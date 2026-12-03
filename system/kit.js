const { build } = require('./lib');
const SITE = 'https://mdshahjalal.github.io/MAT3121-Numerical-Analysis-II/', YT = 'https://www.youtube.com/@MathEdges';
const kit = [
 ['h1', '1. How to use this kit'],
 ['p', 'This kit contains ready-to-use materials to introduce the free MAT 3121 Numerical Analysis II course to JSTU students and to students and teachers across Bangladesh. Copy a text, adjust the details marked in [brackets], and post it. The printable poster (A4, with QR codes) is supplied as a separate PDF and PNG.'],
 ['table', ['Material', 'Where to use', 'When'], [
   ['A4 poster with QR codes', 'Department notice board, classrooms, library, seminar hall', 'Week 1'],
   ['Department notice', 'Official notice board, department page', 'Week 1'],
   ['Facebook post (Bangla)', 'Batch groups, department page, student groups', 'Week 1, then each new unit'],
   ['Facebook post (English)', 'University pages, LinkedIn, academic groups', 'Week 1'],
   ['Messenger / WhatsApp message', 'Class representatives, batch chats', 'Week 1'],
   ['E-mail to teachers', 'Mathematics, Statistics, Physics, CSE, EEE teachers at other universities', 'Weeks 2–6'],
   ['YouTube pinned comment', 'Under every video', 'Once'],
   ['Exam-season post', 'Facebook groups', '2–3 weeks before finals']], [2.6, 4, 1.8]],
 ['h1', '2. Department notice (for the notice board)'],
 ['post', `**Department of Mathematics, Jamalpur Science and Technology University**
**Notice**
Date: [dd/mm/yyyy]
All students of the [3rd year, 1st semester] are informed that a complete free online course for **MAT 3121: Numerical Analysis II** is now available. It contains 47 video lectures and tutorials, unit notes, handouts, Python/MATLAB labs with line-by-line code explanations, self-check quizzes, assignments with video solutions, and unit completion certificates.
Website: ${SITE}
YouTube: ${YT}
Students are strongly encouraged to use these resources for regular study and examination preparation, and to give feedback after each unit through the "Give feedback" button on the website.
[Name]
[Designation], Department of Mathematics`],
 ['h1', '3. Facebook post — Bangla'],
 ['post', `📢 **MAT 3121: Numerical Analysis II — সম্পূর্ণ বিনামূল্যে অনলাইন কোর্স!**
প্রিয় শিক্ষার্থীরা, পুরো কোর্সটি এখন অনলাইনে, একদম ফ্রি 🎓
✅ ৪৭টি ভিডিও: ৩১টি লেকচার, ৫টি ইউনিট রিভিউ, অ্যাসাইনমেন্টের ভিডিও সমাধান ও ল্যাব কোড ব্যাখ্যা
✅ প্রতিটি ইউনিটের নোট ও এক পাতার হ্যান্ডআউট
✅ পাইথন ও MATLAB ল্যাব — প্রতিটি লাইনের ব্যাখ্যাসহ
✅ সেলফ-চেক কুইজ ও ইউনিট সার্টিফিকেট
বিষয়: Jacobi, Gauss–Seidel, SOR, Eigenvalues, Newton's method, Runge–Kutta, Shooting, Finite Difference, Laplace/Heat/Wave equation
🌐 ওয়েবসাইট: ${SITE}
▶️ ইউটিউব: ${YT}
পরীক্ষার প্রস্তুতির জন্য দারুণ সহায়ক — বন্ধুদের সাথে শেয়ার করো! প্রতিটি ইউনিট শেষে ফিডব্যাক দিতে ভুলো না 🙏
#NumericalAnalysis #JSTU #MathEdges #FreeCourse`, 'E9C46A'],
 ['h1', '4. Facebook / LinkedIn post — English'],
 ['post', `📢 **Free complete university course: MAT 3121 Numerical Analysis II**
The full course is now open to everyone, free of charge:
✅ 47 videos — 31 chalkboard lectures, 5 unit reviews, 5 assignment solutions and 5 lab code walkthroughs, all with captions
✅ Unit notes and one-page handouts, every number verified by computer
✅ Python and MATLAB labs explained line by line
✅ Self-check quizzes and free unit completion certificates
Topics: iterative methods and eigenvalues, nonlinear systems, ODE initial- and boundary-value problems, and finite-difference methods for PDEs.
🌐 ${SITE}
▶️ ${YT}
Teachers are welcome to use and share it with their students (CC BY-NC-SA 4.0).
#NumericalAnalysis #OpenEducation #Mathematics #Bangladesh`],
 ['h1', '5. Messenger / WhatsApp message'],
 ['post', `আসসালামু আলাইকুম। MAT 3121 Numerical Analysis II-এর পুরো কোর্স (ভিডিও, নোট, ল্যাব, কুইজ, সার্টিফিকেট) এখন ফ্রি অনলাইনে: ${SITE}
অনুগ্রহ করে ব্যাচের গ্রুপে পিন করে দিও। ধন্যবাদ।
(English) The complete MAT 3121 course is now free online: ${SITE} — please pin it in the batch group. Thank you.`],
 ['h1', '6. E-mail to teachers at other universities'],
 ['post', `**Subject:** Free complete online course for Numerical Analysis II — for your students
Dear [Professor / Dr. Name],
Assalamu alaikum. I hope you are well.
I am [Name], [Designation], Department of Mathematics, Jamalpur Science and Technology University. I have prepared a complete, free online course for Numerical Analysis II (iterative methods and eigenvalues, nonlinear systems, ODE initial- and boundary-value problems, and finite-difference methods for PDEs).
The course includes 47 video lectures and tutorials, unit notes, handouts, Python/MATLAB labs with line-by-line explanations, self-check quizzes, assignments with worked solutions, and unit certificates. All materials are free under a Creative Commons licence (CC BY-NC-SA 4.0).
Website: ${SITE}
YouTube: ${YT}
If it fits your syllabus, I would be grateful if you could share it with your students. Your feedback as a teacher would also be very valuable, and I would be glad to collaborate on future courses.
With kind regards,
[Name]
[Designation], Department of Mathematics
Jamalpur Science and Technology University
[E-mail] · [Phone]`],
 ['h1', '7. YouTube pinned comment'],
 ['post', `📚 Notes, handouts, Python/MATLAB labs, quizzes and free certificates for this course: ${SITE}
নোট, ল্যাব, কুইজ ও সার্টিফিকেট — সব বিনামূল্যে ওয়েবসাইটে। প্রশ্ন থাকলে কমেন্টে লেখো!`],
 ['h1', '8. Exam-season post (Bangla)'],
 ['post', `📝 **Numerical Analysis II ফাইনালের প্রস্তুতি?**
প্রতিটি ইউনিটের রিভিউ ভিডিও, সমাধানসহ এক্সাম-স্টাইল প্রশ্ন আর সেলফ-চেক কুইজ — সব এক জায়গায়, বিনামূল্যে।
👉 ${SITE}
শেষ মুহূর্তের রিভিশনের জন্য প্রতিটি ইউনিটের রিভিউ ভিডিও দেখে কুইজ দাও। শুভকামনা! 🍀`, 'E9C46A'],
 ['h1', '9. Bangla subtitles'],
 ['p', 'The welcome video now has Bangla subtitles (`captions/W0.bn.srt`). For all other videos, YouTube viewers can already choose **Settings → Subtitles → Auto-translate → Bangla**, which translates the English captions automatically. Hand-made Bangla subtitles can be added video by video in the same way as the welcome video.'],
 ['note', 'How viewers turn on Bangla subtitles', 'On any video: click the gear icon (Settings) → Subtitles/CC → English → Auto-translate → Bangla. On mobile: ⋮ → Captions → Auto-translate → Bangla.'],
 ['h1', '10. Outreach plan and tracking'],
 ['table', ['Week', 'Action', 'Measure'], [
   ['1', 'Notice, poster, Bangla post, CR messages at JSTU', 'Website visits, first quiz certificates'],
   ['2', 'Department meeting: recommend as official self-study resource', 'Teachers sharing the link'],
   ['2–6', 'E-mails to 20–30 teachers at other universities (5 per week)', 'Replies, new countries/roles in feedback admin'],
   ['3–8', 'One helpful lecture clip per week in Facebook groups; YouTube Shorts', 'YouTube traffic sources'],
   ['Before finals', 'Exam-season post; pin review videos', 'Views of review videos'],
   ['Each unit end', 'Open the unit survey, post a notice', 'Responses and ratings']], [1.3, 4.5, 2.8]]];
(async () => { await build({ title: 'Course Promotion Kit', subtitle: 'Ready-to-use posts, notice, e-mail and outreach plan', kind: 'Promotion kit', date: '3 December 2026',
  abstract: 'Materials to introduce the free MAT 3121 course to JSTU students and to students and teachers across Bangladesh, in Bangla and English.',
  info: [['Course', 'MAT 3121 Numerical Analysis II (open course)'], ['Website', SITE], ['YouTube', YT], ['Languages', 'Bangla and English']] }, kit, 'out2/MAT3121-Course-Promotion-Kit.docx'); console.log('ok'); })();
