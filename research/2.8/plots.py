from reproduce import *
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as md
from matplotlib.ticker import FuncFormatter
from pathlib import Path
dark='#112e42';muted='#526b7a';grid='#d5e0e5';pal=['#778b9c','#be641f','#008377'];bg='#f3f6f7'
mpl.rcParams.update({'font.family':'DejaVu Sans','axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,'text.color':dark,'axes.labelcolor':muted,'xtick.color':muted,'ytick.color':muted,'axes.facecolor':bg,'figure.facecolor':bg,'axes.titleweight':'bold','axes.titlecolor':dark,'axes.axisbelow':True,'xtick.major.size':0,'ytick.major.size':0})
def header(fig,title,sub):
 fig.text(.055,.949,'WORLD ABLAZE    /    1946 CUTOFF                                        12 ПАРТИЙ     •     4 НА ВЕРСИЮ',color=pal[2],size=11,weight='bold')
 fig.text(.055,.893,title,weight='bold',size=24)
 fig.text(.055,.852,sub,color=muted,size=12)
def fmt(x,n=0):return f'{x:,.{n}f}'.replace(',',' ').replace('.',',')
def graph():
 fig,axs=plt.subplots(2,3,figsize=(15.4,9.3));fig.subplots_adjust(left=.06,right=.97,top=.749,bottom=.133,wspace=.26,hspace=.57)
 header(fig,'Что изменилось от 2.6 до 2.8','Крупные точки показывают среднее. Малые точки — отдельные партии. Шкалы у показателей разные.')
 for ax,(k,label,n) in zip(axs.flat,[('score_score50','Близость к истории, баллы',1),('score_econ','Пропорции выпуска, баллы',1),('USA_fighter','США  /  выпуск истребителей',0),('USA_deployed','США  /  танки в частях',0),('GER-SOV_loss2','СССР  /  потери против GER, млн',2),('USA_deck','США  /  палубные самолёты',0)]):
  a=mat.pivot_table(index='run',columns='v',values=k)/ (1e6 if k=='GER-SOV_loss2' else 1);z=a.mean();low=a.min().min();hi=a.max().max();span=hi-low
  ax.set_title(label,loc='left',size=13,pad=12);ax.set_xlim(-.36,2.38);ax.set_ylim(low-.14*span,hi+.31*span);ax.set_xticks(range(3),['2.6','2.7','2.8'],fontsize=12,weight='bold');ax.yaxis.set_major_locator(mpl.ticker.MaxNLocator(4));ax.yaxis.set_major_formatter(FuncFormatter(lambda x,p:fmt(x,0)));ax.grid(axis='y',color=grid);ax.plot(range(3),z,lw=2.2,color=dark)
  for i,t in enumerate(vs):
   x=a[t].dropna().to_numpy();ax.scatter(i+np.array([-.13,-.065,.065,.13]),x,color=pal[i],alpha=.62,s=30);ax.scatter(i,z[t],s=107,color=pal[i],edgecolors='white',linewidth=1.5,zorder=3)
   ax.text(i,hi+.13*span,fmt(z[t],n),size=12,color=pal[i],ha='center',weight='bold')
 fig.text(.055,.048,'Срез на 01.03.1945     /     Выпуск накоплен с начала партии. Потери включают игровые потери личного состава. Методика баллов — в отчёте.',color=muted,size=10)
 fig.savefig('WA_26_27_28.png',dpi=150);plt.close(fig)
graph()
def timeline():
 fig,axs=plt.subplots(3,2,figsize=(15.4,12.5));fig.subplots_adjust(left=.072,right=.96,top=.775,bottom=.08,wspace=.19,hspace=.49)
 header(fig,'Промышленность и армии по месяцам','Линии показывают среднее по доступным срезам, заливка — диапазон четырёх партий 2.8 при полном покрытии.')
 for i,k in enumerate(vs):fig.text(.072+i*.12,.81,'━━  2.'+str(k)[1],color=pal[i],size=13,weight='bold')
 for ax,(tag,key,lab) in zip(axs.flat,[('USA','MIC','США  /  MIC в сутки'),('USA','NIC','США  /  NIC в сутки'),('GER','MIC','Германия  /  MIC в сутки'),('SOV','MIC','СССР  /  MIC в сутки'),('USA','tank','США  /  танковые дивизии'),('SOV','tank','СССР  /  танковые дивизии')]):
  for i,t in enumerate(vs):
   x=MO[(MO.tag==tag)&(MO.v==t)&(MO.date>='1940-01')].pivot(index='date',columns='run',values=key);d=pd.to_datetime(x.index);ax.plot(d,x.mean(axis=1),color=pal[i],lw=2)
   if t==28:ax.fill_between(d,x.min(axis=1).values,x.max(axis=1).values,where=(x.count(axis=1)==4).values,color=pal[i],alpha=.11)
  ax.set_title(lab,loc='left',pad=8,size=13);ax.grid(axis='y',color=grid);ax.set_ylim(bottom=0);ax.xaxis.set_major_locator(md.YearLocator());ax.xaxis.set_major_formatter(md.DateFormatter('%Y'));ax.yaxis.set_major_locator(mpl.ticker.MaxNLocator(5));ax.yaxis.set_major_formatter(FuncFormatter(lambda x,p:fmt(x)))
 fig.text(.073,.026,'Игровые даты с января 1940 по март 1945. На графике мощности суммируются наблюдаемые скорости активных линий.',size=11,color=muted)
 fig.savefig('WA_monthly.png',dpi=128);plt.close(fig)
timeline()
