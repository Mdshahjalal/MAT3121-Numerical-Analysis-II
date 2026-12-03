# Quality & Security Report — MAT 3121 Open Course Web System

Audit date: 3 December 2026 · Scope: GitHub Pages site (`docs/`), feedback backend (`feedback/Code.gs`, Google Apps Script), admin dashboard.
Frameworks: **ISO/IEC 25010** (product quality), **OWASP Top 10 (2021)** (security), **WCAG 2.2 AA** (accessibility), **Google Lighthouse** (performance / best practice / SEO), **W3C HTML** (html-validate), link integrity (linkinator).

## 1. Automated scores (after fixes)

| Page | Performance | Accessibility | Best practices | SEO |
|---|---|---|---|---|
| Home (index) | 100 | 100 | 96* | 100 |
| Feedback | 100 | 100 | 96* | 91† |
| Certificate | 97 | 100 | 100 | 100 |
| Unit quiz | 100 | 100 | 100 | 100 |
| Lab code walkthrough | 99 | 100 | 100 | 100 |
| Help / About / Verify | 100 | 100 | 100 | 100 |
| Admin | 100 | 100 | 100 | n/a (deliberately `noindex`) |

\* only a network error from the audit sandbox reaching Google; not reproducible for real visitors.
† `robots.txt` lives at the user-site root (not controllable from a project page); a `sitemap.xml` is provided.
Links: 77 internal links checked, **0 broken**.

## 2. ISO/IEC 25010 quality matrix

| Characteristic | Sub-characteristics checked | Finding (before) | Action | Status |
|---|---|---|---|---|
| Functional suitability | completeness, correctness | All units, labs, quizzes, certificates, feedback, admin work end-to-end | — | ✅ Pass |
| Performance efficiency | time behaviour, resource use | Static pages, no frameworks; LCP < 1 s | — | ✅ Pass |
| Compatibility | co-existence, interoperability | Works offline-first; Google Sheet + CSV export for SPSS/R/Excel | — | ✅ Pass |
| Interaction capability (usability) | learnability, operability, user-error protection, accessibility | Plain-text back links; tabs lacked ARIA roles; low-contrast text; iframes without titles | Home button + floating home FAB; ARIA tabs; contrast ≥ 4.5:1; iframe titles; `<main>` landmarks; required-answer checks | ✅ Fixed |
| Reliability | availability, fault tolerance | Depends on GitHub Pages + Google Apps Script (both high-availability); feedback page degrades gracefully if backend is unreachable | — | ✅ Pass |
| Security | confidentiality, integrity, accountability, authenticity | See section 3 | 9 fixes | ✅ Fixed |
| Maintainability | modularity, modifiability, testability | Generators (`build_site.py`, `build_extras.py`, `docgen.py`) + shared post-processor so fixes persist on rebuild | QA post-processor hooked into all generators | ✅ Pass |
| Flexibility (portability) | adaptability, installability | Responsive layouts (mobile tested), print styles, PDFs | — | ✅ Pass |
| Safety / privacy | — | No names, e-mails or IPs collected; small-sample suppression (results hidden until n ≥ 3) | — | ✅ Pass |

## 3. Security matrix (OWASP Top 10 mapping)

| # | Risk | Finding | Severity | Fix | Status |
|---|---|---|---|---|---|
| A01 Broken access control | Admin key sent in URL query (`?admin=`) → could leak via history/logs | Medium | Admin read is now **POST-only**; GET admin removed | ✅ |
| A02 Cryptographic failures | Admin key stored in public repo? | — | Only a SHA-256 hash is stored; 72-bit random key | ✅ |
| A03 Injection (spreadsheet/CSV formula) | Values starting `= + - @` would execute as formulas in Google Sheets / Excel | High | Server prefixes with `'`; CSV export escapes the same | ✅ |
| A03 Injection (XSS) | Free-text country rendered in public chart with partial escaping | Medium | Full HTML escaping; admin already escaped | ✅ |
| A04 Insecure design (column flooding) | Any JSON key created a new Sheet column | High | Strict field **whitelist** + value-range validation (Likert 1–5, NPS 0–10) + length caps | ✅ |
| A04 Insecure design (spam/flood) | No bot or rate protection | Medium | Hidden **honeypot** field + global **throttle** (40 submissions/min) | ✅ |
| A05 Security misconfiguration | No Content-Security-Policy / referrer policy | Medium | CSP on feedback & admin pages; `strict-origin-when-cross-origin` referrer on all pages | ✅ |
| A05 | `target="_blank"` without `rel="noopener"` | Low | Added everywhere | ✅ |
| A07 Identification & authentication | Password field without autocomplete hint | Low | `autocomplete="current-password"` | ✅ |
| A08 Software/data integrity | Third-party scripts | — | None (KaTeX self-hosted; only Google Fonts CSS on certificates) | ✅ |
| A09 Logging & monitoring | — | — | Every response time-stamped; admin can hide/restore (no deletion) | ✅ |
| Secrets scan | Repository history scanned for keys/tokens | — | None found | ✅ |

Residual risks (accepted): GitHub Pages cannot send HTTP security headers (CSP via `<meta>` only, no `frame-ancestors`); the admin key is a shared secret — change it by replacing `KEY_HASH` in `Code.gs` and redeploying.

## 4. Quality-control procedure (repeatable)

1. Rebuild pages (`build_site.py`, `build_extras.py`, `docgen.py`) — the QA post-processor (`homebtn.py`) re-applies home buttons, favicon, meta description, referrer policy, button types, iframe titles and `noopener` automatically.
2. Run `lighthouse` on the key pages (target ≥ 95 in every category), `linkinator` (0 broken), `html-validate`.
3. Backend smoke test: wrong key → `not authorised`; invalid form → `bad request`; honeypot → silently dropped.
4. Review the admin dashboard weekly: hide spam, check Cronbach's α (≥ 0.7) once each survey has ≥ 30 responses.
