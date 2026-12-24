"""Interface matrix for the saved ShoreSense page in an isolated browser profile."""
import json, os, shutil, subprocess, sys, uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def run_matrix(url, ready, steps, **extra):
    profile = ROOT / '.local/temp' / ('m' + uuid.uuid4().hex[:8])
    profile.mkdir(parents=True)
    config = profile / 'config.json'
    env = os.environ.copy()
    # Chrome refuses remote debugging unless the user folder contains AppData/Local.
    folders = dict(USERPROFILE='u', LOCALAPPDATA='u/AppData/Local', APPDATA='u/AppData/Roaming', TEMP='t', TMP='t')
    for key, name in folders.items():
        (profile / name).mkdir(parents=True, exist_ok=True)
        env[key] = str(profile / name)
    config.write_text(json.dumps(dict(url=url, ready=ready, steps=steps, profile=str(profile / 'c'), **extra)), encoding='utf8')
    try:
        return subprocess.run([r'D:\nodejs\node.exe', str(Path(__file__).with_name('matrix.mjs')), str(config)], cwd=ROOT, env=env, timeout=150).returncode
    finally:
        shutil.rmtree(profile, ignore_errors=True)

from coast import safe

steps = [
    dict(do="el('lines').focus()", keys=['ArrowDown'], expect="el('lineName').textContent===el('lines').value&&el('lines').selectedIndex===1", label='arrow keys change the survey line'),
    dict(do="[...document.querySelectorAll('summary')].at(-1).focus()", keys=['Enter'], expect="[...document.querySelectorAll('details')].at(-1).open", label='Enter opens Help'),
    dict(keys=['Escape'], expect="!document.querySelector('details[open]')", label='Escape closes Help'),
    dict(do="el('toggle').focus()", keys=['Space'], expect="el('toggle').textContent==='Show overlay'", label='Space hides the overlay'),
    dict(do="el('theme').value='Dark';el('theme').dispatchEvent(new Event('change'))", expect="root.dataset.dark==='true'&&el('lines').selectedIndex===1&&el('toggle').textContent==='Show overlay'", label='theme change keeps line and overlay'),
]
run = safe('installed/run.txt').read_text().strip()
# The desktop shows the run inside the current page, so the check uses the same page beside copies of the linked files.
from page import compose
view = safe('.local/temp/' + uuid.uuid4().hex)
view.mkdir()
try:
    for name in ('scene.png', 'profiles.csv', 'manifest.json', 'credits.txt'): shutil.copyfile(safe('runs/' + run + '/' + name), view / name)
    (view / 'index.html').write_text(compose(safe('runs/' + run)), encoding='utf8')
    code = run_matrix((view / 'index.html').as_uri(), "document.getElementById('values')?.rows.length===240", steps)
finally: shutil.rmtree(view)
sys.exit(code)
