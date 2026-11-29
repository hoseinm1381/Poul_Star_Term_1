"""Refresh teaching instructions in existing samples without copying code or data."""
from pathlib import Path
from html import escape as e
import json,hashlib
from session_content import SESSIONS
BASE=Path(__file__).resolve().parent.parent

def alternative_commands(n):
    return '\n'.join(['cd output', 'node scripts\\configure-ai.mjs', 'set "AI_MODE="', 'set "AI_FIXTURE_SCENARIO="', 'set "NODE_ENV=development"', 'set "DB_FILE=%CD%\\data\\requests.sqlite"', f'set "WEB_PORT={5300+n}"', f'set "API_PORT={6300+n}"', 'npm.cmd run dev'])

def render_start(n):
    target = 'output/index.html' if n <= 4 else f'http://127.0.0.1:{5300+n}'
    needs = 'صفحه مستقیم در مرورگر باز می‌شود.' if n <= 4 else 'Node.js 24 لازم است. اجرای نخست در صورت نبود وابستگی‌ها ممکن است اینترنت بخواهد.'
    keep_open = '' if n <= 4 else 'پنجرهٔ اجرا را باز نگه دارید؛ برای توقف Ctrl+C بزنید.'
    setup = '<p>تنظیم خصوصی AI در صورت نیاز با <code dir="ltr">START.cmd --configure-ai</code> و اجرای بدون تماس بیرونی با <code dir="ltr">START.cmd --offline</code> انجام می‌شود.</p>' if n >= 8 else ''
    return (
        '<!doctype html><html lang="fa" dir="rtl"><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        '<link rel="stylesheet" href="../../sources/style.css">'
        f'<title>اجرای نمونه جلسهٔ {n}</title><main style="max-width:820px;margin:2rem auto;padding:1rem">'
        '<a href="../../START_HERE.html">میز تدریس</a>'
        f'<section class="card"><h1>اجرای نمونه جلسهٔ {n}</h1>'
        '<p>از File Explorer، پوشهٔ <code dir="ltr">output</code> را باز کنید '
        'و روی <a href="output/START.cmd" download><code dir="ltr">START.cmd</code></a> دوبار کلیک کنید.</p>'
        f'<p>{needs} {keep_open}</p>'
        f'<p><a href="{target}">دیدن خروجی</a></p>{setup}'
        '<p>این نمونه برای دیدن نتیجهٔ جلسه است. پروژهٔ هنرجو از مسیر راهنمای تدریس ادامه پیدا می‌کند.</p>'
        '</section></main></html>'
    )

