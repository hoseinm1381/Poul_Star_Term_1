"""Rebuild 36 readable companions from editable content, then use build_all_pdfs.py."""
from pathlib import Path
from html import escape as e
import json,re,subprocess,hashlib
from pypdf import PdfReader,PdfWriter
from pypdf.generic import NameObject,TextStringObject,ArrayObject
from session_content import SESSIONS
from teaching_path import GUIDES,special
from companion_notes import NOTES
from teacher_support import TERMS, rich
from project_and_concepts import SUMMARY
from prompt_edition import bilingualize,pair_html
from teacher_guidance import annotate_prompts, classroom_setup, extension, orientation
from teaching_terminology import release_text
from teaching_extensions import GITHUB_CLOSE, GITHUB_CLOSE_SESSIONS
from product_workshop import PRODUCT_WORK
BASE=Path(__file__).resolve().parent.parent
WORK=BASE/'sources/companion_pages'
LABELS={'teacher':'جزوه مفصل مربی','summary':'خلاصه دوصفحه‌ای','exercises':'تمرین‌های انتخابی'}
LEVELS=['فوق‌آسان','آسان','متوسط','سخت','خیلی سخت']
def clean(s):
 for a,b in [('باالی','بالای'),('کامالً','کاملاً'),('قبلا','قبلاً'),('قبلاًً','قبلاً'),('فعالً','فعلاً'),('اختالف','اختلاف'),('مسئولیتپذیر','مسئولیت‌پذیر'),('خوشآمد','خوش‌آمد'),('ثبتشده','ثبت‌شده'),('درخواستهای','درخواست‌های'),('دکمههای','دکمه‌های'),('نویسه','نویسه'),('شکستخورده','شکست‌خورده'),('تکرارپذیر','تکرارپذیر')]:s=s.replace(a,b)
 for a,b in [('میخوا','می‌خوا'),('میتوان','می‌توان'),('میشود','می‌شود'),('نمیشود','نمی‌شود'),('میکن','می‌کن'),('نمیکن','نمی‌کن'),('همان محصول جلسه۱۱ با اصلاح اجرای V2','همان محصول شخصی جلسه ۱۱ با تنظیم‌های جاری'),('آنالین','آنلاین'),('موار ِد','موارد'),('دریاف ِت','دریافت'),('ر ِد','رد'),('صفحهای','صفحه‌ای'),('نیمهکارهام','نیمه‌کاره‌ام'),('بیحد','بی‌حد'),('بینهایت','بی‌نهایت'),('بیدلیل','بی‌دلیل'),('صفحهکلید','صفحه‌کلید'),('جستوجو','جست‌وجو'),('انجامشده','انجام‌شده'),('روشنتر','روشن‌تر'),('همزمان','هم‌زمان'),('پیشفرض','پیش‌فرض'),('راهاندازی','راه‌اندازی'),('بهروزرسانی','به‌روزرسانی'),('بازنشانی','بازنشانی')]:s=s.replace(a,b)
 return s
def p(x):return '<p>'+rich(clean(x))+'</p>'
def box(title,text,kind='blue'):return '<div class="box '+kind+'"><h3>'+e(title)+'</h3>'+p(text)+'</div>'
def ul(xs):return '<ul>'+''.join('<li>'+e(clean(x))+'</li>' for x in xs)+'</ul>'
def table(headers,rows):return '<table><thead><tr>'+''.join('<th>'+e(x)+'</th>' for x in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+rich(clean(str(v)))+'</td>' for v in r)+'</tr>' for r in rows)+'</tbody></table>'
def prompt(x):return '<div class="prompt">'+e(clean(x))+'</div>'
def start_prompt(n):
 if n==1:return 'در پوشه شخصی همین جلسه، فایل index.html فعلی را پیدا و در مرورگر باز کن. اگر هنوز ساخت اصلی جلسه انجام نشده، ابتدا مسیر ساخت از پوشه خالی در راهنمای اصلی را اجرا کنید؛ این پیام برای شروع تمرین پس از ساخت است. فقط مسیر را گزارش کن؛ کد را تغییر نده.'
 if n<5:return 'همین index.html پروژه شخصی را باز کن. قبل از تغییر نسخه سالم را '+('با نام تازه کپی کن؛ کپی قبلی بازنویسی نشود.' if n==2 else 'در Git ثبت کن و شناسه نسخه و شاخه کار را بگو؛ تاریخچه موجود حفظ شود.')+' کد یا دستور دستی از من نخواه.'
 return 'همین پروژه شخصی را با وابستگی‌های ثبت‌شده اجرا کن و URL واقعی را بده؛ سرویس دیگر را بی‌خبر متوقف نکن. نسخه سالم کد را حفظ کن. '+('همان SQLite، حساب‌ها و سهم مصرف باقی بمانند؛ داده را پاک یا بازنشانی نکن. ' if n>=6 else '')+'فایل خصوصی، رمز، کلید و داده را وارد Git یا گزارش نکن. فقط راه‌اندازی انجام بده؛ قابلیت جدید نساز.'
