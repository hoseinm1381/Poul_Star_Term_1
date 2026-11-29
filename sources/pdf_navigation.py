"""Validate native PDF GoTo links against measured HTML target pages."""
from pypdf import PdfReader


def audit_pdf_navigation(path, layout):
    reader = PdfReader(path)
    # Chromium stores anchors in the legacy /Dests dictionary as PDF Names
    # (/s11-index), whereas HTML fragments omit the leading slash.
    names = {str(k).lstrip('/'): v for k, v in reader.named_destinations.items()}
    page_ids = {p.indirect_reference.idnum: i+1 for i, p in enumerate(reader.pages)}
    expected = {x['id']: x['page'] for x in layout['targets']}
    required = {x['target'] for x in layout['links']}
    assert required <= names.keys(), f'Missing PDF named destinations: {required-names.keys()}'
    for target in required:
        actual = reader.get_destination_page_number(names[target])+1
        assert actual == expected[target], (target, actual, expected[target])
        top = names[target].top
        assert top is not None and 0 <= float(top) <= float(reader.pages[actual-1].mediabox.height), (target, top)

    destinations = []
    for p in reader.pages:
        for ref in p.get('/Annots', []):
            annot = ref.get_object()
            action = annot.get('/A')
            dest = annot.get('/Dest')
            if action and action.get('/S') == '/GoTo':
                dest = action.get('/D')
            if dest is None:
                continue
            if isinstance(dest, str):
                dest = str(dest).lstrip('/')
                assert dest in names, f'Unknown named GoTo target: {dest}'
                actual = reader.get_destination_page_number(names[dest])+1
                destinations.append(str(dest))
            else:
                assert getattr(dest[0], 'idnum', None) in page_ids, 'Link to a missing PDF page'
                actual = page_ids[dest[0].idnum]
            assert 1 <= actual <= len(reader.pages)
    # Chromium can emit more than one annotation for a label that wraps.
    assert len(destinations) >= len(layout['links']), (len(destinations), len(layout['links']))
    assert required <= set(destinations), 'A measured HTML link did not survive PDF serialization'
    assert len(reader.outline) >= len([x for x in layout['targets'] if x['kind']=='section'])
    return {'internalPdfLinks': len(destinations), 'pdfNamedDestinations': len(names),
            'contextRoundTrips': layout['roundTrips'], 'nativePdfNavigation': True}
