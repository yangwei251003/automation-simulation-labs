from pathlib import Path
import shutil
root=Path(__file__).resolve().parents[1]
out=root/'_site'
out.mkdir(exist_ok=True)
for folder in ['simulation','AT89C51_电路复刻']:
 for p in (root/folder).rglob('*'):
  if p.is_file() and p.suffix.lower() in {'.html','.png','.svg','.json','.csv','.md','.c'}:
   q=out/p.relative_to(root);q.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,q)
(out/'index.html').write_text('<!doctype html><meta charset="utf-8"><meta http-equiv="refresh" content="0;url=simulation/report/"><a href="simulation/report/">打开软件采样回放</a>',encoding='utf8')