def exercises(n,items):
 s=SESSIONS[n];pages=[]
 ready={
  1:'نسخهٔ کامل جلسهٔ ۱ را باز کن. یک نام معتبر ثبت کن و بررسی کن با تازه‌کردن صفحه فهرست خالی می‌شود.',
  2:'نسخهٔ کامل جلسهٔ ۲ را باز کن. با دو درخواست، تغییر وضعیت و جست‌وجو را امتحان کن.',
 }.get(n,GUIDES[n][1])
 pages.append(('از اینجا شروع کن',box('انتخاب با مربی','معمولاً یک تمرین کافی است. اگر آزمون اصلی جلسه ناتمام است، ابتدا همان را جبران کن. تمرین دشوارتر می‌تواند تکلیف خانه باشد؛ قرار نیست همه در زمان کلاس انجام شوند.')+table(['تمرین','سطح','موضوع'],[[str(i),LEVELS[i-1],x['title']] for i,x in enumerate(items,1)])+box('پیش از شروع',ready,'amber')+'<h3>پیام راه‌اندازی؛ فقط یک بار</h3>'+prompt(start_prompt(n))+box('سه قدم ثابت','۱. شماره تمرین و نتیجه مورد انتظار را بخوان. ۲. پیام همان تمرین را به عامل بده. ۳. خودت آزمون را انجام بده و نتیجه واقعی را ثبت کن.')))
 for i,x in enumerate(items,1):
  note='زمان را مربی با توجه به آمادگی تعیین می‌کند؛ تمرین‌های دشوار خارج از زمان هسته کلاس‌اند.'
  if n<=2:note+=' روی نسخهٔ کامل همین جلسه کار کن و بعد از تغییر، تمرین‌های قبلی‌ات را هم امتحان کن.'
  elif n<6 and i>=3:note+=' این قابلیت اختیاری است؛ وجودش در جلسه بعد پیش‌فرض نیست.'
  if n==3 and i==3:note+=' سقف ۴۰ نویسه فقط قانون این تمرین است؛ هنگام رسیدن به قرارداد API جلسه ۶، آن را با حد ۸۰ هماهنگ کنید.'
  if n==5:note+=' بعد از تمرین، حذف جلسهٔ ۴ را دوباره امتحان کن. اگر بازگردانی هم ساخته‌ای، آن را بررسی کن.'
  if n==11:note+=' در مسیر نمایشیِ بدون فضای پایدار، آزمون ماندگاری ممکن است رد شود؛ آن را صادقانه ثبت کنید.'
  mission=x['mission'].replace('با AI','با کمک عامل').replace('با کمک AI','با کمک عامل')
  body='<div class="badge">تمرین '+str(i)+' از ۵ · '+LEVELS[i-1]+'</div>'+box('۱ · چه کاری انجام می‌دهم؟',mission)+box('قبل از اجرا',note,'amber')+'<h3>۲ · این پیام را بفرست</h3>'+prompt(x['prompt'])+box('۳ · آزمون و معیار قبولی',x['test'],'green')+box('۴ · تحویل روشن','شماره تمرین، نسخه یا فایل تغییرکرده و نتیجه آزمون بالا را تحویل بده. سه جمله بنویس: انتظار داشتم…؛ دیدم…؛ تصمیم بعدی من… . یک تصویر بدون اطلاعات خصوصی یا شاهد متنی کافی است. نتیجه ندیده را موفق ننویس.')
  body+='<div class="box amber"><h3>اگر آزمون رد شد</h3>'+pair_html('در قدم [کاری که کردم] انتظار [نتیجه] داشتم، ولی [مشاهده] رو دیدم. فقط همین مشکل رو بررسی کن تا دوباره امتحانش کنیم.','At [my step], I expected [result], but saw [observation]. Check just this problem so we can try it again.',f'feedback-{n}-{i}')+'</div>'
  pages.append((clean(x['title']),body))
 return pages
