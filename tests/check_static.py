#!/usr/bin/env python3
"""Check source preservation and deployable local asset/anchor paths."""
from pathlib import Path
from html.parser import HTMLParser
import hashlib
import json
import re
import zipfile

ROOT=Path(__file__).resolve().parents[1]


class Page(HTMLParser):
    def __init__(self):
        super().__init__(); self.ids=[]; self.refs=[]

    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a:self.ids.append(a['id'])
        for key in ['src','href']:
            if key in a:self.refs.append(a[key])


def main():
    page=Page();page.feed((ROOT/'docs/index.html').read_text())
    assert len(page.ids)==len(set(page.ids)), 'Duplicate element ID'
    local=[]
    for ref in page.refs:
        if ref.startswith('https://'):continue
        if ref.startswith('#'):
            assert ref[1:] in page.ids,ref
        else:
            assert not ref.startswith('/'),f'Absolute deployment path: {ref}'
            assert (ROOT/'docs'/ref).is_file(),f'Missing asset: {ref}'
            local.append(ref)
    for path in (ROOT/'docs/assets/js').glob('*.js'):
        for ref in re.findall(r'from [\'"]([^\'"]+)[\'"]',path.read_text()):
            assert ref.startswith('.'),f'External JS dependency: {ref}'
            assert (path.parent/ref).is_file(),ref
    assert (ROOT/'docs/.nojekyll').is_file()
    assert not list((ROOT/'docs').rglob('*.ipynb'))
    assert not list((ROOT/'docs').rglob('*.zip'))
    checked=0
    with zipfile.ZipFile(ROOT/'Dashboard_Part2_submission(3).zip') as archive:
        for name in archive.namelist():
            if name.endswith('/'):continue
            assert hashlib.sha256(archive.read(name)).digest()==hashlib.sha256((ROOT/name).read_bytes()).digest(),name
            checked+=1
    report={'sourceFilesUnchanged':checked,'uniqueElementIDs':len(page.ids),'localAssets':local,
            'relativeImports':True,'anchorsValid':True,'rawArchivesOrNotebooksInDocs':False,
            'deployableBytes':sum(p.stat().st_size for p in (ROOT/'docs').rglob('*') if p.is_file())}
    (ROOT/'artifacts/static-validation.json').write_text(json.dumps(report,indent=2)+'\n')
    print(f'PASS: {checked} original files unchanged; static assets, imports and anchors valid.')


if __name__=='__main__':main()
