import json
S={}
def step(n,word,color,txt,a,b,extra=''):
    return f'''<div class="abs" style="top:520px" data-a="{a}" data-b="{b}">
<div class="mono" style="font-size:28px;opacity:.75">{n}</div>
<div class="h" style="font-size:150px;line-height:1;color:{color};margin-top:16px">{word}</div>
<div style="font-size:46px;line-height:1.3;margin-top:30px" class="muted">{txt}</div>{extra}</div>'''
bars=''.join(f'<span data-grow="{3.6+i*0.05}" style="flex:1;height:{h}%;background:#22C3DA;border-radius:6px;transform-origin:bottom"></span>' for i,h in enumerate([40,55,48,62,58,70,52,66,60,72,64,58]))
dbars=''.join(f'<span style="flex:1;height:{h}%;background:{"#F5A524" if i==8 else "#3E56DE"};border-radius:6px"></span>' for i,h in enumerate([42,50,46,55,48,52,47,51,92,49,53,45]))
S['reel-02-iot-ia-em-30s']=dict(tag='IoT + IA em 30s',dur=25,cues=[3.1,7.6,12.1,16.6,20.6],body=f'''
<div class="abs h" style="top:560px;font-size:128px;line-height:.98" data-a="0.1" data-b="3">Monitorar não basta.<br><span class="lime">Sua operação precisa agir.</span></div>
{step("01 · IoT","Medir","#22C3DA","Sensores leem cada equipamento em tempo real.",3.1,7.5,f'<div style="display:flex;gap:12px;align-items:flex-end;height:320px;margin-top:70px">{bars}</div>')}
{step("02 · IA","Diagnosticar","#F5A524","A IA aprende o normal e aponta o que foge.",7.6,12,f'<div style="display:flex;gap:12px;align-items:flex-end;height:320px;margin-top:70px">{dbars}</div><div class="mono" style="font-size:24px;color:#F5A524;margin-top:20px">Anomalia detectada</div>')}
{step("03 · Ação","Intervir","#4CD08A","A Musca age — muitas vezes sozinha.",12.1,16.5,'<div class="card" style="margin-top:70px;display:flex;gap:24px;align-items:center"><span style="width:64px;height:64px;border-radius:50%;background:#2BA56A;display:flex;align-items:center;justify-content:center;flex:0 0 auto"><svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12l5 5 9-10"/></svg></span><span style="font-size:38px;line-height:1.3"><strong>A Musca agiu por você.</strong><br>Equipamento restabelecido em 40 s.</span></div>')}
{step("04 · Ciclo","Aprender","#8FA0FF","Fica melhor a cada volta.",16.6,20.5,'<div style="display:flex;gap:18px;margin-top:70px;flex-wrap:wrap"><span class="chip" style="color:#22C3DA">Medir</span><span class="chip" style="color:#F5A524">Diagnosticar</span><span class="chip" style="color:#4CD08A">Intervir</span><span class="chip" style="color:#8FA0FF">Aprender</span></div>')}
<div class="abs h" style="top:560px;font-size:112px;line-height:1" data-a="20.6" data-b="99">Antes, a tecnologia te <span style="color:#8FA0FF">contava</span>.<br>Agora ela <span class="lime">age por você</span>.</div>
<div class="abs" style="top:1300px" data-a="21.6" data-b="99"><span class="pill">Link na bio</span><div class="muted" style="font-size:34px;margin-top:28px">Veja na sua operação</div></div>''')
S['reel-03-pergunte-ao-levi']=dict(tag='Conheça o Levi',dur=21,cues=[3.0,6.6,12.0,14.4,17.2],theme='',body='''
<div class="abs h" style="top:400px;font-size:96px;line-height:1" data-a="0.1" data-b="17">E se a sua planta<br><span class="lime">respondesse você?</span></div>
<div style="position:absolute;left:150px;right:150px;top:690px;height:900px;background:#F7F5EF;border:16px solid #1C2346;border-radius:70px;overflow:hidden;color:#0E1226" data-a="1.2" data-b="17" data-dy="120">
 <div style="padding:30px 36px;display:flex;justify-content:space-between;border-bottom:1px solid #E2DED3;background:#F7F5EF;position:relative;z-index:2"><span class="h" style="font-size:34px;font-weight:600">Levi</span><span class="mono" style="font-size:18px;color:#6E6B63;padding-top:10px">Hoje · 07:12</span></div>
 <div data-sy="0:0,11.6:0,12.6:-330" style="padding:30px 30px;display:flex;flex-direction:column;gap:22px">
  <div data-a="3" data-dy="30" style="align-self:flex-end;background:#0B1024;color:#F3F0E8;border-radius:28px 28px 8px 28px;padding:20px 28px;font-size:30px;min-height:40px"><span data-type="Como estão os equipamentos hoje?" data-ta="3"></span></div>
  <div data-a="5.4" data-b="6.6" data-dy="20" style="align-self:flex-start;background:#fff;border:1px solid #E2DED3;border-radius:28px;padding:18px 26px;font-size:30px;letter-spacing:.3em;color:#6E6B63">•••</div>
  <div data-a="6.6" data-dy="30" style="align-self:flex-start;background:#fff;border:1px solid #E2DED3;border-radius:28px 28px 28px 8px;padding:22px 28px;font-size:30px;line-height:1.4;margin-top:-90px">Quase tudo certo: <strong>3 de 4</strong> rodando normal. O <strong>Compressor 2</strong> pede preventiva — já avisei a manutenção.</div>
  <div data-a="9" data-dy="20" style="display:flex;justify-content:space-between;font-size:26px;padding:14px 20px;border:1px solid #EEEAE0;border-radius:16px;background:#fff"><span>● Compressor 1</span><span style="color:#2BA56A">Normal</span></div>
  <div data-a="9.4" data-dy="20" style="display:flex;justify-content:space-between;font-size:26px;padding:14px 20px;border:1px solid #EEEAE0;border-radius:16px;background:#fff"><span>● Compressor 2</span><span style="color:#B97200">Preventiva</span></div>
  <div data-a="12" data-dy="30" style="align-self:flex-end;background:#0B1024;color:#F3F0E8;border-radius:28px 28px 8px 28px;padding:20px 28px;font-size:30px;min-height:40px"><span data-type="Quando é a próxima manutenção?" data-ta="12"></span></div>
  <div data-a="14.4" data-dy="30" style="align-self:flex-start;background:#fff;border:1px solid #E2DED3;border-radius:28px 28px 28px 8px;padding:22px 28px;font-size:30px;line-height:1.4">Quinta, 9h. Antecipei porque a vibração subiu esta semana. Já está agendado.</div>
 </div></div>
<div class="abs h" style="top:600px;font-size:120px;line-height:1" data-a="17.2">Sem planilha.<br><span class="lime">Sem termo técnico.</span></div>
<div class="abs" style="top:1200px" data-a="18"><div class="muted" style="font-size:34px;margin-bottom:30px">No app, no Telegram ou por e-mail</div><span class="pill">Comente LEVI</span></div>''')
def linha(lbl,val,a,op='+'):
    return f'<div data-a="{a}" data-dy="40" style="display:flex;justify-content:space-between;align-items:baseline;padding:26px 0;border-bottom:1px solid #2A3052;font-size:40px"><span><span class="lime">{op}</span> {lbl}</span><span class="h" style="font-size:52px" data-count="{val}" data-ca="{a}" data-pre="R$ "></span></div>'
