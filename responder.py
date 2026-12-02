#!/usr/bin/env python3
"""Respostas a leads do Instagram @musca.io.

  python3 responder.py comentarios          # responde comentários com palavra-chave (público + direct)
  python3 responder.py comentarios --teste  # só mostra o que faria, sem responder
  python3 responder.py conversas            # lista conversas do direct que esperam resposta (não grava nada)
  python3 responder.py enviar <ig_user_id> "texto"   # envia uma mensagem no direct

Não guarda dados de pessoas no repositório (ele é público): para saber se um comentário já foi
respondido, olha se a conta @musca.io já respondeu naquele comentário.
Rodar com IG_TOKEN=proxy-injected (o token é injetado pelo proxy do ambiente).
"""
import json, os, re, sys, unicodedata, urllib.error, urllib.parse, urllib.request

FILA = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fila.json')
V = 'v23.0'
WHATS = '+55 11 93205-3340'
EMAIL = 'contato@musca.io'
CONTATO = f'Se preferir falar direto com o nosso time: WhatsApp {WHATS} ou {EMAIL}.'
PERGUNTAS = ('Para eu te mandar o exemplo certo, me conta rapidinho:\n'
             '1) Qual é a sua empresa e o seu cargo?\n'
             '2) Quantos equipamentos (ou elevadores) vocês querem acompanhar?')

# Palavra-chave -> mensagem do direct (aprovada em 30/11/2026). Nunca citar preços.
ROTEIRO = {
    'MUSCA': 'Oi! Aqui é da Musca, obrigado pelo interesse. A Musca mede seus equipamentos em tempo real, '
             'avisa quando algo foge do padrão e, em muitos casos, age sozinha pelo Levi, nosso técnico virtual.',
    'DEMO': 'Oi! Aqui é da Musca. Na demonstração (cerca de 20 minutos) mapeamos seus equipamentos críticos, '
            'mostramos o painel e o Levi ao vivo e estimamos o ganho para o seu cenário.',
    'SINAIS': 'Oi! Aqui é da Musca. Segue o checklist dos 5 sinais de manutenção reativa:\n'
              '1. A falha só é descoberta quando o equipamento já parou\n'
              '2. O técnico se desloca para resolver o que era um reset\n'
              '3. A conta de energia, gás ou água surpreende todo mês\n'
              '4. Os relatórios são planilhas que ninguém lê\n'
              '5. A preventiva segue o calendário, não a condição real\n'
              'Marcou 2 ou mais? Dá para mudar isso sem trocar de equipe.',
    'CUSTO': 'Oi! Aqui é da Musca. Vamos fazer a conta da parada juntos? Some produção perdida, equipe parada, '
             'corretiva urgente e atrasos, e multiplique pelas horas paradas no mês.',
    'PREDITIVA': 'Oi! Aqui é da Musca. Hoje a Musca já alerta em tempo real quando um equipamento foge do padrão '
                 'e, em muitos casos, age sozinha. A camada preditiva está chegando em breve.',
    'LEVI': 'Oi! Aqui é da Musca. O Levi é o nosso técnico virtual: acompanha seus equipamentos 24 horas e '
            'conversa por Telegram, WhatsApp, SMS ou e-mail. Dá para ver ele funcionando numa demo rápida.',
    'REMOTO': 'Oi! Aqui é da Musca. Com o Remote Ops, o técnico (ou o Levi) restabelece o equipamento '
              'remotamente pela plataforma, e a sua equipe vai a campo só quando precisa de verdade.',
    'RESGATE': 'Oi! Aqui é da Musca. O resgate remoto é acionado pelo técnico habilitado pela plataforma, '
               'com dupla trava de segurança (hardware e software) e autenticação em duas etapas.',
    'RELATORIO': 'Oi! Aqui é da Musca. Os relatórios mostram, por elevador, conectividade, viagens, consumo de '
                 'energia e uso por horário, prontos para apresentar ao síndico ou ao cliente.',
    'AGUA': 'Oi! Aqui é da Musca. Medimos a água em tempo real, com alerta de vazamento e de consumo fora do '
            'padrão, e relatórios por período em PDF e Excel.',
    'GAS': 'Oi! Aqui é da Musca. Medimos o gás por equipamento em tempo real e avisamos na hora quando o '
           'consumo sai do padrão. Num caso real de uma multinacional, o consumo de gás do secador contínuo '
           'caiu 11,7%.',
    'ESG': 'Oi! Aqui é da Musca. Medimos água, gás e energia em tempo real e geramos relatórios prontos para a '
           'pauta ESG, em PDF e Excel.',
    'HOTEL': 'Oi! Aqui é da Musca. Para hotéis, medimos água e gás por área (blocos, cozinha, lavanderia) e '
             'avisamos na hora quando há vazamento ou consumo fora do padrão.',
    'HOSPITAL': 'Oi! Aqui é da Musca. Para hospitais, medimos gás e água 24 horas, com alerta na hora em que '
                'algo foge do padrão.',
    'CONSUMO': 'Oi! Aqui é da Musca. Medimos água e gás por máquina e por turno, e avisamos quando um turno '
               'foge do padrão.',
    'PARCEIRO': 'Oi! Aqui é da Musca. Que bom que você quer ser parceiro. O programa é para empresas de manutenção: '
                'a sua equipe instala e atende o cliente, e a Musca entra com a plataforma, o Levi e o '
                'comissionamento remoto. Assim você oferece monitoramento 24h e atendimento remoto com o seu '
                'telefone de suporte.',
}
PERGUNTAS_ESPECIAIS = {
    'PARCEIRO': ('Para eu te mandar o exemplo certo, me conta rapidinho:\n'
                 '1) Qual é a sua empresa e a cidade?\n'
                 '2) Quantos elevadores vocês atendem hoje?'),
}
SINONIMOS = {'RELATORIOS': 'RELATORIO', 'REMOTE': 'REMOTO', 'AGUAS': 'AGUA', 'PARCEIROS': 'PARCEIRO', 'PARCERIA': 'PARCEIRO'}


