"""Seleção em centavos, sem estimar datas ou taxas."""
from datetime import datetime
import json,sys
M=1_000_000
MESES='janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro'.split()
def data(t):return f'{t.day} de {MESES[t.month-1]}'
def alvos(centavos):
 if type(centavos)!=int or centavos<0:raise ValueError('Use centavos inteiros não negativos')
 n=centavos//(100*M)
 if n==0:return [500000] if centavos>=50000000 else []
 if n<=4:return [i*M for i in range(1,n+1)]
 # Para contas grandes, arredonde em uma escala editorial de 1, 2 ou 5.
 step=max(v*10**k for k in range(len(str(n))) for v in (1,2,5) if v*10**k*10<=max(n,10))
 top=n//step
 return sorted({step*M*max(1,(top*p+5)//10) for p in (1,4,8,10)})
def hora(value):
 if len(value)<16:raise ValueError('Marco sem hora local confirmada')
 return datetime.fromisoformat(value)
def selecionar(d):
 if d['cobertura']=='lacunas':return []
 total=d.get('centavos',0)
 busca=alvos(total)
 if not busca:return []
 hits={}
 if 'serie' in d:
  soma=0
  for r in sorted(d['serie'],key=lambda r:hora(r['quando'])):
   if type(r['centavos'])!=int:raise ValueError('Use centavos inteiros')
   t=hora(r['quando'])
   if not d['inicio']<=t.date().isoformat()<=d['fim']:raise ValueError('Série fora da janela')
   soma+=r['centavos']
   for a in busca:
    if soma>=a*100:hits.setdefault(a,t)
  if soma!=total:raise ValueError('Série não fecha com o total')
 else:
  for r in d.get('marcos',[]):
   a=r['reais']
   if a not in busca or not r.get('quando') or len(r['quando'])<16:continue
   t=hora(r['quando'])
   if not d['inicio']<=t.date().isoformat()<=d['fim']:raise ValueError('Marco fora da janela')
   hits[a]=min(t,hits.get(a,t))
 result=[]
 for a in busca:
  if a not in hits:continue
  t=hits[a]
  if result and t<result[-1][1]:raise ValueError('Marcos fora de ordem')
  if result and t==result[-1][1]:result.pop()
  result.append((a,t))
 return result
def titulo(a):
 return {500000:'Seus primeiros R$ 500 mil',M:'Seu primeiro milhão',2*M:'Seu segundo milhão',3*M:'Seu terceiro milhão',4*M:'Seu quarto milhão'}.get(a,'Você atingiu')
if __name__=='__main__':
 print(json.dumps(alvos(int(sys.argv[1]))))
