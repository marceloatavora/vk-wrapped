import math,json,re,subprocess as sp
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
A=Path(__file__).resolve().parents[1]/'assets'
def sat(t):return min(1,max(t,0))
def ease(t):
 t=sat(t);return t*t*t*(10+t*(6*t-15))
def out(t):return 1-(1-sat(t))**4
def atlas(codes):
 names=json.loads((A/'nomes.json').read_text(encoding='utf8'))
 sections={}
 for k in codes:
  name,continent,x,y=names[k]
  group={'South America':'Américas','North America':'Américas','Europe':'Europa','Asia':'Ásia','Africa':'África','Oceania':'Oceania'}.get(continent,'Ilhas')
  sections.setdefault(group,[]).append((name,x,y))
 return sorted(sections.items(),key=lambda item:-len(item[1]))
def geography(s,font):
 groups=atlas(s['mapa'])
 land=json.loads((A/'terra.json').read_text())
 ocean='#100d22';tex=Image.new('RGB',(5400,2700),ocean);p=ImageDraw.Draw(tex)
 for x in range(0,5400,90):p.line((x,0,x,2700),'#251c40')
 for y in range(0,2700,90):p.line((0,y,5400,y),'#251c40')
 for k,polys in land.items():
  active=k in s['mapa']
  for ring in polys:p.polygon([(2700+x*15,1350-y*15) for x,y in ring],fill='#9461fc' if active else '#373047',outline='#d7bdff' if active else '#19132b',width=2)
 for _,pts in groups:
  for name,x,y in pts:
   x=2700+x*15;y=1350-y*15
   for r,c in [(20,'#bc9aff'),(11,'white')]:p.ellipse((x-r,y-r,x+r,y+r),c)
 arr=np.asarray(tex);Y,X=np.mgrid[0:1080:2,0:1080:2].astype('f');Y-=540;X-=540
 yy,xx=np.ogrid[:1920,:1080]
 glow=np.exp(-((xx-600)/800)**2-((yy-1270)/395)**2)
 base=Image.fromarray(np.uint8([11,9,24]+glow[:,:,None]*[46,19,91]))
 def face(size):return ImageFont.truetype(font,size,index=int(font.endswith('HelveticaNeue.ttc')))
 def camera(pts):
  xs=[x for _,x,y in pts];ys=[y for _,x,y in pts]
  return ((max(xs)+min(xs))/2,(max(ys)+min(ys))/2,min(17,820/(max(xs)-min(xs)+18),645/(max(ys)-min(ys)+18)))
 wide=(0,9,2.85);views=[wide]+[camera(pts) for _,pts in groups]
 span=(s['seg']-2.6)/len(groups)
 for j in range(round(s['seg']*30)):
  t=j/30;fr=base.copy();d=ImageDraw.Draw(fr)
  def label(x,y,v,size,col='white',width=920):
   f=face(size)
   if f.getlength(v)>width:f=face(max(26,int(size*width/f.getlength(v))))
   d.text((x,y),v,font=f,anchor='lm',fill=col)
  label(74,168,s['marca'].upper(),34,'#ccbaff',710);label(865,168,str(s['ano']),36)
  if t<2.5:
   u=ease((t-1.05)/1.45);theta=.26*(1-u)
   a=X*math.cos(theta)-Y*math.sin(theta);b=X*math.sin(theta)+Y*math.cos(theta)
   v=b/(415*(1-u)+256.5*u)
   q=a/((1-u)*415*np.sqrt(np.maximum(.00001,1-v*v))+513*u)
   lon=(1-u)*(np.arcsin(np.clip(q,-1,1))*57.29578-121+66*t)+u*q*180
   lat=(1-u)*(-np.arcsin(np.clip(v,-1,1))*57.29578)+u*(9-v*90)
   r=np.maximum(abs(q),abs(v));idx=np.clip((1350-lat*15).astype('i'),0,2699)
   rgb=arr[idx,((2700+lon*15).astype('i')%5400)]
   edge=np.exp(-abs(r-1)*17)*(1-u)
   grid=np.minimum(abs((lon+3)%6-3),abs((lat+3)%6-3))
   shine=(np.exp(-grid*3)*.32+np.clip(.4-.3*v-.16*q,0,.95))*(1-u)
   lit=rgb*(1+(1-u)*(.27-.22*q.clip(-1,1)))[:,:,None]+edge[:,:,None]*np.array([112,79,172],dtype='f')
   lit+=shine[:,:,None]*np.array([72,35,148],dtype='f')
   mask=np.maximum(np.clip((1-r)*90,0,1),edge)
   for _,pts in groups:
    for _,gx,gy in pts:
     if abs(gx+121-66*t)>100 and u<.1:continue
     if len(s['mapa'])<=30:
      dist=((lon-gx)*np.cos(gy*.01745))**2+(lat-gy)**2
      light=np.maximum(0,1-dist/9)**3*(1-u)
      lit+=light[:,:,None]*np.array([112,122,100],dtype='f')
   fr.paste(Image.fromarray(np.uint8(lit.clip(0,255))).resize((1080,1080),2),(0,160),Image.fromarray(np.uint8(mask*255)).resize((1080,1080),2))
  else:
   ix=min(len(groups)-1,max(0,int((t-2.6)/span)))
   local=t-2.6-ix*span;u=ease(local/.95)
   def travel(view,f):
    cx,cy,z=view
    return cx+(f-.5)*72/z,cy+(f-.5)*33/z,z*(1+.16*f)
   start=travel(views[ix],1) if ix else wide
   target=travel(views[ix+1],sat(local/span))
   cx,cy,z=[a+(b-a)*u for a,b in zip(start,target)]
   scale=15/z
   tile=tex.transform((1080,930),Image.Transform.AFFINE,(scale,0,2700+cx*15-540*scale,0,scale,1350-cy*15-465*scale),Image.Resampling.BILINEAR,fillcolor=ocean)
   half=256.5+208.5*ease((t-2.5)/.67)
   mask=Image.fromarray(np.uint8(255*np.clip((half-abs(np.arange(930)-465))/(1+93*ease((t-2.5)/.67)),0,1))[:,None]).resize((1080,930))
   fr.paste(tile,(0,235),mask)
   for _,pts in groups:
    for _,x,y in pts:
     px=540+(x-cx)*z;py=700+(cy-y)*z
     if abs(py-700)<half-30:
      pulse=(t*1.45+x*.01)%1;r=9+17*pulse
      d.ellipse((px-r,py-r,px+r,py+r),outline='#b49bff',width=2)
      d.ellipse((px-6,py-6,px+6,py+6),'white')
  if t<2.96:
   x=74-round(1100*ease((t-2.57)/.39))
   label(x,1260,'VENDAS EM',39,'#cdbbff');label(x,1425,s['valor'],192)
  else:
   group,pts=groups[ix];shift=round(1100*(1-ease((local-.12)/.47)))
   if ix<len(groups)-1:shift-=round(1100*ease((local-span+.39)/.39))
   label(74+shift,1240,group,133)
   names=[a for a,_,_ in pts];lines=[]
   for nm in names:
    if not lines or face(48).getlength(lines[-1]+' • '+nm)>917:lines.append(nm)
    else:lines[-1]+=' • '+nm
   if len(lines)>4:lines=lines[:3]+['e mais '+str(len(names)-sum(x.count(' • ')+1 for x in lines[:3]))]
   for m,line in enumerate(lines):label(74+shift,1380+65*m,line,48,'#e2d9ff')
  yield fr