def summary(n):
 s=SESSIONS[n];d=GUIDES[n]
 return [('داستان جلسه و نکته‌های اصلی',box('امروز چه یاد گرفتیم؟',d[0])+box('از کجا رسیدیم و چه چیزی باید کار کند؟',d[1]+' '+d[2],'green')+'<h3>سه نکته‌ای که باید بتوانم توضیح دهم</h3>'+''.join(box(a,b) for a,b,_ in NOTES[n])+'<h3>واژه‌های همین جلسه</h3>'+table(['واژه','معنی'],s['glossary'])),('آزمون، تحویل و قدم بعد','<h3>چک‌لیست جمع‌بندی</h3>'+ul(s['checks'])+box('سؤال برای خودسنجی',d[3]) +box('پاسخ قابل قبول',d[4],'green')+box('اشتباه رایج و راه درست',special(n),'amber')+box('چه چیزی تحویل می‌دهم؟',s['deliver'])+box('قدم بعد',d[5]) +p(SUMMARY.get(n,'این دو صفحه برای مرورند. اجرای کامل کلاس و پرامپت‌های ساخت در راهنمای اصلی آمده‌اند؛ جزوه مفصل برای پیش‌خوان و مرجع است. از تمرین‌ها فقط مورد تعیین‌شده توسط مربی را انجام دهید.')))]
