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

## Acessos (preferência do usuário, 08/12/2026)
- Sempre que entrar uma ferramenta nova, pedir logo no início um token de GESTÃO (acesso completo) pelo
  formulário seguro (request_credential), para o Claude diagnosticar e corrigir sozinho, sem o usuário navegar
  em telas. Nunca pedir token pelo chat. O formulário às vezes aparece antes de o usuário ter o token: nesse caso
  ele escreve "pode abrir o formulário".
- Meta: token do usuário do sistema "musca-publicador" (graph.facebook.com). Cloudflare: token "Claude"
  (api.cloudflare.com), conta Contato@musca.io's Account.

## WhatsApp (robô de atendimento)
- Código em `whatsapp/` (Cloudflare Worker "musca-whatsapp", https://musca-whatsapp.musca.workers.dev).
  `python3 whatsapp/build.py` gera worker.js; deploy pela API do Cloudflare (keep_bindings secret_text).
- KV "CONVERSAS" (id 7c234e6654354ae4907586ed14001499): estado:<wa_id>, log:<data>:<id>, diag, ultimo_webhook.
- Número de teste +1 555 630-6312 (phone id 1470113422859462, WABA 1855266562286961).
- BOT_ATIVO="nao" até confirmar o recebimento das mensagens; textos aprovados em 08/12/2026.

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
- Case de gás: publicar SEMPRE como "caso de uma multinacional". Nunca citar o nome do cliente,
  o setor ou a cidade. O valor de ~R$ 1 milhão/ano é projeção e deve ser dito assim.
- Reels SEMPRE com música de fundo original (fonte-reels/trilhas, compostas por compor.py; nunca música de terceiros).
  O encode.sh já mistura a trilha e normaliza em -16 LUFS.
- Cada peça termina com uma palavra-chave para comentar (MUSCA, ÁGUA, GÁS, REMOTO, LEVI...).

## Leads
- Contato comercial: contato@musca.io · WhatsApp +55 11 93205-3340.
- CRM: planilha Google "CRM Musca" no Drive de contato@musca.io (via conector Google Drive).
  Área interna com base de conhecimento (preços, case) no artifact privado
  https://claude.ai/artifact/VrCA5o5Vu3fn6FJgso1ciG (coleção `base`, documento `conhecimento`).
- Respostas automáticas (opção A, escolhida pelo usuário em 30/11/2026 após ver os textos): só comentários
  com palavra-chave recebem resposta automática (pública + direct), com os textos fixos do `responder.py`.
  Conversas do direct NÃO são respondidas automaticamente: a tarefa só avisa o usuário com um resumo e uma
  sugestão de resposta. Nunca citar preços, prazos ou condições. Nunca gravar dados de leads aqui (repo público).

## Pendências (em 30/11/2026)
- Publicações agendadas (tarefas "Instagram Musca · feed" seg/qua/sex e "· Reels" qui, às 7h57 Brasília).
- Escrever o roteiro de respostas automáticas (comentários e direct) para aprovação.
