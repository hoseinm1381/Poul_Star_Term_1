"""Check real curriculum fields and every exercise against the frozen baseline."""
from pathlib import Path
from html.parser import HTMLParser
import json,re,hashlib
from session_content import SESSIONS
from teaching_flow import lesson_flow,lesson_prompts
from simple_lessons import LESSONS
from teaching_path import GUIDES
BASE=Path(__file__).resolve().parent.parent

class Text(HTMLParser):
 def __init__(self):super().__init__();self.out=[]
 def handle_data(self,s):self.out.append(s)
def norm(s):return re.sub(r'\s+',' ',s).strip()

def verify():
 old=json.loads((BASE/'sources/reference/lesson_contract_before_refresh.json').read_text(encoding='utf8'))
 exercises=json.loads((BASE/'sources/companion_exercises.json').read_text(encoding='utf8'))
 edits={(x['session'],x['exercise'],x['field']):x for x in json.loads((BASE/'sources/exercise_editorial_changes.json').read_text(encoding='utf8'))}
 rows=[];exercise_rows=[]
 assert len(SESSIONS)==len(exercises)==12
 for n,s in SESSIONS.items():
  b=old['sessions'][str(n)]
  for field in ('goal','checks','prompts','schedule','glossary'):
   assert json.loads(json.dumps(s[field],ensure_ascii=False))==b[field],(n,field,'curriculum drift')
  p=BASE/'sources'/f'Poulstar_T1_Session_{n:02d}_{s["tag"]}_Teacher_Guide.html'
  parser=Text();parser.feed(p.read_text(encoding='utf8'));text=norm(''.join(parser.out))
  for item in [LESSONS[n]['story'],LESSONS[n]['result'],*LESSONS[n]['goals'],*[x['text'] for x in lesson_prompts(n)]]:
   assert norm(item) in text,(n,'missing rendered requirement',item[:70])
  prose=Text();prose.feed(re.sub(r'<pre\b[^>]*>.*?</pre>','',p.read_text(encoding='utf8'),flags=re.S));prose=norm(''.join(prose.out))
  for item in [*s['checks'],s['deliver'],GUIDES[n][3],GUIDES[n][4]]:
   assert norm(item) in prose,(n,'missing teacher-facing core',item)
  assert len({x['id'] for x in lesson_flow(n)})==len(lesson_flow(n))
  items=exercises[n-1]['exercises'];assert len(items)==5
  for i,(a,bx) in enumerate(zip(old['exercises'][n-1]['exercises'],items),1):
   for field,before in a.items():
    after=bx[field]
    assert re.findall(r'[0-9۰-۹]+',before)==re.findall(r'[0-9۰-۹]+',after),(n,i,field,'numeric drift')
    if before!=after:
     entry=edits[(n,i,field)];assert entry['before']==before and entry['after']==after
   exercise_rows.append({'id':f'L{n:02d}-E{i}','title':bx['title'],'taskPreserved':True,'numericContractPreserved':True,'editorialFields':[f for f in bx if (n,i,f) in edits]})
  rows.append({'session':n,'scheduleUnchanged':True,'goalsAndCriteriaUnchanged':True,'shortOverviewAndPromptsRendered':True,'coreChecksOutsidePrompts':len(s['checks']),'handoffAndExpectedAnswerVisible':True,'activities':len(lesson_flow(n)),'prompts':len(lesson_prompts(n))})
 result={'status':'PASS','sessions':rows,'exerciseCount':len(exercise_rows),'exercises':exercise_rows,'humanReadabilityAcceptance':'not_run','scope':'Frozen source contracts and rendered coverage; editorial equivalence also reviewed by author, no classroom claim.'}
 (BASE/'sources/build_checks/teaching_coverage.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
 print('PASS: 12 unchanged curricula/schedules, short overview and technical prompts, 60 exercises with traceable editorial changes.')
 return result
if __name__=='__main__':verify()
