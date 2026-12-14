"""Supplemental audit: reconstruct metrics from query indices, not published rates."""
from pathlib import Path
import pandas as pd, numpy as np, yaml
from scipy.stats import binomtest
from src.utils import problem,build_features,budget_for
out=Path('audit_output');out.mkdir(exist_ok=True)
p=pd.read_csv('data/processed/pool.csv')
full=pd.read_csv('data/processed/pool_full.csv')
print('full, pool, no Pb, halides:',len(full),len(p),sum(~p.formula.str.contains('Pb')),p.halide.value_counts().to_dict())
def config(name):return yaml.safe_load(Path('configs/'+name+'.yaml').read_text())
rows=[]; curves=[]
def check(label,df,conf,first=0):
    cfg=config(conf);y,C,bounds,_,ok,thr=problem(p,cfg)
    if label in ['base','control']:
        top=p[ok].nsmallest(3,'formation_energy')[['formula','band_gap','formation_energy','e_above_hull']]
        print(label,bounds,ok.sum(),top.to_string(index=False));top.to_csv(out/(label+'_targets.csv'),index=False)
    B=budget_for(len(p),cfg);assert B==20 and cfg['campaign']['n_start']==5
    df=df.sort_values(['method','seed','n_query'])
    for method,g in df.groupby('method'):
        assert set(g.seed)==set(range(first,first+50)) and len(g)==50*B
        for seed,h in g.groupby('seed'):
            ids=h.idx.to_numpy();assert np.array_equal(h.n_query,np.arange(1,B+1)) and len(set(ids))==B and min(ids)>=0 and max(ids)<len(p)
            best=np.minimum.accumulate(np.where(ok[ids],-y[ids],np.inf));hit=best<=-thr;best[~np.isfinite(best)]=np.nan
            if 'hit' in h:
                assert np.array_equal(h.formula,p.formula.iloc[ids]) and np.array_equal(h.hit,hit) and np.allclose(best,h.best_feasible_fe,equal_nan=True)
            rows.append((label,method,seed,hit[-1],best[-1]))
            curves.extend((label,method,seed,k+1,i,hit[k],best[k]) for k,i in enumerate(ids))
for label,folder,cfg in [('base','stage1_50','stage1'),('logistic','stage1_50_v3','stage1_v3'),('control','control_no_gap','control'),('dev','stage1_50_v5_rf_crys','stage1_v5_rf_crys'),('holdout','stage1_50_v5_rf_crys_holdout','stage1_v5_rf_crys_holdout')]:
    print(label,build_features(p,config(cfg)).shape)
    check(label,pd.read_csv('results/'+folder+'/curves.csv'),cfg,50 if label=='holdout' else 0)
for dim in [21,30]:
    files=[out/f'run_{dim}_{s}.csv' for s in range(50)]
    if all(f.exists() for f in files):check('rerun'+str(dim),pd.concat(map(pd.read_csv,files)),'stage1')
    else:print('Not run:',dim)
for m in ['ucb','greedy']:
    files=[out/f'verify_{m}_{i}.csv' for i in range(50)]
    if all(x.exists() for x in files):check('fresh',pd.concat(map(pd.read_csv,files)),'stage1')
a=pd.DataFrame(rows,columns=['experiment','method','seed','hit','best_fe']);a.to_csv(out/'seeds.csv',index=False)
t=pd.DataFrame(curves,columns=['experiment','method','seed','query','idx','hit','best_fe']);t.to_csv(out/'queries.csv',index=False)
t.groupby(['experiment','method','query']).agg(rate=('hit','mean'),mean=('best_fe','mean'),std=('best_fe','std'),n_feasible_runs=('best_fe','count')).to_csv(out/'trajectory.csv')
s=a.groupby(['experiment','method']).agg(hits=('hit','sum'),rate=('hit','mean'),mean=('best_fe','mean'),sd=('best_fe','std'),n_feasible=('best_fe','count'));print(s.round(5));s.to_csv(out/'rates.csv')
w=a[a.experiment.isin(['dev','holdout'])].pivot(index='seed',columns='method',values='hit').sort_index();assert list(w.index)==list(range(100)) and not w.isna().any().any()
stat=[]
for name,g in [('dev',w.iloc[:50]),('holdout',w.iloc[50:]),('pooled',w)]:
    b=int((g.ei_rf & ~g.random).sum());c=int((g.random & ~g.ei_rf).sum());pv=binomtest(b,b+c,p=.5).pvalue if b+c else 1.
    stat.append((name,len(g),g.ei_rf.mean(),g.random.mean(),b,c,pv))
print(stat);pd.DataFrame(stat,columns=['set','n','RF','random','RF_only','random_only','exact_two_sided_p']).to_csv(out/'paired.csv',index=False)
