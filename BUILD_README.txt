ویرایش جاری تکمیل محتوا — ۴ نوامبر۲۰۲۶
از START_HERE.html و CURRICULUM_COMPLETION_FA.pdf شروع کنید. گروه اصلی۱۴+؛ مسیر هدایت‌شده۱۰تا۱۳ مستقل است. دامنهٔ اجرایی V18، چالش ورود، مفاهیم پایه و پیش‌تمرین مربی در راهنمای تکمیلی تعریف شده‌اند؛ پایلوت انسانی هنوز اجرا نشده است.
راهنماهای اصلی ترم یک۷۹صفحه و ترم دو۸۶صفحه‌اند. تعدادهای پایین مربوط به ویرایش‌های قبلی‌اند؛ مطالب قبلی حفظ شده‌اند. توضیحات روشن‌سازی در جزوهٔ مفصل و راهنمای تکمیلی حفظ شده‌اند؛ طرح اصلی فقط نکتهٔ ضروری را در محل تدریس دارد. خلاصه‌ها و۶۰تمرین هر ترم دست‌نخورده مانده‌اند؛ جزوهٔ مفصل تکمیل شده است.
بازسازی ویرایش نصب‌شده از ریشهٔ مجموعه: python -B -X utf8 curriculum_revision/rebuild.py
کنترل تازه: python -B -X utf8 curriculum_revision/verify_release.py
بسته‌بندی نهایی هر دو ترم: python -B -X utf8 curriculum_revision/package_release.py
بسته‌های PRIVATE و PUBLIC جدا هستند. در PUBLIC تنظیم خصوصی و داده/لاگ/بستهٔ خصوصی نیست. پشتیبان قبل از اصلاح در output/curriculum_completion_2026-11-04/before_private.zip خصوصی است.
منبع محتوای افزوده: sources/edition_content.py. قالب‌ها و CSS قبلی حفظ شده‌اند. برای تغییر محتوای افزودهٔ یک ترم، همین منبع قابل ویرایش است؛ نسخهٔ هماهنگ هر دو از curriculum_revision/edition_content.py کپی می‌شود. در بازسازی مستقل، نصب مجدد اصلاحات لازم نیست.

راهنمای تاریخی ساخت و ویرایش‌های پیشین — مطالب زیر برای مرجع حفظ شده‌اند:

راهنمای نسخه ساده تدریس

برای تدریس START_HERE.html را باز کنید؛ راهنمای هر جلسه ۵ تا ۹ صفحه است.
صفحه اول داستان و هدف؛ بعد توضیح ساده مفهوم، کار کلاس، پیام آماده، نتیجه مورد انتظار و یک راهنمای کوتاه برای گیرهای رایج.
جزوه‌های مفصل، خلاصه‌ها و ۶۰ تمرین جدا و اختیاری‌اند؛ داخل PDF اصلی تکرار نمی‌شوند.

ویرایش متن ساده: sources/simple_lessons.py
توضیح ضروری هر فعالیت و جدول اجازه/نمره: sources/lesson_essentials.py
معیار آزمون و تحویل از session_content و پاسخ سنجش فهم از teaching_path تولید می‌شوند.
پرامپت‌ها و ترتیب کار: sources/teaching_flow.py
هدف‌ها و قرارداد کامل دوره: sources/session_content.py
قالب و ظاهر: sources/guide_layout.py و sources/style.css

بازسازی از پوشه General_term_1 در cmd:
  python build_all_pdfs.py
  python sources/make_index.py
  python sources/verify_guides.py
  python sources/verify_teaching_coverage.py
  python sources/test_teaching_flow.py
  python sources/verify_print_bounds.py

پیش‌نیاز ساخت: Python و requirements-pdf.txt؛ Node، Playwright و Chrome/Chromium.
  python -m pip install -r requirements-pdf.txt
  npm.cmd install
  npx.cmd playwright install chromium
مسیرهای اختیاری: POULSTAR_NODE_PATH، POULSTAR_CHROME_PATH، POULSTAR_PLAYWRIGHT_MODULE.

ساخت جزوه‌های اختیاری، فقط هنگام ویرایش همان جزوه‌ها:
  python sources/build_companions.py
نمونه‌های برنامه، داده‌ها، وابستگی‌ها و فونت‌ها با ساده‌سازی درس تغییر نمی‌کنند.
sources/build_checks/companion_intros تاریخی است؛ گزارش‌های teacher_refresh مربوط به بازنگری قبلی‌اند.

وابستگی‌های مشترک نمونه‌ها — ۲۰۲۶/۱۰/۲۳
جلسه‌های ۵ تا ۱۲ از node_modules ریشه General_term_1 استفاده می‌کنند.
START_SESSION.cmd و فرمان‌های npm.cmd run dev / build / preview همانند قبل کار می‌کنند.
اگر وابستگی‌ها همراه مجموعه نباشند، راه‌انداز مربی آن‌ها را یک بار در ریشه نصب می‌کند.
نصب یا بازسازی دستی برای کل مجموعه، از پوشه General_term_1:
  npm.cmd ci
