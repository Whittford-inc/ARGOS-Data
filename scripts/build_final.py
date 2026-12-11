#!/usr/bin/env python3
# Final assembly with DuckDB: dedupe, merge CAMEO extras, fallback geo, RSS supplement, outputs.
import duckdb, csv, json, os, sys, time
BASE='/workspace/news_geo_90d'; OUT=BASE
os.chdir(BASE)
con=duckdb.connect(f'{BASE}/meta/work.duckdb')
con.execute("SET memory_limit='9GB'; SET threads=8; SET temp_directory='/workspace/news_geo_90d/meta/duck_tmp'; SET preserve_insertion_order=false; SET lambda_syntax='ENABLE_SINGLE_ARROW'")
def log(*a): print(time.strftime('%H:%M:%S'),*a,flush=True)
# country map + regions
MIDEAST_EXTRA={'IR'}; CAUCASUS={'AM','AZ','GE'}
rows=[]
for r in csv.DictReader(open('meta/country-codes.csv',encoding='utf-8')):
    iso=r['ISO3166-1-Alpha-2']; 
    if not iso: continue
    sub=r['Sub-region Name']; inter=r['Intermediate Region Name']; reg=r['Region Name']
    if iso in MIDEAST_EXTRA: region='Middle East'
    elif iso in CAUCASUS: region='Central Asia and Caucasus'
    elif sub=='Western Asia': region='Middle East'
    elif sub=='Northern Africa' and iso in ('EG','LY','TN','DZ','MA','SD','EH'): region='Africa'
    elif reg=='Africa': region='Africa'
    elif sub=='Latin America and the Caribbean': region='Latin America and Caribbean'
    elif sub=='Northern America': region='North America'
    elif sub=='Southern Asia': region='South Asia'
    elif sub=='Eastern Asia': region='East Asia'
    elif sub=='South-eastern Asia': region='Southeast Asia'
    elif sub=='Central Asia': region='Central Asia and Caucasus'
    elif reg=='Europe': region='Europe'
    elif reg=='Oceania': region='Oceania'
    else: region='Other'
    name=r['CLDR display name'] or r['official_name_en']
    for f in (r['FIPS'] or '').split(','):
        f=f.strip()
        if f: rows.append((f,iso,name,region))
con.execute("CREATE OR REPLACE TABLE cmap(fips VARCHAR, iso VARCHAR, cname VARCHAR, region VARCHAR)")
con.executemany("INSERT INTO cmap VALUES (?,?,?,?)", rows)
con.execute("CREATE OR REPLACE TABLE cmap1 AS SELECT fips, any_value(iso) iso, any_value(cname) cname, any_value(region) region FROM cmap GROUP BY fips")
step=sys.argv[1] if len(sys.argv)>1 else 'all'
if step in ('all','exp'):
    log('exp agg')
    con.execute(r"""CREATE OR REPLACE TABLE exp AS
    WITH e AS (SELECT url, root, geo_type, geo_name, geo_cc, geo_adm1, TRY_CAST(lat AS DOUBLE) lat, TRY_CAST(lon AS DOUBLE) lon, a1cc, a2cc, dateadded,
       CASE WHEN filename LIKE '%exp_tr%' THEN 'tr' ELSE 'en' END st
       FROM read_parquet('parts/exp_*/*.parquet', filename=true) WHERE url LIKE 'http%'),
    g AS (SELECT url, geo_type, geo_name, geo_cc, geo_adm1, lat, lon, count(*) n FROM e WHERE lat IS NOT NULL AND geo_name<>'' GROUP BY ALL),
    gb AS (SELECT url, arg_max(struct_pack(geo_type:=geo_type, geo_name:=geo_name, geo_cc:=geo_cc, geo_adm1:=geo_adm1, lat:=lat, lon:=lon), n) best FROM g GROUP BY url),
    a AS (SELECT url, min(dateadded) d, min(st) st,
       list_distinct(list(CASE WHEN root='14' THEN 'protest' WHEN root IN ('18','19','20') THEN 'war_conflict'
            WHEN root IN ('03','04','05','06','16','17') AND a1cc<>'' AND a2cc<>'' AND a1cc<>a2cc THEN 'geopolitics' END)) extra
       FROM e GROUP BY url)
    SELECT a.url, a.d, a.st, list_filter(a.extra, x -> x IS NOT NULL) extra, gb.best FROM a LEFT JOIN gb USING(url)""")
    log('exp rows', con.execute('select count(*) from exp').fetchone())
