/* MAT 3121 unit certificates: shared data and helpers */
const CERT = {
  site: 'https://mdshahjalal.github.io/MAT3121-Numerical-Analysis-II/',
  course: 'MAT 3121 Numerical Analysis II',
  provider: 'Jamalpur Science & Technology University',
  dept: 'Department of Mathematics',
  pass: 6, total: 8,
  units: {
    1: { title: 'Iterative Techniques in Matrix Algebra', lectures: 7,
         topics: 'Vector and matrix norms, Jacobi, Gauss–Seidel and SOR methods, convergence theory, Gerschgorin discs, the power method, Householder reduction and the QR algorithm' },
    2: { title: 'Nonlinear Systems of Equations', lectures: 5,
         topics: "Fixed-point iteration for systems, Newton's method, Broyden's quasi-Newton method and steepest descent" },
    3: { title: 'Initial-Value Problems for Ordinary Differential Equations', lectures: 7,
         topics: "Euler's, Taylor and Runge–Kutta methods, extrapolation, systems and higher-order equations, multistep and predictor–corrector methods, stability and stiffness" },
    4: { title: 'Boundary-Value Problems for Ordinary Differential Equations', lectures: 6,
         topics: 'Linear and nonlinear shooting, finite-difference methods for linear and nonlinear problems, the Rayleigh–Ritz method and cubic splines' },
    5: { title: 'Numerical Solution of Partial Differential Equations', lectures: 6,
         topics: 'Elliptic problems and the five-point formula, explicit, implicit and Crank–Nicolson methods for the heat equation, the wave equation and stability analysis' }
  }
};

const certKey = u => 'mat3121_pass_u' + u;
function getPass(u) { try { return JSON.parse(localStorage.getItem(certKey(u)) || 'null'); } catch (e) { return null; } }
function setPass(u, score, total) {
  try {
    const old = getPass(u);
    if (old && old.score >= score) return old;
    const rec = { score, total, date: new Date().toISOString().slice(0, 10) };
    localStorage.setItem(certKey(u), JSON.stringify(rec)); return rec;
  } catch (e) { return null; }
}
const norm = s => (s || '').normalize('NFC').replace(/\s+/g, ' ').trim();
async function certId(d) {
  const txt = ['MAT3121', d.u, norm(d.n).toLowerCase(), norm(d.sid).toLowerCase(), norm(d.dep).toLowerCase(), norm(d.uni).toLowerCase(), d.s, d.d].join('|');
  const buf = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(txt));
  const h = [...new Uint8Array(buf)].map(b => b.toString(16).padStart(2, '0')).join('').toUpperCase();
  return `M3121-U${d.u}-${h.slice(0, 4)}-${h.slice(4, 8)}-${h.slice(8, 12)}`;
}
function fmtDate(iso) {
  const [y, m, d] = iso.split('-').map(Number);
  return new Date(Date.UTC(y, m - 1, d)).toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC' });
}
function verifyUrl(d, id) {
  const p = new URLSearchParams({ u: d.u, n: norm(d.n), sid: norm(d.sid), uni: norm(d.uni), dep: norm(d.dep), s: d.s, d: d.d, id });
  return CERT.site + 'verify.html?' + p.toString();
}
const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };

/* Builds the certificate DOM. All user text goes in via textContent (no HTML injection). */
function renderCertificate(host, d, id) {
  const U = CERT.units[d.u];
  host.innerHTML = '';
  const c = el('div', 'cert'); host.appendChild(c);
  c.insertAdjacentHTML('beforeend', `
  <svg class="frame" viewBox="0 0 297 210" preserveAspectRatio="none" aria-hidden="true">
    <rect x="6" y="6" width="285" height="198" fill="none" stroke="#1e3a2c" stroke-width="1.6"/>
    <rect x="9" y="9" width="279" height="192" fill="none" stroke="#b8913a" stroke-width="0.5"/>
    <rect x="11" y="11" width="275" height="188" fill="none" stroke="#b8913a" stroke-width="0.25"/>
  </svg>
  ${['tl','tr','bl','br'].map(p => `<svg class="corner ${p}" viewBox="0 0 40 40" aria-hidden="true"><path d="M2 38 V14 Q2 2 14 2 H38" fill="none" stroke="#b8913a" stroke-width="1.4"/><path d="M7 38 V17 Q7 7 17 7 H38" fill="none" stroke="#1e3a2c" stroke-width="0.8"/><circle cx="14" cy="14" r="2.4" fill="#b8913a"/></svg>`).join('')}
  <div class="wm" aria-hidden="true">∑</div>`);
  const top = el('div', 'top'); c.appendChild(top);
  top.insertAdjacentHTML('beforeend', `<svg class="logo" viewBox="0 0 64 64" aria-hidden="true"><circle cx="32" cy="32" r="30" fill="#1e3a2c"/><circle cx="32" cy="32" r="26" fill="none" stroke="#b8913a" stroke-width="1.5"/><text x="32" y="41" text-anchor="middle" font-family="Cormorant Garamond,Georgia,serif" font-size="26" font-weight="700" fill="#f2e6c4">∫∑</text></svg>`);
  const org = el('div', 'org'); top.appendChild(org);
  org.appendChild(el('div', 'uni', CERT.provider));
  org.appendChild(el('div', 'dept', CERT.dept + ' · MathEdges Open Course'));
  const mid = el('div', 'mid'); c.appendChild(mid);
  mid.appendChild(el('div', 'title', 'Certificate of Completion'));
  mid.appendChild(el('div', 'sub', 'Unit ' + d.u + ' · ' + CERT.course));
  mid.appendChild(el('div', 'lead', 'This is to certify that'));
  const nm = el('div', 'name', norm(d.n)); mid.appendChild(nm);
  const who = [];
  if (norm(d.sid)) who.push('Student ID ' + norm(d.sid));
  if (norm(d.dep)) who.push(norm(d.dep));
  if (norm(d.uni)) who.push(norm(d.uni));
  mid.appendChild(el('div', 'who', who.join('  ·  ')));
  const body = el('div', 'body'); mid.appendChild(body);
  body.append('has successfully completed ');
  body.appendChild(el('b', null, 'Unit ' + d.u + ': ' + U.title));
  body.append(' of the course ');
  body.appendChild(el('b', null, CERT.course));
  body.append(`, comprising ${U.lectures} video lectures, a unit review, lecture notes, handouts and a computer lab, and has passed the unit assessment.`);
  mid.appendChild(el('div', 'topics', 'Topics covered: ' + U.topics + '.'));
  const facts = el('div', 'facts'); mid.appendChild(facts);
  [['Assessment score', d.s + ' / ' + CERT.total + '  (' + Math.round(100 * d.s / CERT.total) + '%)'],
   ['Date of completion', fmtDate(d.d)],
   ['Certificate ID', id]].forEach(([k, v]) => { const f = el('div', 'fact'); f.appendChild(el('span', 'k', k)); f.appendChild(el('span', 'v', v)); facts.appendChild(f); });
  const foot = el('div', 'foot'); c.appendChild(foot);
  const s1 = el('div', 'sig'); s1.appendChild(el('div', 'line')); s1.appendChild(el('div', 'role', 'Course Team, MathEdges')); s1.appendChild(el('div', 'role2', 'MAT 3121 Numerical Analysis II'));
  const seal = el('div', 'seal'); seal.insertAdjacentHTML('beforeend', `<svg viewBox="0 0 120 120" aria-hidden="true"><defs><path id="sc" d="M60 60 m-44 0 a44 44 0 1 1 88 0 a44 44 0 1 1 -88 0"/></defs>
    <g fill="#b8913a">${Array.from({length: 36}, (_, i) => { const a = i * 10 * Math.PI / 180; return `<circle cx="${(60 + 57 * Math.cos(a)).toFixed(2)}" cy="${(60 + 57 * Math.sin(a)).toFixed(2)}" r="3.2"/>`; }).join('')}</g>
    <circle cx="60" cy="60" r="56" fill="#b8913a"/><circle cx="60" cy="60" r="51" fill="#1e3a2c"/><circle cx="60" cy="60" r="34" fill="none" stroke="#e9c46a" stroke-width="1"/>
    <text font-family="Cormorant Garamond,Georgia,serif" font-size="10.5" letter-spacing="2" fill="#f2e6c4"><textPath href="#sc" startOffset="0">MAT 3121 · NUMERICAL ANALYSIS II · MATHEDGES ·</textPath></text>
    <text x="60" y="57" text-anchor="middle" font-family="Cormorant Garamond,Georgia,serif" font-size="13" font-weight="700" fill="#e9c46a">UNIT</text>
    <text x="60" y="80" text-anchor="middle" font-family="Cormorant Garamond,Georgia,serif" font-size="30" font-weight="700" fill="#f2e6c4">${d.u}</text></svg>`);
  const s2 = el('div', 'sig'); s2.appendChild(el('div', 'line')); s2.appendChild(el('div', 'role', CERT.dept)); s2.appendChild(el('div', 'role2', CERT.provider));
  foot.append(s1, seal, s2);
  c.appendChild(el('div', 'cnote', 'Open online course unit certificate, awarded on passing the unit self-assessment; not an academic transcript or credit.  Verify: ' + CERT.site.replace('https://', '') + 'verify.html'));
  // shrink long names to fit
  requestAnimationFrame(() => { let fs = 44; nm.style.fontSize = fs + 'px'; while (nm.scrollWidth > nm.clientWidth && fs > 22) { fs -= 2; nm.style.fontSize = fs + 'px'; } });
}
