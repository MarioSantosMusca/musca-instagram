# Fonte dos Reels

Os Reels são animações em HTML gravadas quadro a quadro (30 fps) e codificadas em MP4.

- `specs.py` — roteiros dos Reels 02 a 05 (textos e tempos)
- `reel-01.html` — Reel 01 (versão original, autônoma)
- `engine.html` — modelo visual comum (cores, fontes, animações)
- `build.py` → `rec.js` → `encode.sh` — gerar HTML, gravar quadros, montar MP4 com áudio

Exemplo: `python3 specs.py && python3 build.py reel-02-iot-ia-em-30s.json r.html && node rec.js r.html quadros 25 && ./encode.sh quadros 25 saida.mp4 "3.1 7.6 12.1"`