if step in ('all','gkg'):
    log('gkg dedupe')
    con.execute("""CREATE OR REPLACE TABLE gk AS SELECT * FROM read_parquet('enriched/*.parquet')
       QUALIFY row_number() OVER (PARTITION BY url ORDER BY published_utc, source_dataset)=1""")
    log('gk rows', con.execute('select count(*) from gk').fetchone())
if step in ('all','merge','from_merge'):
    log('merge')
    con.execute(r"""CREATE OR REPLACE TABLE merged AS
    WITH j AS (
      SELECT g.url, g.title, g.published_utc, g.source_domain, g.language,
        list_distinct(string_split(g.categories,';') || coalesce(x.extra, [])) cats,
        CASE WHEN g.lat IS NOT NULL THEN g.primary_place ELSE x.best.geo_name END primary_place,
        CASE WHEN g.lat IS NOT NULL THEN g.country_fips ELSE x.best.geo_cc END fips,
        CASE WHEN g.lat IS NOT NULL THEN g.adm1 ELSE x.best.geo_adm1 END adm1,
        CASE WHEN g.lat IS NOT NULL THEN g.lat ELSE x.best.lat END lat,
        CASE WHEN g.lat IS NOT NULL THEN g.lon ELSE x.best.lon END lon,
        CASE WHEN g.lat IS NOT NULL THEN g.all_locations ELSE x.best.geo_name || ' [' || round(x.best.lat,4) || ',' || round(x.best.lon,4) || ']' END all_locations,
        g.themes, g.tone, CASE WHEN g.lat IS NOT NULL THEN g.place_type END place_type,
        CASE WHEN g.lat IS NOT NULL THEN 'gdelt' WHEN x.best.lat IS NOT NULL THEN 'gdelt_event' END geotag_method,
        g.source_dataset
      FROM gk g LEFT JOIN exp x USING(url)
      UNION ALL
      SELECT x.url, NULL, strftime(strptime(x.d,'%Y%m%d%H%M%S'),'%Y-%m-%dT%H:%M:%SZ'), regexp_extract(x.url,'^https?://(?:www\.)?([^/:]+)',1), NULL,
        x.extra, x.best.geo_name, x.best.geo_cc, x.best.geo_adm1, x.best.lat, x.best.lon,
        x.best.geo_name || ' [' || round(x.best.lat,4) || ',' || round(x.best.lon,4) || ']', NULL, NULL, NULL,
        CASE WHEN x.best.lat IS NOT NULL THEN 'gdelt_event' END,
        CASE WHEN x.st='tr' THEN 'gdelt_events_translingual' ELSE 'gdelt_events' END
      FROM exp x ANTI JOIN gk g USING(url))
    SELECT j.* EXCLUDE(cats, fips), 
      CASE WHEN len(list_filter(cats, c -> c<>'other'))>0 THEN array_to_string(list_sort(list_filter(cats, c -> c<>'other')),';') ELSE 'other' END categories,
      m.iso country_code, m.cname country_name, coalesce(m.region, CASE WHEN j.fips IS NOT NULL THEN 'Other/Unmapped' END) region, j.fips country_fips
    FROM j LEFT JOIN cmap1 m ON m.fips=j.fips""")
    log('merged', con.execute('select count(*), count(lat) from merged').fetchone())

