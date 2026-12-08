"""Rebuild the review package from bundled raw data. Does not access the network."""
from pathlib import Path
import subprocess,sys
ROOT=Path(__file__).resolve().parents[1]
for name in ['pipeline.py','forecast.py','build_powerbi.py','build_fabric.py']:
    subprocess.run([sys.executable,str(ROOT/'scripts'/name)],check=True)
p=ROOT/'dashboard/dist'
(p/'data.js').write_text('window.CLEARLEDGER='+(p/'data.json').read_text()+';\nwindow.CL_FORECAST='+(p/'forecast.json').read_text()+';\n')
html=(p/'index.html').read_text()
html=html.replace('<link rel="stylesheet" href="style.css">','<style>'+ (p/'style.css').read_text()+'</style>')
html=html.replace('<link rel="icon" href="favicon.svg">','')
for script in ['data.js','metrics.js','app.js']:
    html=html.replace('<script src="'+script+'"></script>','<script>'+ (p/script).read_text().replace('</script>','<\\/script>')+'</script>')
(ROOT/'ClearLedger-Interactive-Demo.html').write_text(html)
print('Ready: open dashboard/dist/index.html in a browser, or run scripts/serve.py.')
