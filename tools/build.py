#!/usr/bin/env python3
"""Genera entrada autónoma de forma reproducible a partir de fuentes locales."""
from pathlib import Path
import base64, re
ROOT=Path(__file__).resolve().parents[1]
source=(ROOT/'index-fuentes.html').read_text(encoding='utf-8')
source=re.sub(r'<link rel="stylesheet" href="([^"]+)">', lambda m:'<style>\n'+(ROOT/m[1]).read_text()+'\n</style>',source)
source=re.sub(r'<script src="([^"]+)" defer></script>', lambda m:'',source)
for src in ('map.js','storage.js','location.js','navigation.js','routing.js','traffic.js','home.js'):
    code=(ROOT/'js'/src).read_text(encoding='utf-8').replace('</script','<\\/script')
    source=source.replace('</body>','<script>\n'+code+'\n</script>\n</body>')
source=source.replace('src="assets/cabecera.webp"','src="data:image/webp;base64,'+base64.b64encode((ROOT/'assets/cabecera.webp').read_bytes()).decode()+'"')
(ROOT/'index.html').write_text(source,encoding='utf-8')
print('index.html autónomo generado:',(ROOT/'index.html').stat().st_size,'bytes')
