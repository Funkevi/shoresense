"""Read-only audit of the project preview and documentation."""
from coast import safe, digest
import hashlib, re, zipfile
from pathlib import Path
run = safe('installed/run.txt').read_text().strip()
assert re.fullmatch('[a-f0-9]{12}',run)
dist='dist/windows/'
sums=safe(dist+'SHA256SUMS.txt').read_text().splitlines()
assert len(sums)==3
for row in sums:
    expected,name=row.split()
    path=safe(dist+('CoastVisionAI/' if name=='CoastVisionAI.exe' else '')+name)
    with path.open('rb') as f:
        assert hashlib.file_digest(f,'sha256').hexdigest()==expected.lower(),name
assert digest(safe('installed/CoastVisionAI.exe'))==digest(safe(dist+'CoastVisionAI/CoastVisionAI.exe'))
with zipfile.ZipFile(safe(dist+'ShorelineChangeTracker-0.1.1.zip')) as archive:
    assert archive.read('run.txt').decode().strip()==run
    for file in ('desktop.py', 'review.py', 'scheme.py', 'page.py'):
        packaged = archive.read('runtime/' + file)
        assert packaged == safe('installed/runtime/' + file).read_bytes()
        assert packaged == safe('dist/windows/CoastVisionAI/runtime/' + file).read_bytes()
        assert packaged == safe('src/' + file).read_bytes()
    assert archive.read('web/index.html') == safe('web/index.html').read_bytes() == safe('installed/web/index.html').read_bytes()
    assert len({s.casefold() for s in archive.namelist()})==len(archive.namelist())
    assert not any(s.lower().endswith(('.nc','.tif','.csv','.gpkg','.sqlite')) for s in archive.namelist())
    assert archive.testzip() is None
    print('ZIP CRC and unique entries',len(archive.namelist()))
for file in [Path('README.md'),Path('STATUS.md'),Path('ORIGIN.md'),*Path('docs').glob('*.md')]:
    content=file.read_text(encoding='utf-8-sig')
    for link in re.findall(r'\]\(([^)]+)\)',content):
        if link.startswith('https://'):continue
        target,_,anchor=link.partition('#')
        page=file.parent/target if target else file
        assert page.resolve().is_relative_to(Path.cwd()) and page.exists(),link
        if anchor:
            ids=[re.sub('[^a-z0-9 -]','',line.strip('# ').lower()).replace(' ','-') for line in page.read_text(encoding='utf-8-sig').splitlines() if line.startswith('#')]
            assert anchor in ids,link
    if file.name=='README.md':assert 'runs/'+run+'/index.html' in content
print('PASS local links, anchors, Windows checksums and installed run',run)
