"""Render local a partir do resumo verificado pelo agente via MCP."""
import json,sys,os,subprocess as sp,tempfile,math
from pathlib import Path
from marcos import selecionar,titulo,data
from galeria import Galeria
from movimento import atlas,compose
import re
from datetime import date,datetime
A=Path(__file__).resolve().parents[1]/'assets'
def check(ok,msg):
 if not ok: raise ValueError(msg)
def br(n):return f'{n:,}'.replace(',','.')
def plan(d):
 y=d['ano'];lo,hi=map(date.fromisoformat,[d['inicio'],d['fim']])
 check(lo<=hi and lo.year==hi.year==y,'Confira a janela')
 name=d['marca'];n=d['vendas'];check(type(n)==int and n>0 and name.strip(),'Sem vendas verificadas ou marca')
 check(d['fonte'].strip() and d['fuso'].strip(),'Informe fonte e fuso')
 scope=d['cobertura'];check(scope in ['ano','desde_adesao','recorte','lacunas'],'Cobertura desconhecida')
 if scope=='desde_adesao':check(d.get('adesao')==lo.isoformat(),'Confirme a adesão ou use recorte')
 if scope=='ano':check(lo==date(y,1,1),'Histórico parcial')
 moedas=set(d.get('moedas',['BRL']))
 multi=len(moedas)>1
 brl=d.get('receita_brl_centavos')
 apenas=moedas!={'BRL'} and d.get('conversao_validada') is not True
 if apenas:
  d=dict(d,centavos=brl or 0)
  if brl is None or 'BRL' not in moedas:d=dict(d,centavos=0)
 cenas_moeda='Só vendas em reais' if apenas else 'Receita acumulada'
 scenes=[]
 def add(title,value,detail='',sec=3,**kw):scenes.append(dict(titulo=title,valor=value,apoio=detail,seg=sec,**kw))
 pago=d.get('primeira_paga')
 first=pago or (None if d.get('vendas_zero',0) else d.get('primeira'))
 if first and scope!='lacunas':
  t=datetime.fromisoformat(first)
  check(lo<=t.date()<=hi,'Venda fora do período')
  if scope=='recorte':q='Qual foi a primeira venda|nesse período?'
  elif d.get('importado'):q=f'Você lembra da sua|primeira venda de {y}?' if scope=='ano' else 'Qual foi a primeira venda|nesse período?'
  else:q=f'Você lembra da sua|primeira venda em {y}|com o VK Metrics?'
  if pago:q=q.replace('primeira venda','primeira venda paga')
  add(name,q,'A gente lembra.',4)
  add('Sua primeira venda paga' if pago else 'A primeira venda do período' if scope=='recorte' or d.get('importado') else 'Olha a hora em que ela chegou.',t.strftime('%Hh%M'),data(t)+f' de {y}')
 else:add(name,f'Seu negócio em {y}|com o VK Metrics','Uma história em números.',4)
 if scope in ['recorte','lacunas'] or (scope!='ano' and d.get('importado')):scenes[0]['apoio']=('Dados disponíveis • ' if scope=='lacunas' else '')+lo.strftime('%d/%m')+' a '+hi.strftime('%d/%m')
 for k,label in [('sequencia','dias seguidos com vendas'),('madrugada','vendas de madrugada'),('cliques','cliques nos seus anúncios'),('criativos','criativos em circulação')]:
  v=d.get('posts_patrocinados') if k=='criativos' and d.get('posts_patrocinados') else d.get(k)
  if not v or v<2 or (k=='sequencia' and scope=='lacunas'):continue
  if k=='sequencia':check(v<=(hi-lo).days+1 and v<=n,'Sequência impossível')
  if k=='madrugada':check(v<=n,'Madrugada inconsistente')
  add({'sequencia':'Uma venda puxou a outra.','madrugada':'Enquanto a cidade dormia…','cliques':'Seus anúncios despertaram interesse.','criativos':'Você colocou suas ideias no ar.'}[k],br(v),label,2.5,rede=d.get('rede_cliques'),posts=bool(d.get('posts_patrocinados')))
  if k=='sequencia' and d.get('inicio_sequencia') and d.get('fim_sequencia'):
   ini,fim=[date.fromisoformat(d[key]) for key in ('inicio_sequencia','fim_sequencia')]
   check(lo<=ini<=fim<=hi and (fim-ini).days+1==v,'Confira as datas da sequência')
   scenes[-1]['titulo']=(data(ini)+'  —  '+data(fim)).upper()
 seen=set()
 for a in d.get('anuncios',[]):
  if len(seen)>=4:break
  if a['arquivo'] in seen or a.get('autorizado') is not True:continue
  seen.add(a['arquivo'])
  apoio='mín. '+br(a['min_impressoes'])+' impressões' if a.get('min_impressoes') else a['apoio']
  add(a['titulo'],a['valor'],apoio,5,clip=a['arquivo'])
 if seen:
  j=next(i for i,s in enumerate(scenes) if 'clip' in s)
  if scenes[j-1]['apoio']=='criativos em circulação':
   scenes[j-1].update(galeria=True,seg=3.5)
  else:
   scenes.insert(j,dict(titulo='SEUS ANÚNCIOS',valor='Criativos',apoio='em destaque',galeria=True,seg=3.5))
 codes=sorted(set(d.get('paises',[])))
 if len(codes)>1:add('Até onde suas vendas chegaram?',f'{len(codes)} países','',min(11,3+2.5*len(atlas(codes))),mapa=codes,marca=name,ano=y)
 for c in d.get('recordes',[])[:4]:
  financeiro='R$' in str(c) or c.get('financeiro')
  if financeiro and (not d.get('centavos') or (apenas and c.get('moeda')!='BRL')):continue
  if scope!='lacunas':add(c['titulo'],c['valor'],c['apoio'])
 for reais,t in selecionar(d):
  add(titulo(reais),'R$ '+br(reais),data(t),3.5,marco=True,hora=t.strftime('às %Hh%M'),escopo=cenas_moeda+'  /  '+(str(y) if scope=='ano' else 'no período'))
 b=d.get('compradores')
 if b is not None:check(0<b<=n,'Compradores inconsistentes')
 add('Todas as moedas' if multi else 'Seu negócio em números',br(n),('venda nova' if n==1 else 'vendas novas')+('  •  '+br(b)+(' comprador' if b==1 else ' compradores') if b else ''),3.5,resumo=True)
 labels={'pagina':'Conversão da página','cartao':'Aprovação no cartão','recompra':'Recompra em 90 dias'}
 for k,label in labels.items():
  g=d.get('comparacoes',{}).get(k)
  if not isinstance(g,dict) or not all(type(g.get(z)) in (int,float) for z in ('conta','mediana')) or g.get('comparavel') is not True or scope=='lacunas':continue
  if not lo<=date.fromisoformat(g['inicio'])<=date.fromisoformat(g['fim'])<=hi:continue
  if k=='recompra' and (hi-date.fromisoformat(g['fim'])).days<90:continue
  if k=='pagina' and g.get('geral') is not True:continue
  check(all(0<=g[i]<=100 for i in ['conta','mediana']),'Taxas inválidas')
  if not any('grafico' in s for s in scenes):add('Seu negócio e o mercado','Como você se saiu?','Comparação com contas semelhantes')
  add(label,name,'Venda direta geral • Pixel' if k=='pagina' else 'Contas semelhantes',4.5,grafico=g)
 if d.get('centavos',0)>0:
  v=d['centavos'];add(name+' / '+str(y) if apenas else 'Quanto suas vendas novas geraram?',f'R$ {br(v//100)},{v%100:02d}','só em vendas novas em reais.' if apenas else 'nos dados disponíveis' if scope=='lacunas' else 'no período',4)
 add(name,f'Seu negócio em {y}|com o VK Metrics','E o seu? Crie sua retrospectiva.',3.5)
 while sum(s['seg'] for s in scenes)>90:
  ajuste=next((c for c in scenes if (c.get('marco') and c['seg']>3) or ('grafico' in c and c['seg']>4) or ('mapa' in c and c['seg']>max(6,3+1.9*len(atlas(c['mapa']))))),None)
  if ajuste:ajuste['seg']-=.5
  else:
   remove=next((c for c in scenes if c['seg']==2.5 or c.get('galeria')),None)
   if not remove:raise ValueError('Revisar duração do roteiro')
   scenes.remove(remove)
 return scenes
