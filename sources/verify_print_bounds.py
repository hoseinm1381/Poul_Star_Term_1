"""Check actual printed main-guide text against the footer, after Chrome layout.

DOM bounds alone cannot detect wrapping introduced by a different print width.
Companions have their own fixed-page DOM check; all complete pages are also
rendered for visual inspection. This checks every main-guide page in the PDFs.
"""
from pathlib import Path
import json,logging,sys
import pdfplumber
logging.getLogger('pdfminer').setLevel(logging.ERROR)
BASE=Path(__file__).resolve().parent.parent

def check_page(page,companion=False):
    # The existing muted footer is #94a3b8; its small text provides a baseline.
    def muted(c):
        color=c.get('non_stroking_color')
        return isinstance(color,(list,tuple)) and len(color)==3 and all(abs(a-b)<0.025 for a,b in zip(color,(148/255,163/255,184/255)))
    footer=[c for c in page.chars if 750<c['top']<815 and (companion or muted(c)) and 7.8<c['size']<8.8 and c['text'].strip()]
    if not footer:return ['Footer baseline not detected']
    top=min(c['top'] for c in footer)
    collisions=[c for c in page.chars if c['text'].strip() and c['size']>=8.8 and c['bottom']>top-4]
    return [dict(text=''.join(c['text'] for c in collisions)[:120],footerTop=round(top,2),contentBottom=round(max(c['bottom'] for c in collisions),2))] if collisions else []

def main():
    issues=[];count=0;companions=0
    for receipt in sorted((BASE/'sources/build_checks').glob('Poulstar*.json')):
        meta=json.loads(receipt.read_text(encoding='utf8'))
        with pdfplumber.open(BASE/(receipt.stem+'.pdf')) as pdf:
            for i,p in enumerate(pdf.pages,1):
                is_companion=i>meta['renderedGuidePages']
                if is_companion:companions+=1
                else:count+=1
                issues.extend(dict(file=receipt.stem,page=i,issue=x) for x in check_page(p,is_companion))
                p.close()
    report=dict(mainGuidePages=count,embeddedCompanionPages=companions,issues=issues,passed=not issues)
    (BASE/'sources/build_checks/print_bounds.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
    print(json.dumps(dict(mainGuidePages=count,embeddedCompanionPages=companions,issues=len(issues),passed=not issues)))
    return 1 if issues else 0

if __name__=='__main__':sys.exit(main())
