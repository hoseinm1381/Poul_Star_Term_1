"""Short teacher guide: one story page, then actions with their prompts."""
from pathlib import Path
from html import escape as e
import json
from session_content import SESSIONS
from teaching_flow import classroom_step,lesson_flow,lesson_prompts
from teaching_extensions import GITHUB_CLOSE, GITHUB_CLOSE_SESSIONS
from teaching_path import GUIDES,TIMES
from teacher_support import github_setup_links, rich
from simple_lessons import LESSONS,DETAILS,HOSTING_STEPS,HOSTING_SOURCES,groups
from lesson_essentials import ACTIVITY_NOTES,PERMISSIONS,SCORES,GATES
from project_and_concepts import concept_bodies,project_bodies
from product_workshop import PRODUCT_WORK
from prompt_edition import bilingualize
from teacher_guidance import annotate_prompts, classroom_setup, extension, orientation, setup_note
from teaching_terminology import INTRO_PLACEHOLDER, release_text
BASE=Path(__file__).resolve().parent.parent

def box(title,text,kind='goal'):
    return '<div class="callout callout-'+kind+'"><div class="callout-title">'+e(title)+'</div><p>'+rich(text)+'</p></div>'

def page(n,title,body,anchor):
    return '<section class="doc-page"><header class="page-header"><span class="brand">🚀 پل استار · آکادمی نوآوری و هوش مصنوعی</span><span class="session-meta">ترم ۱ · جلسه '+str(n)+' از ۱۲</span></header><div class="page-content"><h2 class="section-title" id="'+anchor+'">'+e(title)+'</h2>'+body+'</div><footer class="page-footer"><a href="#s'+f'{n:02d}'+'-start">داستان امروز</a><span class="page-number"></span></footer></section>'

def table(headers,rows):
    return '<table class="timeline-table"><thead><tr>'+''.join('<th>'+e(x)+'</th>' for x in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+rich(x)+'</td>' for x in row)+'</tr>' for row in rows)+'</tbody></table>'

def teacher_note(text):
    return rich(text).replace(rich('node --version'),'<code class="inline-code" dir="ltr">node --version</code>')

def assessment_reference():
    body='<p>نمره را مربی از کار واقعی و توضیح خود هنرجو می‌دهد. این همان معیار قبلی است؛ امتیازها و شروط قبولی تغییر نکرده‌اند.</p>'
    body+=table(['بخش','سقف','از چه چیزی نمره بدهم؟'],SCORES)
    body+='<h3 class="sub-title">چهار شرط فنی؛ هر چهار مورد شاهد می‌خواهند</h3>'+table(['شرط','چه چیزی را باید واقعاً دیده باشیم؟'],GATES)
    body+='<p><strong>قبولی:</strong> حداقل ۷۰ از ۱۰۰، حداقل ۱۵ از ۲۵ فهم فردی و هر چهار شرط. نمره بالا جای شاهد فنی را نمی‌گیرد؛ کار ناتمام با مسئول و موعد جبران می‌ماند.</p>'
    body+='<h3 class="sub-title">پاسخ ضعیف، قابل قبول و قوی</h3><p>برای مسیر و اجزا و برای دلیل تصمیم، هرکدام از ۱۰: فقط نام ابزار یا دلیل بی‌ربط ۰–۳؛ توضیح مرتبط با کمک مربی ۴–۷؛ توضیح مستقل با مثال واقعی و شاهد ۸–۱۰. برای پیش‌بینی از ۵: غلط یا نامعلوم ۰–۱؛ یک اثر درست با کمک ۲–۳؛ پیش‌بینی درستِ تغییر و رفتار ثابت، سپس نشان‌دادن نتیجه ۴–۵.</p>'
    return page(12,'ارزیابی؛ نمره و چهار شرط قبولی',body,'s12-rubric')

