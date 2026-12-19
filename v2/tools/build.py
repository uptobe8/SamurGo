#!/usr/bin/env python3
"""Genera entrada autónoma de forma reproducible a partir de fuentes locales."""
from pathlib import Path
import base64, re, json
ROOT=Path(__file__).resolve().parents[1]
source=(ROOT/'index-fuentes.html').read_text(encoding='utf-8')
source=re.sub(r'<link rel="stylesheet" href="([^"]+)">', lambda m:'<style>\n'+(ROOT/m[1]).read_text()+'\n</style>',source)
source=re.sub(r'<script src="([^"]+)" defer></script>', lambda m:'',source)
for src in ('extras.js','map.js','storage.js','location.js','navigation.js','routing.js','traffic.js','voice-data.js','voice.js','v13-core.js','v13-map.js','v13-traffic.js','home.js'):
    code=(ROOT/'js'/src).read_text(encoding='utf-8').replace('</script','<\\/script')
    if src=='voice-data.js':
        manifest=json.loads((ROOT/'assets/voice/manifest.json').read_text(encoding='utf-8'))
        clips={key:'data:audio/mpeg;base64,'+base64.b64encode((ROOT/value).read_bytes()).decode() for key,value in manifest.items()}
        code='window.SamurVoiceClips='+json.dumps(clips,ensure_ascii=False,separators=(',',':'))+';' 
    source=source.replace('</body>','<script>\n'+code+'\n</script>\n</body>')
source=source.replace('src="assets/cabecera.webp"','src="data:image/webp;base64,'+base64.b64encode((ROOT/'assets/cabecera.webp').read_bytes()).decode()+'"')
(ROOT/'index.html').write_text(source,encoding='utf-8')
print('index.html autónomo generado:',(ROOT/'index.html').stat().st_size,'bytes')
