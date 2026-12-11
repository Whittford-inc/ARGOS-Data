#!/usr/bin/env python3
# Pass 2: enrich each GKG part -> enriched/<set>_<ts>.parquet (primary location, categories, trimmed themes). Resumable.
import os, re, sys, glob, csv
from multiprocessing import Pool
import pyarrow as pa, pyarrow.parquet as pq
BASE='/workspace/news_geo_90d'
R=lambda p: re.compile(p)
RULES=[
 ('war_conflict', R(r'^(ARMEDCONFLICT|MILITARY|MIL_|TAX_MILITARY_TITLE|WB_2462_POLITICAL_VIOLENCE_AND_WAR|CEASEFIRE|REBELLION|REBELS|SEIGE|BLOCKADE|WMD|TAX_WEAPONS|WB_2433_CONFLICT_AND_VIOLENCE|WB_2471_PEACEKEEPING|PEACEKEEPING|TAX_FNCACT_(SOLDIER|TROOPS|MILITANT|INSURGENT)|AIRSTRIKE|MISSILE|ARMED|WAR_|UNREST_BELLIGERENT)'),3),
 ('terrorism', R(r'^(TERROR|TAX_TERROR_GROUP|SUICIDE_ATTACK|EXTREMISM|WB_2442_|TAX_FNCACT_(TERRORIST|JIHADIST|EXTREMIST))'),2),
 ('crime', R(r'^(CRIME|SOC_GENERALCRIME|UNGP_CRIME_VIOLENCE|ARREST|KIDNAP|ROBBERY|DRUG_TRADE|TRAFFICKING|WB_2453_ORGANIZED_CRIME|WB_2456_DRUGS|RAPE|MURDER|TAX_FNCACT_(CRIMINAL|POLICE|SUSPECT|GANG|ROBBER|KILLER|THIEF)|WB_1014_CRIMINAL_JUSTICE|WB_2082_LAW_ENFORCEMENT|SOC_POINTSOFINTEREST_(PRISON|JAIL)|TRIAL|CORRUPTION|FRAUD|SMUGGLING|GANG|ASSASSINATION|EXTORTION|WB_2020_BRIBERY|SEXUAL_ASSAULT|CHILD_ABUSE|HATE_CRIME|SOC_MASSMURDER|GENDER_VIOLENCE)'),3),
 ('health', R(r'^(GENERAL_HEALTH|MEDICAL|HEALTH_|TAX_DISEASE|DISEASE|EPIDEMIC|WB_621_HEALTH|WB_635_PUBLIC_HEALTH|WB_1406_DISEASES|UNGP_HEALTHCARE|EPU_CATS_HEALTHCARE|SOC_POINTSOFINTEREST_HOSPITAL|TAX_FNCACT_(DOCTOR|NURSE|PHYSICIAN|SURGEON|PATIENT)|WB_1350_PHARMA|WB_2167_PANDEMICS|WB_2165_HEALTH_EMERGENCIES|VACCIN|TAX_CHRONICDISEASE|MENTAL_HEALTH|WB_1427_|WB_1458_|WB_1287_HEALTH)'),4),
 ('religion', R(r'^(RELIGION|TAX_RELIGION|SLFID_RELIG|TAX_FNCACT_(PRIEST|PASTOR|IMAM|RABBI|BISHOP|POPE|CLERIC|CLERGY|MONK|NUN|ARCHBISHOP|CARDINAL|CHAPLAIN|SHEIKH|AYATOLLAH|MUFTI|PREACHER)|SECTARIAN|BLASPHEMY|SOC_POINTSOFINTEREST_(CHURCH|MOSQUE|TEMPLE|SYNAGOGUE|CATHEDRAL)|RELIGIOUS)'),2),
 ('cyber', R(r'^(CYBER|TAX_FNCACT_HACKER|HACK|MALWARE|RANSOM|DATA_BREACH|INTERNET_BLACKOUT)'),1),
 ('cyber', R(r'^(WB_670_ICT_SECURITY|WB_2372_AUTHENTICATION)'),3),
 ('tech', R(r'^(WB_133_INFORMATION_AND_COMMUNICATION_TECHNOLOGIES|WB_652_ICT_APPLICATIONS|WB_667_ICT_INFRASTRUCTURE|SOC_INNOVATION|SCIENCE|WB_662_SOCIAL_MEDIA|MEDIA_SOCIAL|TECH|ARTIFICIAL_INTELLIGENCE|AI_|WB_1331_HEALTH_TECHNOLOGIES|SPACE|SATELLITE|ROBOT|INTERNET|SURVEILLANCE|WB_658_ENTERPRISE_APPLICATIONS|WB_672_NETWORK|WB_2384_)'),4),
 ('economy', R(r'^(ECON_|EPU_ECONOMY|EPU_CATS_(MONETARY|TAXES|TRADE|FINANCIAL)|TAX_ECON|WB_1104_MACRO|WB_442_INFLATION|WB_471_ECONOMIC_GROWTH|UNEMPLOYMENT|WB_698_TRADE|WB_450_DEBT|WB_1235_CENTRAL_BANKS|WB_332_CAPITAL_MARKETS|WB_2670_JOBS|WB_1920_FINANCIAL_SECTOR|POVERTY|SHORTAGE|WB_439_MACRO|EPU_POLICY_(INTEREST_RATES|CENTRAL_BANK|FEDERAL_RESERVE|BUDGET|TAX))'),4),
 ('disaster', R(r'^(NATURAL_DISASTER|DISASTER_|MANMADE_DISASTER_(?!IMPLIED)|CRISISLEX_O01_WEATHER|TAX_DISEASE_EMERGENCIES|AVIATION_INCIDENT|MARITIME_INCIDENT|PIPELINE_INCIDENT|EVACUATION|WB_2166_HEALTH_EMERGENCY_PREPAREDNESS_AND_DISASTER|CRISISLEX_T08_MISSINGFOUND|WB_1160_SHOCKS|CRISISLEX_C05_NEED_OF_SHELTERS)'),2),
 ('environment', R(r'^(ENV_(?!OIL|NATURALGAS|COAL|MINING|NUCLEARPOWER|HYDRO|FOSSIL|GASOLINE|DIESEL|METALS)|CLIMATE|WB_567_CLIMATE|UNGP_CLIMATE|WB_566_ENVIRONMENT|POLLUTION|WB_590_ECOSYSTEMS|DEFORESTATION|WATER_SECURITY|UNGP_FORESTS_RIVERS_OCEANS|WB_1979_NATURAL_RESOURCE|ENDANGERED|BIODIVERSITY|EMISSIONS|RENEWABLE|WB_525_RENEWABLE|WB_1777_)'),4),
 ('migration', R(r'^(IMMIGRATION|REFUGEES|TAX_FNCACT_(REFUGEE|MIGRANT|IMMIGRANT|ASYLUM)|DISPLACED|WB_2837_IMMIGRATION|WB_2836_MIGRATION|EPU_CATS_MIGRATION_FEAR_MIGRATION|ASYLUM|DEPORTATION|HUMAN_TRAFFICKING|BORDER)'),3),
 ('protest', R(r'^(PROTEST|RIOT|UNREST_|TAX_FNCACT_(PROTESTER|DEMONSTRATOR|ACTIVIST|STRIKER)|STRIKE|GENERAL_STRIKE|CIVIL_DISOBEDIENCE|DEMONSTRATION)'),2),
 ('elections', R(r'^(ELECTION|VOTE|BALLOT|REFERENDUM|TAX_FNCACT_(CANDIDATE|VOTER|CANDIDATES|VOTERS)|EPU_POLICY_POLITICAL_CAMPAIGN)'),2),
]
GEO=R(r'^(SANCTIONS|TAX_FNCACT_(DIPLOMAT|AMBASSADOR|FOREIGN_MINISTER|ENVOY|PRESIDENT|PRIME_MINISTER|SECRETARY_OF_STATE)|WB_2473_DIPLOMACY|DIPLOMACY|NEGOTIATIONS|ALLIANCE|RELATIONS|TREATY|SOVEREIGNTY|WB_962_INTERNATIONAL_LAW|PEACE|CEASEFIRE|TERRITORIAL|NUCLEAR|WMD|SUMMIT|EPU_CATS_NATIONAL_SECURITY|WB_2470_PEACE_OPERATIONS|ARMEDCONFLICT|MILITARY|LEADER|GENERAL_GOVERNMENT)')
LOCALP=R(r'^(GOV_LOCALGOV|TAX_FNCACT_(MAYOR|GOVERNOR|COUNCILMAN|COUNCILMEMBER|COUNCILLOR|COUNCILOR|ALDERMAN|SHERIFF|COMMISSIONER|COMMISSIONERS|LEGISLATOR|LAWMAKERS|SUPERVISORS)|WB_\d+_DECENTRALIZATION|LOCAL_GOVERNMENT|URBAN|WB_699_URBAN|GENERAL_GOVERNMENT|LEGISLATION|USPEC_POLITICS|EPU_POLICY_(GOVERNMENT|POLITICAL|BUDGET)|ELECTION)')
LOCALSTRONG=R(r'^(GOV_LOCALGOV|TAX_FNCACT_(MAYOR|GOVERNOR|COUNCILMAN|COUNCILMEMBER|COUNCILLOR|COUNCILOR|ALDERMAN|SHERIFF|COMMISSIONERS?|LEGISLATOR)|WB_\d+_DECENTRALIZATION|LOCAL_GOVERNMENT)')
NOISY=R(r'^(TAX_FNCACT_|TAX_ETHNICITY_|TAX_WORLDLANGUAGES_|TAX_WORLDMAMMALS_|TAX_WORLDBIRDS_|TAX_WORLDFISH_|TAX_WORLDREPTILES_|TAX_WORLDARACHNIDS_|TAX_WORLDINSECTS_|TAX_POLITICAL_PARTY_|CRISISLEX_CRISISLEXREC|AFFECT|USPEC_|SOC_POINTSOFINTEREST_|MEDIA_MSM|GEN_HOLIDAY)')
FIPS={}
for row in csv.DictReader(open(f'{BASE}/meta/country-codes.csv',encoding='utf-8')):
    if row.get('FIPS'):
        for f in row['FIPS'].split(','): FIPS[f.strip()]=row['ISO3166-1-Alpha-2']