def finish_page(n):
    s=SESSIONS[n];d=GUIDES[n];pref=f's{n:02d}'
    body='<h3 class="sub-title">پیش از پایان، این نتیجه‌ها را ببینید</h3><ul>'+''.join('<li>'+rich(t)+'</li>' for t in s['checks'])+'</ul>'
    body+=box('چه چیزی نگه داریم و تحویل بگیریم؟',s['deliver'])
    from edition_content import CORE_BRIEFS
    if n in CORE_BRIEFS:body+='<p>'+rich(CORE_BRIEFS[n])+'</p>'
    body+='<p><strong>یک سؤال از هنرجو:</strong> '+rich(d[3])+'</p><p><strong>پاسخ قابل قبول:</strong> '+rich(d[4])+'</p>'
    body+='<h3 class="sub-title">برای ادامه آماده باشیم</h3><p>'+rich(d[5])+'</p>'
    if n<12:body+='<p><strong>آغاز جلسه بعد:</strong> '+rich(LESSONS[n+1]['before'])+'</p>'
    body+='<p>اگر کار اصلی ناتمام ماند، مورد باز را با موعد جبران یادداشت کنید تا پیش‌نیاز جلسهٔ بعد کامل باشد.</p>'
    body+=extension(n)
    if n in GITHUB_CLOSE_SESSIONS:body+='<p>'+rich(GITHUB_CLOSE)+'</p>'
    c=json.loads((BASE/'companions/manifest.json').read_text(encoding='utf8'))[n-1]
    body+='<p class="optional-links">منابع اختیاری: <a href="../companions/'+e(c['teacher'])+'">جزوهٔ مفصل مربی</a> · <a href="../companions/'+e(c['exercises'])+'">پنج تمرین</a> · <a href="../CURRICULUM_COMPLETION_FA.pdf">راهنمای تکمیلی</a> · <a href="../START_HERE.html">میز تدریس</a></p>'
    return page(n,'پایان جلسه؛ آزمون، تحویل و قدم بعد',body,pref+'-handoff')

def term_intro_page():
    body=box('به هنرجوها بگویید',
        'فرض کنید برای کلاس یک کابل لازم دارید و درخواستتان بین پیام‌ها گم می‌شود. این ترم برنامه‌ای می‌سازید که یک نیاز واقعی را ثبت و پیگیری کند. نمونهٔ ما «درخواست وسایل کلاس» است. شما می‌توانید نیاز دیگری را انتخاب کنید و همان پروژهٔ خودتان را هر هفته یک قدم جلو ببرید.')
    body+='<h3 class="sub-title">مسیر ساخت در دوازده جلسه</h3>'
    body+=table(['جلسه‌ها','برنامه چطور پیش می‌رود؟'],[
        ('۱ تا ۳','۱. اولین درخواست را ثبت می‌کنیم. ۲. وضعیتش را عوض می‌کنیم و با جست‌وجو پیدایش می‌کنیم. ۳. نامش را ویرایش می‌کنیم و نسخهٔ سالم را برای برگشت نگه می‌داریم.'),
        ('۴ تا ۶','۴. مسیر ثبت و پیگیری را در سه نما روشن می‌کنیم. ۵. همان برنامه را با React بازسازی می‌کنیم. ۶. درخواست‌ها را در پایگاه داده می‌گذاریم تا پس از بستن برنامه بمانند.'),
        ('۷ تا ۹','۷. حساب و اجازهٔ دسترسی می‌سازیم. ۸. پیشنهاد هوش مصنوعی را اضافه می‌کنیم و قبول یا رد آن با کاربر است. ۹. یک خرابی واقعی را بازتولید، اصلاح و دوباره امتحان می‌کنیم.'),
        ('۱۰ تا ۱۲','۱۰. کاربران تازه برنامه را امتحان می‌کنند و از بازخوردشان استفاده می‌کنیم. ۱۱. برای انتشار و آزمون از دستگاه دیگر آماده می‌شویم. ۱۲. محصول را با راهنما و شواهد آزمون تحویل می‌دهیم.'),
    ])
    body+='<p><strong>پایان ترم:</strong> برنامه‌ای دارید که یک نفر دیگر می‌تواند با آن درخواست ثبت و پیگیری کند. در جلسهٔ ۱۲، پروژهٔ کوچک تازه‌ای را هم که بین دو جلسهٔ آخر با کمک هوش مصنوعی ساخته‌اید، اجرا و ارائه می‌کنید.</p>'
    body+='<p><strong>برای شروع بپرسید:</strong> کدام درخواست یا کار تکراری در کلاس یا خانه گم می‌شود؟ بعد از پاسخ‌ها، به <a href="#s01-step-1">اولین کار امروز</a> بروید.</p>'
    return page(1,'این ترم چه می‌سازیم و چرا؟',body,'s01-term-intro')


