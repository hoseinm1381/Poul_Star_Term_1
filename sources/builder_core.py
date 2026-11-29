"""Path-independent, fail-fast PDF generation for teacher guides."""
from pathlib import Path
import os,subprocess,json,shutil
SOURCE_DIR=Path(__file__).resolve().parent
source_dir=str(SOURCE_DIR)
output_dir=str(SOURCE_DIR.parent)
def render_html_to_pdf(html_path,pdf_path):
 html=Path(html_path).resolve();pdf=Path(pdf_path).resolve()
 node=os.environ.get('POULSTAR_NODE_PATH') or shutil.which('node')
 if not node:raise RuntimeError('Node.js is required to run the PDF renderer.')
 check=SOURCE_DIR/'build_checks'/f'{pdf.stem}.json'
 result=subprocess.run([node,str(SOURCE_DIR/'render_pdf.cjs'),str(html),str(pdf),str(check)],capture_output=True,text=True,encoding='utf-8',timeout=120)
 if result.returncode:raise RuntimeError(f'PDF build failed: {pdf.name}\n{result.stdout}\n{result.stderr}')
 if not pdf.exists() or pdf.stat().st_size<10000:raise RuntimeError(f'Fresh PDF output missing: {pdf}')
 data=json.loads(check.read_text(encoding='utf-8'))
 from pypdf import PdfReader, PdfWriter
 from pypdf.generic import NameObject, TextStringObject
 from urllib.parse import urlparse, unquote
 reader=PdfReader(pdf);writer=PdfWriter();writer.clone_document_from_reader(reader)
 from pypdf.generic import Fit
 for target in data['navigation']['targets']:
  if target['kind']!='section':continue
  dest=reader.named_destinations.get(target['id']) or reader.named_destinations.get('/'+target['id'])
  writer.add_outline_item(target['title'],target['page']-1,fit=Fit.fit_horizontally(top=dest.top if dest else None))
 links=0
 for p in writer.pages:
  for ref in p.get('/Annots',[]):
   action=ref.get_object().get('/A')
   if not action or action.get('/S')!='/URI':continue
   uri=str(action.get('/URI',''))
   if not uri.startswith('file:'):continue
   parsed=unquote(urlparse(uri).path)
   if len(parsed)>2 and parsed[0]=='/' and parsed[2]==':':parsed=parsed[1:]
   target=Path(parsed).resolve()
   try:relative=target.relative_to(pdf.parent)
   except ValueError:raise RuntimeError(f'Unexpected nonportable local PDF link: {uri}')
   if not target.is_file():raise RuntimeError(f'Missing companion PDF: {target}')
   action[NameObject('/URI')]=TextStringObject(relative.as_posix());links+=1
 linked=pdf.with_suffix('.linked.pdf')
 with linked.open('wb') as stream:writer.write(stream)
 linked.replace(pdf)
 actual=len(PdfReader(pdf).pages)
 if actual!=data['pages']:raise RuntimeError(f'Printed page count {actual} differs from measured layout {data["pages"]}: {pdf.name}')
 data['portableCompanionLinks']=links
 from pdf_navigation import audit_pdf_navigation
 data.update(audit_pdf_navigation(pdf,data['navigation']))
 check.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
 print(f'SUCCESS: {pdf.name} -> {actual} pages; no overflow; {links} portable links; {data["internalPdfLinks"]} internal links; {data["contextRoundTrips"]} round trips.',flush=True)
 return actual