def teacher(n,items):
 s=SESSIONS[n];d=GUIDES[n];pages=[]
 pages.append(('هدف و مسیر این جلسه',orientation(n)+box('داستان شروع کلاس',d[0])+box('حداقل خروجی امروز',d[2],'green')))
 title,mission,proof,optional_task=PRODUCT_WORK[n]
 pages.append((title,box('کار واقعی کاربر',mission)+box('قبولی با شاهد',proof,'green')+box('تمرین تکمیلی پس از قبولی',optional_task)))
 prep='<h3>پیش‌نیازها</h3>'+ul(s['prerequisites'])+p('پیش از کلاس راهنما، مسیر پوشه، دسترسی‌ها و وسایل تمرین را مشخص کنید. بررسی و نصب احتمالی ابزار و آماده‌کردن اجرای پروژه در کارگاه مربوط انجام می‌شود.')
 pages.append(('پیش از کلاس · اطلاعات و دسترسی‌ها',prep))
 pages.append(('زمان‌بندی و قرارداد کلاس',table(['دقیقه','کار و نتیجه'],s['schedule'])+'<p><a href="#classroom-setup">کار عملی راه‌اندازی در دقیقهٔ '+e(classroom_setup(n)['minutes'])+'</a></p>'+box('روش اجرای هر گام','توضیح کوتاه بدهید؛ پیش‌بینی بگیرید؛ پیام محدود را بفرستید؛ روی محصول شخصی آزمون کنید؛ سپس قبول یا اصلاح محدود را انتخاب کنید. پرامپت بعدی پیش از دیدن نتیجه قبلی ارسال نشود.')+box('نکته اجرایی همین جلسه',special(n),'amber')))
 from edition_content import PER_SESSION
 from detailed_expansion import expansion
 title,(explain,question,answer)=PER_SESSION[1,n]
 pages.append((title,p(explain)+box('سؤال مربی',question)+box('پاسخ مورد انتظار',answer,'green')))
 pages.extend(expansion(n,box,p,ul,prompt,table))
 pages.append(('آزمون نهایی و رفع ابهام','<h3>پیش از قبول جلسه، این‌ها را ببینید</h3>'+ul(s['checks'])+''.join(box(a,b,'amber') for a,b in s['pitfalls'])))
 pages.append(('ارزیابی فردی و تحویل',box('سؤال مربی',d[3])+box('پاسخ قابل قبول',d[4],'green')+box('تحویل جلسه',s['deliver'])+box('چطور نتیجه را ثبت کنیم؟','برای هر هنرجو بنویسید: نسخه/محیط، انتظار، مشاهده، نتیجه و قدم بعد. وضعیت یکی از «قبول با شاهد»، «نیاز به جبران» یا «اجرا نشده به علت مانع» است. مشکل زیرساخت را جدا از فهم فردی ثبت کنید.')+box('پل جلسه بعد',d[5])))
 pages.append(('انتخاب تمرین و پایان کلاس',table(['شماره','سطح','تمرین'],[[str(i),LEVELS[i-1],x['title']] for i,x in enumerate(items,1)])+box('انتخاب متناسب','ابتدا هسته ناتمام را جبران کنید. برای هنرجوی آماده، یک تمرین انتخاب کنید و شماره و موعدش را ثبت کنید. تمرین دشوار را فقط با زمان کافی بدهید. متن کامل پیام، آزمون و تحویل در جزوه تمرین است.')+box('سؤال پایانی','از هر نفر بخواهید یک تصمیم خودش، یک نتیجه‌ای که واقعاً دیده و یک محدودیت محصول را بگوید. خلاصه دوصفحه‌ای برای مرور پس از کلاس است.')+extension(n)))
 if n in GITHUB_CLOSE_SESSIONS:
  title,body=pages[-1]
  pages[-1]=(title,body+p(GITHUB_CLOSE))
 usage={
  1:'پس از ساخت index.html، برای بازکردن دوبارهٔ همان فایل در پوشهٔ هنرجو.',
  3:'پس از کلون و کپی فایل، برای بازکردن دوبارهٔ همان پوشهٔ کار و ثبت نقطهٔ بازگشت در صورت نیاز.',
  5:'پس از مهاجرت و ایجاد package.json در پروژهٔ هنرجو، در صورت نیاز به راه‌اندازی دوبارهٔ نسخهٔ React.',
 }.get(n,'در کلاس، هنگام بازکردن یا بازیابی همان نسخه و پیش از ادامهٔ ساخت، در صورت نیاز.')
 pages.append(('مرجع · بازکردن یا اجرای دوبارهٔ پروژه',p(usage)+prompt(start_prompt(n))))
 pages.append(('مرجع · واژه‌های همین جلسه',table(['اصطلاح','معنی'],TERMS[n])))
 reference=json.loads((BASE/'sources/reference/teacher_technical_pages.json').read_text(encoding='utf8'))
 pages.extend(reference[str(n)])
 return pages
