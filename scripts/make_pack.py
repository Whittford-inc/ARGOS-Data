#!/usr/bin/env python3
import duckdb, os, json, datetime, glob, csv
BASE='/workspace/news_geo_90d'; PK=BASE+'/claude_pack'; os.makedirs(PK,exist_ok=True); os.chdir(BASE)
con=duckdb.connect()
con.execute("SET memory_limit='8GB'; SET threads=8; SET temp_directory='/workspace/news_geo_90d/meta/duck_tmp2'; SET preserve_insertion_order=false")
con.execute("CREATE VIEW f AS SELECT * FROM read_parquet('articles_90d.parquet')")
con.execute("CREATE TABLE fc AS SELECT url,title,published_utc,source_domain,country_code,country_name,region,primary_place,lat,lon,categories,tone,language,source_dataset,geotag_method, substr(published_utc,1,10) d, unnest(string_split(categories,';')) cat FROM f")
q=lambda s: con.execute(s).fetchall()
LIM=19_500_000
def copy(sql,name):
    p=f'{PK}/{name}'; con.execute(f"COPY ({sql}) TO '{p}' (HEADER)"); return os.path.getsize(p)
copy("SELECT d date, cat category, count(*) articles FROM fc GROUP BY ALL ORDER BY 1,2",'counts_by_category_by_day.csv')
copy("SELECT coalesce(country_code,'') iso_code, coalesce(country_name,'Unmapped') country, coalesce(region,'Unmapped') region, cat category, count(*) articles FROM fc GROUP BY ALL ORDER BY 5 DESC",'counts_by_country_by_category.csv')
copy("SELECT strftime(date_trunc('week', CAST(d AS DATE)),'%Y-%m-%d') week_start_monday, coalesce(region,'Unmapped') region, count(*) articles FROM f, (SELECT 1) x(z) CROSS JOIN (SELECT 1) y(w) WHERE true GROUP BY ALL ORDER BY 1,2".replace("FROM f,","FROM (SELECT *, substr(published_utc,1,10) d FROM f) f,"),'counts_by_region_by_week.csv')
copy("SELECT source_domain, count(*) articles, round(100.0*count(*)/(SELECT count(*) FROM f),3) pct_of_total, mode(language) main_language, mode(country_code) main_country FROM f GROUP BY 1 ORDER BY 2 DESC LIMIT 500",'top_domains.csv')
COLS="url,title,published_utc,source_domain,country_code,country_name,primary_place,lat,lon,categories,tone"
cats=[r[0] for r in q("SELECT DISTINCT cat FROM fc ORDER BY 1")]
sizes={}
for c in cats:
    con.execute(f"CREATE OR REPLACE TEMP TABLE rk AS SELECT {COLS}, row_number() OVER (PARTITION BY d, coalesce(country_code,'') ORDER BY hash(url)) r FROM fc WHERE cat='{c}'")
    target=60000
    while True:
        lo,hi=1,20000
        while lo<hi:
            mid=(lo+hi+1)//2
            if q(f'select count(*) from rk where r<={mid}')[0][0]<=target: lo=mid
            else: hi=mid-1
        n=q(f'select count(*) from rk where r<={lo}')[0][0]
        s=copy(f"SELECT {COLS} FROM rk WHERE r<={lo} ORDER BY published_utc",f'sample_{c}.csv')
        if s<=LIM: break
        target=int(n*LIM/s*0.95)
    sizes[c]=(n,lo,s); print(c,n,lo,s,flush=True)
# map sample geojson
con.execute("CREATE OR REPLACE TEMP TABLE rk AS SELECT url,title,published_utc,country_code,region,split_part(categories,';',1) cat1,categories,lat,lon, row_number() OVER (PARTITION BY d, coalesce(region,''), split_part(categories,';',1) ORDER BY hash(url)) r FROM (SELECT *, substr(published_utc,1,10) d FROM f)")
target=45000
while True:
    lo,hi=1,20000
    while lo<hi:
        mid=(lo+hi+1)//2
        if q(f'select count(*) from rk where r<={mid}')[0][0]<=target: lo=mid
        else: hi=mid-1
    rows=q(f'select url,left(title,120),published_utc,country_code,categories,lat,lon from rk where r<={lo}')
    p=f'{PK}/map_points_sample.geojson'
    with open(p,'w') as fh:
        fh.write('{"type":"FeatureCollection","features":[\n')
        for i,(u,t,pu,cc,ca,la,lo2) in enumerate(rows):
            fh.write((',\n' if i else '')+json.dumps({'type':'Feature','geometry':{'type':'Point','coordinates':[round(lo2,4),round(la,4)]},'properties':{'url':u,'title':t,'date':pu[:10],'cc':cc,'cat':ca}},ensure_ascii=False,separators=(',',':')))
        fh.write('\n]}\n')
    s=os.path.getsize(p)
    if s<=LIM: break
    target=int(len(rows)*LIM/s*0.95)
print('geojson',len(rows),s,flush=True)
json.dump({'samples':sizes,'geojson_rows':len(rows)},open('meta/pack_sizes.json','w'))
# stats for summary
st={}
st['total']=q('select count(*) from f')[0][0]
st['range']=q('select min(published_utc),max(published_utc) from f')[0]
st['by_source']=q('select source_dataset, geotag_method, count(*) from f group by all order by 3 desc')
st['by_cat']=q('select cat,count(*) from fc group by 1 order by 2 desc')
st['lang']=q("select coalesce(language,'unknown'),count(*) from f group by 1 order by 2 desc limit 25")
st['nonen']=q("select count(*) filter (where language is not null and language<>'eng'), count(*) filter (where language is not null), count(*) filter (where language is null and source_dataset like '%translingual') from f")[0]
st['regions']=q("select coalesce(region,'Unmapped'),count(*) from f group by 1 order by 2 desc")
st['top25']=q("select coalesce(country_name,'Unmapped'),coalesce(country_code,''),coalesce(region,''),count(*) from f group by all order by 4 desc limit 25")
st['ncountries']=q('select count(distinct country_code) from f')[0][0]
st['days']=q("select substr(published_utc,1,10),count(*) from f group by 1 order by 1")
st['top20dom']=q("select source_domain,count(*) from f group by 1 order by 2 desc limit 20")
st['methods']=q("select geotag_method,count(*) from f group by 1")
json.dump(st,open('meta/pack_stats.json','w'),default=str)
print('stats done')
