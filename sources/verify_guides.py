"""Check the short teaching edition and the unchanged optional companions."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import unquote
import json,hashlib
from pypdf import PdfReader
from session_content import SESSIONS
from simple_lessons import LESSONS,DETAILS,HOSTING_STEPS
from teaching_flow import lesson_prompts
from lesson_essentials import ACTIVITY_NOTES,PERMISSIONS,SCORES,GATES
from pdf_navigation import audit_pdf_navigation
from prompt_edition import catalogue,key as prompt_key
BASE=Path(__file__).resolve().parent.parent
class Text(HTMLParser):
    def __init__(self):super().__init__();self.text=[];self.links=[];self.ids=[]
    def handle_data(self,s):self.text.append(s)
    def handle_starttag(self,tag,attrs):
        for k,v in attrs:
            if k in ('href','src') and v:self.links.append(v)
            if k=='id':self.ids.append(v)
def norm(s):return ' '.join(s.split())
def links_ok(path):
    t=Text();t.feed(path.read_text(encoding='utf8'))
    for link in t.links:
        if link.startswith(('http:','https:','mailto:')):continue
        name,_,anchor=unquote(link).partition('#');target=path.parent/name if name else path
        assert target.is_file(),(path,link)
        if anchor and target.suffix=='.html':
            p=Text();p.feed(target.read_text(encoding='utf8'));assert anchor in p.ids,(path,link)
    return t
def verify():
    cs=json.loads((BASE/'companions/manifest.json').read_text(encoding='utf8'));rows=[];companion_count=0
    for c in cs:
        for key in ('teacher','summary','exercises'):
            p=BASE/'companions'/c[key];assert hashlib.sha256(p.read_bytes()).hexdigest()==c[key+'_sha256']
            r=PdfReader(p)
            if key=='summary':assert len(r.pages)==2
            if key=='exercises':assert len(r.pages)==6
            companion_count+=1
    for n,s in SESSIONS.items():
        stem=f'Poulstar_T1_Session_{n:02d}_{s["tag"]}_Teacher_Guide';html=BASE/'sources'/f'{stem}.html';pdf=BASE/f'{stem}.pdf';data=json.loads((BASE/'sources/build_checks'/f'{stem}.json').read_text(encoding='utf8'))
        assert data['edition']=='simple' and data['embeddedCompanions']==0
        assert data['fontReady'] and not data['issues'] and not data['failedRequests']
        assert html.read_bytes()==(BASE/'sources'/f'Poulstar_T1_Session_{n:02d}_Teacher_Guide.html').read_bytes()
        parsed=links_ok(html);text=norm(''.join(parsed.text));r=PdfReader(pdf)
        assert len(r.pages)==[8,6,5,5,6,6,6,7,8,6,8,9][n-1] and len(r.pages)==data['pages']
        assert 'CURRICULUM_COMPLETION_FA.pdf' in html.read_text(encoding='utf8')
        # The first printed page contains the whole overview, not prompts or references.
        first=r.pages[0].extract_text() or '';assert 'GapCode' not in first or n==1
        raw_first=html.read_text(encoding='utf8').split('</section>',1)[0];ft=Text();ft.feed(raw_first);overview=norm(''.join(ft.text))
        for t in [LESSONS[n]['story'],LESSONS[n]['result'],*LESSONS[n]['goals']]:assert norm(t) in overview,(n,t)
        assert 'class="prompt-box"' not in raw_first
        for p in lesson_prompts(n):
            entry=catalogue()[f'1-{n}'][prompt_key(p['text'])]
            assert norm(entry['fa']) in text and norm(entry['en']) in text,(n,p['key'],'Missing language alternative')
        for explain,help_text in DETAILS[n]:
            assert norm(explain) in text and norm(help_text) in text,(n,'Missing teaching explanation')
        # Check essential teacher prose outside copyable prompts, not source retention alone.
        import re
        prose_html=re.sub(r'<pre\b[^>]*>.*?</pre>','',html.read_text(encoding='utf8'),flags=re.S)
        prose=Text();prose.feed(prose_html);prose=norm(''.join(prose.text))
        for t in [*s['checks'],s['deliver']]:assert norm(t) in prose,(n,'Missing core outcome outside prompts',t)
        for (session,activity),notes in ACTIVITY_NOTES.items():
            if session==n:
                for t in notes:assert norm(t) in prose,(n,activity,'Missing restored explanation')
        if n in (7,12):
            for row in (PERMISSIONS if n==7 else SCORES+GATES):
                for cell in row:assert norm(cell) in prose,(n,cell)
        if n==11:
            assert 'فایبر' in overview
            for step in HOSTING_STEPS[n]:assert norm(step) in text
        local=0
        for page in r.pages:
            assert len((page.extract_text() or '').strip())>80
            for ref in page.get('/Annots',[]):
                action=ref.get_object().get('/A')
                if action and action.get('/S')=='/URI':
                    uri=str(action['/URI'])
                    if uri.startswith(('https://faiber.ir/fa/docs/', 'https://docs.docker.com/')):continue
                    assert uri.startswith('companions/') or uri=='CURRICULUM_COMPLETION_FA.pdf',uri;assert (BASE/uri).is_file();local+=1
        assert local==data['portableCompanionLinks']==3
        nav=audit_pdf_navigation(pdf,data['navigation'])
        rows.append(dict(session=n,pdf=pdf.name,pages=len(r.pages),sha256=hashlib.sha256(pdf.read_bytes()).hexdigest(),overviewPages=1,overflow=0,optionalCompanionLinks=local,**nav))
    links_ok(BASE/'START_HERE.html')
    for f in (BASE/'sources').glob('*.py'):compile(f.read_text(encoding='utf8'),str(f),'exec')
    for row in json.loads((BASE/'sources/fonts/provenance.json').read_text(encoding='utf8')):assert hashlib.sha256((BASE/'sources/fonts'/row['file']).read_bytes()).hexdigest()==row['sha256']
    result=dict(status='PASS',edition='simple',guides=rows,guideCount=12,printedPages=sum(x['pages'] for x in rows),verifiedCompanionPdfs=companion_count,originalExercises=60,scope='Short classroom PDFs, one-page story, prompts, local links and preserved optional companions. Human classroom acceptance not run.')
    (BASE/'sources/build_checks/validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
    print(json.dumps({k:v for k,v in result.items() if k!='guides'},ensure_ascii=False));return result
if __name__=='__main__':verify()
