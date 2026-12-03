// MAT3121 course feedback backend (Google Apps Script web app).
// Deploy: Execute as "Me", access "Anyone". Responses go to the Google Sheet
// "MAT3121 Course Feedback" in the owner's Drive. Public GET returns anonymous
// aggregates only; admin calls need the admin key (only its SHA-256 hash is stored here).
const KEY_HASH = '27bb6ba169eaf593199baecb2f95f808d10eed04b022a4852b2ddd0b756f8ccf';
const NUM = /^(LV|OC|VQ|MT|OV|CO|CL)\d$|^(nps|diff)$/;
const GROUPS = ['unit1', 'unit2', 'unit3', 'unit4', 'unit5', 'course'];
const FIELDS = /^(form|unit|role|country|level|src|(LV|OC|VQ|MT|OV|CO|CL)\d|nps|diff|hours|best|improve|unclear|consent|lang|bestunit|cert)$/;
// Neutralise spreadsheet formula injection and enforce value ranges.
function clean_(k, v) {
  v = String(v === undefined || v === null ? '' : v).slice(0, k === 'best' || k === 'improve' || k === 'unclear' ? 2000 : 80);
  if (/^(LV|OC|VQ|MT|OV|CO|CL)\d$|^diff$/.test(k)) return /^[1-5]$/.test(v) ? v : '';
  if (k === 'nps') return /^([0-9]|10)$/.test(v) ? v : '';
  if (k === 'unit') return /^[0-5]$/.test(v) ? v : '';
  if (k === 'form') return v === 'unit' || v === 'course' ? v : '';
  return /^[=+\-@\t\r]/.test(v) ? "'" + v : v;
}
function throttle_() {             // global flood guard: at most 40 submissions per minute
  const c = CacheService.getScriptCache(), k = 'n' + Math.floor(Date.now() / 60000), n = +(c.get(k) || 0);
  if (n >= 40) return false; c.put(k, String(n + 1), 120); return true;
}

function book_() {
  const p = PropertiesService.getScriptProperties();
  let id = p.getProperty('ID');
  if (!id) { id = SpreadsheetApp.create('MAT3121 Course Feedback').getId(); p.setProperty('ID', id); }
  return SpreadsheetApp.openById(id);
}
function setup() { return book_().getUrl(); }
function settings_() {
  const s = JSON.parse(PropertiesService.getScriptProperties().getProperty('SET') || '{}');
  s.open = s.open || {}; GROUPS.forEach(g => { if (s.open[g] === undefined) s.open[g] = true; });
  if (s.publicResults === undefined) s.publicResults = true;
  if (s.minN === undefined) s.minN = 3;          // hide detailed public results until n >= minN (privacy)
  s.notice = s.notice || '';
  return s;
}
function isAdmin_(k) {
  if (!k) return false;
  const h = Utilities.computeDigest(Utilities.DigestAlgorithm.SHA_256, String(k), Utilities.Charset.UTF_8)
    .map(b => ('0' + (b & 255).toString(16)).slice(-2)).join('');
  return h === KEY_HASH;
}
function rows_() {
  const v = book_().getSheets()[0].getDataRange().getValues();
  const head = v.shift() || [];
  return { head, rows: v.map((r, i) => { const o = { _row: i + 2 }; head.forEach((h, j) => o[h] = r[j]); return o; }).filter(o => o.form) };
}
const has_ = x => x !== '' && x !== undefined && x !== null;
const key_ = o => o.form === 'course' ? 'course' : 'unit' + o.unit;

function doPost(e) {
  const lock = LockService.getScriptLock(); lock.waitLock(20000);
  try {
    let d = JSON.parse(e.postData.contents);
    if (d.action) {                                   // admin actions
      if (!isAdmin_(d.key)) return out_({ ok: false, error: 'not authorised' });
      if (d.action === 'read') { const R = rows_(); return out_({ ok: true, settings: settings_(), sheet: book_().getUrl(), head: R.head, rows: R.rows, updated: new Date().toISOString() }); }
      if (d.action === 'settings') { PropertiesService.getScriptProperties().setProperty('SET', JSON.stringify(d.settings)); return out_({ ok: true, settings: settings_() }); }
      if (d.action === 'hide' || d.action === 'restore') {
        const sh = book_().getSheets()[0], head = sh.getRange(1, 1, 1, sh.getLastColumn()).getValues()[0];
        let c = head.indexOf('hidden') + 1; if (!c) { c = head.length + 1; sh.getRange(1, c).setValue('hidden'); }
        (d.rows || []).forEach(r => sh.getRange(+r, c).setValue(d.action === 'hide' ? 'yes' : ''));
        return out_({ ok: true });
      }
      return out_({ ok: false, error: 'unknown action' });
    }
    if (d.website) return out_({ ok: true });       // honeypot: bots fill hidden field
    const c = {}; Object.keys(d).forEach(k => { if (FIELDS.test(k)) c[k] = clean_(k, d[k]); });
    if (!d.consent || !c.form) throw new Error('bad request');
    if (!settings_().open[key_(c)]) return out_({ ok: false, error: 'closed' });
    if (!throttle_()) return out_({ ok: false, error: 'busy' });
    d = c; d.consent = 'true'; d.time = new Date().toISOString();
    const sh = book_().getSheets()[0];
    let head = sh.getLastRow() ? sh.getRange(1, 1, 1, sh.getLastColumn()).getValues()[0] : [];
    Object.keys(d).forEach(k => { if (head.indexOf(k) < 0) { head.push(k); sh.getRange(1, head.length).setValue(k); } });
    sh.appendRow(head.map(k => d[k] === undefined ? '' : d[k]));
    return out_({ ok: true });
  } catch (err) { return out_({ ok: false, error: String(err) }); }
  finally { lock.releaseLock(); }
}

function doGet(e) {
  const S = settings_();
  const A = {};
  if (S.publicResults) rows_().rows.forEach(o => {
    if ((o.form !== 'unit' && o.form !== 'course') || o.hidden === 'yes') return;
    const g = A[key_(o)] = A[key_(o)] || { n: 0, m: {}, diff: {}, hours: {}, role: {}, country: {}, nps: [0, 0, 0] };
    g.n++;
    Object.keys(o).forEach(h => { if (NUM.test(h) && has_(o[h]) && !isNaN(o[h])) { const s = g.m[h] = g.m[h] || [0, 0]; s[0] += +o[h]; s[1]++; } });
    if (has_(o.nps)) g.nps[+o.nps >= 9 ? 0 : +o.nps >= 7 ? 1 : 2]++;
    ['diff', 'hours', 'role', 'country'].forEach(f => { if (has_(o[f])) { const x = String(o[f]).trim().slice(0, 40); g[f][x] = (g[f][x] || 0) + 1; } });
  });
  Object.keys(A).forEach(k => { if (A[k].n < S.minN) A[k] = { n: A[k].n, few: true }; });
  return out_({ updated: new Date().toISOString(), open: S.open, publicResults: S.publicResults, minN: S.minN, notice: S.notice, groups: A });
}

function out_(o) { return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON); }
