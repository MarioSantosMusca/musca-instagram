# Instagram @musca.io — instruções para o Claude

Responda sempre em português do Brasil, de forma didática: um passo de cada vez, com o caminho exato dos menus.

## O que existe
- `fila.json` — fila de publicação (posts de feed, carrosséis e Reels) com legendas e status
  (`pendente` / `publicado` / `erro`). Só entra na fila conteúdo aprovado pelo usuário.
- `publicar.py` — publica o próximo item pendente pela API do Instagram (Graph API v23.0):
  `python3 publicar.py --tipo feed`, `--tipo reel`, `--checar` (não publica), `--descobrir`.
  Rodar com `IG_TOKEN=proxy-injected`: o token real está salvo como segredo de rede do ambiente
  "musca-instagram" (host graph.facebook.com) e é injetado pelo proxy. Nunca grave tokens no repositório.
- `posts/` — imagens JPEG 1080×1350; `reels/` — vídeos MP4 1080×1920; `fonte-reels/` — motor de animação
  dos Reels (HTML + Playwright + ffmpeg) e roteiros em JSON.
- Este repositório é PÚBLICO: nada de preços, dados de leads ou resultados de clientes sem autorização.

## Padrão visual
Fundos navy #0B1024 (grade de pontos lima) e creme #F3F0E8 alternados; destaque lima #A9E034 no navy e
azul #2E46D8 no creme; Space Grotesk (títulos), Inter (texto), JetBrains Mono (rótulos em caixa alta);
logo "musca" com dois pontos (lima + branco/navy) — o da apresentação 2026. Uma palavra de destaque por título.
Canvas de design com todas as peças: https://claude.ai/artifact/1Khjqi5hXdYq3DyBDT3ARb

## Regras de conteúdo
- Públicos: indústrias variadas (alternar setores; incluir sempre os de alto consumo de gás e água:
  alimentos, hospitais, hotéis, lavanderias, cerâmica/vidro/metal, têxtil), empresas de manutenção de
  elevadores, condomínios.
- Serviços em operação: Monitorar, Remote Ops, Levi (técnico virtual), medição de gás/água/energia.
  Preditivo: "em breve". O usuário optou por manter as peças atuais que citam preditiva.
- Nunca inventar números de economia. Exemplos ilustrativos devem dizer isso na peça e na legenda.
- Case de gás (fábrica de louças sanitárias na PB): aguardando autorização do cliente — não publicar
  nem citar o nome do cliente até o usuário confirmar.
- Cada peça termina com uma palavra-chave para comentar (MUSCA, ÁGUA, GÁS, REMOTO, LEVI...).

## Leads
- Contato comercial: contato@musca.io · WhatsApp +55 11 93205-3340.
- CRM: planilha Google "CRM Musca" no Drive de contato@musca.io (via conector Google Drive).
  Área interna com base de conhecimento (preços, case) no artifact privado
  https://claude.ai/artifact/VrCA5o5Vu3fn6FJgso1ciG (coleção `base`, documento `conhecimento`).
- Respostas automáticas a leads: ainda NÃO aprovadas. Nunca citar preços; encaminhar ao comercial.

## Pendências (em 30/11/2026)
- Confirmar horário das publicações (sugestão: 8h Brasília; feed seg/qua/sex, Reels qui) e então criar
  as tarefas agendadas.
- Escrever o roteiro de respostas automáticas (comentários e direct) para aprovação.
- Autorização do cliente para publicar o case de gás.
