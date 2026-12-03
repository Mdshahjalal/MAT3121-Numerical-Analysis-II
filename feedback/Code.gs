// MAT3121 course feedback backend (Google Apps Script web app).
// Deploy: Execute as "Me", access "Anyone". Responses go to the Google Sheet
// "MAT3121 Course Feedback" in the owner's Drive; doGet serves anonymous aggregates only.
const NUM = /^(LV|OC|VQ|MT|OV|CO|CL)\d$|^(nps|diff)$/;

function book_() {
  const p = PropertiesService.getScriptProperties();
  let id = p.getProperty('ID');
  if (!id) { id = SpreadsheetApp.create('MAT3121 Course Feedback').getId(); p.setProperty('ID', id); }
  return SpreadsheetApp.openById(id);
}

function setup() { return book_().getUrl(); }   // run once from the editor to create the sheet

function doPost(e) {
  const lock = LockService.getScriptLock(); lock.waitLock(20000);
  try {
    const d = JSON.parse(e.postData.contents);
    if (!d.consent || !d.form) throw new Error('bad request');
    d.time = new Date().toISOString();
    const sh = book_().getSheets()[0];
    let head = sh.getLastRow() ? sh.getRange(1, 1, 1, sh.getLastColumn()).getValues()[0] : [];
    Object.keys(d).forEach(k => { if (head.indexOf(k) < 0) { head.push(k); sh.getRange(1, head.length).setValue(k); } });
    sh.appendRow(head.map(k => d[k] === undefined ? '' : String(d[k]).slice(0, 3000)));
    return out_({ ok: true });
  } catch (err) { return out_({ ok: false, error: String(err) }); }
  finally { lock.releaseLock(); }
}

function doGet() {
  const sh = book_().getSheets()[0], v = sh.getDataRange().getValues();
  const head = v.shift() || [], A = {};
  const has = x => x !== '' && x !== undefined && x !== null;
  v.forEach(r => {
    const o = {}; head.forEach((h, i) => o[h] = r[i]);
    if (o.form !== 'unit' && o.form !== 'course') return;
    const key = o.form === 'course' ? 'course' : 'unit' + o.unit, g = A[key] = A[key] || { n: 0, m: {}, diff: {}, hours: {}, role: {}, country: {}, nps: [0, 0, 0] };
    g.n++;
    head.forEach(h => { if (NUM.test(h) && has(o[h]) && !isNaN(o[h])) { const s = g.m[h] = g.m[h] || [0, 0]; s[0] += +o[h]; s[1]++; } });
    if (has(o.nps)) g.nps[+o.nps >= 9 ? 0 : +o.nps >= 7 ? 1 : 2]++;
    ['diff', 'hours', 'role', 'country'].forEach(f => { if (has(o[f])) { const x = String(o[f]).trim().slice(0, 40); g[f][x] = (g[f][x] || 0) + 1; } });
  });
  return out_({ updated: new Date().toISOString(), groups: A });
}

function out_(o) { return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON); }
