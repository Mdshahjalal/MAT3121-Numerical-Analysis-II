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
// ── Official unit quizzes: server-side marking; answer keys and solution PDFs never leave the server before an attempt ──
function sheet_(name, head) {
  const b = book_(); let sh = b.getSheetByName(name);
  if (!sh) { sh = b.insertSheet(name); if (head) sh.appendRow(head); }
  return sh;
}
function quizcfg_() { return JSON.parse(PropertiesService.getScriptProperties().getProperty('QUIZ') || '{"keys":{},"video":{}}'); }
function pdf_(u) {
  const v = sheet_('Files').getDataRange().getValues().filter(r => String(r[0]) === String(u));
  return v.length ? v.map(r => r.slice(2).join('')).join('') : '';
}
const PB_HEAD = ['id', 'time', 'unit', 'files', 'txt11', 'txt12', 'm11', 'm12', 'comment', 'marked', 'report'];
function partB_(id) {
  const r = sheet_('PartB', PB_HEAD).getDataRange().getValues().find(x => x[0] === id);
  if (!r) return { status: 'none' };
  let rep = null; try { rep = r[10] ? JSON.parse(r[10]) : null; } catch (e) {}
  return r[6] === '' ? { status: 'pending', files: +r[3], txt11: r[4], txt12: r[5] }
    : { status: 'marked', by: String(r[9]).indexOf('self') === 0 ? 'self' : 'instructor', files: +r[3], txt11: r[4], txt12: r[5], m11: +r[6], m12: +r[7], comment: r[8], report: rep };
}
function result_(row, cfg) {
  const u = String(row[2]), key = cfg.keys[u] || '', a = String(row[3]);
  return { ok: true, id: row[1], unit: +u, score: +row[4], of: key.length, answers: a, key: key,
    correct: key.split('').map((k, i) => a[i] === k ? 1 : 0), video: cfg.video[u] || '', pdf: pdf_(u), partB: partB_(row[1]) };
}
function quiz_(d) {
  const cfg = quizcfg_();
  if (d.quiz === 'attempt') {
    if (d.website) return out_({ ok: false, error: 'rejected' });
    const u = String(d.unit), key = cfg.keys[u];
    if (!/^[1-5]$/.test(u) || !key) return out_({ ok: false, error: 'quiz not available' });
    if (!d.pledge) return out_({ ok: false, error: 'please accept the academic integrity pledge' });
    const a = String(d.ans || '').toLowerCase().replace(/[^a-d-]/g, '-').slice(0, key.length).padEnd(key.length, '-');
    if ((a.match(/-/g) || []).length > key.length / 2) return out_({ ok: false, error: 'answer at least half of the questions' });
    if (!throttle_()) return out_({ ok: false, error: 'busy, try again in a minute' });
    const score = a.split('').filter((c, i) => c === key[i]).length;
    const id = Utilities.getUuid().replace(/-/g, '').slice(0, 16);
    const secs = Math.max(0, Math.min(86400, +d.secs || 0)), name = clean_('country', d.name || '').slice(0, 60);
    const row = [new Date().toISOString(), id, u, a, score, secs, name, d.pledge ? 'yes' : ''];
    sheet_('QuizAttempts', ['time', 'id', 'unit', 'answers', 'score', 'seconds', 'name', 'pledge']).appendRow(row);
    // Part B: typed final answers and photos/PDF of handwritten working, stored for instructor marking
    const files = (Array.isArray(d.files) ? d.files : []).slice(0, 6).filter(f => /^(image\/(jpeg|png)|application\/pdf)$/.test(f.type) && typeof f.data === 'string' && /^[A-Za-z0-9+/=]+$/.test(f.data));
    let total = 0; const keep = files.filter(f => (total += f.data.length) <= 6000000);
    const t11 = clean_('best', d.txt11 || '').slice(0, 1500), t12 = clean_('best', d.txt12 || '').slice(0, 1500);
    if (keep.length || t11 || t12) {
      const up = sheet_('Uploads', ['id', 'n', 'type', 'data']);
      keep.forEach((f, n) => { const ch = []; for (let i = 0; i < f.data.length; i += 45000) ch.push(f.data.slice(i, i + 45000)); up.appendRow([id, n, f.type].concat(ch)); });
      const pb = sheet_('PartB', PB_HEAD);
      if (pb.getRange(1, 11).getValue() !== 'report') pb.getRange(1, 11).setValue('report');
      pb.appendRow([id, row[0], u, keep.length, t11, t12, '', '', '', '', '']);
    }
    return out_(result_(row, cfg));
  }
  if (d.quiz === 'selfb') {                      // student's honest self-assessment of Part B against the model solutions
    const id = String(d.id || '').replace(/[^0-9a-f]/g, '');
    const q = id && sheet_('QuizAttempts', ['time', 'id', 'unit', 'answers', 'score', 'seconds', 'name', 'pledge']).getDataRange().getValues().find(x => x[1] === id);
    if (!q) return out_({ ok: false, error: 'attempt not found' });
    const m = x => Math.max(0, Math.min(5, Math.round((+x || 0) * 2) / 2)), sh = sheet_('PartB', PB_HEAD), v = sh.getDataRange().getValues(), i = v.findIndex(r => r[0] === id);
    if (i > 0 && String(v[i][9]).indexOf('instructor') === 0) return out_({ ok: false, error: 'already marked by the instructor' });
    const ticks = JSON.stringify(d.ticks || {}).slice(0, 2000), when = 'self ' + new Date().toISOString();
    if (i > 0) sh.getRange(i + 1, 7, 1, 5).setValues([[m(d.m11), m(d.m12), '', when, ticks]]);
    else sh.appendRow([id, new Date().toISOString(), String(q[2]), 0, '', '', m(d.m11), m(d.m12), '', when, ticks]);
    return out_({ ok: true });
  }
  if (d.quiz === 'reveal') {
    const id = String(d.id || '').replace(/[^0-9a-f]/g, '');
    const r = id && sheet_('QuizAttempts', ['time', 'id', 'unit', 'answers', 'score', 'seconds', 'name', 'pledge']).getDataRange().getValues().find(x => x[1] === id);
    return out_(r ? result_(r, cfg) : { ok: false, error: 'attempt not found' });
  }
  return out_({ ok: false, error: 'unknown request' });
}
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
    if (d.quiz) return quiz_(d);
    if (d.action) {                                   // admin actions
      if (!isAdmin_(d.key)) return out_({ ok: false, error: 'not authorised' });
      if (d.action === 'getfiles') {
        const id = String(d.id || '');
        const f = sheet_('Uploads', ['id', 'n', 'type', 'data']).getDataRange().getValues().filter(r => r[0] === id).map(r => ({ n: r[1], type: r[2], data: r.slice(3).join('') }));
        return out_({ ok: true, files: f });
      }
      if (d.action === 'markb') {
        const sh = sheet_('PartB', PB_HEAD), v = sh.getDataRange().getValues(), i = v.findIndex(r => r[0] === String(d.id));
        if (i < 1) return out_({ ok: false, error: 'not found' });
        const m = x => Math.max(0, Math.min(5, Math.round((+x || 0) * 2) / 2));
        sh.getRange(i + 1, 7, 1, 4).setValues([[m(d.m11), m(d.m12), clean_('best', d.comment || '').slice(0, 1000), 'instructor ' + new Date().toISOString()]]);
        return out_({ ok: true });
      }
      if (d.action === 'purgetest') {             // delete instructor test attempts (name starts with "TEST (admin)")
        const qa = sheet_('QuizAttempts'), v = qa.getDataRange().getValues(), ids = [];
        for (let i = v.length - 1; i >= 1; i--) if (String(v[i][6]).indexOf('TEST (admin)') === 0) { ids.push(v[i][1]); qa.deleteRow(i + 1); }
        ['PartB', 'Uploads'].forEach(n => { const sh = sheet_(n), w = sh.getDataRange().getValues(); for (let i = w.length - 1; i >= 1; i--) if (ids.indexOf(w[i][0]) >= 0) sh.deleteRow(i + 1); });
        return out_({ ok: true, deleted: ids.length });
      }
      if (d.action === 'quizcfg') { PropertiesService.getScriptProperties().setProperty('QUIZ', JSON.stringify(d.cfg)); return out_({ ok: true }); }
      if (d.action === 'putfile') {               // solution PDF stored as base64 chunks in a hidden sheet
        const sh = sheet_('Files'), u = String(d.unit), v = sh.getDataRange().getValues();
        for (let i = v.length; i >= 1; i--) if (String(v[i - 1][0]) === u && d.part === 0) sh.deleteRow(i);
        const s = String(d.data), ch = []; for (let i = 0; i < s.length; i += 45000) ch.push(s.slice(i, i + 45000));
        sh.appendRow([u, d.part].concat(ch)); return out_({ ok: true, cells: ch.length });
      }
      if (d.action === 'read') { const R = rows_(), Q = sheet_('QuizAttempts', ['time', 'id', 'unit', 'answers', 'score', 'seconds', 'name', 'pledge']).getDataRange().getValues(); return out_({ ok: true, settings: settings_(), sheet: book_().getUrl(), head: R.head, rows: R.rows, quiz: Q.slice(1), keys: quizcfg_().keys, partB: sheet_('PartB', PB_HEAD).getDataRange().getValues().slice(1), updated: new Date().toISOString() }); }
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
