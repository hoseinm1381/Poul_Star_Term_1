"""Render session orientation and notes around the existing teacher prompts."""
from functools import lru_cache
from hashlib import sha256
from html import escape, unescape
import json
from pathlib import Path
import re


@lru_cache(maxsize=1)
def guidance():
    path = Path(__file__).with_suffix('.json')
    return json.loads(path.read_text(encoding='utf-8'))


def orientation(session, result=None):
    intro = guidance()[str(session)]
    rows = [('هدف امروز', intro['goal']), ('مسیر تدریس', intro['route'])]
    if result:
        rows.append(('چیزی که آخر جلسه می‌بینیم', result))
    return '<div class="teacher-orientation">' + ''.join(
        f'<p><strong>{label}</strong> {escape(content)}</p>' for label, content in rows
    ) + '</div>'


def extension(session):
    text = guidance()[str(session)].get('extension')
    if not text:
        return ''
    return ('<p class="teacher-extension small"><strong>اگر شواهد اصلی کامل شد</strong> '
            + escape(text) + '</p>')


def classroom_setup(session):
    return guidance()[str(session)]['classroom_setup']


def setup_note(session):
    item = classroom_setup(session)
    return (
        '<p class="classroom-setup" id="classroom-setup"><strong>راه‌اندازی در کلاس · دقیقهٔ '
        + escape(item['minutes']) + '</strong> ' + escape(item['explanation']) + '</p>'
    )


# Match the final prompt markup without changing its text, copy targets or
# attributes. A bilingual pair shares the same notes.
PROMPT = re.compile(
    r'<div class="[^"]*\bbilingual-prompt"[^>]*>.*?'
    r'<pre class="spoken-text spoken-fa"[^>]*>(?P<spoken>.*?)</pre>'
    r'|<div class="teacher-contract"[^>]*>(?P<reference>.*?)</div>'
    r'|<pre id="visual-contract"[^>]*>(?P<visual>.*?)</pre>',
    re.S,
)
TAG = re.compile(r'<[^>]+>')
STYLE = """
.teacher-orientation{border-inline-start:3px solid #4479af;padding-inline-start:.75em;margin:0 0 1em}
.teacher-orientation p{margin:.25em 0 .65em}
.teacher-orientation strong{display:block;color:#174578}
.teacher-prompt-notes{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.5em;margin:.45em 0;break-inside:avoid;break-after:avoid}
.teacher-prompt-note{border:1px solid #d7e2ef;border-inline-start:3px solid #4479af;border-radius:7px;background:#f4f8fc;color:#24394e;padding:.4em .65em;font-size:.91em;line-height:1.65;overflow-wrap:anywhere}
.teacher-prompt-note.why{border-color:#c7e1db;border-inline-start-color:#168578;background:#eef9f6}
.teacher-prompt-note.example-hint{grid-column:1 / -1;border-color:#e8d8b5;border-inline-start-color:#b45309;background:#fffbeb;color:#451a03}
.teacher-prompt-note strong{color:#174578}
.teacher-prompt-note.why strong{color:#17695f}
.teacher-prompt-note.example-hint strong{color:#92400e}
.classroom-setup{border-inline-start:3px solid #4479af;padding-inline-start:.65em;font-size:.91em;line-height:1.65}
.classroom-setup strong{color:#174578}
@media screen and (max-width:540px){.teacher-prompt-notes{grid-template-columns:minmax(0,1fr)}}
@media print{
 .teacher-prompt-notes{gap:1.5mm;margin:1.15mm 0;print-color-adjust:exact;-webkit-print-color-adjust:exact}
 .teacher-prompt-note{font-size:8.7pt;line-height:1.55;padding:.7mm 1.4mm;border-radius:1.5mm}
 .teacher-orientation{margin-bottom:2mm}
 .teacher-orientation p{margin:0 0 1.4mm}
}
"""