CSS='''bdi[dir=ltr]{direction:ltr;unicode-bidi:isolate}a:focus-visible{outline:3px solid #d99a23;outline-offset:2px}
@font-face{font-family:Vazirmatn;src:url('../fonts/Vazirmatn-Regular.woff2')}@font-face{font-family:Vazirmatn;src:url('../fonts/Vazirmatn-Bold.woff2');font-weight:700}
@page{size:A4;margin:12mm}*{box-sizing:border-box}body{margin:0;color:#22324a;font:10.5pt/1.85 Vazirmatn;direction:rtl;background:#fff}section{height:272mm;page-break-after:always;display:flex;flex-direction:column;padding:0 1mm}section:last-child{page-break-after:avoid}header{display:flex;justify-content:space-between;border-bottom:2px solid #d9a540;padding:0 0 8px;color:#536581;font-size:9pt}main{flex:1;min-height:0;padding-top:12px}h1{font-size:20pt;color:#123d70;line-height:1.55;margin:5px 0 17px}h3{font-size:11pt;color:#174578;margin:3px 0 6px}p{margin:5px 0}ul{padding-right:22px;margin:8px 0}li{margin-bottom:5px}.box{border:1px solid #dce6f1;border-right:4px solid #4479af;background:#f4f8fc;border-radius:9px;padding:10px 13px;margin:11px 0}.amber{background:#fff8e8;border-color:#e9d19a;border-right-color:#d99a23}.green{background:#f0f8f5;border-right-color:#339277}.prompt,.prompt-box{white-space:pre-wrap;font:10pt/1.9 Vazirmatn;background:#eef2ff;border:1px solid #b9c9e8;border-right:4px solid #5977bb;border-radius:10px;padding:14px;overflow-wrap:anywhere}.badge{display:inline-block;border-radius:7px;background:#163e70;color:white;padding:5px 13px;font-size:9pt}table{width:100%;border-collapse:collapse;font-size:9.7pt;margin:10px 0}th{background:#173e6b;color:white;text-align:right}td,th{border:1px solid #d8e3ed;padding:7px 9px}tr:nth-child(even){background:#f5f8fc}footer{border-top:1px solid #d7e2ef;padding-top:8px;display:flex;justify-content:space-between;font-size:8.5pt;min-height:28px}a{color:#08659e;text-decoration:underline}.toc{line-height:2.15}.code-box{direction:ltr;text-align:left;white-space:pre-wrap;font:9pt/1.6 Consolas;overflow-wrap:anywhere}.callout{margin:10px 0;padding:10px;border:1px solid #d7e2ef;border-radius:8px}.callout-title{font-weight:bold;color:#174578}.summary{font-size:10pt;line-height:1.7}.summary .box{margin:8px 0;padding:8px 11px}.summary h1{font-size:18pt;margin-bottom:10px}.summary table{font-size:9pt}.reference{font-size:10pt}.reference .sub-title{font-size:12pt}.reference .code-box{font-size:9pt}
@media print{section{width:186mm}}
@media screen{body{background:#eaf0f8;padding:10px}section{width:min(100%,794px);height:auto;min-height:0;display:block;background:white;margin:12px auto;padding:24px;border-radius:12px;box-shadow:0 8px 35px #16336918}main{overflow-x:auto}footer{margin-top:24px;gap:12px;flex-wrap:wrap}header{gap:12px;flex-wrap:wrap}}
@media screen and (max-width:700px){section{padding:15px}h1{font-size:18pt}.prompt,.prompt-box{padding:10px}table{font-size:9pt}td,th{padding:6px}main{overflow-wrap:anywhere}}
.teacher .toc{line-height:1.8;column-gap:20px}
.teacher .toc li{break-inside:avoid;margin-bottom:4px}
@media print{.teacher .toc{columns:2}}
@media screen and (min-width:640px){.teacher .toc{columns:2}}
'''
def document(n,key,pages):
 stem=f'Poulstar_T1_Session_{n:02d}_{SESSIONS[n]["tag"]}_Teacher_Guide.pdf'
 pref=f'c{n:02d}-{key}-';sections=[]
 if key=='teacher':
  entries=[(i,t) for i,(t,_) in enumerate(pages) if t.startswith((
   'پیش از کلاس', 'زمان‌بندی', 'کارگاه ', 'آزمون نهایی', 'ارزیابی فردی',
   'انتخاب تمرین', 'مرجع', 'تکلیف الزامی', 'ارائهٔ الزامی',
  ))]
  heading,intro=pages[0]
  toc='<h3 id="'+pref+'contents">فهرست تدریس و مرجع‌ها</h3><ul class="toc">'+''.join('<li><a href="#'+pref+str(i)+'">'+e(t)+'</a></li>' for i,t in entries)+'</ul>'
  pages[0]=(heading,intro+toc)
 if key=='exercises':
  title,body=pages[0]
  for i,(t,_) in enumerate(pages[1:],1):body=body.replace('<td>'+e(t)+'</td>','<td><a href="#'+pref+str(i)+'">'+e(t)+'</a></td>')
  pages[0]=(title,body)
 for i,(title,body) in enumerate(pages):
  nav='<a href="#'+pref+('contents' if key=='teacher' else '0')+'">'+('فهرست' if key=='teacher' else 'شروع')+'</a>'
  if i:nav+=' · <a href="#'+pref+str(i-1)+'">قبلی</a>'
  if i<len(pages)-1:nav+=' · <a href="#'+pref+str(i+1)+'">بعدی</a>'
  sections.append(f'<section id="{pref}{i}" class="{key}"><header><span>پل استار · ترم یک · جلسه {n}</span><span>{LABELS[key]}</span></header><main><h1>{e(title)}</h1>{body}</main><footer><span>{nav} · <a href="../../{stem}">راهنمای اصلی</a></span><span>{i+1} / {len(pages)}</span></footer></section>')
 raw='<!doctype html><html lang="fa" dir="rtl"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+LABELS[key]+'</title><style>'+CSS+'</style><body>'+''.join(sections)+'</body></html>'
 if key=='exercises' and n in (5,6,7):
  raw=raw.replace('</style>','@media print{.exercises .box{margin:8px 0;padding:8px 11px}.exercises h1{margin-bottom:12px}}</style>',1)
 if key=='summary':return release_text(raw)
 rendered=bilingualize(raw,1,n)
 return release_text(annotate_prompts(rendered,n) if key=='teacher' else rendered)
