"""Render reviewed conversational alternatives, without changing other teaching text."""
from pathlib import Path
from html import escape,unescape
from html.parser import HTMLParser
import hashlib,json,re,unicodedata
HERE=Path(__file__).resolve().parent
class _Text(HTMLParser):
 def __init__(self):super().__init__();self.parts=[]
 def handle_data(self,s):self.parts.append(s)
def text_of(s):p=_Text();p.feed(s);return ''.join(p.parts)
def key(s):
 s=unicodedata.normalize('NFKC',text_of(s))
 return hashlib.sha256(re.sub(r'[\s\u200c\u200e\u200f\u2066-\u2069]','',s).encode('utf8')).hexdigest()[:18]
def catalogue():
 from teaching_extensions import EXTRA_STEPS
 entries=json.loads((HERE/'prompt_catalog.json').read_text(encoding='utf8'))
 for session, steps in EXTRA_STEPS.items():
  entries[f'1-{session}'].update({
   key(step.fa): dict(action='pair', original=step.fa, fa=step.fa, en=step.en)
   for step in steps
  })
 return entries
CSS='''
/* Conversational alternatives: Persian and English are separate choices. */
.bilingual-prompt{white-space:normal!important;overflow-wrap:anywhere;break-inside:avoid;background:#1e1e2e;color:#f8fafc;border-right:4px solid #a855f7;border-radius:8px;padding:9px 12px;margin:6px 0}
.bilingual-prompt .spoken-text{font:inherit!important;font-size:10pt!important;line-height:1.65!important;white-space:pre-wrap!important;overflow-wrap:anywhere;margin:0!important;padding:0!important;background:transparent!important;color:inherit!important;border:0!important;box-shadow:none!important;border-radius:0!important}
.bilingual-prompt .spoken-en{direction:ltr!important;text-align:left!important;unicode-bidi:isolate}
.bilingual-prompt .spoken-fa{direction:rtl!important;text-align:right!important}
.prompt-language{font-size:8pt;line-height:1.4;display:flex;align-items:center;gap:8px;margin:0 0 3px;color:inherit;opacity:.9}.prompt-language.en-label{border-top:1px solid #ffffff40;padding-top:5px;margin-top:6px;direction:ltr}
.prompt-copy{font:inherit;font-size:10px;cursor:pointer;border:1px solid #c3bdd4;border-radius:4px;padding:1px 6px;background:#fff;color:#332d49}.prompt-copy:focus-visible{outline:3px solid #f59e0b;outline-offset:2px}.prompt-copy-status{font-size:10px}.prompt-copy-status:empty{display:none}
.box.prompt:has(.bilingual-prompt)>.copy{display:none}
.teacher-contract{font-size:12px;line-height:1.9;white-space:normal}.prompt-context-note{display:none}
.teacher .bilingual-prompt,.exercises .bilingual-prompt{background:#eef2ff;color:#22324a;border-color:#b9c9e8;border-right-color:#5977bb}.teacher .bilingual-prompt .en-label,.exercises .bilingual-prompt .en-label{border-color:#b9c9e8}
@media print{.prompt-copy,.prompt-copy-status{display:none!important}.bilingual-prompt{padding:2mm 3mm;margin:1.5mm 0;print-color-adjust:exact;-webkit-print-color-adjust:exact}.bilingual-prompt .spoken-text{font-size:9.6pt!important;line-height:1.65!important}.prompt-language{font-size:7.5pt}.prompt-language.en-label{margin-top:1.3mm;padding-top:1.2mm}}
@media print{.compact-guide .bilingual-prompt{padding:1.5mm 2mm;margin:1mm 0}.compact-guide .bilingual-prompt .prompt-language{display:none}.compact-guide .bilingual-prompt .spoken-en{border-top:1px solid #ffffff40!important;padding-top:1mm!important;margin-top:1mm!important}}
'''
JS='''<script data-spoken-prompts>document.addEventListener('click',async function(ev){const b=ev.target.closest('[data-prompt-copy]');if(!b)return;const p=document.getElementById(b.dataset.promptCopy);if(!p)return;const status=b.closest('.bilingual-prompt').querySelector('.prompt-copy-status');try{await navigator.clipboard.writeText(p.textContent);if(status)status.textContent='کپی شد'}catch{const r=document.createRange();r.selectNodeContents(p);const s=getSelection();s.removeAllRanges();s.addRange(r);if(status)status.textContent='متن انتخاب شد؛ کپی کنید'}});</script>'''
def pair_html(fa,en,pid,classes=''):
 return '<div class="'+escape(classes+' bilingual-prompt').strip()+'" data-bilingual="true"><div class="prompt-language">فارسی <button type="button" class="prompt-copy" data-prompt-copy="'+pid+'">کپی فارسی</button></div><pre class="spoken-text spoken-fa" lang="fa" dir="rtl" id="'+pid+'">'+escape(fa)+'</pre><div class="prompt-language en-label">English <button type="button" class="prompt-copy" data-prompt-copy="'+pid+'-en">کپی انگلیسی</button></div><pre class="spoken-text spoken-en" lang="en" dir="ltr" id="'+pid+'-en">'+escape(en)+'</pre><div class="prompt-copy-status" role="status" aria-live="polite"></div></div>'
PATTERN=re.compile(r'<(?P<tag>pre)\b(?P<attrs>[^>]*)>(?P<body>.*?)</pre>|<(?P<div>div)\s+class="prompt">(?P<divbody>.*?)</div>',re.S)
def bilingualize(source,term,n):
 if 'data-spoken-edition="2026-11-04"' in source:return source
 entries=catalogue()[f'{term}-{n}'];count=0
 def replace(m):
  nonlocal count
  attrs=m['attrs'] or '';body=m['body'] if m['tag'] else m['divbody']
  if m['tag'] and not ('prompt' in attrs):return m[0]
  k=key(body)
  if k not in entries:raise ValueError(f'Unreviewed prompt T{term}/{n}: {text_of(body)[:110]} [{k}]')
  entry=entries[k]
  if entry['action']=='context':return ''
  if entry['action']=='reference':
   ident=re.search(r'\bid="([^"]+)"',attrs)
   return '<div class="teacher-contract"'+(' id="'+ident[1]+'"' if ident else '')+'>'+body+'</div>'
  count+=1;pid=re.search(r'\bid="([^"]+)"',attrs)
  pid=pid[1] if pid else f'spoken-{term}-{n}-{count}'
  classes='prompt-box' if 'prompt-box' in attrs else 'prompt' if m['div'] else ''
  return pair_html(entry['fa'],entry['en'],pid,classes)
 source=PATTERN.sub(replace,source)
 source=re.sub(r'<button\b[^>]*>کپی قرارداد کامل</button>','',source)
 source=source.replace('<body','<body data-spoken-edition="2026-11-04"',1)
 if '</head>' in source:source=source.replace('</head>','<style data-spoken-prompts>'+CSS+'</style></head>',1)
 else:source=source.replace('<body','<style data-spoken-prompts>'+CSS+'</style><body',1)
 return source.replace('</body>',JS+'</body>',1)
