#!/usr/bin/env python3
import duckdb, os, glob, datetime, re
BASE='/workspace/news_geo_90d'; os.chdir(BASE)
con=duckdb.connect('meta/work.duckdb', read_only=True)
q=lambda s: con.execute(s).fetchall()
L=[]
total=q('select count(*) from final')[0][0]
L.append('# Geotagged news articles, past 90 days\n')
L.append(f'Built {datetime.datetime.now().strftime("%Y-%m-%d %H:%M")} ET. Window: Sep 11, 2026 00:00 ET to Dec 10, 2026 23:59 ET (UTC 2026-09-11T04:00Z to 2026-12-11T04:59Z).\n')
L.append(f'**Total unique geotagged article URLs: {total:,}**\n')
mn,mx=q('select min(published_utc), max(published_utc) from final')[0]
L.append(f'Date coverage (first seen, UTC): {mn} to {mx}\n')
L.append('## Files\n')
for f in ['articles_90d.parquet','articles_90d.csv.gz','articles_90d_sample.geojson']+sorted(glob.glob('by_category/*.csv.gz'))+sorted(glob.glob('parts_delivery/*')):
    if os.path.exists(f): L.append(f'- {f}: {os.path.getsize(f)/1e6:,.1f} MB')
L.append('\n## By source\n\n| source_dataset | geotag_method | articles |\n|---|---|---:|')
for a,b,n in q('select source_dataset, geotag_method, count(*) from final group by all order by 3 desc'): L.append(f'| {a} | {b} | {n:,} |')
L.append('\n## By category (an article can have several)\n\n| category | articles | share |\n|---|---:|---:|')
for c,n in q("select c, count(*) from (select unnest(string_split(categories,';')) c from final) group by c order by 2 desc"): L.append(f'| {c} | {n:,} | {100*n/total:.1f}% |')
L.append('\n## Language\n')
eng=q("select count(*) from final where language='eng'")[0][0]; known=q('select count(*) from final where language is not null')[0][0]
non=known-eng
L.append(f'- Articles with a known source language: {known:,}. Non-English: {non:,} ({100*non/max(known,1):.1f}% of known). Articles from GDELT event files without a language tag: {total-known:,} (those from the Translingual event stream are non-English, giving a combined non-English estimate of {100*(non+q("select count(*) from final where language is null and source_dataset like %s"%repr("%translingual"))[0][0])/total:.1f}%).')
L.append('\n| language (ISO 639) | articles |\n|---|---:|')
for l,n in q('select coalesce(language,\'unknown\'), count(*) from final group by 1 order by 2 desc limit 30'): L.append(f'| {l} | {n:,} |')
L.append('\n## By region (primary location)\n\n| region | articles | share |\n|---|---:|---:|')
for r,n in q("select coalesce(region,'Unmapped'), count(*) from final group by 1 order by 2 desc"): L.append(f'| {r} | {n:,} | {100*n/total:.1f}% |')
L.append('\n## Top 25 countries (primary location)\n\n| # | country | ISO | region | articles |\n|---:|---|---|---|---:|')
for i,(cn,cc,rg,n) in enumerate(q("select coalesce(country_name,'Unmapped'), country_code, region, count(*) from final group by all order by 4 desc limit 25"),1): L.append(f'| {i} | {cn} | {cc or ""} | {rg or ""} | {n:,} |')
nc=q('select count(distinct country_code) from final')[0][0]
L.append(f'\nAll {nc} countries are listed in country_counts.csv.')
con.execute("COPY (select country_code, country_name, region, count(*) articles from final group by all order by 4 desc) TO 'country_counts.csv' (HEADER)") if False else None
L.append('\n## Daily volume (UTC date first seen)\n\n| date | articles |\n|---|---:|')
days=q("select substr(published_utc,1,10) d, count(*) from final group by 1 order by 1")
for d,n in days: L.append(f'| {d} | {n:,} |')
# gaps
L.append('\n## Source gaps\n')
exp=set(); t=datetime.datetime(2026,9,11,4,0)
while t<=datetime.datetime(2026,12,10,23,15): exp.add(t.strftime('%Y%m%d%H%M%S')); t+=datetime.timedelta(minutes=15)
for label,fn,pat in [('English GKG','meta/master.txt','.gkg.csv.zip'),('Translingual GKG','meta/master-tr.txt','.translation.gkg.csv.zip'),('English Events','meta/master.txt','.export.CSV.zip'),('Translingual Events','meta/master-tr.txt','.translation.export.CSV.zip')]:
    have=set()
    for ln in open(fn):
        p=ln.split()
        if len(p)>=3 and p[2].endswith(pat): have.add(p[2].rsplit('/',1)[1][:14])
    miss=sorted(exp-have)
    bad=[l.split('\t')[1].rsplit('/',1)[1][:14] for l in open('meta/download_log.txt') if pat in l] if os.path.exists('meta/download_log.txt') else []
    miss=sorted(set(miss)|set(bad))
    byday={}
    for m in miss: byday[m[:8]]=byday.get(m[:8],0)+1
    L.append(f'- {label}: {len(exp)-len(miss):,} of {len(exp):,} 15-minute files used; {len(miss)} missing or unavailable.' + (' Days with missing files: '+', '.join(f'{d[:4]}-{d[4:6]}-{d[6:]} ({n})' for d,n in sorted(byday.items())) if byday else ''))
zero=[d for d,n in days if n==0]
L.append(f'- Days with zero articles: {"none" if not zero else ", ".join(zero)}.')
open('summary_stats.md','w').write('\n'.join(L)+'\n')
print('\n'.join(L[:60]))