def support_document(title,body):
    return '<!doctype html><html lang="fa" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+title+'</title><link rel="stylesheet" href="sources/style.css"><style>body{background:#eef3fa;padding:25px;font-size:11pt}main{max-width:1000px;margin:auto}.card{padding:20px;margin:20px 0}.card h2{font-size:19px;color:#174578}.blank{display:block;border-bottom:1px dashed #94a3b8;min-height:34px;margin:7px 0}.muted{color:#64748b}td[contenteditable]{min-width:85px}@media screen and (max-width:700px){.card{overflow-x:auto}}@media print{body{padding:0;background:white}.print-button{display:none}.card{break-inside:avoid;box-shadow:none}}</style></head><body><main><a href="START_HERE.html">← میز تدریس</a><header class="hero-banner"><h1>'+title+'</h1><p class="subtitle">همان معیارها؛ برگه آماده برای ثبت مشاهده واقعی</p></header><button class="copy-prompt print-button" onclick="window.print()">چاپ برگه</button>'+body+'</main></body></html>'

def write_forms():
    empty='<span class="blank" contenteditable="true"></span>'
    personal='<section class="card"><h2>۱. برگه هر هنرجو و هر فعالیت</h2><p>شناسه هنرجو، جلسه، نسخه و محیط اجرا:</p>'+empty+'<p>پیش‌بینی و نتیجه مورد انتظار:</p>'+empty+'<p>قدم‌ها و مشاهده واقعی:</p>'+empty+'<p>نتیجه: قبول با شاهد / نیاز به جبران / اجرا نشده به علت مانع</p>'+empty+'<p>قدم بعد، مسئول و موعد جبران:</p>'+empty+'</section>'
    rows=''.join('<tr><td>'+t+'</td>'+''.join('<td contenteditable="true">—</td>' for _ in range(5))+'</tr>' for t in ['T1','T2','T3'])
    human='<section class="card"><h2>۲. گردش آزمون جلسه ۱۰</h2><p>پروژه ثابت است؛ تستر جابه‌جا می‌شود. در هدف دوم محیط مسئول جدا از هنرجو است. ۸ دقیقه کار و ۲ دقیقه ثبت در هر دور.</p><p>هدف ۱: ثبت/یافتن/خروج و ورود مجدد، ۱۸۰ ثانیه. هدف ۲: تغییر مسئول و پیگیری هنرجو، ۱۲۰ ثانیه. هدف ۳: یافتن پس از جست‌وجو/فیلتر بی‌نتیجه، ۶۰ ثانیه.</p><table class="timeline-table"><thead><tr><th>تستر</th><th>نسخه/دستگاه</th><th>زمان هدف۱/۲/۳</th><th>مستقل/کمک/ناتمام</th><th>خطا و کمک</th><th>مشاهده و جمله واقعی</th></tr></thead><tbody>'+rows+'</tbody></table><p>دو اصلاح: شاهد، اولویت، معیار، نتیجه بازآزمون و میزان آشنایی تستر:</p>'+empty+empty+'</section>'
    guests='<section class="card"><h2>۳. کاربر تازه و تحویل جلسه ۱۲</h2><p>مهمان راهنمای تحویلی را دارد؛ دمو ندیده است. هر نوبت ۶ دقیقه کار و ۲ دقیقه ثبت. نسخه و حساب/محیط مسئول پیش از شروع مشخص باشند.</p><p>شناسه مهمان، نسخه، محیط و میزان آشنایی:</p>'+empty+'<p>زمان، مستقل/با کمک/ناتمام، خطا و مشاهده واقعی:</p>'+empty+'<p>تصمیم اصلاح ضروری و بازآزمون:</p>'+empty+'<p>کارت محصول: مسئله/مخاطب، سه کار اصلی، URL، مخزن/commit، راهنمای آزموده، محدودیت، پشتیبان، راه برگشت و مسئول:</p>'+empty+'<p>G1 جریان و ماندگاری؛ G2 حساب/نقش/کلید؛ G3 AI/شکست/مسیر دستی/سقف؛ G4 سه انسان قبلی/کاربر تازه/URL/راهنما. برای هرکدام نسخه، انتظار، مشاهده و وضعیت ثبت شود.</p>'+empty+'</section>'
    example='<section class="card"><h2>نمونه آموزشی ساختگی؛ شاهد کلاس نیست</h2><p>انتظار: جست‌وجوی «کابل» فقط نام‌های مرتبط را نشان دهد. مشاهده فرضی: توپ هم دیده شد. تصمیم نمونه: فقط منطق نمایش بررسی شود؛ پس از اصلاح، همان جست‌وجو و یک ثبت معتبر دوباره آزموده شود.</p><p>این مثال برای فهم فرم است؛ نتیجه یا نمره واقعی هیچ هنرجویی محسوب نمی‌شود.</p></section>'
    (BASE/'TEACHER_FORMS.html').write_text(support_document('برگه‌های آماده مربی',personal+human+guests+example),encoding='utf8')
    acceptance='<section class="card"><h2>وضعیت آغاز: اجرا نشده</h2><p>این برگه برای آزمون با یک مربی واقعیِ ناآشنا با نویسنده است. بررسی فایل و صفحه‌آرایی جای این آزمون را نمی‌گیرد.</p><ol><li>مربی فقط صفحه شروع و فایل‌های لازم را بگیرد؛ راهنمایی شفاهی نویسنده داده نشود.</li><li>جلسه ۱ را از انتخاب پوشه تا ثبت و آزمون اجرا کند؛ سپس بخش حساب‌های مستقل و نقش مسئول جلسه ۷ را انجام دهد.</li><li>زمان مطالعه، سؤال‌ها، حدس‌ها، نقاط توقف و کمک‌های لازم ثبت شوند.</li><li>مربی هدف را با زبان خودش بگوید، خروجی درست و غلط را تشخیص دهد و قدم بعد را انتخاب کند.</li></ol><p>نام/تاریخ/نسخه بسته:</p>'+empty+'<p>ابهام‌ها و توقف‌ها؛ محل دقیق صفحه/فعالیت:</p>'+empty+empty+'<p>نتیجه و اصلاح لازم؛ این بخش پس از اجرای واقعی تکمیل شود:</p>'+empty+'</section>'
    (BASE/'TEACHER_ACCEPTANCE.html').write_text(support_document('آزمون واقعی خودخوانی مربی',acceptance),encoding='utf8')

def main():
    write_forms()
    manifest=json.loads((BASE/'companions/output_manifest.json').read_text(encoding='utf8'))
    records=[]
    for n in range(1,13):
        folder=BASE/'companions'/f'session_{n:02d}';(folder/'OUTPUT_START.html').write_text(render_start(n),encoding='utf8')
        if (folder/'output/START.cmd').is_file():
            continue
        guide='''# شروع نمونه برای مربی - جلسه {n}

این پوشه نمونه پایان جلسه است؛ هنرجو پروژه شخصی خودش را ادامه می‌دهد.
مسیر پیش‌فرض: از پوشه بالاتر، صفحه OUTPUT_START.html را باز کنید و START_SESSION.cmd را اجرا کنید.
راهنما، نتیجه مورد انتظار، حساب تمرینی، خطاهای اجرا و روش توقف در همان صفحه آمده‌اند.

فرمان‌های همین صفحه از پوشه session_{nn} اجرا می‌شوند، نه از داخل output.
نمونه‌های هر جلسه مستقل‌اند. داده و حساب جلسات متفاوت با هم یکی نیستند.

## اجرای جایگزین فنی
فرمان کامل اجرای جایگزین همین نمونه در ../OUTPUT_START.html آمده است.
اگر README یا START_HERE_FA در همین پوشه وجود دارد، مرجع فنی تکمیلی است؛ وجودش فرض نشود.
فرمان‌های مرجع ممکن است درگاه‌های پیش‌فرض 5173 و 3001 داشته باشند.
آن آدرس‌ها با درگاه راه‌انداز مربی تفاوت دارند.
برای تدریس پروژه شخصی، URL واقعی همان اجرای عامل ملاک است.

SYNC_EVIDENCE و شناسه commit، سابقه کد مرجعند؛ مشاهده کلاس، انتشار آنلاین یا وجود اسرار
در این بسته را ثابت نمی‌کنند. فرم‌های مشاهده تنها با نتیجه واقعی تکمیل شوند.
'''.format(n=n,nn=f'{n:02d}')
        if n>=8:
            guide+='\n## تنظیم و اجرای AI\nاز پوشه بالاتر START_AI.cmd را اجرا کنید. START_SESSION.cmd تنظیم ذخیره‌شدهٔ همان نمونه را می‌خواند؛ START_OFFLINE.cmd بدون تماس API اجرا می‌کند. پس از تغییر تنظیم، اجرای قبلی را با Ctrl+C ببندید و دوباره اجرا کنید.\n'
        (folder/'output/TEACHER_START_FA.md').write_text(guide,encoding='utf8')
        if n>=8:
            with (folder/'output/TEACHER_START_FA.md').open('a',encoding='utf8') as f:
                f.write('\n## فرمان کامل تنظیم خصوصی همین نمونه\nراه‌انداز قبلی را ببندید؛ cmd تازه را از پوشه بالاتر (session_'+f'{n:02d}'+') باز کنید.\nخط تنظیم، URL فرم محلی می‌دهد؛ پس از ذخیره و پایان ابزار، خط‌های بعد را اجرا کنید.\nکلید فقط در فرم خصوصی؛ ابتدا fixture و برای live فقط بودجه و تنظیم معتبر. داده و سهم محفوظ بمانند.\n\n```cmd\n'+alternative_commands(n)+'\n```\n\nنشانی رابط: http://127.0.0.1:'+str(5300+n)+' . توقف: Ctrl+C.\nبرای پروژه شخصی، فعالیت تنظیم خصوصی جلسه ۸ و ابزار واقعی همان پروژه ملاک است.\n')
        for p in (folder/'output').glob('*.md'):
            if p.name=='TEACHER_START_FA.md':continue
            s=p.read_text(encoding='utf8')
            s=s.replace('بسته خصوصی مربی شامل .env شخصی است؛ آن را به هنرجوها ندهید.','این کپی آموزشی، کلید یا حساب آماده در اختیار هنرجو نمی‌گذارد؛ فایل خصوصی خودتان را توزیع نکنید.')
            s=s.replace('فایل .env شخصی موجود محلی حفظ شده ولی در آرشیو V3 نیست؛','گزارش مرجع درباره فایل خصوصی، وصف نسخه مبدأ است؛ برای کپی جاری، تنها فایل واقعی همین پوشه ملاک است؛')
            s=s.replace('`.env` محلی موجود دست‌نخورده حفظ شده، اما در ZIP جدید V3 هیچ `.env` واقعی وجود ندارد.','این جمله‌های مربوط به نسخه مبدأ، سابقه کد را توضیح می‌دهند؛ وجود فایل خصوصی در این کپی فرض نشود. کلید و داده خصوصی توزیع نشوند.')
            s=s.replace('فایل `.env` شخصی موجود حفظ شده ولی در آرشیو V3 نیست.','فایل `.env` خصوصی در بسته آموزشی توزیع نمی‌شود؛ اگر خودتان ساخته‌اید، آن را حفظ و خصوصی نگه دارید.')
            s=s.replace('`.env` محلی موجود دست‌نخورده حفظ شده ولی در ZIP جدید نیست','این توضیح مربوط به نسخه مبدأ است؛ وجود فایل خصوصی در کپی جاری فرض نشود و فایل خصوصی توزیع نشود')
            prefix='> مسیر پیشنهادی مربی: ابتدا [راهنمای شروع همین نمونه](TEACHER_START_FA.md) و سپس [صفحه اجرای مرحله‌ای](../OUTPUT_START.html). متن زیر مرجع فنی/اجرای جایگزین است؛ آدرس‌های آن با راه‌انداز مربی ممکن است متفاوت باشند.\n\n'
            if not s.startswith('> مسیر پیشنهادی مربی:'):s=prefix+s
            p.write_text(s,encoding='utf8')
        # Preserve original provenance and record local document revisions separately.
        row=manifest[n-1];known={x['file']:x for x in row['files']}
        for p in sorted((folder/'output').glob('*.md')):
            rel=p.relative_to(folder/'output').as_posix();sha=hashlib.sha256(p.read_bytes()).hexdigest()
            if rel in known:
                entry=known[rel]
                if entry['sha256']!=sha:entry.setdefault('origin_sha256',entry['sha256']);entry['sha256']=sha;entry['local_revision']='teacher-readability-2026-10-21'
            else:row['files'].append({'file':rel,'sha256':sha,'origin_sha256':None,'local_revision':'teacher-readability-2026-10-21'})
            records.append({'path':str(p.relative_to(BASE)).replace('\\','/'),'sha256':sha})
    (BASE/'companions/output_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf8')
    (BASE/'sources/build_checks/teacher_docs.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf8')
    print('Updated 12 sample start pages and all current sample Markdown instructions; code/data untouched.')

if __name__=='__main__':main()