S['reel-04-a-conta-da-parada']=dict(tag='A conta da parada',dur=17,cues=[3.0,4.3,5.6,6.9,8.4,10.2],body=f'''
<div class="abs h" style="top:420px;font-size:100px;line-height:1" data-a="0.1" data-b="13">Quanto custa <span class="lime">1 hora</span> da sua fábrica parada?</div>
<div class="abs" style="top:760px" data-a="2.6" data-b="13" data-dy="0">
 <div class="mono" style="font-size:22px;opacity:.7;margin-bottom:10px">Exemplo ilustrativo · faça a sua conta</div>
 {linha("Produção perdida",12000,3.0,"")}{linha("Equipe parada",1800,4.3)}{linha("Corretiva urgente",3500,5.6)}{linha("Atrasos e multas",2700,6.9)}
 <div data-a="8.4" data-dy="40" style="display:flex;justify-content:space-between;align-items:baseline;padding:30px 0 0;font-size:44px"><span class="h">= por hora</span><span class="h lime" style="font-size:72px" data-count="20000" data-ca="8.4" data-pre="R$ "></span></div>
 <div data-a="10.2" data-dy="40" style="display:flex;justify-content:space-between;align-items:baseline;padding:20px 0 0;font-size:40px" class="muted"><span>× 3 horas paradas no mês</span><span class="h lime" style="font-size:72px" data-count="60000" data-ca="10.2" data-pre="R$ "></span></div>
</div>
<div class="abs h" style="top:560px;font-size:110px;line-height:1" data-a="13.2">É esse valor que a <span class="lime">manutenção preditiva</span> protege.</div>
<div class="abs" style="top:1250px" data-a="14.2"><span class="pill">Comente CUSTO</span><div class="muted" style="font-size:34px;margin-top:28px">e fazemos a conta do seu cenário</div></div>''')
S['reel-05-mito-fato']=dict(tag='Mito × Fato',dur=14,cues=[0.2,2.6,4.6,9.8],body='''
<div class="abs" style="top:480px" data-a="0.1" data-b="4.4">
 <div class="mono" style="font-size:30px;opacity:.75">Mito</div>
 <div class="h" style="font-size:104px;line-height:1.02;margin-top:20px;position:relative;display:inline-block">“IoT precisa de internet perfeita.”<span data-strike="2.2" style="position:absolute;left:0;top:52%;height:12px;background:#E5484D;width:0"></span></div>
 <div data-a="2.6" data-dy="30" style="margin-top:50px"><span style="background:#E5484D;color:#fff;font-family:'Space Grotesk';font-weight:600;font-size:56px;padding:16px 36px;border-radius:16px">ERRADO</span></div>
</div>
<div class="abs" style="top:480px" data-a="4.6" data-b="9.6">
 <div class="mono lime" style="font-size:30px">Fato</div>
 <div class="h" style="font-size:96px;line-height:1.02;margin-top:20px">O novo módulo da Musca <span class="lime">continua trabalhando</span> quando a internet cai.</div>
 <div style="margin-top:60px"><span class="chip" data-a="6.2" data-dy="30">Guarda todos os dados</span><span class="chip" data-a="6.8" data-dy="30">Atualiza sozinho</span><span class="chip" data-a="7.4" data-dy="30">Sem visita técnica</span></div>
</div>
<div class="abs h" style="top:560px;font-size:110px;line-height:1" data-a="9.8">Qual mito sobre IoT <span class="lime">você já ouviu?</span></div>
<div class="abs" style="top:1200px" data-a="10.6"><span class="pill">Conta nos comentários</span></div>''')
for k,v in S.items(): json.dump(v,open(k+'.json','w'),ensure_ascii=False)
print(' '.join(S))
