"""Build outcome counts, denominators and indirectly standardised expected counts (2019-2024) from the yearbook tables."""
import os,re,json,hashlib,unicodedata as u,pandas as pd,numpy as np
H='data/common';D0='data/raw';J='data/raw/N139_json'
O='data/derived';N=lambda s:re.sub(r'\s','',u.normalize('NFC',str(s)));Y=list(range(2019,2025));SX=['남자','여자'];IT='C002'
def ck(f):
    assert not os.stat(f).st_flags&0x40000000,('dataless',f);return f
sha=lambda f:hashlib.sha256(open(ck(f),'rb').read()).hexdigest()
hs={f:sha(f) for f in(f'{D0}/DT_35007_N138.csv',f'{D0}/DT_35007_N139_national_long.csv',f'{D0}/DT_35007_N137_official_data.json',f'{H}/population_sex_age_229.csv')}
assert hs[f'{D0}/DT_35007_N138.csv'].startswith('7fac2b5083c1e451')
for k,v in hs.items():print('sha',v[:16],k.split('/')[-1])
src=open('code/region_map_snippet.py',encoding='utf-8').read()
exec(src[src.index('K=pd.read_csv'):src.index('def load(')]);exec(src[src.index('def region(d):'):src.index("S={'대상'")])
d=pd.read_csv(f'{D0}/DT_35007_N138.csv',dtype=str);d=d[(d.ITM_ID=='E01')&d.C3.isin(['C001',IT])]
d=d.assign(year=d.PRD_DE.astype(int),n=d.C1_NM.map(N),v=pd.to_numeric(d.DT.str.replace(',',''),errors='coerce'),dash=d.DT.eq('-'),sex=d.C2_NM.str.strip());d=d[d.year.isin(Y)]
print('N138 non-numeric cells',int(d.v.isna().sum()),'| dash cells',int(d.dash.sum()))
NT=pd.read_csv(f'{D0}/DT_35007_N139_national_long.csv');NT=NT[NT.year.isin(Y)]
I=pd.DataFrame(json.load(open(ck(f'{D0}/DT_35007_N137_official_data.json'),encoding='utf-8')));I['v']=pd.to_numeric(I.DT,errors='coerce');I=I[I.ITM_NM.eq('인원')]
print('N137 C3 items',I[['C3','C3_NM']].drop_duplicates().values.tolist())
S={};chk=[];mp=[]
for (sx,c3),g in d.groupby(['sex','C3']):
    x,nat=region(g[['C1','n','year','v','dash']]);un=x[x.t.isna()];assert un.n.isin(['계','전국','합계']).all() or (un.C1.str.len()==12).all(),un.n.unique()
    x=x[x.t.notna()];r=x.groupby(['t','year']).role.agg(set);both=[i for i,s in r.items() if '일반구' in s and '시군구' in s];x=x[~(pd.MultiIndex.from_frame(x[['t','year']]).isin(both)&(x.role=='일반구'))]
    if sx=='합계' and c3=='C001':mp=x.groupby(['t','year']).agg(codes=('C1',lambda s:'+'.join(sorted(s))),roles=('role',lambda s:'+'.join(sorted(set(s)))),n_codes=('C1','size')).reset_index();print('city+ward overlaps',len(both))
    S[sx,c3]=x.groupby(['t','year']).v.sum()
    pv=g[(g.C1.str.len()==12)&(g.n!='계')].groupby('year').v.sum()
    for y in Y:
        a=int(S[sx,c3].xs(y,level='year').sum());n9=NT[(NT.year==y)&(NT.age=='계')&(NT.sex==sx)&(NT.grp_code==c3)&(NT.item=='인원')].value.item()
        nm={'C001':'수검자수','C002':'높은혈압'}[c3];n7=I[(I.PRD_DE==str(y))&(I.C1=='A001')&(I.C2_NM==sx)&(I.C3_NM.map(N)==nm)].v
        chk.append((y,sx,c3,a,int(pv[y]),int(nat[y]),int(n9),int(n7.iloc[0]) if len(n7)==1 else None))
