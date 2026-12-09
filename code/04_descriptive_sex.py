"""Male/female standardised ratios (2019-2024 pooled), Spearman correlation, quintile cross-tabulation and top-20% overlap."""
import os, pandas as pd, numpy as np
from scipy.stats import spearmanr
d=pd.read_csv('data/derived/outcome_denominator_E_2019_2024.csv',encoding='utf-8-sig',dtype={'sigungu_cd':str})
d.columns=[c.lstrip('\ufeff') for c in d.columns]; key=['sigungu_cd','key']; O='data/derived/descriptive'; os.makedirs(O,exist_ok=True)
g=d.groupby(key)[['cases','cases_m','cases_f','E_std','E_m','E_f','offset','offset_m','offset_f']].sum()
g['SIR_m']=g.cases_m/g.E_m; g['SIR_f']=g.cases_f/g.E_f; g['SIR']=g.cases/g.E_std
r,p=spearmanr(g.SIR_m,g.SIR_f)
qm=pd.qcut(g.SIR_m,5,labels=[1,2,3,4,5]); qf=pd.qcut(g.SIR_f,5,labels=[1,2,3,4,5])
ct=pd.crosstab(qm,qf); same=np.trace(ct.values); adj=sum(ct.values[i,j] for i in range(5) for j in range(5) if abs(i-j)<=1)
tm=g.SIR_m>=g.SIR_m.quantile(.8); tf=g.SIR_f>=g.SIR_f.quantile(.8)
yr=d.groupby('year')[['cases','cases_m','cases_f','offset','offset_m','offset_f']].sum()
yr['rate']=yr.cases/yr.offset*100; yr['rate_m']=yr.cases_m/yr.offset_m*100; yr['rate_f']=yr.cases_f/yr.offset_f*100
g.to_csv(f'{O}/district_SIR_2019_2024.csv'); ct.to_csv(f'{O}/quintile_crosstab.csv'); yr.to_csv(f'{O}/national_rate_by_year.csv')
with open(f'{O}/descriptive_summary.txt','w') as f:
  print(f'n={len(g)} Spearman rho={r:.3f} p={p:.2g}',file=f)
  print(f'SIR_m range {g.SIR_m.min():.3f}-{g.SIR_m.max():.3f}; SIR_f range {g.SIR_f.min():.3f}-{g.SIR_f.max():.3f}',file=f)
  print(f'quintile same={same}/{len(g)} ({same/len(g)*100:.1f}%), within1={adj} ({adj/len(g)*100:.1f}%)',file=f)
  print(f'top20 m={tm.sum()} f={tf.sum()} both={(tm&tf).sum()} overlap_of_m={(tm&tf).sum()/tm.sum()*100:.1f}%',file=f)
  print(yr[['rate','rate_m','rate_f']].round(2).to_string(),file=f)
  print(ct.to_string(),file=f)
