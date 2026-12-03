const { build } = require('./lib');
const SITE = 'https://mdshahjalal.github.io/MAT3121-Numerical-Analysis-II/';
const B = [
 ['h1', '1. Verdict'],
 ['ok', 'The system is ready for public release', 'All components were reviewed and tested on 3 December 2026. Every defect found during this review was fixed and re-verified. No open critical, high or medium issues remain. The course website, the YouTube channel, the quiz system, the feedback system and the admin dashboard work correctly and securely.'],
 ['table', ['Area', 'Result', 'Status'], [
   ['Website quality (Lighthouse)', 'Accessibility 100 on every page; performance 90–100; best practice 96–100; SEO 91–100', 'Pass'],
   ['Links', '122 internal links checked, 0 broken', 'Pass'],
   ['HTML conformance', '18 pages; all errors fixed during this review', 'Pass'],
   ['Security (OWASP Top 10)', 'No secrets in the repository; all backend protections verified live', 'Pass'],
   ['Academic integrity', 'Answer keys, solution PDFs and solution-video links released only after an attempt', 'Pass (after fix)'],
   ['YouTube', '47-video public playlist; quiz solution videos unlisted', 'Pass (after fix)'],
   ['Privacy', 'Anonymous feedback, small-sample suppression, optional names only', 'Pass']], [2.4, 4.6, 1.3]],
 ['h1', '2. Scope'],
 ['ul', ['**Website** (' + SITE + '): home page with 5 unit sections, lecture tables, assignments, official quiz cards, rating banners, Labs section with 5 lab cards; 18 pages in total.', '**Learning tools**: practice quizzes, official quiz system (Part A online marking, Part B self-assessment, achievement report PDF), certificates and verification, line-by-line lab walkthroughs.', '**Feedback and analytics**: unit and end-of-course surveys, public results, admin dashboard (statistics, moderation, settings, quiz analytics, Part B review).', '**Backend**: Google Apps Script web app and Google Sheet.', '**YouTube**: channel @MathEdges, course playlist, captions and visibility.']],
 ['h1', '3. Measured results'],
 ['h2', '3.1 Lighthouse (after fixes)'],
 ['table', ['Page', 'Perf.', 'Access.', 'Best pr.', 'SEO'], [
   ['Home', '90', '100', '96*', '100'], ['Official quiz', '99', '100', '100', '91†'], ['Feedback', '100', '100', '96*', '91†'], ['Certificate', '97', '100', '100', '100'],
   ['Practice quiz', '100', '100', '100', '100'], ['Lab walkthrough', '93', '100', '100', '100'], ['Help', '100', '100', '100', '100'], ['Admin', '100', '100', '100', 'n/a‡']], [3, 1, 1, 1, 1]],
 ['p', '* Only deduction: the audit machine cannot reach Google’s servers (not seen by real visitors). † A project site cannot own robots.txt; a sitemap is provided. ‡ The admin page is deliberately hidden from search engines. Home-page performance (90) reflects the many lecture links and lab figures; images are lazy-loaded.'],
 ['h2', '3.2 Live backend tests'],
 ['table', ['Test', 'Expected', 'Observed'], [
   ['Public results request', 'Aggregates only, no raw rows', 'Pass'], ['Admin access with a wrong key', 'Refused', '“not authorised”'],
   ['Quiz attempt without the integrity pledge', 'Refused', 'Refused with message'], ['Quiz attempt with too few answers', 'Refused', 'Refused with message'],
   ['Quiz for a non-existent unit', 'Refused', '“quiz not available”'], ['Solutions request with a fake attempt ID', 'Refused', '“attempt not found”'],
   ['Feedback with an invalid form type', 'Refused', '“bad request”'], ['Bot submission (hidden field filled)', 'Silently dropped', 'Dropped'],
   ['Official quiz page online', 'HTTP 200', '200']], [3.4, 2, 2]],
 ['h2', '3.3 Security scan of the public repository'],
 ['table', ['Check', 'Result'], [['Admin key, API keys, tokens, private keys', 'None found'], ['Quiz answer keys', 'None found (stored only on the server)'], ['Quiz solution PDFs', 'None found (stored only on the server)'], ['Quiz solution video links (including history)', 'None found']], [4, 3]],
 ['h1', '4. Issues found in this review and fixed'],
 ['table', ['#', 'Issue', 'Severity', 'Fix', 'Status'], [
   ['1', 'The five quiz solution videos were still Public on YouTube: an earlier change to Unlisted had not been saved', 'High (integrity)', 'Set to Unlisted and confirmed on a fresh load of YouTube Studio', 'Fixed'],
   ['2', 'Links without a target address (question paper and solution download buttons)', 'Low', 'Default addresses added', 'Fixed'],
   ['3', 'Empty headings filled only by script (quiz, certificate)', 'Low', 'Default text added', 'Fixed'],
   ['4', 'Text fields without a declared type (verify page)', 'Low', 'type="text" added', 'Fixed'],
   ['5', 'Feedback form without a submit button (accessibility rule)', 'Low', 'Hidden submit button added', 'Fixed']], [0.4, 3.6, 1.3, 2.8, 0.8]],
 ['warn', 'Correction to an earlier report', 'An earlier message stated that the quiz solution videos had been made Unlisted. This review found that change had not been saved; they were still Public until it was corrected and verified today.'],
 ['h1', '5. Quality by component'],
 ['table', ['Component', 'Assessment'], [
   ['Course content', '47 videos with captions, unit notes (167 pages), 31 handouts, 5 labs, 5 assignments with worked answers and video solutions, 5 official quizzes with full solutions.'],
   ['Official quiz system', '40-minute timer, integrity pledge, server-side marking, solutions and video unlocked only after an attempt, Part B self-assessment rubric, encouraging achievement report (PDF), “quiz to learn, not to be judged” messaging.'],
   ['Feedback system', 'Standards-based questionnaire (SEEQ/CEQ style), public anonymous results with small-sample suppression, admin moderation and statistics (means, CI, Cronbach’s α, NPS).'],
   ['Labs section', 'Five lab cards with figures, walkthrough video/web/PDF, lab sheets, Python and MATLAB files, experiments.'],
   ['Accessibility', 'WCAG 2.2 AA (score 100), captions, keyboard use, contrast, home button and floating home icon on every subpage.'],
   ['Documentation', 'System documentation, deployment guide, new-course playbook, quality and course audit reports, all scripts in system/.']], [2, 6]],
 ['h1', '6. Notes and recommendations (not blocking)'],
 ['ul', ['**Unrelated draft on the channel**: a draft video titled “Adult Neck Pillow…” is not part of the course. It is private (draft) and not visible, but you may wish to delete it.', '**Shared solutions**: a student who has attempted a quiz can still pass on the revealed PDF or video link; the integrity pledge and the “learning, not judging” approach address this.', '**Admin key**: keep it private; it can be changed at any time (Deployment Guide, section 4).', '**Course audit recommendations** (interaction, quiz banks, learner support, Bangla subtitles) remain valid next steps for version 1.1.']],
 ['h1', '7. Conclusion'],
 ['p', 'After this review and the fixes above, the MAT 3121 open course system meets the quality, accessibility, security and academic-integrity standards set for it. **The system is OK and can be made public.**']];
(async () => { await build({ title: 'Final System Audit Review', subtitle: 'Pre-release review of the MAT 3121 open course system', kind: 'Audit review report', date: '3 December 2026',
  abstract: 'Full review of the website, learning tools, quiz and feedback systems, backend, repository and YouTube channel, with live tests, issues found and fixed, and a release verdict.',
  info: [['Course', 'MAT 3121 Numerical Analysis II (open course)'], ['Website', SITE], ['Review date', '3 December 2026'], ['Verdict', 'Ready for public release']] }, B, 'out4/MAT3121-Final-System-Audit-Review.docx'); console.log('ok'); })();
