// Robô de atendimento do WhatsApp da Musca (Cloudflare Worker "musca-whatsapp").
// Responde na hora com textos fixos aprovados: menu, triagem de suporte (CNPJ, instalação, SN),
// perguntas frequentes do Guia de Respostas e encaminhamento para uma pessoa.
// Nunca envia preços, condições comerciais nem orienta comandos de segurança (resgate, atuadores).
//
// Segredos do Worker (nunca no repositório): WHATSAPP_TOKEN, VERIFY_TOKEN.
// KV "CONVERSAS": estado de cada contato (24 h) e registro das mensagens (30 dias) para o resumo do Claude.
// Este arquivo é gerado em worker.js por build.py (que insere as respostas do Guia).

const GRAPH = 'https://graph.facebook.com/v23.0';
const HORAS_PESSOA = 12; // depois de passar para uma pessoa, o robô fica quieto com esse contato

const FAQ = __FAQ__;

const T = {
  menu:
    'Olá! 👋 Aqui é a *Musca*, monitoramento inteligente de equipamentos com IoT e IA.\n\n' +
    'Para agilizar, responda com o número:\n' +
    '*1* · Já sou cliente (suporte)\n' +
    '*2* · Quero conhecer a Musca\n' +
    '*3* · Quero ser parceiro\n' +
    '*4* · Falar com uma pessoa',
  suporte:
    'Certo! Para abrir o seu chamado, me envie *numa única mensagem*:\n' +
    '• CNPJ da empresa\n' +
    '• Nome da instalação (prédio, planta ou unidade)\n' +
    '• SN do dispositivo (é o número que aparece no app.musca.io ao tocar no dispositivo)\n' +
    '• O que está acontecendo',
  conhecer:
    FAQ.c.comofunciona + '\n\n' +
    'Para eu te direcionar a um especialista, me conta numa mensagem:\n' +
    '1) Empresa e cargo\n2) Cidade\n3) O que você quer acompanhar (ex.: elevadores, gás, água, energia, máquinas)',
  parceiro:
    FAQ.c.parceiro + '\n\n' +
    'Para eu te direcionar, me conta numa mensagem:\n1) Empresa e cidade\n2) Quantos elevadores vocês atendem hoje',
  pessoa: 'Combinado! Vou chamar uma pessoa do nosso time, que vai continuar o atendimento por aqui. 🙂',
  recebido_suporte:
    'Recebido ✅ Seu chamado foi registrado e a nossa equipe técnica vai continuar o atendimento por aqui.',
  recebido_lead:
    'Obrigado! ✅ Um especialista da Musca vai falar com você por aqui. Se quiser, já podemos agendar uma demonstração de 20 minutos.',
  urgente:
    '🚨 Entendi que é urgente.\n' +
    'Se houver pessoa presa ou qualquer risco à segurança, siga o procedimento de emergência do local e, se preciso, ligue para o Corpo de Bombeiros (193).\n\n' +
    'Para a nossa equipe técnica agir agora, me envie: CNPJ, nome da instalação e SN do dispositivo. Uma pessoa do nosso time vai assumir este atendimento.',
  mais: '\n\nPosso ajudar em algo mais? Digite *MENU* para ver as opções.',
  nao_entendi:
    'Não consegui entender por aqui, então vou chamar uma pessoa do nosso time para te responder. 🙂\n' +
    'Se preferir, digite *MENU* para ver as opções.',
};

// Palavras (sem acento, minúsculas) -> resposta do Guia. A ordem importa: a primeira que casar vence.
const REGRAS = [
  [/(vermelh|offline|off-line|desconect|sem sinal)/, 't', 'offline'],
  [/(codigo de verificacao|codigo nao chegou|nao chegou o codigo|\bsms\b)/, 't', 'codigo'],
  [/(link|email de cadastro|e-mail de cadastro|expirou)/, 't', 'link'],
  [/(atuador|comandos? remoto|nao aparece(m)? os comandos)/, 't', 'atuadores'],
  [/(nova instalacao|cadastrar (uma )?instalacao)/, 't', 'instalacaonova'],
  [/(criar (um )?usuario|novo usuario|cadastrar (um )?usuario)/, 't', 'usuario'],
  [/(receber alerta|configurar alerta|notificac)/, 't', 'alertas'],
  [/relatori/, 't', 'relatorios'],
  [/(mudou de endereco|transferir)/, 't', 'transferir'],
  [/(regra|anomalia)/, 't', 'regra'],
  [/idioma/, 't', 'idioma'],
  [/(no celular|tablet|tem app|aplicativo)/, 't', 'celular'],
  [/(ferramenta|material para instal|instalar o modulo)/, 't', 'ferramentas'],
  [/(\bapi\b|swagger)/, 't', 'api'],
  [/(preco|quanto custa|valor|orcamento|mensalidade|cotacao|proposta)/, 'c', 'preco'],
  [/(prazo|quanto tempo demora|quando fica pronto)/, 'c', 'prazo'],
  [/(contrato|fidelidade)/, 'c', 'contrato'],
  [/(integra|erp|scada|cmms|rs-?485)/, 'c', 'integracao'],
  [/(internet|wi-?fi|\b4g\b|conexao)/, 'c', 'internet'],
  [/(quem instala|instalacao fisica)/, 'c', 'instalacao'],
  [/(e seguro|seguranca dos dados|hacker|invadi)/, 'c', 'seguranca'],
  [/\blevi\b/, 'c', 'levi'],
  [/(servicos|o que voces (fazem|oferecem)|remote ops|preditiv)/, 'c', 'servicos'],
  [/(segmento|setores|quais clientes|onde atuam)/, 'c', 'segmentos'],
  [/(resultado|case|economia|economiza)/, 'c', 'case'],
  [/(parceir|parceria|revend)/, 'c', 'parceiro'],
  [/(como funciona|o que (e|faz) a musca)/, 'c', 'comofunciona'],
];

