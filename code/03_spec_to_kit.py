"""Build the analysis panel (z scores over 1,374 district-years), the model list and the inputs for the fitting kit."""
import os,json,shutil,hashlib,pandas as pd,numpy as np
R='.';KIT='kit'
B=pd.read_csv(f'{R}/data/derived/outcome_denominator_E_2019_2024.csv',encoding='utf-8-sig',dtype={'sigungu_cd':str})
C=pd.read_csv(f'{R}/data/derived/covariates_2019_2024.csv',encoding='utf-8-sig',dtype={'sigungu_cd':str})
F=['urban_population_share','physicians_per_1000','sex_ratio','fiscal_autonomy','pop80_share'];ED='university_graduate_share'
HY=[ED,'general_recipient_rate','high_risk_drinking','smoking_rate','walking_rate','moderate_pa_rate','public_sport_fac_per100k','village_sport_fac_per100k','screening_uptake'];TV=HY[1:]
NC=['hit_and_run_rate','fires_per_10000','traffic_culture_index'];EV=['university_graduate_share_fixed2015','university_level_share_incl_enrolled','university_graduate_share_each'];MED=['obesity_rate'];MV=HY+F
ob=pd.read_csv(os.path.join('data/covariates','covariates.csv'),dtype={'sigungu_cd':str},usecols=['sigungu_cd','year','obesity_rate'])
P=B[['sigungu_cd','key','region_group','year','cases','offset','cases_m','offset_m','cases_f','offset_f','E_std','E_m','E_f','E_age','E_std_15_19','E_crude']].merge(C.drop(columns=['key']),on=['sigungu_cd','year'],validate='one_to_one').merge(ob,on=['sigungu_cd','year'],validate='one_to_one');assert len(P)==1374
for v in MV+NC+EV+MED:P['z_'+v]=(P[v]-P[v].mean())/P[v].std(ddof=1)
P=P.sort_values(['sigungu_cd','year']).reset_index(drop=True)
for v in MV:P['lag1_'+v]=P.groupby('sigungu_cd')['z_'+v].shift(1)
for v in TV:P['b_'+v]=P.groupby('sigungu_cd')['z_'+v].transform('mean');P['w_'+v]=P['z_'+v]-P['b_'+v]
# flag values: '보간' = interpolated cell
fl=pd.read_csv(os.path.join('data/covariates','covariate_cell_status.csv'),dtype={'sigungu_cd':str});fl=fl[(fl.variable=='village_sport_fac_per100k')&fl.flag.str.startswith('보간')];s=set(zip(fl.sigungu_cd,fl.year));P['village_interp']=[int(k in s) for k in zip(P.sigungu_cd,P.year)]
# JJ = Jeju-si and Seogwipo-si (fiscal autonomy available only at province level); GW = Gunwi-gun (moved province in 2023)
JJ=sorted(P[P.key.str.contains('제주시|서귀포')].sigungu_cd.unique());GW=sorted(P[P.key.str.contains('군위')].sigungu_cd.unique());assert len(JJ)==2 and len(GW)==1
for s_,e in(('','E_std'),('_m','E_m'),('_f','E_f')):P['off_bin'+s_]=np.log(P[e]/(P['offset'+s_]-P[e]));assert np.isfinite(P['off_bin'+s_]).all()
A=pd.read_csv(f'{KIT}/area_map_229.csv',dtype={'sigungu_cd':str});P=P.merge(A[['sigungu_cd','area']],on='sigungu_cd',validate='many_to_one');assert P.area.nunique()==229
P.to_csv(f'{R}/data/derived/panel_2019_2024.csv',index=False,encoding='utf-8-sig')
z=lambda a:['z_'+x for x in a];L=[]
def add(i,grp,role,terms=None,fam='nbinomial',E='E_std',y='cases',row='year>0',st='main',den=0,note=''):
    t=z(MV) if terms is None else terms;d=P.query(row);ok=d[t].notna().all(axis=1);d=d[ok];assert d[t].std().gt(0).all(),(i,t)
    sx={'cases':'','cases_m':'_m','cases_f':'_f'}[y];L.append(dict(model_id=i,group=grp,role=role,family=fam,y=y,E_col=E,sx=sx,structure=st,row_rule=row+(' & terms non-missing' if not ok.all() else ''),n_rows=len(d),rows_sha256=hashlib.sha256('\n'.join(d.sigungu_cd+'_'+d.year.astype(str)).encode()).hexdigest(),n_terms=len(t),terms='|'.join(t),in_denominator=den,note=note))
