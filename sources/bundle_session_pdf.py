"""Make companion navigation independent of external-file PDF reader support."""
from pathlib import Path
import json,hashlib
from pypdf import PdfReader,PdfWriter
from pypdf.generic import NameObject,ArrayObject
BASE=Path(__file__).resolve().parent.parent

def strip_page_number(text):
    import re
    return re.sub(r'\n?PDF \d+ / \d+\s*$', '', text).rstrip()

def number_pages(writer):
    from io import BytesIO
    from reportlab.pdfgen.canvas import Canvas
    total=len(writer.pages)
    for i,page in enumerate(writer.pages,1):
        stream=BytesIO();c=Canvas(stream,pagesize=(float(page.mediabox.width),float(page.mediabox.height)))
        c.setFillColorRGB(0.28,0.39,0.55);c.setFont('Helvetica',7)
        c.drawCentredString(float(page.mediabox.width)/2,13,f'PDF {i} / {total}');c.save();stream.seek(0)
        page.merge_page(PdfReader(stream).pages[0])


def bundle(pdf,n):
    pdf=Path(pdf);check=BASE/'sources/build_checks'/f'{pdf.stem}.json'
    receipt=json.loads(check.read_text(encoding='utf-8'))
    assert not receipt.get('embeddedCompanions'), 'Already bundled; rebuild original first'
    reader=PdfReader(pdf);w=PdfWriter();w.clone_document_from_reader(reader)
    original_count=len(w.pages)
    c=json.loads((BASE/'companions/manifest.json').read_text(encoding='utf-8'))[n-1]
    offsets={pdf.resolve():0};ranges=[]
    for key,label in [('teacher','Teacher reference'),('summary','Summary'),('exercises','Exercises')]:
        p=(BASE/'companions'/c[key]).resolve();offset=len(w.pages);r=PdfReader(p)
        offsets[p]=offset;ranges.append((offset,offset+len(r.pages),p))
        w.append(r,outline_item=label)
    def local_destination(annot,page_number):
        annot.pop(NameObject('/A'),None)
        annot[NameObject('/Dest')]=ArrayObject([w.pages[page_number].indirect_reference,NameObject('/Fit')])
    converted=[]
    for i,page in enumerate(w.pages):
        origin=pdf.resolve() if i<original_count else next(p for start,end,p in ranges if start<=i<end)
        for ref in page.get('/Annots',[]):
            annot=ref.get_object();a=annot.get('/A')
            if not a:continue
            kind=a.get('/S');target=None;target_page=0
            if kind=='/URI':
                uri=str(a.get('/URI',''))
                if not uri.startswith(('http:','https:','mailto:')):target=(origin.parent/uri).resolve()
            elif kind=='/GoToR':
                target=(origin.parent/str(a.get('/F',''))).resolve();d=a.get('/D')
                if isinstance(d,list) and isinstance(d[0],int):target_page=int(d[0])
                else:raise ValueError('Unsupported external destination')
            if target in offsets:
                dest=offsets[target]+target_page
                if target==pdf.resolve():
                    dest=next(t['page']-1 for t in receipt['navigation']['targets'] if t['id']==f's{n:02d}-handoff')
                local_destination(annot,dest);converted.append({'fromPage':i+1,'toPage':dest+1,'target':target.name})
            elif target is not None:raise ValueError(f'Unbundled local link: {origin}: {target}')
    assert sum(x['fromPage']<=original_count for x in converted)==3
    number_pages(w)
    temp=pdf.with_suffix('.bundled.pdf')
    with temp.open('wb') as f:w.write(f)
    temp.replace(pdf)
    new=PdfReader(pdf);ids={p.indirect_reference.idnum:i for i,p in enumerate(new.pages)}
    for p in new.pages:
        for ref in p.get('/Annots',[]):
            a=ref.get_object();action=a.get('/A');d=a.get('/Dest')
            assert not(action and action.get('/S')=='/GoToR')
            if action and action.get('/S')=='/URI':assert str(action['/URI']).startswith(('https:','http:','mailto:'))
            if isinstance(d,list):assert d[0].idnum in ids
    # Ensure original content and ordering have not changed.
    for i,p in enumerate(reader.pages):assert p.extract_text().rstrip()==strip_page_number(new.pages[i].extract_text())
    receipt.update(renderedGuidePages=original_count,pages=len(new.pages),embeddedCompanions=3,portableCompanionLinks=0,embeddedCompanionNavigation=converted,continuousPageNumbers=True)
    from pdf_navigation import audit_pdf_navigation
    receipt.update(audit_pdf_navigation(pdf,receipt['navigation']))
    check.write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
    return len(new.pages)

if __name__=='__main__':
    from session_content import SESSIONS
    for n,s in SESSIONS.items():
        p=BASE/f'Poulstar_T1_Session_{n:02d}_{s["tag"]}_Teacher_Guide.pdf'
        print(n,bundle(p,n))
