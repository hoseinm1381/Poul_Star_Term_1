"""Display the current coding-agent and API terminology in teaching materials."""
import re

LEGACY_PROVIDER = r'(?:Gap[\s_-]*GPT|گپ[\s‌-]*جی[\s‌-]*پی[\s‌-]*تی)'
LEGACY_AGENT = r'(?:Gap[\s_-]*Code|گپ[\s‌-]*کد)'
BDI = r'<bdi(?: [^>]*)?>'
PROVIDER_MARKUP = rf'(?:{BDI}{LEGACY_PROVIDER}</bdi>|{LEGACY_PROVIDER})'
INTRO_PLACEHOLDER = '<!-- first-model-api-introduction -->'

FIRST_API_INTRO = (
    '<div class="classroom-setup api-introduction" id="first-model-api">'
    '<h3>اولین اتصال به API مدل</h3>'
    '<p>عامل برنامه‌نویسی فایل‌های پروژه را می‌سازد و فرمان‌ها را اجرا می‌کند. '
    'برای اینکه محصول هم بتواند از یک مدل پیشنهاد بگیرد، از یک حساب جدا دسترسی و کلید API تهیه کنید. '
    'نمونهٔ پنل‌ها: <a href="https://openrouter.ai/keys">OpenRouter</a>، '
    '<a href="https://platform.openai.com/api-keys">API رسمی OpenAI</a> یا '
    '<a href="https://gapgpt.app/">GapGPT</a>.</p>'
    '<p>سر کلاس فقط نام سرویس انتخابی را جایگزین عبارت داخل کروشهٔ پیام تنظیم کنید. عامل جزئیات اتصال را از مستندات همان سرویس پیدا می‌کند. '
    'کلید API را در پنل سرویس بسازید. بعد از اینکه عامل فایل .env را آماده کرد، کلید را خودتان در همان فایل وارد کنید.</p></div>'
)


def release_text(source):
    """Keep legacy identifiers out of lesson prose without touching links or scripts."""
    source = re.sub(
        rf'{PROVIDER_MARKUP}\s+{BDI}(API)</bdi>',
        r'<bdi dir="ltr">\1</bdi>', source, flags=re.I,
    )
    source = re.sub(
        rf'(\bAPI(?:</bdi>)?(?:\s+فعلی)?(?:\s+پولی)?)\s+{PROVIDER_MARKUP}',
        r'\1', source, flags=re.I,
    )
    result = []
    for part in re.split(r'(<script\b.*?</script>|<style\b.*?</style>|<[^>]+>)', source, flags=re.S):
        if not part.startswith('<'):
            part = re.sub(r'GAPGPT_API_KEY', 'کلید خصوصی API', part)
            part = re.sub(rf'Plus/\s*{LEGACY_AGENT}', 'اشتراک عامل یا چت', part, flags=re.I)
            part = re.sub(LEGACY_AGENT, 'Codex یا Claude Code', part, flags=re.I)
            part = re.sub(LEGACY_PROVIDER, 'API', part, flags=re.I)
        result.append(part)
    source = ''.join(result)
    source = source.replace('کلید <bdi dir="ltr">کلید خصوصی API</bdi>', 'کلید خصوصی API')
    source = source.replace('از طریق سرویس API', 'از طریق API')
    source = source.replace('<bdi dir="ltr">Codex یا Claude Code</bdi>',
                            '<bdi dir="ltr">Codex</bdi> یا <bdi dir="ltr">Claude Code</bdi>')
    return source.replace(INTRO_PLACEHOLDER, FIRST_API_INTRO)