def run(*args):
 sp.run(['ffmpeg','-v','error','-y',*map(str,args)],check=True)
def render(scenes,root,out,tmp):
 from PIL import Image,ImageDraw,ImageFont
 font=next((f for f in [os.getenv('VK_FONT'),'/System/Library/Fonts/HelveticaNeue.ttc','/System/Library/Fonts/Supplemental/Arial Bold.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf','C:/Windows/Fonts/arialbd.ttf'] if f and Path(f).is_file()),None)
 check(font,'Defina VK_FONT com o caminho de uma fonte TTF em negrito')
 purple='#b59aff';logo=Image.open(A/'vk.png')
 gallery=Galeria(root,scenes)
 clips=[];time=0;voices=[];duck=''
 for i,s in enumerate(scenes):
  dur=s['seg'];clip=s.get('clip');g=s.get('grafico')
  bg=A/('51.mp4' if i in (0,len(scenes)-1) or s['apoio'] in ('dias seguidos com vendas','vendas de madrugada') or 'compradores' in s['apoio'] else '45.mp4')
  if clip:
   bg=(root/clip).resolve()
   check(root in bg.parents and bg.suffix.lower() in ['.mp4','.mov','.webm'] and bg.is_file(),'Confira a mídia local')
   info=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',bg]))
   video=next(x for x in info['streams'] if x['codec_type']=='video')
   check(float(video.get('duration') or info['format']['duration'])>=dur,'Use um trecho contínuo de 5 segundos')
   if any(x['codec_type']=='audio' for x in info['streams']):
    voices.append((bg,time));duck+=f'+between(t,{time},{time+dur})'
  layers=[];counters=[];bars=[]
  def layer():
   global im,pen
   im=Image.new('RGBA',(1080,1920));layers.append(im);pen=ImageDraw.Draw(im)
  def txt(y,text,size,color='white',x=74,w=920):
   while size>=27:
    f=ImageFont.truetype(font,size,index=1 if font.endswith("HelveticaNeue.ttc") else 0);track=-size*.051 if size>55 else 0
    if sum(f.getlength(c)+track for c in text)-track<=w:break
    size-=2
   check(size>=27,'Encurte a copy '+text)
   match=re.fullmatch(r'([0-9.]+(?:,[0-9]{2})?)( dias)?',text)
   if match and size>=95 and not s.get("marco") and not clip and not g and not (len(v)==5 and v[2]=='h'):
    counters.append((len(layers)-1,x,y,match[1],f,track,color,match[2] or ''));return
   for c in text:
    pen.text((round(x),y),c,font=f,fill=color,anchor='lm');x+=f.getlength(c)+track
  layer()
  if s.get('galeria'):pass
  elif clip:
   for j in range(805,1920):pen.line((0,j,1080,j),fill=(16,10,37,min(247,int((j-805)*.61))))
  else:pen.rectangle((0,0,1080,1920),(8,3,24,105))
  v=s['valor'];a=s['apoio'];title=s['titulo']
  if i==0 or i==len(scenes)-1 or (v.startswith('R$') and not clip):im.paste('white',(74,192,384,246),logo)
  if i==0 or i==len(scenes)-1:
   txt(520,title.upper(),36,purple)
   lines=v.split('|')
   if len(lines)==3 and lines[2]=='com o VK Metrics?':
    lines=['Você lembra da','sua primeira venda',('paga em ' if 'paga' in lines[1] else 'em ')+lines[1][-4:]+' com o','VK Metrics?']
   for j,line in enumerate(lines):
    layer();txt(873+(j-(len(lines)-1)/2)*125,line,126)
   layer();pen.rectangle((74,1160,970,1164),purple)
   layer();txt(1290,a,110 if i==0 else 75,purple)
  elif g:
   txt(321,'VK METRICS     /     BENCHMARK',34,purple)
   layer();txt(505,title,98);txt(625,a,58)
   for j,(key,label) in enumerate([('conta',v),('mediana','Mediana do mercado')]):
    layer();y=806+243*j
    txt(y,label,55,w=475);txt(y-7,f"{g[key]:.2f}%".replace('.',','),96,purple if not j else 'white',566,410)
    length=890*g[key]/max(.01,g['mediana'],g['conta'])
    pen.rounded_rectangle((74,y+70,964,y+110),20,'#413256')
    if length:bars.append((len(layers)-1,y,length,purple if not j else 'white'))
   layer();delta=round(g['conta']-g['mediana'],2)
   txt(1335,f'{abs(delta):.2f}'.replace('.',',')+' p.p.' if delta else 'Na mediana',98,purple)
   txt(1430,('acima da mediana.' if delta>0 else 'abaixo da mediana.') if delta else 'do mercado.',79)
   months=[g[k][5:7]+'/'+g[k][:4] for k in ('inicio','fim')]
   txt(1570,'   —   '.join(dict.fromkeys(months)),35,purple)
  elif 'mapa' in s:pass
  elif s.get('galeria'):
   layer();txt(762,'DESTAQUES    /    ANÚNCIOS',35,purple)
   layer();txt(1058,v,420,purple)
   layer();txt(1340,'posts' if s.get('posts') else 'criativos' if v!='Criativos' else 'em destaque.',185)
   if v!='Criativos':txt(1495,'patrocinados.' if s.get('posts') else 'em circulação.',81)
  elif clip:
   layer();txt(1150,title,40,purple)
   m=re.fullmatch(r'([0-9.]+) (dias|leads|vendas)',v)
   layer()
   if m:
    txt(1345,m[1],313,w=564);txt(1410,m[2],113,purple,666,328)
   else:txt(1340,v,237)
   layer();txt(1540,a,58)
  elif a=='dias seguidos com vendas':
   n=int(v.replace('.',''));cols=max(7,math.ceil(math.sqrt(n*2)));rows=math.ceil(n/cols)
   step=min(900/cols,460/rows)
   for k in range(n):
    if k%math.ceil(n/6)==0:layer()
    x=75+k%cols*step;y=976-(rows-k//cols)*step
    pen.rounded_rectangle((x,y,x+step*.83,y+step*.83),step*.18,purple)
   layer();txt(1135,v+' dias',254);txt(1297,'seguidos com vendas.',91,purple)
   txt(1475,title,42)
  elif a=='cliques nos seus anúncios':
   bg=A/'33.mp4'
   layer();txt(842,v,296,purple);layer()
   if s.get('rede'):txt(1045,'cliques em anúncios',124);txt(1185,s['rede'],142)
   else:txt(1045,'cliques nos seus',135);txt(1185,'anúncios.',147)
  elif a=='vendas de madrugada' or (len(v)==5 and v[2]=='h'):
   layer();pen.ellipse((79,456,457,834),fill=purple); 
   if a=='vendas de madrugada':pen.ellipse((201,381,567,760),fill=(0,0,0,0))
   else:
    for h,length in [(int(v[:2])*30+int(v[3:])*.5,94),(int(v[3:])*6,143)]:
     r=math.radians(h);pen.line((268,645,268+length*math.sin(r),645-length*math.cos(r)),fill='#1b1034',width=17)
   layer();txt(1060,v,310)
   layer();txt(1250,a if a=='vendas de madrugada' else title,91,purple)
   if a!='vendas de madrugada':txt(1390,a,66)
  elif a=='criativos em circulação':
   layer();txt(808,v,422,purple);layer();txt(1065,'posts' if s.get('posts') else 'criativos',182);txt(1224,'patrocinados.' if s.get('posts') else 'em circulação.',123)
  elif s.get('marco'):
   txt(474,s['escopo'].upper(),37,purple)
   layer();txt(698,title,105)
   layer();txt(916,v,173,purple)
   layer();pen.rectangle((74,1072,973,1076),purple)
   layer();txt(1215,a,108);txt(1350,s['hora'],116,purple)
  elif s.get('resumo'):
   txt(412,title.upper(),39,purple)
   for j,part in enumerate(a.split('  •  ')):
    layer();txt(700+j*433,v if not j else part.split()[0],259)
    txt(891+j*433,part if not j else part.split(' ',1)[1],103,purple)
  elif v.startswith('R$') and not clip:
   txt(561,title.upper(),39,purple)
   layer();txt(795,'R$',142,purple);layer();txt(999,v[2:].strip(),211)
   layer();txt(1190,'em vendas novas.' if a=='no período' else a,101,purple)
  elif title=='Seu negócio e o mercado':
   layer();txt(755,'E em relação',139);txt(912,'ao mercado?',144,purple)
   layer();pen.rectangle((74,1040,968,1044),purple)
   txt(1175,'O VK comparou seus resultados',65);txt(1255,'com os de contas semelhantes.',65)
  else:
   txt(1120 if clip else 680,title,54 if clip else 79,purple)
   layer();txt(1310 if clip else 938,v,213)
   layer();txt(1480 if clip else 1140,a,83,purple)
  dst=tmp/f'{i}.mp4'
  compose(scenes,i,font,layers,counters,bars,bg,dst,gallery)
  clips.append('file '+dst.name);time+=dur
 (tmp/'list').write_text('\n'.join(clips)+'\n')
 args=['-f','concat','-safe','0','-i',tmp/'list','-i',A/'trilha.m4a']
 vf=f"[1:a]volume='if(gt(0{duck},0),0.13,0.68)':eval=frame,afade=t=out:st={time-1.3}:d=1.3[m]"
 mix='[m]'
 for j,(bg,start) in enumerate(voices):
  args+=['-i',bg];vf+=f';[{j+2}:a]atrim=duration=5,asetpts=PTS-STARTPTS,afade=t=out:st=4.85:d=0.15,adelay={int(start*1000)}:all=1[a{j}]';mix+=f'[a{j}]'
 vf+=';'+mix+f'amix=inputs={1+len(voices)}:normalize=0,alimiter=limit=0.76[a]'
 run(*args,'-filter_complex',vf,'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','224k','-t',time,'-movflags','+faststart',out/'wrapped.mp4')
 run('-ss',3,'-i',out/'wrapped.mp4','-frames:v',1,out/'capa.png')
if __name__=='__main__':
 src=Path(sys.argv[1]).resolve();d=json.loads(src.read_text(encoding='utf8'));scenes=plan(d)
 out=Path(sys.argv[2]);out.mkdir(exist_ok=False,parents=True)
 (out/'roteiro.json').write_text(json.dumps(scenes,ensure_ascii=False,indent=2),encoding='utf8')
 caption=f"{d['marca']} • Nosso {d['ano']} com o VK Metrics\n{br(d['vendas'])} vendas novas nos dados disponíveis de {d['inicio']} a {d['fim']} ({d['fuso']}).\n"+d['nota']
 if set(d.get('moedas',['BRL']))!={'BRL'} and not d.get('conversao_validada'):
  caption+='\nOs valores financeiros exibidos consideram apenas vendas em reais. As contagens abrangem as moedas da operação.'
 for s in scenes:
  if 'grafico' in s:
   g=s['grafico'];caption+=f"\n{s['titulo']} • {g['inicio']} a {g['fim']} • "+g['nota']
 (out/'legenda.txt').write_text(caption,encoding='utf8')
 print(sum(s['seg'] for s in scenes),'s')
 if '--planejar' not in sys.argv:
  with tempfile.TemporaryDirectory() as path:render(scenes,src.parent,out,Path(path))