if step in ('all','rss','from_merge'):
    import glob, re
    log('rss geotag')
    items={}
    for f in sorted(glob.glob('rss/items_*.jsonl')):
        for ln in open(f):
            it=json.loads(ln); items.setdefault(it['url'],it)
    # gazetteer derived from GDELT-geocoded places in this dataset
    gz=con.execute(r"""WITH p AS (SELECT split_part(primary_place,',',1) short, primary_place, country_fips fips, adm1, lat, lon, count(*) n
          FROM merged WHERE geotag_method='gdelt' AND primary_place IS NOT NULL GROUP BY ALL)
       SELECT short, arg_max(primary_place,n), arg_max(fips,n), arg_max(adm1,n), arg_max(lat,n), arg_max(lon,n), sum(n) FROM p GROUP BY short HAVING sum(n)>=30""").fetchall()
    STOP=set('Best Mobile Reading Nice March May Bath Most Media Live Victory Unity Liberty Independence Union Friendly Normal Hope Paradise Eagle Opportunity Sale Of The New Royal Central Grand Capital Republic Federal National State Home Island Valley Lake Mountain Port Fort Mount Market'.split())
    gaz={}
    for short,full,fips,adm1,lat,lon,n in gz:
        if not short or len(short)<4 or short in STOP: continue
        gaz[short]=(full,fips,adm1,lat,lon)
    # countries: centroid = most common GDELT country-level coordinate
    cc=con.execute("""SELECT country_fips, arg_max(lat,n), arg_max(lon,n) FROM (SELECT country_fips, lat, lon, count(*) n FROM merged WHERE place_type='1' GROUP BY ALL) GROUP BY 1""").fetchall()
    cen={f:(la,lo) for f,la,lo in cc}
    for f,iso,name,region in con.execute('select * from cmap1').fetchall():
        if f in cen and name: gaz.setdefault(name,(name,f,f,cen[f][0],cen[f][1]))
    maxw=max(len(k.split()) for k in gaz)
    tok=re.compile(r"[A-Z\u00C0-\u00DE][\w\u00C0-\u024F'\-]*(?:\s+(?:de|del|da|do|al|el|la|of)?\s*[A-Z\u00C0-\u00DE][\w\u00C0-\u024F'\-]*)*")
    def geotag(text):
        if not text: return None
        words=re.findall(r"[\w\u00C0-\u024F'\-]+", text)
        best=None
        for i in range(len(words)):
            for w in range(min(maxw,4),0,-1):
                cand=' '.join(words[i:i+w])
                if cand in gaz and cand[0].isupper():
                    hit=gaz[cand]
                    # prefer sub-national place over country name, else first hit
                    if best is None or (best[1]==best[2] and hit[1]!=hit[2]): best=hit
                    break
            if best and best[1]!=best[2]: break
        return best
    KW=[('cyber',r'cyber|hack|ransomware|malware|data breach|phishing|ciberataque|cyberattaque'),('tech',r'\bAI\b|artificial intelligence|tech|software|chip|semiconductor|smartphone|startup|robot|satellite|internet'),
        ('war_conflict',r'\bwar\b|military|troops|airstrike|missile|drone strike|shelling|ceasefire|guerra|guerre|Krieg'),('terrorism',r'terror|jihad|extremis'),
        ('crime',r'murder|arrest|police|crime|criminal|shooting|robbery|fraud|trafficking|cartel|gang|corruption|polic[ií]a|crimen'),('health',r'health|hospital|disease|outbreak|vaccine|virus|cancer|medical|sa[uú]de|salud|sant[eé]'),
        ('religion',r'church|mosque|temple|pope|religio|christian|muslim|islam|jewish|hindu|buddhis|bishop|imam|priest|faith|igreja|iglesia|[ée]glise'),
        ('economy',r'econom|inflation|market|trade|tariff|budget|GDP|bank|stocks|jobs|unemploy|investment|econom[ií]a|[ée]conomie'),('disaster',r'earthquake|flood|cyclone|hurricane|typhoon|wildfire|landslide|eruption|disaster|storm|drought'),
        ('environment',r'climate|environment|pollution|emissions|deforest|biodiversity|COP3'),('migration',r'migra|refugee|asylum|deport|border'),('protest',r'protest|demonstrat|riot|strike|march'),
        ('elections',r'election|vote|ballot|poll\b|referendum|candidate|elecci|[ée]lection'),('geopolitics',r'sanction|diplomat|summit|treaty|foreign minister|bilateral|NATO|United Nations|\bUN\b|alliance'),
        ('local_politics',r'mayor|governor|city council|municipal|county|state legislature|prefeit|alcald|maire')]
    KW=[(c,re.compile(p,re.I)) for c,p in KW]
    FEEDCAT={'Cyber':'cyber','Tech':'tech','Religion':'religion'}
    LANG={'Folha de S.Paulo':'por','G1 Globo':'por','La Nacion Argentina':'spa','Infobae America':'spa','Le Monde':'fra','RFI Afrique':'fra','Tagesschau':'deu','ANSA':'ita'}
    recs=[]
    for u,it in items.items():
        txt=' '.join(x for x in (it.get('title'),it.get('desc')) if x)
        g=geotag(it.get('title')) or geotag(it.get('desc'))
        cats=sorted({c for c,rx in KW if rx.search(txt)} | ({FEEDCAT[it['feed_region']]} if it['feed_region'] in FEEDCAT else set())) or ['other']
        p=it.get('published_utc')
        recs.append((u,it.get('title'),(f'{p[0:4]}-{p[4:6]}-{p[6:8]}T{p[8:10]}:{p[10:12]}:{p[12:14]}Z' if p else None),it.get('source_domain'),LANG.get(it['feed'],'eng'),
            g[0] if g else None, g[1] if g else None, g[2] if g else None, g[3] if g else None, g[4] if g else None, ';'.join(cats), (it.get('desc') or '')[:300], 'rss:'+it['feed']))
    con.execute("CREATE OR REPLACE TABLE rssg(url VARCHAR,title VARCHAR,published_utc VARCHAR,source_domain VARCHAR,language VARCHAR,primary_place VARCHAR,fips VARCHAR,adm1 VARCHAR,lat DOUBLE,lon DOUBLE,categories VARCHAR,snippet VARCHAR,feed VARCHAR)")
    con.executemany("INSERT INTO rssg VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",recs)
    log('rss items',len(recs),'geotagged',sum(1 for r in recs if r[8] is not None),'gazetteer size',len(gaz))