add('M01_main','','주모형',note='sex x 15 age-band indirectly standardised E, NB, BYM2+RW1+year iid')
for f in('poisson','binomial','betabinomial'):add('L_'+f,'','비교용 우도',fam=f,note='failure is recorded and the run continues'+('' if f=='poisson' else '; Ntrials=screened, offset logit(E/screened), effects are OR'))
for i,st in(('K_nospatial','nospatial'),('K_icar','icar'),('K_typeI','typeI'),('K_KH2','KH2'),('K_KH3','KH3'),('K_KH4','KH4'),('K_rw2','rw2'),('K_ar1','ar1')):add(i,'structure','구조',st=st,den=1)
add('A_crudeE','A','민감도',E='E_crude',den=1);add('A_ageE','A','민감도',E='E_age',den=1,note='age-only (sexes combined) indirect standardisation');add('A_E15_19','A','민감도',E='E_std_15_19',den=1,note='0-19 band population replaced by ages 15-19')
for v in EV:add('A_edu_'+v.split('share_')[-1],'A','민감도',z([v]+MV[1:]),den=1,note='alternative education definition')
add('A_dropJeju','A','민감도',row=f'sigungu_cd not in {JJ}',den=1,note='two cities with province-level fiscal autonomy');add('A_dropSejong','A','민감도',row="sigungu_cd!='29010'",den=1);add('A_dropGunwi','A','민감도',row=f'sigungu_cd not in {GW}',den=1,note='province change in 2023');add('A_dropVillageInterp','A','민감도',row='village_interp==0',den=1)
for y in range(2019,2025):add(f'Y_drop{y}','Y','민감도',row=f'year!={y}',den=1,note='rw1 index kept as 1:6')
add('Y_2019_2021','Y','민감도',row='year<=2021',den=1,note='rw1 index kept as 1:6');add('Y_2022_2024','Y','민감도',row='year>=2022',den=1,note='rw1 index kept as 1:6');add('Y_drop2020_2021','Y','민감도',row='year not in [2020,2021]',den=1)
for v in HY:add('B_without_'+v,'B_leave_one_out','대안',z([x for x in MV if x!=v]),den=1)
for v in HY:add('B_single_'+v,'B_single','대안',z([v]+F),den=1)
add('B_forced_only','','대안',z(F))
add('X_lag1','','민감도',['lag1_'+v for v in MV],row='year>=2020',note='compare with Y_drop2019 (same rows)')
add('X_within_between','','대안',z([ED]+F)+['b_'+v for v in TV]+['w_'+v for v in TV])
add('X_plus_obesity','','민감도',z(MV+MED),note='adds self-reported obesity (possible mediator, outside denominators)')
add('S_male','','대안',y='cases_m',E='E_m',note='men: male counts, male age-standardised E')
add('S_female','','대안',y='cases_f',E='E_f',note='women: female counts, female age-standardised E')
for v in NC:add('N_'+v,'','음성대조',z(MV+[v]),note='negative-control exposure added to the main model')
M=pd.DataFrame(L);assert M.model_id.is_unique and not M.duplicated(['family','y','E_col','structure','rows_sha256','terms']).any()
M.to_csv(f'{R}/data/derived/model_list.csv',index=False,encoding='utf-8-sig')
D=pd.DataFrame([dict(variable=v,**{g:int(sum('z_'+v in t.split('|') for t in M[(M.group==g)&(M.in_denominator==1)].terms)) for g in('structure','A','Y','B_leave_one_out','B_single')}) for v in HY+F]);D.to_csv(f'{R}/data/derived/group_denominators.csv',index=False)
print(len(M),M.group.value_counts().to_dict(),M.role.value_counts().to_dict());print(M.n_rows.value_counts().to_dict());print(M[M.n_rows!=1374][['model_id','n_rows']].values.tolist());print(D.to_string(index=False))
def vif(t,d):X=d[t].dropna();return np.diag(np.linalg.inv(np.corrcoef(X.T.values)))
vv=[]
for m in M.itertuples():
    t=m.terms.split('|')
    if len(t)<2:vv.append((m.model_id,t[0],1.0));continue
    q=vif(t,P.query(m.row_rule.split(' & terms')[0]));vv.append((m.model_id,t[int(np.argmax(q))],round(float(q.max()),2)))
V=pd.DataFrame(vv,columns='model_id max_term max_vif'.split());V.to_csv(f'{R}/data/derived/max_vif_by_model.csv',index=False);print('main model max VIF',vv[0],'| VIF>10',V[V.max_vif>10].values.tolist())
# Fitting-kit inputs, written to the project root
rows={};K=[]
for m in M.itertuples():
    t=m.terms.split('|');d=P.query(m.row_rule.split(' & terms')[0]);d=d[d[t].notna().all(axis=1)].sort_values(['sigungu_cd','year']);assert len(d)==m.n_rows
    c=rows.setdefault(m.rows_sha256,'r_all' if len(d)==1374 else 'r_'+m.model_id);P[c]=P.index.isin(d.index).astype(int);b=m.family in('binomial','betabinomial')
    K.append(dict(id=m.model_id,batch=m.group or m.role,group=m.group,role=m.role,family=m.family,y=m.y,ecol='' if b else m.E_col,ntcol=('offset'+m.sx) if b else '',offcol=('off_bin'+m.sx) if b else '',vars=';'.join(t),struct=m.structure,graph='g593',rows=c,cpo=int(m.role=='주모형'),need_waic=int(m.role in('주모형','비교용 우도','구조')),timeout=0,note=''))
K=pd.DataFrame(K);v=K.vars[0].split(';');gd={g:int(n) for g,n in K[K.group!=''].groupby('group').size().items()}
keep=[c for c in P.columns if c not in('key','region_group')]
P.sort_values(['year','area'])[keep].to_csv(f'{R}/panel.csv',index=False,encoding='utf-8');K.to_csv(f'{R}/models.csv',index=False,encoding='utf-8')
for f in('area_map_229.csv','graph_593.graph'):shutil.copyfile(f'{KIT}/{f}',f'{R}/{f}')
json.dump(dict(ho='hbp',mock=False,panel='panel.csv',models='models.csv',area_map='area_map_229.csv',graphs={'g593':'graph_593.graph'},n_area=229,year_start=2019,n_time=6,base_rows='r_all',base_n_rows=1374,main_id='M01_main',hyp_vars=v[:9],control_vars=v[9:],group_denominators=gd,criteria=dict(credible_same_min=[75,100],same_direction_min=[95,100]),extra_files=[]),open(f'{R}/config.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('kit models',len(K),'group denominators',gd)
