"""Package clean, independent session outputs and Windows launch shortcuts."""
from pathlib import Path
import os,json,hashlib,shutil
from html import escape as e
SOURCE_DIR=Path(__file__).resolve().parent
BASE=SOURCE_DIR.parent
TERM=BASE.parent/'Term_1'
EXCLUDE={'node_modules','.git','dist','data','logs','backups','secrets','tmp','.cache','test-results','playwright-report','__pycache__'}
ALLOW={'.html','.css','.ts','.tsx','.js','.jsx','.mjs','.cjs','.json','.md','.txt','.svg','.png','.jpg','.woff2'}
def adapt_shared_launcher(target):
 """Keep reference projects intact while making packaged launchers portable."""
 text=target.read_text(encoding='utf-8')
 local="'node_modules/vite/bin/vite.js'"
 if local not in text:return
 imports="import {createRequire} from 'node:module';\nimport {dirname,join} from 'node:path';\n"
 executable="join(dirname(createRequire(import.meta.url).resolve('vite/package.json')),'bin/vite.js')"
 target.write_text(imports+text.replace(local,executable),encoding='utf-8')

def main():
 report=[]
 for n in range(1,13):
  src=TERM/f'session_{n}'/f'Expected_End_Output_L{n}';folder=BASE/'companions'/f'session_{n:02d}';dest=folder/'output'
  if dest.exists():raise RuntimeError(f'Output already exists; refusing to overwrite teacher work: {dest}')
  dest.mkdir();files=[]
  for current,dirs,names in os.walk(src):
   dirs[:]=[d for d in dirs if d not in EXCLUDE and not d.startswith('.')]
   for name in names:
    f=Path(current)/name
    if name.startswith('.') and name not in {'.env.example','.gitignore','.dockerignore'}:continue
    if f.suffix not in ALLOW and name not in {'Dockerfile','.env.example','.gitignore','.dockerignore'}:continue
    rel=f.relative_to(src);target=dest/rel;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(f,target)
    if rel.as_posix()=='scripts/start.mjs':adapt_shared_launcher(target)
    if rel.as_posix()=='ai.mjs':target.write_text(target.read_text(encoding='utf8').replace(',temperature:0.2',''),encoding='utf8')
    if rel.as_posix()=='scripts/configure-ai.mjs':shutil.copy2(SOURCE_DIR/'configure_sample_ai.mjs',target)
    files.append({'file':str(rel).replace('\\','/'),'sha256':hashlib.sha256(target.read_bytes()).hexdigest()})
  cmd='@echo off\r\nsetlocal\r\n'
  if n<=4:cmd+='start "" "%~dp0output\\index.html"\r\n'
  else:cmd+='where node >nul 2>nul\r\nif errorlevel 1 (\r\n echo Install Node.js 24 or newer, then reopen this file.\r\n pause\r\n exit /b 1\r\n)\r\nnode "%~dp0..\\..\\sources\\launch_sample.mjs" '+str(n)+'\r\nif errorlevel 1 pause\r\n'
  (folder/'START_SESSION.cmd').write_bytes(cmd.encode('ascii'))
  if n>=8:
   for name,flag in [('START_AI.cmd','--configure-ai'),('START_OFFLINE.cmd','--offline')]:
    (folder/name).write_bytes(('@echo off\r\nsetlocal\r\nnode "%~dp0..\\..\\sources\\launch_sample.mjs" '+str(n)+' '+flag+'\r\nif errorlevel 1 pause\r\n').encode('ascii'))
  from refresh_teacher_docs import render_start
  (folder/'OUTPUT_START.html').write_text(render_start(n),encoding='utf8')
  report.append({'session':n,'source':str(src),'files':files,'webPort':None if n<=4 else 5300+n,'apiPort':None if n<=5 else 6300+n})
 (BASE/'companions/output_manifest.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
 print('Packaged 12 independent session outputs and launch pages.')
if __name__=='__main__':main()
