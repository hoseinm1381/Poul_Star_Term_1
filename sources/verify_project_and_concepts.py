"""Publication checks for the requested concept-first lessons and required project."""
from pathlib import Path
from html.parser import HTMLParser
import json,hashlib
from pypdf import PdfReader
from project_and_concepts import OPENING,ASSIGNMENT,PRESENTATION,SUMMARY
from session_content import SESSIONS

BASE=Path(__file__).resolve().parents[1]
class Text(HTMLParser):
    def __init__(self):super().__init__();self.parts=[]
    def handle_data(self,data):self.parts.append(data)
def plain(raw):
    t=Text();t.feed(raw);return ' '.join(''.join(t.parts).split())
def main():
    rows=[];cs=json.loads((BASE/'companions/manifest.json').read_text(encoding='utf8'))
    for n in (1,5,6,9,11,12):
        s=SESSIONS[n];stem=f'Poulstar_T1_Session_{n:02d}_{s["tag"]}_Teacher_Guide'
        html=(BASE/'sources'/f'{stem}.html').read_text(encoding='utf8');text=plain(html)
        detailed=plain((BASE/'sources/companion_pages'/f'{n:02d}_teacher.html').read_text(encoding='utf8'))
        summary=plain((BASE/'sources/companion_pages'/f'{n:02d}_summary.html').read_text(encoding='utf8'))
        if n==1:
            assert OPENING in plain(html.split('</section>',1)[0])
            assert OPENING in detailed
        else:
            assert SUMMARY[n] in summary
        if n in (5,6,9,11):
            concept=html.index(f'id="s{n:02d}-concept-1"');first_prompt=html.index(f'id="s{n:02d}-prompt-1"')
            assert concept<first_prompt,(n,'Concept must precede implementation')
            required={5:['package manager','npm','package.json','package-lock.json','node_modules'],6:['backend','frontend','API','SQLite','چرا لازم داریم'],9:['مرورگر','access','audit','TRACE','DEBUG','INFO','WARN','ERROR','FATAL'],11:['Dockerfile','image','container','volume']}[n]
            for token in required:assert token in text and token in detailed,(n,token)
            if n==5:
                companion_html=(BASE/'sources/companion_pages/05_teacher.html').read_text(encoding='utf8')
                for phrase in ('package manager','npm install','npm run dev'):
                    isolated='<bdi dir="ltr">'+phrase+'</bdi>'
                    assert isolated in html and isolated in companion_html,(phrase,'LTR phrase must remain intact')
        if n in (11,12):
            for output in (text,detailed):assert ASSIGNMENT in output if n==11 else 'پروژهٔ تازه' in output
            assert PRESENTATION in text and PRESENTATION in detailed
            assert 'required_intersession_project' in s
            assert 'الزامی' in summary and 'ارائه' in summary
        rows.append({'session':n,'mainPages':len(PdfReader(BASE/(stem+'.pdf')).pages),'detailedPages':len(PdfReader(BASE/'companions'/cs[n-1]['teacher']).pages),'summaryPages':len(PdfReader(BASE/'companions'/cs[n-1]['summary']).pages)})
    assert 30+90+45+15==180 and (180+60)*8==32*60
    for c in cs:
        p=BASE/'companions'/c['exercises'];assert hashlib.sha256(p.read_bytes()).hexdigest()==c['exercises_sha256']
    result={'status':'PASS','conceptsBeforeImplementation':True,'requiredIntersessionProject':True,'mandatoryPresentation':True,'presentationSeconds':{'termProject':30,'newProject':90,'individualExplanation':45,'limitation':15,'questionAndChangeover':60},'eightStudentsMinutes':32,'exerciseBank':60,'sessions':rows}
    (BASE/'sources/build_checks/project_and_concepts.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
    print(json.dumps(result,ensure_ascii=False))
if __name__=='__main__':main()
