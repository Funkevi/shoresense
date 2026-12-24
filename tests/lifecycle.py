"""Install, remove, roll back and restore ShoreSense on this computer without touching user data. Close ShoreSense first.

This is not a clean-machine test. The previous version is kept at .local/state/installed-010.
"""
import hashlib, shutil, subprocess, time, uuid, zipfile
from pathlib import Path
VERSION = '0.1.1'
OLD = '0.1.0'
INSTALLED = 'installed'
PREVIOUS = '.local/state/installed-010'
SETUP = 'dist/windows/CoastVisionAI-Setup-x64.exe'
ARCHIVE = 'dist/windows/ShorelineChangeTracker-0.1.1.zip'
EXE = 'CoastVisionAI.exe'
LAUNCH = ['--capture']
QUIET = ['--verify-install']
REFUSE = 12
LONG = True
DATA = ['.local/state/reviews-*.sqlite', 'runs/*/*']
root = Path.cwd().resolve(); assert root == Path('D:/Chatgpt projects') / Path(__file__).resolve().parents[1].name
installed, previous = root / INSTALLED, root / PREVIOUS
setup, archive, images = root / SETUP, root / ARCHIVE, root / 'docs/images'
saved = root / '.local/temp' / uuid.uuid4().hex
if images.exists(): shutil.copytree(images, saved)
def move(a, b):
    # Windows can hold a folder for a few seconds after a program closes.
    for wait in (0, 1, 2, 4, 8, 15):
        time.sleep(wait)
        try: return a.rename(b)
        except PermissionError as error: held = error
    raise held
def digest(p):
    with p.open('rb') as f: return hashlib.file_digest(f, 'sha256').hexdigest()
def user(): return {str(p): digest(p) for pattern in DATA for p in sorted(root.glob(pattern)) if p.is_file()}
def run(path, *args): return subprocess.run([str(path), *args], timeout=170, creationflags=subprocess.CREATE_NO_WINDOW).returncode
def launch(folder, label):
    try: code = run(folder / EXE, *LAUNCH)
    finally:
        for p in saved.iterdir() if saved.exists() else (): shutil.copyfile(p, images / p.name)
    assert code == 0, (label, code)
    now = user(); assert now == data, (label, [k for k in now.keys() | data.keys() if now.get(k) != data.get(k)])
    print('PASS', label, flush=True)
def same(folder):
    with zipfile.ZipFile(archive) as z:
        names = [n for n in z.namelist() if not n.endswith('/')]
        for n in names:
            with z.open(n) as f: assert hashlib.file_digest(f, 'sha256').hexdigest() == digest(folder / n), n
    return len(names)
data = user(); assert data
aside = installed.with_name(installed.name + '-lifecycle')
beside = installed.parent != root
if not beside:
    if previous.exists(): assert not installed.exists(), 'Previous version already kept. Move the current installation first.'
    else: move(installed, previous)
else: assert not installed.exists() and previous.exists()
ok = False
try:
    assert run(setup, *QUIET) == 0
    print('PASS setup installed', VERSION, 'with', same(installed), 'verified files', flush=True)
    assert run(setup, *QUIET) == REFUSE; print('PASS setup refused an occupied folder', flush=True)
    launch(installed, VERSION + ' launched')
    move(installed, aside); assert user() == data
    print('PASS removing the program kept all runs, reviews and settings', flush=True)
    if beside: launch(previous, 'rollback to ' + OLD + ' launched')
    else:
        move(previous, installed)
        try: launch(installed, 'rollback to ' + OLD + ' launched')
        finally: move(installed, previous)
    move(aside, installed); launch(installed, VERSION + ' restored and launched')
    if LONG:
        long = root / '.local/temp' / ('Portable copy with a long folder name ' + 'x' * 42)
        with zipfile.ZipFile(archive) as z:
            longest = max(len(str(long / n)) for n in z.namelist()); z.extractall('\\\\?\\' + str(long))
        try: launch(long, 'portable copy launched from a long path, longest file %d characters' % longest)
        finally: shutil.rmtree('\\\\?\\' + str(long), ignore_errors=True)
    ok = True
finally:
    if not installed.exists() and aside.exists(): move(aside, installed)
    if not beside and not installed.exists() and previous.exists(): move(previous, installed)
    shutil.rmtree(saved, ignore_errors=True)
