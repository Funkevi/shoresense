"""Show a verified run in the current interface. The files in the run folder never change."""
from pathlib import Path

def compose(folder):
    template = (Path(__file__).resolve().parents[1] / 'web/index.html').read_text(encoding='utf8')
    evidence = (folder / 'evidence.json').read_text(encoding='utf8')
    assert template.count('DATA_HERE') == 1
    return template.replace('DATA_HERE', evidence.replace('<', '\\u003c'))
