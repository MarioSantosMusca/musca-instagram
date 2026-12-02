#!/usr/bin/env python3
"""Publica o próximo post pendente de fila.json no Instagram @musca.io.

Uso:
  python3 publicar.py --descobrir   # encontra e grava o ID da conta do Instagram
  python3 publicar.py --checar      # só valida acesso, sem publicar
  python3 publicar.py --tipo feed   # publica o próximo post de feed (imagem ou carrossel)
  python3 publicar.py --tipo reel   # publica o próximo Reel

O token NÃO fica neste repositório: o ambiente injeta a credencial nas
chamadas para graph.facebook.com. Para rodar em outro lugar, defina IG_TOKEN.
"""
import json, os, sys, time, urllib.parse, urllib.request, urllib.error
from datetime import datetime, timezone

FILA = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fila.json')
TOKEN = os.environ.get('IG_TOKEN', 'injetado-pelo-proxy')


def carregar():
    with open(FILA, encoding='utf-8') as f:
        return json.load(f)


def salvar(fila):
    with open(FILA, 'w', encoding='utf-8') as f:
        json.dump(fila, f, ensure_ascii=False, indent=2)
        f.write('\n')


def api(fila, metodo, caminho, params=None):
    url = f"https://graph.facebook.com/{fila['config']['graph_version']}/{caminho}"
    dados = urllib.parse.urlencode(params or {}).encode()
    if metodo == 'GET' and params:
        url, dados = url + '?' + dados.decode(), None
    req = urllib.request.Request(url, data=dados if metodo == 'POST' else None, method=metodo,
                                 headers={'Authorization': f'Bearer {TOKEN}'})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        raise RuntimeError(f'{metodo} {caminho} -> HTTP {e.code}: {e.read().decode()[:500]}')


def descobrir(fila):
    paginas = api(fila, 'GET', 'me/accounts', {'fields': 'name,instagram_business_account{id,username}'})
    for p in paginas.get('data', []):
        ig = p.get('instagram_business_account')
        if ig:
            print(f"Página: {p['name']} -> Instagram @{ig.get('username')} (id {ig['id']})")
            fila['config']['ig_user_id'] = ig['id']
            salvar(fila)
            return ig['id']
    raise RuntimeError(f'Nenhuma conta do Instagram encontrada nas páginas: {paginas}')


def esperar_container(fila, cid, tentativas=30):
    for _ in range(tentativas):
        st = api(fila, 'GET', cid, {'fields': 'status_code,status'})
        if st.get('status_code') == 'FINISHED':
            return
        if st.get('status_code') in ('ERROR', 'EXPIRED'):
            raise RuntimeError(f'Container {cid} falhou: {st}')
        time.sleep(5)
    raise RuntimeError(f'Container {cid} não ficou pronto a tempo')


def publicar(fila, post):
    ig, base = fila['config']['ig_user_id'], fila['config']['image_base_url']
    urls = [base + img for img in post['imagens']]
    if post.get('tipo') == 'reel':
        cid = api(fila, 'POST', f'{ig}/media', {'media_type': 'REELS', 'share_to_feed': 'true',
                                                'video_url': fila['config']['video_base_url'] + post['video'],
                                                'caption': post['legenda']})['id']
        esperar_container(fila, cid, tentativas=72)
        mid = api(fila, 'POST', f'{ig}/media_publish', {'creation_id': cid})['id']
        return api(fila, 'GET', mid, {'fields': 'permalink'}).get('permalink')
    if len(urls) == 1:
        cid = api(fila, 'POST', f'{ig}/media', {'image_url': urls[0], 'caption': post['legenda']})['id']
    else:
        filhos = []
        for u in urls:
            fid = api(fila, 'POST', f'{ig}/media', {'image_url': u, 'is_carousel_item': 'true'})['id']
            esperar_container(fila, fid)
            filhos.append(fid)
        cid = api(fila, 'POST', f'{ig}/media', {'media_type': 'CAROUSEL', 'children': ','.join(filhos),
                                                'caption': post['legenda']})['id']
    esperar_container(fila, cid)
    mid = api(fila, 'POST', f'{ig}/media_publish', {'creation_id': cid})['id']
    return api(fila, 'GET', mid, {'fields': 'permalink'}).get('permalink')


def chave_legenda(texto):
    return ' '.join((texto or '').split())[:120]


def sincronizar(fila, ig):
    """Marca como publicado tudo que já está no Instagram com a mesma legenda.

    Assim nada é publicado duas vezes, mesmo que uma execução anterior não tenha
    conseguido salvar a fila no repositório."""
    feitos = {}
    for m in api(fila, 'GET', f'{ig}/media', {'fields': 'caption,permalink,timestamp', 'limit': 50}).get('data', []):
        feitos.setdefault(chave_legenda(m.get('caption')), m)
    mudou = False
    for p in fila['posts']:
        m = feitos.get(chave_legenda(p['legenda']))
        if p['status'] != 'publicado' and m:
            p.update(status='publicado', erro=None, permalink=m.get('permalink'), publicado_em=m.get('timestamp'))
            print(f"JA_PUBLICADO: {p['id']} -> {m.get('permalink')}")
            mudou = True
    if mudou:
        salvar(fila)


def main():
    fila = carregar()
    if '--descobrir' in sys.argv or not fila['config']['ig_user_id']:
        descobrir(fila)
        if '--descobrir' in sys.argv:
            return
    ig = fila['config']['ig_user_id']
    if '--checar' in sys.argv:
        print(api(fila, 'GET', ig, {'fields': 'username,media_count'}))
        print(api(fila, 'GET', f'{ig}/content_publishing_limit', {'fields': 'quota_usage,config'}))
        return
    tipo = sys.argv[sys.argv.index('--tipo') + 1] if '--tipo' in sys.argv else 'feed'
    quer = (lambda p: p.get('tipo') == 'reel') if tipo == 'reel' else (lambda p: p.get('tipo') != 'reel')
    sincronizar(fila, ig)
    # Itens com "data" (AAAA-MM-DD, horário de Brasília) só saem nesse dia e passam na frente da fila.
    from zoneinfo import ZoneInfo
    hoje = datetime.now(ZoneInfo('America/Sao_Paulo')).date().isoformat()
    candidatos = [p for p in fila['posts'] if p['status'] == 'pendente' and quer(p)]
    do_dia = [p for p in candidatos if p.get('data') == hoje]
    pendentes = do_dia or [p for p in candidatos if not p.get('data')]
    if not pendentes:
        print('FILA_VAZIA: nenhum post pendente.')
        return
    post = pendentes[0]
    try:
        post['permalink'] = publicar(fila, post)
        post['status'], post['erro'] = 'publicado', None
        post['publicado_em'] = datetime.now(timezone.utc).isoformat(timespec='seconds')
        print(f"PUBLICADO: {post['id']} -> {post['permalink']}")
    except Exception as e:
        post['status'], post['erro'] = 'erro', str(e)[:800]
        print(f"ERRO: {post['id']}: {e}")
        salvar(fila)
        sys.exit(1)
    salvar(fila)
    print(f'Restam {len(pendentes) - 1} posts pendentes.')


if __name__ == '__main__':
    main()
