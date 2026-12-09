"""Check covariate cell status, missingness and VIF for the 2019-2024 panel."""
import os,hashlib,pandas as pd,numpy as np
H='data/covariates';O='data/derived'
h=lambda f:hashlib.sha256(open(f,'rb').read()).hexdigest()
assert h(f'{H}/공용공변량_v2.csv').startswith('adec47ba64bace12') and h(f'{H}/공용공변량_v2_칸상태.csv').startswith('40e2de1b5d6d4c4d')
D=pd.read_csv(f'{H}/공용공변량_v2.csv',dtype={'sigungu_cd':str});D=D[D.year.between(2019,2024)];F=pd.read_csv(f'{H}/공용공변량_v2_칸상태.csv',dtype={'sigungu_cd':str});F=F[F.year.between(2019,2024)]
print('행',len(D),'지역',D.sigungu_cd.nunique(),'excluded',D.excluded.sum())
V=['urban_population_share','physicians_per_1000','sex_ratio','fiscal_autonomy','pop80_share','university_graduate_share','general_recipient_rate','walking_rate','moderate_pa_rate','public_sport_fac_per100k','village_sport_fac_per100k','smoking_rate','high_risk_drinking','monthly_drinking_rate','screening_uptake','living_alone_elderly','clinics_per100k','hit_and_run_rate','fires_per_10000','traffic_culture_index','university_graduate_share_fixed2015','university_level_share_incl_enrolled','university_graduate_share_each']
R=[]
for v in V:
    f=F[F.variable==v];c=f.groupby('flag').size().to_dict();oth=f[~f.flag.str.startswith('관측')];R.append((v,int(D[v].isna().sum()),D[v].nunique(),c,oth.groupby(['flag','year']).size().to_dict() if len(oth) else ''))
    print(v,'| 빈칸',R[-1][1],'|',c,'|',str(R[-1][4])[:330])
pd.DataFrame(R,columns='variable missing n_unique flags nonobserved_by_year'.split()).to_csv(f'{O}/공변량_칸상태_요약.csv',index=False,encoding='utf-8-sig')
D[['sigungu_cd','key','year','excluded']+V].to_csv(f'{O}/공변량_2019_2024.csv',index=False,encoding='utf-8-sig')
def vif(vs):
    X=D[vs].dropna();Z=(X-X.mean())/X.std();return pd.Series(np.diag(np.linalg.inv(np.corrcoef(Z.T))),vs).round(2)
Fc=V[:5];print('강제',vif(Fc).to_dict())
A=Fc+['university_graduate_share','general_recipient_rate','walking_rate','moderate_pa_rate','public_sport_fac_per100k','village_sport_fac_per100k','smoking_rate','high_risk_drinking','screening_uptake','obesity_rate'];print('전체 후보',vif(A).to_dict())
print('교육 제외',vif([a for a in A if a!='university_graduate_share']).to_dict())
print(D[A].corr(method='spearman').university_graduate_share.round(2).to_dict())
