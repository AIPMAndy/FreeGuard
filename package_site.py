"""Create the portable public site without build or adapter code."""
from pathlib import Path
import json
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

root = Path(__file__).resolve().parent
assets = ['en.md','sitemap.xml','llms.txt','app.webmanifest','guard-192.png','guard-512.png','feed.xml','style.css','page.js',
          'guide.md','news.md','news.json','guides.json','capability.json']
for key in ['index','en','news','print', *json.loads((root/'guides.json').read_text())]:
    assets.append(key+'.html')
with ZipFile(root/'FreeGuard.zip','w') as out:
    for name in ['LICENSE'] + assets:
        out.writestr(ZipInfo(name), (root/name).read_bytes(), compress_type=ZIP_DEFLATED)