PLACEHOLDER_EXAMPLES = {
    'نام من': 'دفتر وسایل کلاس',
    'رنگ دلخواه': 'آبی تیره',
    'کاری که انجام داد': 'پس از ثبت «ماژیک»، به مدیریت رفت و آن را جست‌وجو کرد',
    'نتیجهٔ مورد انتظار': 'فقط ردیف «ماژیک» دیده شود و پیام خطایی نباشد',
    'مشاهدهٔ واقعی': 'بقیهٔ درخواست‌ها هم همراه «ماژیک» نمایش داده شدند',
    'نام کاربری مسئول': 'masool_class',
    'نام ارائه‌دهنده': 'سرویس مجاز کلاس (مثلاً GapGPT)',
    'پنج توضیح نیاز': 'کابل HDMI؛ سه ماژیک آبی؛ توپ ورزش؛ کابل USB-C؛ تبدیل نمایشگر',
    'نمونه‌ها': 'ورودی «سه ماژیک آبی» ← پیشنهاد «۳ عدد ماژیک آبی»',
    'قدم‌ها': 'اینترنت را قطع کردم، پیشنهاد هوشمند را زدم و دوباره وصل کردم',
    'مشاهدات': 'دو تستر پس از جست‌وجوی بی‌نتیجه دکمهٔ برگشت به همه را نیافتند',
    'مشاهده': 'دو تستر دکمهٔ پاک‌کردن جست‌وجو را پیدا نکردند',
    'تغییر': 'کنار پیام بی‌نتیجه دکمهٔ «نمایش همه» اضافه شود',
    'مشاهده، تغییر و معیار': 'مشاهده: پیام ثبت زود می‌رفت | تغییر: دکمهٔ «دیدن در مدیریت» کنارش بماند | معیار: تستر بی‌کمک به فهرست برسد',
    'مخاطب': 'هنرجوها و مسئول وسایل کلاس',
    'کار اصلی': 'ثبت درخواست وسیله و پیگیری وضعیت انجام آن',
    'کاری که می‌خواست انجام دهد': 'یک وسیله ثبت کند، خارج شود و پس از ورود دوباره آن را پیدا کند',
}
PH_RE = re.compile(r'\[([^\]]+)\]')


def placeholder_hint(phrase):
    items = []
    seen = set()
    for token in PH_RE.findall(phrase):
        if token in PLACEHOLDER_EXAMPLES and token not in seen:
            seen.add(token)
            items.append(f'[{token}] ← مثلاً: «{PLACEHOLDER_EXAMPLES[token]}»')
    if not items:
        return ''
    return (
        '<div class="teacher-prompt-note example-hint">'
        '<strong>نمونهٔ پیش‌فرض جای‌خالی‌ها (فقط مثال است؛ با نتیجهٔ واقعی کلاس عوض کنید)</strong> '
        + escape(' · '.join(items)) + '</div>'
    )


def annotate_prompts(source, session):
    from teaching_extensions import EXTRA_STEPS
    notes = dict(guidance()[str(session)]['prompts'])
    for step in EXTRA_STEPS.get(session, ()):
        key = sha256(' '.join(step.fa.split()).encode('utf-8')).hexdigest()[:20]
        notes[key] = (step.explanation, step.reason)

    def add_notes(match):
        prompt = next(text for text in match.groups() if text is not None)
        phrase = ' '.join(unescape(TAG.sub('', prompt)).split())
        key = sha256(phrase.encode('utf-8')).hexdigest()[:20]
        if key not in notes:
            raise ValueError(f'Missing teaching notes for session {session}: {phrase[:110]}')
        explanation, reason = map(escape, notes[key])
        hint = placeholder_hint(phrase)
        return (
            '<div class="teacher-prompt-notes">'
            '<div class="teacher-prompt-note"><strong>توضیح</strong> ' + explanation + '</div>'
            '<div class="teacher-prompt-note why"><strong>چرایی</strong> ' + reason + '</div>'
            + hint +
            '</div>' + match[0]
        )

    result = PROMPT.sub(add_notes, source)
    style = '<style data-teacher-guidance>' + STYLE + '</style>'
    if '</head>' in result:
        return result.replace('</head>', style + '</head>', 1)
    return result.replace('<body', style + '<body', 1)