def categorize(tc, ncountries, primary_type):
    cats=[]
    for cat,rx,mn in RULES:
        if cat in cats: continue
        s=sum(c for t,c in tc if rx.match(t))
        if s>=mn: cats.append(cat)
    g=sum(c for t,c in tc if GEO.match(t))
    if ncountries>=2 and g>=4: cats.append('geopolitics')
    if ncountries<=1 and primary_type not in ('1',''):
        ls=sum(c for t,c in tc if LOCALSTRONG.match(t)); lp=sum(c for t,c in tc if LOCALP.match(t))
        if ls>=1 and lp>=3: cats.append('local_politics')
    return cats

def parse_locs(s):
    out=[]
    if not s: return out
    for e in s.split(';'):
        p=e.split('#')
        if len(p)<9 or not p[5] or not p[6]: continue
        try: lat=float(p[5]); lon=float(p[6]); off=int(p[8] or 999999)
        except: continue
        out.append((off,p[0],p[1],p[2],p[3],lat,lon))
    out.sort()
    return out

def proc(path):
    s=os.path.basename(os.path.dirname(path)); ts=os.path.basename(path)[:14]
    out=f'{BASE}/enriched/{s}_{ts}.parquet'
    if os.path.exists(out): return 0
    t=pq.read_table(path).to_pydict()
    cols={k:[] for k in ['url','title','published_utc','source_domain','language','categories','primary_place','place_type','country_fips','country_code','adm1','lat','lon','all_locations','n_countries','themes','tone','geotag_method','source_dataset']}
    for i in range(len(t['url'])):
        locs=parse_locs(t['locs'][i])
        tc=[]
        for e in (t['themes'][i] or '').split(';'):
            if not e: continue
            k,_,v=e.rpartition(':')
            try: tc.append((k,int(v)))
            except: tc.append((e,1))
        if locs:
            cnt={}
            for l in locs: cnt[l[3]]=cnt.get(l[3],0)+1
            best=max(cnt.items(), key=lambda kv:(kv[1], -min(l[0] for l in locs if l[3]==kv[0])))[0]
            sub=[l for l in locs if l[3]==best and l[1]!='1']
            pl=sub[0] if sub else [l for l in locs if l[3]==best][0]
            seen=[]; names=set()
            for l in locs:
                if l[2] not in names:
                    names.add(l[2]); seen.append(f'{l[2]} [{l[5]:.4f},{l[6]:.4f}]')
                if len(seen)>=10: break
            ncountries=len(cnt)
        else:
            pl=None; seen=[]; ncountries=0
        cats=categorize(tc, ncountries, pl[1] if pl else '') or ['other']
        th=[k for k,v in tc if not NOISY.match(k)][:15]
        p=t['published_utc'][i]
        cols['url'].append(t['url'][i]); cols['title'].append(t['title'][i])
        cols['published_utc'].append(f'{p[0:4]}-{p[4:6]}-{p[6:8]}T{p[8:10]}:{p[10:12]}:{p[12:14]}Z' if p and len(p)>=14 else None)
        cols['source_domain'].append(t['source_domain'][i]); cols['language'].append(t['lang'][i])
        cols['categories'].append(';'.join(cats))
        cols['primary_place'].append(pl[2] if pl else None); cols['place_type'].append(pl[1] if pl else None)
        cols['country_fips'].append(pl[3] if pl else None); cols['country_code'].append(FIPS.get(pl[3]) if pl else None)
        cols['adm1'].append(pl[4] if pl else None)
        cols['lat'].append(pl[5] if pl else None); cols['lon'].append(pl[6] if pl else None)
        cols['all_locations'].append(' | '.join(seen) if seen else None); cols['n_countries'].append(ncountries)
        cols['themes'].append(';'.join(th)); cols['tone'].append(t['tone'][i])
        cols['geotag_method'].append('gdelt' if pl else None)
        cols['source_dataset'].append('gdelt_gkg_translingual' if s=='gkg_tr' else 'gdelt_gkg')
    pq.write_table(pa.table(cols), out+'.tmp', compression='zstd'); os.replace(out+'.tmp', out)
    return len(cols['url'])

if __name__=='__main__':
    os.makedirs(f'{BASE}/enriched',exist_ok=True)
    files=sorted(glob.glob(f'{BASE}/parts/gkg_*/*.parquet'))
    lim=int(sys.argv[2]) if len(sys.argv)>2 else None
    if lim: files=files[:lim]
    with Pool(int(sys.argv[1]) if len(sys.argv)>1 else 4) as p:
        n=0
        for i,k in enumerate(p.imap_unordered(proc,files,chunksize=8)):
            n+=k
            if i%500==0: print(i,n,flush=True)
    print('DONE files',len(files),'rows',n,flush=True)
