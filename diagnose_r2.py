import os, warnings
for key in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'): os.environ[key]='1'
import numpy as np,pandas as pd, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.gaussian_process import GaussianProcessRegressor as GP
from sklearn.gaussian_process.kernels import Matern, WhiteKernel, ConstantKernel
from sklearn.preprocessing import StandardScaler
from sklearn.exceptions import ConvergenceWarning
from src.utils import build_features
warnings.filterwarnings('ignore',category=ConvergenceWarning)
os.makedirs('audit_output',exist_ok=True)
p=pd.read_csv('data/processed/pool.csv');X=build_features(p);assert X.shape==(200,21)
rows=[]
for n in [10,20,40,80,120]:
    for seed in range(10):
        ix=np.random.default_rng(seed).permutation(len(p));tr,te=ix[:n],ix[n:]
        z=StandardScaler().fit(X[tr]).transform(X)
        for name in ['formation_energy','e_above_hull','band_gap']:
            y=p[name].to_numpy(float)
            model=GP(kernel=ConstantKernel(1.)*Matern(1.,nu=2.5)+WhiteKernel(.05),normalize_y=False,n_restarts_optimizer=1,random_state=seed)
            rows.append((name,n,seed,model.fit(z[tr],y[tr]).score(z[te],y[te])))
a=pd.DataFrame(rows,columns=['property','N','seed','r2']);a.to_csv('audit_output/r2_splits.csv',index=False)
b=a.groupby(['property','N']).r2.agg(avg='mean',sd=lambda x:x.std(ddof=0)).reset_index();b.to_csv('audit_output/r2.csv',index=False);print(b[b.N==20])
for k,g in b.groupby('property'):
    plt.errorbar(g.N,g.avg,yerr=g.sd,marker='o',label=k)
plt.axvline(20,ls='--',color='gray');plt.axhline(0,color='black',lw=.6);plt.legend();plt.xlabel('Training size');plt.ylabel('Held-out R² (mean ± SD, 10 splits)');plt.tight_layout();plt.savefig('audit_output/r2.png',dpi=180)