def main():
 WORK.mkdir(exist_ok=True)
 manifest=json.loads((BASE/'companions/manifest.json').read_text(encoding='utf8'))
 content=json.loads((BASE/'sources/companion_exercises.json').read_text(encoding='utf8'))
 jobs=[]
 for c in manifest:
  n=c['session'];items=content[n-1]['exercises']
  import sys
  if '--sessions' in sys.argv:
   selected=sys.argv[sys.argv.index('--sessions')+1].split(',')
   if str(n) not in selected:continue
  for key,fn in [('teacher',lambda:teacher(n,items)),('summary',lambda:summary(n)),('exercises',lambda:exercises(n,items))]:
   import sys
   if '--teacher-only' in sys.argv and key!='teacher':continue
   if '--kinds' in sys.argv and key not in sys.argv[sys.argv.index('--kinds')+1].split(','):continue
   pages=fn();html=WORK/f'{n:02d}_{key}.html';html.write_text(document(n,key,pages),encoding='utf8')
   jobs.append(dict(session=n,key=key,html=str(html),pdf=str(BASE/'companions'/c[key]),expectedPages=len(pages)))
 jobfile=WORK/'jobs.json';jobfile.write_text(json.dumps(jobs),encoding='utf8')
 subprocess.run(['node',str(BASE/'sources/render_companions.cjs'),str(jobfile)],check=True)
 for j in jobs:
  target=Path(j['pdf']);r=PdfReader(target);assert len(r.pages)==j['expectedPages'],j
  if j['key']=='summary':assert len(r.pages)==2
  w=PdfWriter();w.clone_document_from_reader(r)
  destinations={str(k).lstrip('/'):r.get_destination_page_number(v) for k,v in r.named_destinations.items()}
  stem=f'Poulstar_T1_Session_{j["session"]:02d}_{SESSIONS[j["session"]]["tag"]}_Teacher_Guide.pdf'
  for page in w.pages:
   for ref in page.get('/Annots',[]):
    annot=ref.get_object();a=annot.get('/A');dest=annot.get('/Dest')
    if a and a.get('/S')=='/GoTo':dest=a.get('/D')
    if isinstance(dest,str):
     index=destinations[str(dest).lstrip('/')]
     annot.pop(NameObject('/A'),None)
     annot[NameObject('/Dest')]=ArrayObject([w.pages[index].indirect_reference,NameObject('/Fit')])
    if a and a.get('/S')=='/URI' and not str(a['/URI']).startswith(('http:','https:')):a[NameObject('/URI')]=TextStringObject('../../'+stem)
  with target.open('wb') as f:w.write(f)
  c=manifest[j['session']-1];c[j['key']+'_sha256']=hashlib.sha256(target.read_bytes()).hexdigest()
 (BASE/'companions/manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf8')
 print('PASS:',len(jobs),'rebuilt companions; selected PDFs checked.')
if __name__=='__main__':main()