برای جابه‌جایی آمادهٔ اجرا، کل پوشه General_term_1 را با node_modules ریشه کپی کنید.
برای کپی مستقل یک جلسه، پوشه output آن را به مقصد ببرید و در همان پوشه اجرا کنید:
  npm.cmd ci
  npm.cmd run dev
package.json و package-lock.json هر جلسه برای این نصب مستقل حفظ شده‌اند.
اجرای npm ci داخل تک‌تک جلسه‌های همین مجموعه دوباره نسخه‌های محلی می‌سازد؛ برای این مجموعه نصب ریشه کافی است.
Vite ممکن است پوشه کوچک node_modules/.vite مخصوص کش هر جلسه ایجاد کند؛ این کش، نصب تکراری پکیج‌ها نیست.
آزمون جلوگیری از نصب تکراری:
  node sources/test_shared_dependencies.mjs
آزمون سازگاری خروجی بازسازی‌شده با وابستگی مشترک:
  node sources/test_packaged_dependencies.mjs


جزوه‌های مفصل گسترش‌یافته — ۱ نوامبر ۲۰۲۶
۱۲ جزوه مفصل مربی اکنون در مجموع ۳۱۱ صفحه دارند؛ هر جلسه ۲۲ تا ۳۲ صفحه است.
شرح عمیق ویژه هر جلسه: sources/detailed_expansion.py
شرح کامل کارگاه‌ها از همان teaching_flow و simple_lessons و lesson_essentials تولید می‌شود؛ ترتیب و زمان هسته تغییر نمی‌کند.
بازسازی فقط ۱۲ جزوه مفصل، بدون تغییر خلاصه و تمرین:
  python -X utf8 sources/build_companions.py --teacher-only
متن HTML کامل در sources/companion_pages/NN_teacher.html و PDFها در companions/session_NN هستند.
پشتیبان قبل از تغییر و گزارش کنترل در output/detailed_guides_2026-11-01 از ریشه پروژه محفوظ‌اند.

تکمیل مفاهیم و پروژهٔ الزامی — ۱ نوامبر ۲۰۲۶
منبع مشترک: sources/project_and_concepts.py
جلسه ۱: اعلام پروژه‌محور بودن دوره از آغاز؛ جلسه ۵: package و npm؛ جلسه ۶: backend پیش از ساخت؛ جلسه ۹: محل/کاربرد و سطح لاگ؛ جلسه ۱۱: Docker و تکلیف بین‌جلسه‌ای.
ساخت پروژهٔ تازه با کمک AI بین جلسه‌های ۱۱ و ۱۲ و اجرای آن در ارائهٔ جلسهٔ ۱۲ الزامی است. داشتن AI داخل خود محصول تازه شرط نیست.
راهنماهای اصلی اکنون در مجموع ۷۹ صفحه‌اند؛ زمان‌بندی ۱۲۰ دقیقه، ۶۰ تمرین انتخابی و جدول نمره/چهار دروازهٔ پروژهٔ ترمی حفظ شده‌اند.
کنترل افزوده‌ها: python -X utf8 sources/verify_project_and_concepts.py
بازسازی جزوه‌های مفصل و خلاصهٔ همین شش جلسه:
  python -X utf8 sources/build_companions.py --sessions 1,5,6,9,11,12 --kinds teacher,summary
پشتیبان و شواهد این اصلاح: output/term1_concepts_and_project_2026-11-01 در ریشهٔ پروژه.


اصلاح اتصال AI — ۱ نوامبر ۲۰۲۶
START_SESSION.cmd تنظیم خصوصی همان نمونه را می‌خواند؛ بدون .env، حالت خاموش می‌ماند.
در جلسه‌های ۸ تا ۱۲، START_AI.cmd فرم محلی تنظیم را باز می‌کند و سپس نمونه را اجرا می‌کند.
START_OFFLINE.cmd اجرای بدون تماس API است؛ حالت smoke هم همیشه آفلاین است.
پس از تغییر تنظیم یا کد، اجرای قبلی را با Ctrl+C ببندید و راه‌انداز را دوباره اجرا کنید.
پارامتر temperature ثابت از درخواست‌ها حذف شد؛ مدل تنظیم‌شده مقدار 0.2 را رد می‌کرد.
تنظیم خصوصی جلسه ۸ این دستگاه با تنظیم موجود مربی آماده است؛ فایل output/.env خصوصی و خارج از Git است.
برای تحویل عمومی، .env را همراه فایل‌ها منتشر نکنید؛ هر دستگاه تنظیم خصوصی خودش را دارد.
بازسازی خروجی از مرجع قدیمی هم اصلاح سازگاری API و ابزار تنظیم به‌روز را اعمال می‌کند.
آزمون محلی اجرا/تنظیم: node sources/test_ai_sample_launcher.mjs
گزارش آزمون واقعی و بسته‌ها: output/ai_connection_check_2026-11-01 در ریشه مجموعه.