if step in ('all','final','from_merge'):
    log('final table')
    con.execute(r"""CREATE OR REPLACE TABLE final AS
    WITH u AS (
      SELECT url,title,published_utc,source_domain,categories,primary_place,country_code,country_name,region,adm1,lat,lon,all_locations,themes,tone,language,geotag_method,source_dataset,NULL::VARCHAR snippet FROM merged
      UNION ALL
      SELECT r.url,r.title,r.published_utc,r.source_domain,r.categories,r.primary_place,m.iso,m.cname,m.region,r.adm1,r.lat,r.lon,
        r.primary_place || ' [' || round(r.lat,4) || ',' || round(r.lon,4) || ']', NULL, NULL, r.language, 'gazetteer', 'rss_feed', r.snippet
      FROM rssg r LEFT JOIN cmap1 m ON m.fips=r.fips ANTI JOIN merged g ON g.url=r.url)
    SELECT * FROM u WHERE lat IS NOT NULL AND lon IS NOT NULL AND published_utc BETWEEN '2026-09-11T04:00:00Z' AND '2026-12-11T04:59:59Z'
    ORDER BY published_utc""")
    log('final', con.execute('select count(*), count(distinct url) from final').fetchone())

COLS="url,title,published_utc,source_domain,categories,primary_place,country_code,adm1,lat,lon,all_locations,themes,tone,geotag_method,source_dataset,country_name,region,language,snippet"
CATS=['geopolitics','local_politics','war_conflict','crime','health','religion','cyber','tech','economy','disaster','environment','terrorism','protest','elections','migration','other']
if step in ('all','outputs','from_merge','outputs_only'):
    log('write parquet/csv')
    con.execute(f"COPY (SELECT {COLS} FROM final) TO 'articles_90d.parquet' (FORMAT PARQUET, COMPRESSION ZSTD, ROW_GROUP_SIZE 200000)")
    con.execute(f"COPY (SELECT {COLS} FROM final) TO 'articles_90d.csv.gz' (HEADER, COMPRESSION GZIP)")
    os.makedirs('by_category',exist_ok=True)
    for c in CATS:
        con.execute(f"COPY (SELECT {COLS} FROM final WHERE list_contains(string_split(categories,';'),'{c}')) TO 'by_category/{c}.csv.gz' (HEADER, COMPRESSION GZIP)")
        log('cat',c)
    log('geojson sample')
    con.execute("""CREATE OR REPLACE TEMP TABLE rk AS SELECT url,title,published_utc,source_domain,categories,primary_place,country_code,region,language,lat,lon,geotag_method,
        row_number() OVER (PARTITION BY substr(published_utc,1,10), region, split_part(categories,';',1) ORDER BY hash(url)) r FROM final""")
    lo,hi=1,100000
    while lo<hi:
        mid=(lo+hi+1)//2
        if con.execute(f'select count(*) from rk where r<={mid}').fetchone()[0]<=50000: lo=mid
        else: hi=mid-1
    rows=con.execute(f'select * exclude(r) from rk where r<={lo}').fetchall()
    names=[d[0] for d in con.description]
    with open('articles_90d_sample.geojson','w') as f:
        f.write('{"type":"FeatureCollection","features":[\n')
        for i,row in enumerate(rows):
            p=dict(zip(names,row)); lat=p.pop('lat'); lon=p.pop('lon')
            f.write((',\n' if i else '')+json.dumps({'type':'Feature','geometry':{'type':'Point','coordinates':[round(lon,5),round(lat,5)]},'properties':p},ensure_ascii=False))
        f.write('\n]}\n')
    log('geojson rows',len(rows),'cap per day/region/category',lo)