C=pd.DataFrame(chk,columns='year sex item district province N138_total N139_total N137_total'.split());C.to_csv(f'{O}/national_totals_check.csv',index=False)
for k in('province','N138_total','N139_total','N137_total'):print('national check',k,'match',int((C.district==C[k]).sum()),'/',len(C),'missing',int(C[k].isna().sum()))
B=pd.DataFrame(S);B.columns=[f'{a}_{b}' for a,b in B.columns];B=B.reset_index()
P=K[['sigungu_cd','key','region_group']].merge(pd.DataFrame({'year':Y}),how='cross').merge(B.rename(columns={'t':'sigungu_cd'}),on=['sigungu_cd','year'],how='left',validate='one_to_one').merge(mp.rename(columns={'t':'sigungu_cd'}),on=['sigungu_cd','year'],how='left')
v=[c for c in P if c.startswith(('합계_','남자_','여자_'))]
print('rows',len(P),'districts',P.sigungu_cd.nunique(),'missing',int(P[v].isna().sum().sum()),'zeros',int((P[v]==0).sum().sum()),
      'men+women!=total',int(sum((P[f'남자_{c}']+P[f'여자_{c}']!=P[f'합계_{c}']).sum() for c in('C001',IT))),'numerator>denominator',int(sum((P[f'{s}_{IT}']>P[f'{s}_C001']).sum() for s in('합계','남자','여자'))))
P['cases']=P[f'합계_{IT}'];P['offset']=P['합계_C001'];P['cases_m']=P[f'남자_{IT}'];P['offset_m']=P['남자_C001'];P['cases_f']=P[f'여자_{IT}'];P['offset_f']=P['여자_C001']
# Cross-check C002/C001 between the N139 source JSON and the local long CSV
bad=0;nn=0
for y in Y:
    jj=pd.DataFrame(json.load(open(ck(f'{J}/{y}.json'),encoding='utf-8')));jj=jj[jj.C3.isin(['C001',IT])]
    jj=jj.assign(v=pd.to_numeric(jj.DT,errors='coerce'));m=NT[(NT.year==y)&NT.grp_code.isin(['C001',IT])]
    for c in('C2_NM','C1_NM','ITM_NM'):jj[c]=jj[c].str.strip()
    z=m.merge(jj,left_on=['sex','age','grp_code','item'],right_on=['C2_NM','C1_NM','C3','ITM_NM'],how='left');nn+=len(z);bad+=int(((z.v-z.value).abs()>1e-9).sum()+z.v.isna().sum())
print('N139 JSON check cells',nn,'different/missing',bad)
# National sex x 15 age-band rates
bk=['0-19']+[f'{i}-{i+4}' for i in range(20,85,5)]+['85+'];f=lambda a:{'19세이하':'0-19','85세이상':'85+'}.get(N(a),N(a).replace('세','').replace('~','-') if '~' in N(a) else None)
M=NT[(NT['item']=='인원')&NT.sex.isin(SX)].copy();M['band']=M.age.map(f);tt=M[M.age=='계'].set_index(['year','sex','grp_code']).value;M=M[M.band.notna()]
EX=M[M.grp_code=='C001'].pivot(index=['year','sex'],columns='band',values='value')[bk];CA=M[M.grp_code==IT].pivot(index=['year','sex'],columns='band',values='value')[bk]
print('age bands',len(bk),'missing',int(EX.isna().sum().sum()+CA.isna().sum().sum()),'max |sum of bands - total|',float((EX.sum(1)-tt.xs('C001',level=2)).abs().max()),float((CA.sum(1)-tt.xs(IT,level=2)).abs().max()))
R_=NT[(NT['item']=='비율')&NT.sex.isin(SX)&(NT.grp_code==IT)].copy();R_['band']=R_.age.map(f);R_=R_[R_.band.notna()].set_index(['year','sex','band']).value;q=(CA/EX*100).stack();z=(q-R_.reindex(q.index)).abs()
print('national sex x age rate vs published, cells',int(z.notna().sum()),'>0.051',int((z>0.0501).sum()),'max',round(float(z.max()),4))
print('national elevated BP proportion (%)',(CA.sum(1)/EX.sum(1)*100).groupby('year').apply(lambda s:None).index.tolist() and (M[M.grp_code==IT].groupby('year').value.sum()/M[M.grp_code=='C001'].groupby('year').value.sum()*100).round(2).to_dict())
G=pd.read_csv(ck(f'{H}/population_sex_age_229.csv'),dtype={'t':str});G=G[G.year.isin(Y)]
assert len(G)==229*6*2 and not G.duplicated(['t','year','sex']).any() and G.notna().all().all()
IX=pd.MultiIndex.from_frame(P[['sigungu_cd','year']])
def mkE(young):
    Q=G.copy();Q['0-19']=Q[young].sum(axis=1);Q=Q.set_index(['t','year','sex'])[bk];NP=Q.groupby(['year','sex']).sum();out={}
    for s in SX:
        a=Q.xs(s,level='sex').loc[IX];yy=P.year.values;e=a.to_numpy()*(EX/NP).xs(s,level='sex').loc[yy].to_numpy();e*=(P[f'{s}_C001'].to_numpy()/e.sum(1))[:,None]
        out[s]=(e*(CA/EX).xs(s,level='sex').loc[yy].to_numpy()).sum(1)
    return out