const URGENTE = /(pessoa presa|ficou preso|ficou presa|\bpresos?\b|\bpresas?\b|emergencia|urgente|socorro|acidente|alerta grave|elevador parado|equipamento parado|parou de funcionar|cheiro de gas|vazamento de gas)/;
const SAUDACAO = /^(oi+|ola|ola+|bom dia|boa tarde|boa noite|menu|inicio|comecar|voltar|hello|hi|e ai)\b/;

const norm = (s) => (s || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase().trim();

async function lerEstado(env, wa) {
  return (await env.CONVERSAS.get('estado:' + wa, 'json')) || { etapa: 'novo' };
}
async function salvarEstado(env, wa, est) {
  await env.CONVERSAS.put('estado:' + wa, JSON.stringify(est), { expirationTtl: 86400 });
}
async function registrar(env, item) {
  const chave = 'log:' + new Date().toISOString() + ':' + (item.id || Math.random().toString(36).slice(2));
  await env.CONVERSAS.put(chave, JSON.stringify(item), { expirationTtl: 30 * 86400 });
}

async function enviar(env, phoneId, para, texto) {
  const r = await fetch(`${GRAPH}/${phoneId}/messages`, {
    method: 'POST',
    headers: { Authorization: 'Bearer ' + env.WHATSAPP_TOKEN, 'Content-Type': 'application/json' },
    body: JSON.stringify({ messaging_product: 'whatsapp', to: para, type: 'text', text: { body: texto, preview_url: false } }),
  });
  if (!r.ok) throw new Error('envio ' + r.status + ': ' + (await r.text()).slice(0, 300));
}

function pessoaAte() {
  return Date.now() + HORAS_PESSOA * 3600 * 1000;
}

// Decide a resposta. Devolve [texto ou null, novo estado, marca].
function decidir(textoOriginal, est) {
  const t = norm(textoOriginal);
  const agora = Date.now();

  if (/^(menu|inicio|voltar)$/.test(t)) return [T.menu, { etapa: 'menu' }, 'menu'];
  if (est.etapa === 'pessoa' && est.ate > agora) return [null, est, 'com_pessoa'];

  if (URGENTE.test(t)) return [T.urgente, { etapa: 'pessoa', ate: pessoaAte(), urgente: true }, 'URGENTE'];

  // Respostas às perguntas da triagem: registra e passa para uma pessoa.
  if (['suporte', 'conhecer', 'parceiro'].includes(est.etapa) && !/^[1-4]$/.test(t)) {
    const txt = est.etapa === 'suporte' ? T.recebido_suporte : T.recebido_lead;
    return [txt, { etapa: 'pessoa', ate: pessoaAte(), origem: est.etapa }, 'triagem_' + est.etapa];
  }

  if (/^1\b/.test(t)) return [T.suporte, { etapa: 'suporte' }, 'opcao_1'];
  if (/^2\b/.test(t)) return [T.conhecer, { etapa: 'conhecer' }, 'opcao_2'];
  if (/^3\b/.test(t)) return [T.parceiro, { etapa: 'parceiro' }, 'opcao_3'];
  if (/^4\b/.test(t)) return [T.pessoa, { etapa: 'pessoa', ate: pessoaAte() }, 'opcao_4'];

  for (const [re, grupo, chave] of REGRAS) {
    if (re.test(t)) return [FAQ[grupo][chave] + T.mais, { etapa: 'menu' }, 'faq_' + chave];
  }

  if (est.etapa === 'novo' || SAUDACAO.test(t)) return [T.menu, { etapa: 'menu' }, 'menu'];
  return [T.nao_entendi, { etapa: 'pessoa', ate: pessoaAte() }, 'nao_entendi'];
}

async function tratarMensagem(env, valor, msg) {
  if (await env.CONVERSAS.get('visto:' + msg.id)) return; // a Meta às vezes reenvia
  await env.CONVERSAS.put('visto:' + msg.id, '1', { expirationTtl: 172800 });

  const wa = msg.from;
  const nome = (valor.contacts || []).find((c) => c.wa_id === wa)?.profile?.name || '';
  const texto =
    msg.type === 'text' ? msg.text.body
    : msg.type === 'interactive' ? (msg.interactive.button_reply || msg.interactive.list_reply || {}).title
    : msg.type === 'button' ? msg.button.text
    : '[' + msg.type + ']';

  const est = await lerEstado(env, wa);
  let [resposta, novo, marca] =
    msg.type === 'text' || msg.type === 'interactive' || msg.type === 'button'
      ? decidir(texto, est)
      : est.etapa === 'pessoa' && est.ate > Date.now()
        ? [null, est, 'com_pessoa']
        : [T.pessoa, { etapa: 'pessoa', ate: pessoaAte() }, 'midia']; // áudio, foto etc.: uma pessoa olha

  let erro = null;
  if (resposta && env.BOT_ATIVO !== 'nao') {
    try { await enviar(env, valor.metadata.phone_number_id, wa, resposta); }
    catch (e) { erro = String(e); }
  }
  await salvarEstado(env, wa, novo);
  await registrar(env, { id: msg.id, quando: new Date().toISOString(), de: wa, nome, texto, marca, etapa: novo.etapa, respondeu: !!resposta && !erro, erro });
}

// Quando alguém da equipe responde pelo app WhatsApp Business (coexistência), o robô fica quieto com o contato.
async function tratarEco(env, eco) {
  const wa = eco.to;
  if (!wa) return;
  await salvarEstado(env, wa, { etapa: 'pessoa', ate: pessoaAte() });
  await registrar(env, { id: eco.id, quando: new Date().toISOString(), de: 'equipe', para: wa, texto: eco.text?.body || '[' + eco.type + ']', marca: 'equipe_respondeu' });
}

async function processar(env, corpo) {
  for (const entrada of corpo.entry || []) {
    for (const mudanca of entrada.changes || []) {
      const v = mudanca.value || {};
      for (const m of v.messages || []) await tratarMensagem(env, v, m);
      for (const e of v.message_echoes || []) await tratarEco(env, e);
    }
  }
}

export default {
  async fetch(req, env, ctx) {
    const url = new URL(req.url);
    if (req.method === 'GET') {
      if (url.searchParams.get('hub.mode') === 'subscribe') {
        return url.searchParams.get('hub.verify_token') === env.VERIFY_TOKEN
          ? new Response(url.searchParams.get('hub.challenge') || '', { status: 200 })
          : new Response('token inválido', { status: 403 });
      }
      return new Response('Musca WhatsApp: no ar.', { status: 200 });
    }
    if (req.method === 'POST') {
      let corpo;
      try { corpo = await req.json(); } catch { return new Response('ok'); }
      ctx.waitUntil(env.CONVERSAS.put('ultimo_webhook', JSON.stringify({ quando: new Date().toISOString(), campos: (corpo.entry || []).flatMap((e) => (e.changes || []).map((c) => c.field)) }), { expirationTtl: 30 * 86400 }));
      ctx.waitUntil(processar(env, corpo).catch((e) => registrar(env, { quando: new Date().toISOString(), marca: 'falha', erro: String(e) })));
      return new Response('ok', { status: 200 });
    }
    return new Response('método não suportado', { status: 405 });
  },

  // Verificação periódica (Cron do Cloudflare): garante que a conta do WhatsApp está ligada a este app
  // e grava um diagnóstico em KV ("diag") para o Claude conferir.
  async scheduled(evento, env, ctx) {
    ctx.waitUntil(diagnosticar(env));
  },
};

async function graph(env, metodo, caminho) {
  const r = await fetch(`${GRAPH}/${caminho}`, { method: metodo, headers: { Authorization: 'Bearer ' + env.WHATSAPP_TOKEN } });
  return { status: r.status, corpo: (await r.text()).slice(0, 600) };
}

async function diagnosticar(env) {
  const anterior = await env.CONVERSAS.get('diag', 'json');
  if (anterior && anterior.tem_token && Date.now() - Date.parse(anterior.quando) < 3600e3) return;
  const d = { quando: new Date().toISOString(), tem_token: !!env.WHATSAPP_TOKEN };
  if (env.WHATSAPP_TOKEN) {
    d.numero = await graph(env, 'GET', `${env.PHONE_ID}?fields=display_phone_number,verified_name,quality_rating,code_verification_status`);
    d.apps_antes = await graph(env, 'GET', `${env.WABA_ID}/subscribed_apps`);
    if (!d.apps_antes.corpo.includes('"id"')) d.assinar = await graph(env, 'POST', `${env.WABA_ID}/subscribed_apps`);
    d.apps_depois = await graph(env, 'GET', `${env.WABA_ID}/subscribed_apps`);
  }
  await env.CONVERSAS.put('diag', JSON.stringify(d), { expirationTtl: 30 * 86400 });
}

export { decidir, T, FAQ };
