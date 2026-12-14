# Run with Python 3, pandas and numpy from this directory.
import pandas as pd,numpy as np,os
from pathlib import Path
os.chdir(Path(__file__).parent)
def read(k):return pd.read_csv(k+'.csv')
V,R,A,FR,J,L,X,N,W,B,F,LV,MO,Z,Q,O,T,LF=map(read,'coverage annual_IC production states islands warsaw snapshots naval_losses bilateral divisions_tanks fuel_flags LVT monthly shortages quarterly outcomes tech loss_sample_feb45'.split())
hist=pd.DataFrame([[6,5,1.5,3.5,1],[6,8.5,4.5,6.5,2],[8.5,11.5,20,9,3],[13.5,14,38,11,4.5],[17,16,42,11,6]],index=range(1940,1945),columns=['GER','SOV','USA','ENG','JAP'])
import itertools,math,re
vs=[26,27,28];major=list(hist.columns);countries=major[:4]
href={'armor':[[6.3,24.4,27,8.6],[12.1,24.1,38.5,7.5],[19,29,20.5,4.6]],'air':[[14.2,21.7,47.8,23.6],[25.2,29.8,85.9,26.2],[39.6,33.2,96.3,26.5]]}
res=[];sc=[];annual=[]
def histcomp(r,v):
 row={}
 for k in ['IC','armor','air']:
  scores=[]
  for y in range(1941 if k=='IC' else 1942,1945):
   ts=major if k=='IC' else countries
   table=R if k=='IC' else A
   z=table[(table.year==y)&(table.run==r)].set_index('tag').loc[ts,k].astype(float)
   ref=hist.loc[y] if k=='IC' else pd.Series(href[k][y-1942],index=ts)*1000
   assert not z.isna().any()
   diff=(z/z.sum()-ref/ref.sum())*100; gap=abs(diff).sum()/2
   scores.append(100-gap)
   for t in ts:annual.append(dict(run=r,v=v,key=k,year=y,tag=t,game=z[t],ref=ref[t],game_pct=100*z[t]/z.sum(),ref_pct=100*ref[t]/ref.sum(),delta_pp=diff[t],TV=gap))
  row[k]=np.mean(scores)
 return row
for _,a in V.iterrows():
 r=a.run;v=a.v
 def seq(i):
  s=FR.query('run==@r and state==@i').history.iloc[0].split()
  return list(zip(s[::2],s[1::2]))
 def first(i,c):return next((d for d,k in seq(i)[1:] if k==c),'')
 ky=seq(202);wk=L[(L.run==r)&(L.state==10)&(L.date<='1945-03')].sort_values('date');ws=wk[wk.control=='SOV'].date.min();w=ws if isinstance(ws,str) else ''
 fc=dict(war='1941.6.19'<=a.war[:9]<='1941.6.29',Kiev_fall='1941-09'<=ky[1][0]<='1941-11',Kiev_back='1943-11'<=ky[-1][0]<='1944-01' and ky[-1][1]=='SOV',Moscow=len(seq(219))==1,Leningrad=len(seq(195))==1,Normandy=first(15,'FRA')=='1944-07',Paris=first(855,'FRA')=='1944-09',Warsaw=w=='1945-02',Berlin=a.berlin=='GER/GER',Pacific=any(J[(J.run==r)&(J.date=='1945-03')][k].iloc[0]=='USA' for k in ['633','646','638']))
 sc.append(dict(run=r,v=v,**{k:int(x) for k,x in fc.items()}))
 z=histcomp(r,v)
 res.append(dict(run=r,v=v,**z,econ=np.mean(list(z.values())),front=10*sum(fc.values()),ky1=ky[1][0],ky2=ky[-1][0],normandy=first(15,'FRA'),paris=first(855,'FRA'),warsaw=w,berlin=first(804,'SOV')))
rank=pd.DataFrame(res);events=pd.DataFrame(sc);cmp=pd.DataFrame(annual)
for a in [25,50,75]:rank['score'+str(a)]=(a*rank.front+(100-a)*rank.econ)/100
rank=rank.sort_values('score50',ascending=False)
def test(z):
 x=z[z.v==27].value.to_numpy();y=z[z.v==28].value.to_numpy()
 assert len(x)==len(y)==4 and np.isfinite(np.r_[x,y]).all()
 a=np.r_[x,y];d=y.mean()-x.mean()
 p=sum(abs(2*np.mean(a[list(i)])-a.mean()*2)>=abs(d)-1e-8 for i in itertools.combinations(range(8),4))/70
 b=np.mean(a[np.array(list(itertools.product(range(4),repeat=4)))],1)
 c=np.mean(a[4+np.array(list(itertools.product(range(4),repeat=4)))],1)
 lo,hi=np.quantile((c[:,None]-b).ravel(),[.025,.975])
 return dict(delta=d,relative=d/x.mean()*100 if x.mean()!=0 else np.nan,lo=lo,hi=hi,p=p)
m={}
def metric(z,k,n):
 z=z.set_index('run').reindex(V.run);m[n]=z[k].to_numpy()
for a in ['IC','armor','air','econ','front','score50']:metric(rank,a,'score_'+a)
for t in major:
 for k in ['air','armor']:metric(A[(A.year==1944)&(A.tag==t)],k,t+'_'+k+'44')
 for k in 'div tank armor fighter air_transport transport_planes deck mp cas carrier submarine mech raw_support raw_stability casualties_k'.split():
  if k=='transport_planes' and t!='USA':continue
  metric(X[X.tag==t],k,t+'_'+k)
 for k in ['deployed','reserve']:metric(B[(B.date=='1945-03')&(B.tag==t)],k,t+'_'+k)
 for k in ['MIC','NIC','IC']:metric(R[(R.year==1944)&(R.tag==t)],k,t+'_'+k+'44')
 metric(N[N.tag==t],'country',t+'_lost')
for t in ['GER-SOV','USA-GER','ENG-GER','JAP-USA','JAP-CHI']:
 a=W[(W.date=='1945-03')&(W.pair==t)].copy();a['ratio']=a.loss2/a.loss1.replace(0,np.nan)
 for k in ['loss1','loss2','ratio']:metric(a,k,t+'_'+k)
metric(LV,'stock','LVT');metric(F[F.tag=='GER'].assign(dry=lambda x:100*x.nil1944/x.n1944),'dry','dry')
mat=V[['run','v']].copy().join(pd.DataFrame(m))
stats=[]
for k,vs0 in m.items():
 z=mat[['v',k]].rename(columns={k:'value'})
 if not np.isfinite(vs0).all():continue
 cols={f'{op}{v}':getattr(z[z.v==v].value,op)() for op in ('mean','std','min','median','max') for v in vs}
 stats.append(dict(metric=k,**cols,**test(z)))
stat=pd.DataFrame(stats).set_index('metric')

if __name__=="__main__":
 print(rank[["run","v","score50"]])
 print(rank.groupby("v")[["econ","front","score50"]].mean())
 print(stat.loc["score_score50"])
 np.testing.assert_allclose(rank.score50.to_numpy(),read("ranking").score50.to_numpy(),atol=.00001)
 assert V.n.sum()==1247 and V.run.nunique()==12 and len(MO)==4370
 assert set(stat.index)==set(read('statistics').metric)
 print("OK")
