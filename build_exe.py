"""Build a portable Windows directory with an EXE entry point."""
from pathlib import Path
import os
import hashlib
import time
import subprocess
import shutil
import sys

ROOT=Path(__file__).resolve().parent
env=os.environ.copy()
env['PYINSTALLER_CONFIG_DIR']=str(ROOT/'build/pyinstaller-cache')
env['PYTHONDONTWRITEBYTECODE']='1'
# Avoid unrelated PATH tools supplying incompatible Qt/ICU DLLs.
env['PATH']=os.pathsep.join([str(Path(os.environ['SystemRoot'])/'System32'),os.environ['SystemRoot'],str(Path(sys.executable).parent),str(Path(sys.executable).parent/'Lib/site-packages/PySide6')])
command=[sys.executable,'-B','-m','PyInstaller','--noconfirm','--clean','--onedir','--console',
         '--name','M3EffectsLab','--distpath',str(ROOT/'build/package'),'--workpath',str(ROOT/'build/pyinstaller'),
         '--specpath',str(ROOT/'build'),'--paths',str(ROOT),
         '--collect-data','PySide6','--hidden-import','PySide6.QtWebEngineCore',
         '--hidden-import','PySide6.QtWebEngineWidgets','--hidden-import','PIL.DdsImagePlugin',
         '--hidden-import','PIL.TgaImagePlugin']
for file in ('web/bundle.js', 'web/index.html', 'web/style.css', 'schemas/structures.xml',
             'schemas/semantics.json', 'schemas/layouts.json'):
    command += ['--add-data',str(ROOT/file)+os.pathsep+str(Path(file).parent)]
command += [str(ROOT/'launcher.py')]
subprocess.run(command,cwd=ROOT,env=env,check=True)
package=ROOT/'dist/M3EffectsLab'
# PyInstaller replaces its destination. Stage separately to preserve authored output.
def publish_file(source, destination):
    source, destination = Path(source), Path(destination)
    # A running viewer locks DLLs even when they are byte-for-byte unchanged.
    if destination.is_file() and source.stat().st_size == destination.stat().st_size:
        if hashlib.sha256(source.read_bytes()).digest() == hashlib.sha256(destination.read_bytes()).digest():
            return str(destination)
    try:
        return shutil.copy2(source, destination)
    except PermissionError:
        if destination == package/'M3EffectsLab.exe':
            backup = destination.with_name('M3EffectsLab.previous-' + str(time.time_ns()) + '.exe')
            destination.rename(backup)
            try:
                return shutil.copy2(source, destination)
            except Exception:
                if not destination.exists(): backup.rename(destination)
                raise
        raise
shutil.copytree(ROOT/'build/package/M3EffectsLab',package,dirs_exist_ok=True,copy_function=publish_file)
for name in ['README.md','THIRD_PARTY.md','LICENSE']:
    shutil.copy2(ROOT/name,package/name)
for name in ['licenses','docs']:
    if (ROOT/name).exists():shutil.copytree(ROOT/name,package/name,dirs_exist_ok=True)
library = package/'reference-library'
library.mkdir(exist_ok=True)
for name in ('INDEX.md','catalog.json'):
    shutil.copy2(ROOT/'reference-library'/name,library/name)
print(package/'M3EffectsLab.exe')
