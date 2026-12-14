from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd, yaml
from src.utils import problem
out=Path('audit_output');out.mkdir(exist_ok=True)
a=pd.read_csv('results/stage1_50/curves.csv');b=pd.read_csv('results/stage1_50_v3/curves.csv')
a=pd.concat([a,b[b.method=='ei_v2']])
th=-problem(pd.read_csv('data/processed/pool.csv'),yaml.safe_load(Path('configs/stage1.yaml').read_text()))[-1]
keys=['random','ei','ei_v2','ucb','greedy'];labels=['Random','GP-EI','Logistic EI','GP-UCB','Greedy'];colors=['#718295','#193B64','#CB7705','#008280','#A44456']
w=a[a.n_query==20].pivot(index='seed',columns='method',values='hit')[keys];assert w.shape==(50,5) and not w.isna().any().any()
r=w.mean().values*100
fig,(u,v)=plt.subplots(1,2,figsize=(13,5.45),layout='constrained')
for ax,title in zip((u,v),['(a) Top-3 success within 20 queries','(b) Best feasible formation energy']):
    ax.set_title(title,loc='left',pad=15,color='#193B64',weight='bold',fontsize=15);ax.spines[['top','right']].set_visible(False);ax.set_axisbelow(True);ax.grid(axis='y',color='#e1e8ed');ax.tick_params(labelsize=11)
u.bar(labels,r,color=colors,width=.64);u.set_ylim(0,35);u.set_ylabel('Success rate over 50 seeds (%)',fontsize=12);u.set_xlabel('21D composition features',fontsize=12)
u.axhline(r[0],color=colors[0],ls='--')
for i,x in enumerate(r):u.text(i,x+1,f'{x:.0f}%',ha='center',weight='bold',fontsize=14,color=colors[i])
for i in [0,1,3]:
    g=a[a.method==keys[i]].groupby('n_query').best_feasible_fe.agg(['mean','std']);m=g['mean'];s=g['std'];v.plot(g.index,m,color=colors[i],lw=2.4,label=f'{labels[i]} ({r[i]:.0f}%)',marker=['o','s','x','^'][i],ms=4);v.fill_between(g.index,m-s,m+s,color=colors[i],alpha=.11)
v.axhline(th,color='#B54640',ls='--',label=f'Top 3 ({th:.2f})');v.set_xticks([1,5,10,15,20]);v.set_xlabel('Query number',fontsize=12);v.set_ylabel('Mean ± 1 SD (eV/atom)',fontsize=12);v.legend(loc='upper right',ncol=2,fontsize=10);v.set_ylim(top=max(v.get_ylim()[1]+.26,-.6));fig.savefig(out/'slide4.png',dpi=200);print(r)
