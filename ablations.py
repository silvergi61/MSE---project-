"""Extra runs using submitted BO logic. Does not edit original results."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'): os.environ[k]='1'
from pathlib import Path
import yaml, pandas as pd, warnings
from src.bo import run_campaign
from src.utils import build_features,problem,budget_for
from sklearn.exceptions import ConvergenceWarning
warnings.filterwarnings('ignore',category=ConvergenceWarning)
from concurrent.futures import ProcessPoolExecutor
cfg=yaml.safe_load(Path('configs/stage1_v5_rf_crys.yaml').read_text())
pool=pd.read_csv(cfg['data']['pool_csv'])
y,C,bounds,_,_,threshold=problem(pool,cfg)
c=cfg['campaign']
def trial(job):
    dim,method,s=job
    X=build_features(pool,cfg if dim==30 else {})
    assert X.shape[1]==dim
    h=run_campaign(X,y,C,bounds,method,budget_for(len(pool),cfg),c['n_start'],s,c['ucb_beta'])
    return [(dim,method,s,k,i) for k,(i,_,_) in enumerate(h,1)]
if __name__=='__main__':
    import argparse
    a=argparse.ArgumentParser();a.add_argument('--workers',type=int,default=2);a.add_argument('--start',type=int,default=0);a.add_argument('--stop',type=int,default=50);args=a.parse_args()
    out=Path('audit_output');out.mkdir(exist_ok=True)
    with ProcessPoolExecutor(args.workers) as ex:
        for batch in ex.map(trial,[(d,m,s) for s in range(args.start,args.stop) for d,m in [(30,'ei'),(21,'ei_rf')]]):
            d,m,s,*_=batch[0]
            pd.DataFrame(batch,columns=['dim','method','seed','n_query','idx']).to_csv(out/f'run_{d}_{s}.csv',index=False)
