#!/usr/bin/env python3
"""Gera worker.js (para o Cloudflare) e teste.mjs a partir de worker.src.js + respostas-guia.json."""
import json, os
d = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(d, 'worker.src.js'), encoding='utf-8').read()
faq = json.dumps(json.load(open(os.path.join(d, 'respostas-guia.json'), encoding='utf-8')), ensure_ascii=False, indent=1)
out = src.replace('__FAQ__', faq)
open(os.path.join(d, 'worker.js'), 'w', encoding='utf-8').write(out.replace('\nexport { decidir, T, FAQ };\n', '\n'))
open(os.path.join(d, 'teste.mjs'), 'w', encoding='utf-8').write(out)
print('ok')
