"""Build all guides or --sessions 1 7 11; independent of the caller cwd."""
from pathlib import Path
import json,sys,argparse,hashlib
from guide_layout import render_session
from session_content import SESSIONS
from builder_core import render_html_to_pdf
from teacher_portal import enhance
BASE=Path(__file__).resolve().parent.parent
def build_sessions(numbers=None):
 results=[]
 for n in (numbers or list(SESSIONS)):
  s=SESSIONS[n];stem=f'Poulstar_T1_Session_{n:02d}_{s["tag"]}_Teacher_Guide'
  html=BASE/'sources'/f'{stem}.html';pdf=BASE/f'{stem}.pdf'
  html.write_text(render_session(n),encoding='utf-8')
  count=render_html_to_pdf(html,pdf)
  # The classroom PDF stays short; companions remain separate optional files.
  check=BASE/"sources/build_checks"/f"{stem}.json"
  data=json.loads(check.read_text(encoding="utf8"));data.update(renderedGuidePages=count,embeddedCompanions=0)
  check.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding="utf8")
  enhance(html)
  alias=BASE/'sources'/f'Poulstar_T1_Session_{n:02d}_Teacher_Guide.html'
  alias.write_bytes(html.read_bytes())
  results.append({'session':n,'pdf':pdf.name,'pages':count,'sha256':hashlib.sha256(pdf.read_bytes()).hexdigest()})
 (BASE/'sources/build_checks/latest_build.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
 return results
if __name__=='__main__':
 sys.stdout.reconfigure(encoding='utf-8')
 parser=argparse.ArgumentParser();parser.add_argument('--sessions',type=int,nargs='+',choices=list(SESSIONS));args=parser.parse_args()
 build_sessions(args.sessions)