def number(text,u):
 if u>=1:return text
 head,_,tail=text.partition(',')
 v=int((head.replace('.','')+tail))*out(u)
 v=int(round(v))
 if tail:return f'{v//100:,}'.replace(',','.')+f',{v%100:02d}'
 return f'{v:,}'.replace(',','.')
def compose(scenes,i,font,layers,counters,bars,bg,dst,gallery):
 s=scenes[i];dur=s['seg'];count=round(dur*30);is_map='mapa' in s
 def chapter(idx):
  if not 0<idx<len(scenes):return False
  c=scenes[idx];prev=scenes[idx-1]
  if 'clip' in c or 'clip' in prev:return False
  return bool('mapa' in c or 'mapa' in prev or c['titulo']=='Seu negócio e o mercado' or 'grafico' in prev and 'grafico' not in c or 'clip' in c and 'clip' not in prev or idx==len(scenes)-1)
 if is_map:frames=geography(s,font)
 else:
  dec=sp.Popen(['ffmpeg','-v','error','-i',str(bg),'-an','-vf','fps=30,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920','-frames:v',str(count),'-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE)
  frames=(Image.frombytes('RGB',(1080,1920),dec.stdout.read(1080*1920*3)) for _ in range(count))
 enc=sp.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p',str(dst)],stdin=sp.PIPE)
 parts=[]
 for j,img in enumerate(layers):
  box=img.getbbox()
  if box:parts.append((j,box,img.crop(box)))
 for k,fr in enumerate(frames):
  t=k/30
  wall=i==gallery.intro or i in gallery.clips
  if wall:fr=gallery.paint(fr,i,t,dur)
  d=ImageDraw.Draw(fr)
  def delay(j):
   if s['apoio']=='dias seguidos com vendas' and j:return .06 if j==len(layers)-1 else .075*j
   if i==0 and j>=len(layers)-2:return 1.56 if j==len(layers)-2 else 2.02
   if 'clip' in s and j:return .58+j*.13
   if 'grafico' in s and j==4:return 1.45
   return j*.14
  leave=ease((t-dur+.24)/.30) if i<len(scenes)-1 and not chapter(i+1) else 0
  if wall:leave=ease((t-dur+.91)/.48)
  for j,(x,y,r,b),tile in parts:
   if not j:
    alpha=ease((t-.39)/.4)*(1-leave) if 'clip' in s else 1
    if alpha>0:fr.paste(tile,(x,y),tile if alpha==1 else tile.getchannel('A').point(lambda p:p*alpha))
    continue
   u=out((t-delay(j))/.52)
   if u<=0:continue
   off=round((1-u)*(b-y+6));w=round(1080*leave)
   if off>=b-y or w>=r:continue
   piece=tile.crop((0,0,r-x,b-y-off)) if off else tile
   fr.paste(piece,(x-w,y+off),piece)
  for j,x,y,text,f,tr,color,suffix in counters:
   u=(t-delay(j))/(1.78 if dur>=4 else 1.13)
   if u<0:continue
   z=number(text,u)+suffix
   xx=x-round(1080*leave)
   yy=y+int(82*(1-out(u*4)))
   for c in z:
    d.text((round(xx),yy),c,font=f,anchor='lm',fill=color);xx+=f.getlength(c)+tr
  for j,y,length,col in bars:
   w=length*out((t-delay(j)-.15)/1.14)*(1-leave)
   if w>1:d.rounded_rectangle((74,y+70,74+w,y+110),min(20,w/2),col)
  # A moving diagonal veil bridges the two shots without trimming source audio.
  step=k+9 if k<9 and chapter(i) else k-count+9 if k>=count-9 and chapter(i+1) else None
  if step is not None:
   x=-1070+3200*ease(step/18)
   for w,c in [(916,'#7854e6'),(838,'#b59aff'),(756,'#21113e'),(670,'#100b1c')]:
    d.polygon([(x-w+115,0),(x+w+115,0),(x+w-115,1920),(x-w-115,1920)],fill=c)
  enc.stdin.write(fr.tobytes())
 enc.stdin.close()
 if enc.wait() or (not is_map and dec.wait()):raise RuntimeError('Falha ao montar cena')
