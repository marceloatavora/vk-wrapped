"""Câmera contínua sobre os criativos autorizados da execução."""
from PIL import Image,ImageDraw
import subprocess as sp, math
def ease(t):
 t=min(1,max(0,t));return t*t*t*(10+t*(6*t-15))
class Galeria:
 def __init__(self,root,scenes):
  self.clips=[i for i,s in enumerate(scenes) if s.get('clip')]
  self.intro=self.clips[0]-1 if self.clips and scenes[self.clips[0]-1].get('galeria') else None
  self.pos=[(0,0),(1,1),(-1,1),(0,-1)]
  if not self.clips:return
  shots=[]
  for i in self.clips:
   f=(root/scenes[i]['clip']).resolve()
   if root not in f.parents or not f.is_file() or f.suffix.lower() not in ['.mp4','.mov','.webm']:raise ValueError('Mídia inválida')
   raw=sp.check_output(['ffmpeg','-v','error','-i',str(f),'-t','18','-vf','fps=1,scale=225:400:force_original_aspect_ratio=increase,crop=225:400','-an','-pix_fmt','rgb24','-f','rawvideo','-'])
   shots.append([Image.frombytes('RGB',(225,400),raw[j:j+270000]) for j in range(0,len(raw),270000)])
  self.wall=Image.new('RGB',(17*238,15*413),'#120e1c')
  for y in range(-7,8):
   for x in range(-8,9):
    group=shots[(x+3*y+y//2)%len(shots)]
    tile=group[(x*7+y*11+x*y)%len(group)]
    self.wall.paste(tile,((x+8)*238+6,(y+7)*413+6))
  # A câmera chega exatamente no primeiro quadro do próximo anúncio.
  for h,i in enumerate(self.clips):
   f=root/scenes[i]['clip']
   raw=sp.check_output(['ffmpeg','-v','error','-i',str(f),'-frames:v','1','-vf','scale=225:400:force_original_aspect_ratio=increase,crop=225:400','-pix_fmt','rgb24','-f','rawvideo','-'])
   x,y=self.pos[h]
   self.wall.paste(Image.frombytes('RGB',(225,400),raw),((x+8)*238+6,(y+7)*413+6))
  self.fade=Image.new('L',(1,1920))
  self.fade.putdata([round(242*min(1,max(0,(y-140)/900))) for y in range(1920)])
  self.fade=self.fade.resize((1080,1920))
 def pose(self,i,t,d):
  if i==self.intro:
   p=t/d;u=ease((t-d+.59)/1.23)
   return (-2.85*(1-p),1.54*(1-p),.147+.032*p+.835*u,-.115+.19*p-.075*u)
  h=self.clips.index(i);x,y=self.pos[h]
  if t<.64 and h==0:
   u=ease((t+.59)/1.23)
   return 0,0,.179+.835*u,.075*(1-u)
  if t<.64 or t>d-.64:
   if t<.64:left=h-1;z=t
   else:left=h;z=t-d
   a,b=self.pos[left];c,e=self.pos[left+1] if left+1<len(self.clips) else (a+1.4,b+.48)
   if left==len(self.clips)-1:
    u=ease((z+.64)/.75)
    return a+(c-a)*u,b+(e-b)*u,1.014-.84*u,-.14*u
   u=ease((z+.61)/1.22);v=ease((.64-abs(z))/.68)
   return a+(c-a)*u,b+(e-b)*u,1.014-.67*v,(-1)**left*.13*v
  return x,y,1.014,0
 def paint(self,fr,i,t,d):
  x,y,zoom,theta=self.pose(i,t,d)
  if zoom>=1.013:return fr
  scale=225/(1080*zoom)
  a=math.cos(theta)*scale;b=math.sin(theta)*scale
  tx=(x+8)*238+118.5-a*540-b*960;ty=(y+7)*413+206+b*540-a*960
  proj=(a,b,tx,-b,a,ty)
  pic=self.wall.transform((1080,1920),Image.Transform.AFFINE,proj,Image.Resampling.BILINEAR)
  if i==self.intro:
   pic.paste('#120c25',(0,0,1080,1920),self.fade.point(lambda p:p*(1-ease((t-d+.61)/.6))))
   return pic
  cx,cy=self.pos[self.clips.index(i)]
  if t>=d-1/30-.00001:
   self.wall.paste(fr.resize((225,400),2),((cx+8)*238+6,(cy+7)*413+6))
  f=1080/225
  affine=tuple(q*f for q in (a,b,tx-((cx+8)*238+6),-b,a,ty-((cy+7)*413+6)))
  mask=Image.new('L',(1080,1920),255).transform((1080,1920),Image.Transform.AFFINE,affine)
  pic.paste(fr.transform((1080,1920),Image.Transform.AFFINE,affine,Image.Resampling.BILINEAR),(0,0),mask)
  return pic