def scale(e,c):
    t=pd.Series(e);sc=P.groupby('year')[c].sum()/t.groupby(P.year.values).sum();print(c,'yearly rescaling factor',sc.round(6).to_dict());return t.values*P.year.map(sc).values
e=mkE(['0-4','5-9','10-14','15-19']);P['E_std']=scale(e['남자']+e['여자'],'cases');P['E_m']=scale(e['남자'],'cases_m');P['E_f']=scale(e['여자'],'cases_f')
e2=mkE(['15-19']);P['E_std_15_19']=scale(e2['남자']+e2['여자'],'cases')
P['E_crude']=P.offset*P.year.map(P.groupby('year').cases.sum()/P.groupby('year').offset.sum())
# Age-only E (sexes combined), for the sensitivity analysis without sex in the standardisation
EXa=EX.groupby('year').sum();CAa=CA.groupby('year').sum();Q=G.copy();Q['0-19']=Q[['0-4','5-9','10-14','15-19']].sum(axis=1);Qa=Q.groupby(['t','year'])[bk].sum();NPa=Qa.groupby('year').sum()
a=Qa.loc[IX].to_numpy()*(EXa/NPa).loc[P.year.values].to_numpy();a*=(P.offset.to_numpy()/a.sum(1))[:,None];P['E_age']=scale((a*(CAa/EXa).loc[P.year.values].to_numpy()).sum(1),'cases')
print('E_std/E_age range',round(float((P.E_std/P.E_age).min()),4),round(float((P.E_std/P.E_age).max()),4),'| 15-19 variant max relative difference',float((P.E_std_15_19/P.E_std-1).abs().max()))
print('E_m+E_f vs E_std max relative difference',float(((P.E_m+P.E_f)/P.E_std-1).abs().max()))
P.to_csv(f'{O}/outcome_denominator_E_2019_2024.csv',index=False,encoding='utf-8-sig')
print(P.groupby('year')[['cases','offset','cases_m','offset_m','cases_f','offset_f']].sum().assign(p=lambda x:x.cases/x.offset*100,pm=lambda x:x.cases_m/x.offset_m*100,pf=lambda x:x.cases_f/x.offset_f*100).round(2).to_string())
# spot-check districts with boundary changes (Changwon, Cheongju, Sejong, Jeju, Seogwipo, Bucheon, Gunwi)
for k in('창원','청주','세종','제주시','서귀포','부천','군위'):print(k,P[P.key.map(N).str.contains(k)][['year','n_codes','roles','cases','offset']].values.tolist())
print('O/E range',round(float((P.cases/P.E_std).min()),3),round(float((P.cases/P.E_std).max()),3),'| min denominator',int(P.offset.min()),'| min count',int(P.cases.min()))
# Abrupt-change flags: district-year rate >1.5x or count >3x away from the district's own median
P['rate']=P.cases/P.offset;md=P.groupby('sigungu_cd').rate.transform('median');mc=P.groupby('sigungu_cd').cases.transform('median')
fl=P[((P.rate/md)>1.5)|((P.rate/md)<1/1.5)|((P.cases/mc)>3)|((P.cases/mc)<1/3)];fl[['sigungu_cd','key','year','cases','offset','rate']].to_csv(f'{O}/abrupt_change_flags.csv',index=False,encoding='utf-8-sig');print('flagged district-years',len(fl))