def render_session(n):
    s=SESSIONS[n];d=LESSONS[n];pref=f's{n:02d}';flow=lesson_flow(n);ps={p['key']:p for p in lesson_prompts(n)}
    assert len(d['steps'])==sum('extension_step' not in activity for activity in flow)==len(DETAILS[n]),(n,'Instruction/flow mismatch')
    hero='<div class="hero-banner"><div class="badge-row"><span class="badge badge-blue">راهنمای ساده تدریس · ۱۲۰ دقیقه</span></div><h1>جلسه '+str(n)+' · '+e(s['title'])+'</h1></div>'
    goals='<h3 class="sub-title">هدف من در این جلسه</h3><ul>'+''.join('<li>'+rich(t)+'</li>' for t in d['goals'])+'</ul>'
    timing='<h3 class="sub-title">مسیر امروز در یک نگاه</h3><table class="timeline-table"><tbody>'+''.join('<tr><td>'+rich(t)+'</td></tr>' for t in TIMES[n])+'</tbody></table>'
    first='<span id="'+pref+'-index"></span><span id="'+pref+'-plan"></span>'+hero+'<p class="today-story">'+rich(d['story'])+'</p>'+orientation(n)+goals+box('آخر کلاس چه چیزی داشته باشیم؟',d['result'])+'<p><strong>قبل از شروع:</strong> '+rich(d['before'])+'</p>'+timing
    first+='<p class="optional-links"><a href="#classroom-setup">کار عملی راه‌اندازی در دقیقهٔ '+e(classroom_setup(n)['minutes'])+'</a></p>'
    if n==1:
        first+='<p><a href="#s01-term-intro">معرفی پروژه و مسیر دوازده جلسه برای هنرجوها</a></p>'
    pages=[page(n,'داستان امروز؛ این یک صفحه را اول بخوانید',first,pref+'-start')]
    if n==1:
        pages.append(term_intro_page())
    title, mission, proof, _ = PRODUCT_WORK[n]
    product = box('کار واقعی کاربر',mission)+box('نتیجه‌ای که در مرورگر باید ببینید',proof,'tip')
    product += '<p>این مسیر را در بازهٔ آزمون همین جلسه اجرا کنید و نسخه، محیط و نتیجه را ثبت کنید.</p>'
    pages.append(page(n,title,product,pref+'-product'))
    seen=set();gs=groups(n,flow)
    for k,indices in enumerate(gs,1):
        concepts=concept_bodies(n,lambda text:'<p>'+rich(text)+'</p>',box,table)
        if (n in (5,6,12) and k==1) or (n==9 and k==2):
            selected=list(enumerate(concepts,1))
        elif n==11 and k==1:
            selected=list(enumerate(concepts[:1],1))
        elif n==11 and any(flow[i]['id']=='stage-2' for i in indices):
            selected=list(enumerate(concepts[1:],2))
        else:
            selected=[]
        for j,(title,content) in selected:
            pages.append(page(n,title,content,pref+'-concept-'+str(j)))
        if n==12 and any(flow[i]['id']=='present' for i in indices):
            for j,(title,content) in enumerate(project_bodies(n,lambda text:'<p>'+rich(text)+'</p>',box,lambda xs:'',lambda text:''),1):
                pages.append(page(n,title,content,pref+'-required-project-'+str(j)))
        if n==12 and any(flow[i]['id']=='assessment' for i in indices):pages.append(assessment_reference())
        body='';titles=[]
        for i in indices:
            x=flow[i];(instruction,check),(explain,help_text)=classroom_step(n,x,i);titles.append(x['title'])
            aliases='<span id="'+pref+'-activity-'+x['id']+'"></span>'
            if x['stage'] not in seen:aliases+='<span id="'+pref+'-scene-'+str(x['stage'])+'"></span>';seen.add(x['stage'])
            if n==8 and x.get('prompt')=='3a':aliases+='<span id="s08-prompt-3"></span>'
            part=aliases+('' if i==indices[0] else '<h3 class="sub-title">'+e(x['title'])+'</h3>')
            if explain:part+='<p>'+rich(explain)+'</p>'
            if isinstance(instruction, str):
                part+='<p><strong>در کلاس:</strong> '+rich(instruction)+'</p>'
            else:
                part+='<h3 class="sub-title">در کلاس چه کار کنیم؟</h3><ol class="action-list">'
                part+=''.join('<li>'+rich(item)+'</li>' for item in instruction)+'</ol>'
            part+=''.join('<p>'+teacher_note(t)+'</p>' for t in ACTIVITY_NOTES.get((n,x['id']),[]))
            if x['id']==classroom_setup(n)['stage']:
                part += '<p id="classroom-setup" class="small">راه‌اندازی و کلون مخزن در همین بازهٔ ۰ تا ۴۰ انجام می‌شود.</p>' if (n==3 and x['id']=='github-project') else setup_note(n)
            if n==3 and x['id']=='github-project':
                part+=github_setup_links()
            if n==7 and x['id']=='ownership':part+=table(['کار','هنرجو','مسئول'],PERMISSIONS)
            if n in HOSTING_STEPS and x.get('prompt')=='2':
                part+='<ol class="action-list">'+''.join('<li>'+rich(t)+'</li>' for t in HOSTING_STEPS[n])+'</ol>'
                part+='<p class="optional-links">راهنمای رسمی: '+ ' · '.join('<a href="'+e(url)+'">'+e(label)+'</a>' for label,url in HOSTING_SOURCES[n])+'</p>'
            if n==8 and x['id']=='ai-api':
                part+=INTRO_PLACEHOLDER
            if x.get('prompt'):
                p=ps[x['prompt']]
                part+='<div class="callout callout-prompt"><div class="callout-title">پیام آماده؛ همین متن را به عامل بدهید</div><pre class="prompt-box" id="'+pref+'-prompt-'+p['key']+'">'+rich(p['text'])+'</pre></div>'
            part+='<p class="short-check"><strong>ببینید:</strong> '+rich(check)+'</p><p class="simple-help">'+rich(help_text)+'</p>'
            body+='<div class="simple-activity">'+part+'</div>'
        pages.append(page(n,'کار '+str(k)+' · '+titles[0],body,pref+'-step-'+str(k)))
    if n==11:
        for j,(title,content) in enumerate(project_bodies(n,lambda text:'<p>'+rich(text)+'</p>',box,lambda xs:'<ol>'+''.join('<li>'+rich(x)+'</li>' for x in xs)+'</ol>',lambda text:'<pre class="prompt-box">'+rich(text)+'</pre>'),1):
            pages.append(page(n,title,content,pref+'-required-project-'+str(j)))
    pages.append(finish_page(n))
    raw='<!doctype html><html lang="fa" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>جلسه '+str(n)+' · راهنمای ساده مربی</title><link rel="stylesheet" href="style.css"></head><body data-edition="simple">'+''.join(pages)+'</body></html>'
    return release_text(annotate_prompts(bilingualize(raw,1,n),n))