def norm(s):
    return unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().upper()


def palavra_chave(texto):
    for w in re.findall(r'[A-Z]+', norm(texto or '')):
        w = SINONIMOS.get(w, w)
        if w in ROTEIRO:
            return w
    return None


def api(metodo, caminho, params=None, token=None):
    params = dict(params or {})
    headers = {}
    if token:
        params['access_token'] = token
    else:
        headers['Authorization'] = 'Bearer ' + os.environ.get('IG_TOKEN', 'proxy-injected')
    url = f'https://graph.facebook.com/{V}/{caminho}'
    dados = None
    if metodo == 'GET':
        url += '?' + urllib.parse.urlencode(params)
    else:
        dados = urllib.parse.urlencode(params).encode()
    req = urllib.request.Request(url, data=dados, method=metodo, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        raise RuntimeError(f'{metodo} {caminho} -> HTTP {e.code}: {e.read().decode()[:300]}')


def contexto():
    ig = json.load(open(FILA, encoding='utf-8'))['config']['ig_user_id']
    pg = api('GET', 'me/accounts', {'fields': 'id,access_token,instagram_business_account'})['data']
    pagina = next(p for p in pg if p.get('instagram_business_account', {}).get('id') == ig)
    return ig, pagina['id'], pagina['access_token']


# Respostas públicas aprovadas em 02/12/2026. Alternam para o Instagram não tratar como spam.
PUBLICAS = [
    'Oi @{u}! 👋 Te mandamos os detalhes no direct. Se preferir falar agora com nosso time, chama no WhatsApp: {w}',
    '@{u}, obrigado pelo interesse! Já te enviamos uma mensagem no direct 📩 Para atendimento imediato: WhatsApp {w}',
    'Oi @{u}! Mandamos o material no direct. Quer conversar com um especialista? É só chamar no WhatsApp {w} 💬',
    '@{u}, te respondemos no direct! 🙂 Se for mais prático, fale com a Musca pelo WhatsApp: {w}',
]
PUBLICA_SEM_DIRECT = 'Oi @{u}! Obrigado pelo interesse 🙂 Fala com nosso time pelo WhatsApp {w} ou pelo e-mail {e}'


def resposta_publica(usuario, comment_id, dm_ok):
    if not dm_ok:
        return PUBLICA_SEM_DIRECT.format(u=usuario, w=WHATS, e=EMAIL)
    i = sum(ord(ch) for ch in str(comment_id)) % len(PUBLICAS)
    return PUBLICAS[i].format(u=usuario, w=WHATS)


def mensagem_direct(chave):
    return f'{ROTEIRO[chave]}\n\n{PERGUNTAS_ESPECIAIS.get(chave, PERGUNTAS)}\n\n{CONTATO}'


def comentarios(teste):
    ig, pid, ptok = contexto()
    eu = api('GET', ig, {'fields': 'username'})['username']
    midias = api('GET', f'{ig}/media', {'fields': 'id,permalink', 'limit': 15})['data']
    leads, n = [], 0
    for m in midias:
        cs = api('GET', f"{m['id']}/comments",
                 {'fields': 'id,text,username,timestamp,replies{username}', 'limit': 50}).get('data', [])
        for c in cs:
            if c.get('username') == eu:
                continue
            if any(r.get('username') == eu for r in c.get('replies', {}).get('data', [])):
                continue
            chave = palavra_chave(c.get('text'))
            if not chave:
                continue
            n += 1
            lead = {'instagram': '@' + c.get('username', ''), 'palavra_chave': chave,
                    'comentario': c.get('text'), 'post': m.get('permalink'), 'em': c.get('timestamp')}
            if teste:
                print('TESTE: responderia', json.dumps(lead, ensure_ascii=False))
                continue
            dm_ok = True
            try:
                api('POST', f'{pid}/messages', {'recipient': json.dumps({'comment_id': c['id']}),
                                                'message': json.dumps({'text': mensagem_direct(chave)})}, ptok)
            except RuntimeError as e:
                dm_ok = False
                lead['erro_direct'] = str(e)[:200]
            publica = resposta_publica(c.get('username'), c['id'], dm_ok)
            api('POST', f"{c['id']}/replies", {'message': publica})
            lead['direct_enviado'] = dm_ok
            leads.append(lead)
    print(json.dumps({'comentarios_com_palavra_chave': n, 'respondidos': leads}, ensure_ascii=False, indent=2))


def conversas():
    ig, pid, ptok = contexto()
    cv = api('GET', f'{pid}/conversations', {'platform': 'instagram', 'limit': 20,
             'fields': 'id,updated_time,participants,messages.limit(6){from,message,created_time}'}, ptok)
    pendentes = []
    for c in cv.get('data', []):
        msgs = c.get('messages', {}).get('data', [])
        if not msgs or msgs[0].get('from', {}).get('id') == ig:
            continue  # sem mensagens ou a última já é nossa
        outro = next((p for p in c.get('participants', {}).get('data', []) if p.get('id') != ig), {})
        pendentes.append({'ig_user_id': outro.get('id'), 'usuario': outro.get('username'),
                          'mensagens_recentes_mais_nova_primeiro': [
                              {'de': 'musca' if x.get('from', {}).get('id') == ig else 'lead',
                               'texto': x.get('message'), 'em': x.get('created_time')} for x in msgs]})
    print(json.dumps({'aguardando_resposta': pendentes}, ensure_ascii=False, indent=2))


def enviar(uid, texto):
    _, pid, ptok = contexto()
    api('POST', f'{pid}/messages', {'recipient': json.dumps({'id': uid}),
                                    'message': json.dumps({'text': texto})}, ptok)
    print('ENVIADO')


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a:
        print(__doc__); sys.exit(1)
    if a[0] == 'comentarios':
        comentarios('--teste' in a)
    elif a[0] == 'conversas':
        conversas()
    elif a[0] == 'enviar' and len(a) == 3:
        enviar(a[1], a[2])
    else:
        print(__doc__); sys.exit(1)
