"""Navigation follows the single shared, ordered classroom route."""
from html import escape,unescape
import re
from teaching_flow import lesson_flow,lesson_prompts

def _link(target,label,source,kind):
 return f'<a href="#{target}" data-nav-kind="{kind}" data-nav-from="{source}" data-nav-to="{target}">{escape(label)}</a>'

def add_navigation(n,pages,page_factory):
 prefix=f's{n:02d}';records=[];refs=[];prep=[]
 for raw in pages:
  m=re.search(r'<h2 class="section-title">(.*?)</h2>',raw,re.S)
  if not m:raise ValueError('Logical section needs a heading')
  title=unescape(m.group(1));explicit=re.search(r'data-route-role="([^"]+)"',raw)
  if explicit:role=explicit.group(1)
  elif title.startswith(('آماده‌سازی','مفهوم برای مربی')):role=f'prep-{len(prep)+1}'
  elif title.startswith('جمع‌بندی'):role='review'
  elif title.startswith('۱.'):role='start'
  elif title.startswith('۲.'):role='plan'
  elif title.startswith('۵.'):role='checks'
  elif title.startswith('۶.'):role='handoff'
  else:role=f'reference-{len(refs)+1}'
  title=re.sub(r'^[۱۲۴۵۶]\.\s*','',title)
  r=dict(id=f'{prefix}-{role}',role=role,title=title,raw=raw,resume=f'{prefix}-{role}-resume');records.append(r)
  if role.startswith('prep-'):prep.append(r)
  if role.startswith('reference-'):refs.append(r)
 by={r['role']:r for r in records};flow=lesson_flow(n);prompts=lesson_prompts(n);activities=[];seen=set();callers={}
 for x in flow:
  role=f'scene-{x["stage"]}' if x['stage'] not in seen else f'activity-{x["id"]}';seen.add(x['stage']);r=by[role];activities.append(r)
  if x.get('prompt'):callers[f'{prefix}-prompt-{x["prompt"]}']=r
 index=prefix+'-index';rows=[]
 for x,r in zip(flow,activities):
  p=next((p for p in prompts if p['key']==x.get('prompt')),None)
  command=_link(f'{prefix}-prompt-{p["key"]}',p['title'],index,'contents') if p else 'فعالیت انسانی؛ پیام ساخت ندارد'
  rows.append('<tr><td>'+escape(x['when'])+'</td><td>'+_link(r['id'],x['title'],index,'contents')+'</td><td>'+command+'</td></tr>')
 table='<table class="timeline-table navigation-table"><thead><tr><th>بازه برنامه</th><th>فعالیت به ترتیب اجرا</th><th>پیام مرتبط</th></tr></thead><tbody>'+''.join(rows)+'</tbody></table>'
 intro='<div class="callout callout-tip"><div class="callout-title">یک مسیر برای خواندن و اجرا</div><p>آماده‌سازی را پیش از کلاس بخوانید. هر فعالیت: توضیح، پیش‌بینی، پیام مرتبط و سپس مشاهده نتیجه. «ادامه تدریس» ترتیب واقعی را دنبال می‌کند؛ فعالیت انسانی میان دو پیام را انجام دهید. مرجع فقط هنگام نیاز باز و سپس به همان فعالیت برگردید.</p></div>'
 reference=''.join('<p>'+_link(r['id'],r['title'],index,'contents')+'</p>' for r in refs)
 ix=dict(id=index,role='index',title='فهرست و مسیر پیوسته تدریس',raw=page_factory(n,'فهرست و مسیر پیوسته تدریس',[intro,table,'<div class="card"><h3>مرجع‌های همین جلسه</h3>'+reference+'</div>']),resume=index+'-resume')
 core=[r for r in records if r not in refs];core.insert(core.index(by['plan']),ix);positions={r['id']:i for i,r in enumerate(core)};output=[]
 for r in core+refs:
  current=r['id'];toolbar=[_link(index,'فهرست و مسیر تدریس',current,'route')];bottom=[]
  if current in callers:
   caller=callers[current];toolbar.append(_link(caller['resume'],'برگشت به محل فعالیت',current,'return'));bottom.append(_link(caller['resume'],'برگشت به محل فعالیت؛ مشاهده و آزمون',current,'return'))
  elif r in refs:
   for caller in activities:toolbar.append(_link(caller['resume'],'برگشت: '+caller['title'],current,'return'))
  elif r['role'] not in ('start','index'):toolbar.append(_link(by['plan']['id'],'زمان‌بندی کلاس',current,'route'))
  if r in activities:
   x=flow[activities.index(r)]
   if x.get('prompt'):
    p=next(p for p in prompts if p['key']==x['prompt']);bottom.append(_link(f'{prefix}-prompt-{p["key"]}','پیام همین فعالیت: '+p['title'],r['resume'],'context'))
   for ref in refs:bottom.append(_link(ref['id'],ref['title'],r['resume'],'context'))
  if r in refs:bottom.append(_link(index,'بازگشت به فهرست',current,'route'))
  elif current in positions and positions[current]+1<len(core):
   following=core[positions[current]+1];bottom.append(_link(following['id'],'ادامه تدریس: '+following['title'],current,'sequence'))
  else:bottom.append(_link(index,'بازگشت به فهرست',current,'route'))
  heading=f'<h2 class="section-title" id="{current}">{escape(r["title"])}</h2>'
  if n==8 and r['role']=='prompt-3a':heading='<span id="s08-prompt-3" class="legacy-anchor"></span>'+heading
  raw=re.sub(r'<h2 class="section-title">.*?</h2>',lambda _:heading+'<nav class="section-nav">'+' · '.join(toolbar)+'</nav>',r['raw'],count=1,flags=re.S)
  tail=f'<nav class="teaching-links" id="{r["resume"]}">'+' · '.join(bottom)+'</nav>';before,marker,after=raw.rpartition('</div></div><footer')
  if not marker:raise ValueError('Section wrapper missing')
  output.append(before+tail+marker+after)
 return ''.join(output)
