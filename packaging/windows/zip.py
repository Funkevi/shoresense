"""Create a portable ZIP with forward slashes. Works the same under PowerShell 5.1 and 7."""
import sys, zipfile
from pathlib import Path
folder, target = map(Path, sys.argv[1:])
partial = target.with_suffix('.partial')
partial.unlink(missing_ok=True)
with zipfile.ZipFile(partial, 'w', zipfile.ZIP_DEFLATED, compresslevel=1) as archive:
    for path in sorted(folder.rglob('*')):
        if path.is_file() and '__pycache__' not in path.parts:
            archive.write(path, path.relative_to(folder).as_posix())
partial.rename(target)
print('PASS', target.name, target.stat().st_size, 'bytes')
