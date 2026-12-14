import duckdb, time, os
D='/workspace/gb14_release'; os.makedirs(D+'/duck_tmp',exist_ok=True)
con=duckdb.connect(); con.execute(f"SET memory_limit='4GB'; SET threads=2; SET temp_directory='{D}/duck_tmp'; SET preserve_insertion_order=false")
RX=r"^TAX_FNCACT_(SINGERS?|ACTORS?|ACTRESS(ES)?|MUSICIANS?|ENTERTAINERS?|COMEDIANS?|FILM_DIRECTORS?|FILM_STARS?|ATHLETES?|FOOTBALLERS?|COACH(ES)?|PLAYERS?|RAPPERS?|POP_STARS?|SUPERMODELS?|FASHION_DESIGNERS?|COSTUME_DESIGNERS?|SPORTSMEN|SPORTSMAN|GOALKEEPERS?|STRIKERS?|MIDFIELDERS?|DEFENDERS?|QUARTERBACKS?|REFEREES?|SWIMMERS?|CYCLISTS?|BOXERS?|WRESTLERS?|GOLFERS?|CRICKETERS?|BATSMAN|BOWLERS?|TENNIS_PLAYERS?|DJS?|BANDLEADER|SONGWRITERS?|PRODUCERS?)$"
t0=time.time()
for kind in ('gkg_en','gkg_tr'):
    out=f"{D}/ent_scores_{kind}.parquet"
    if os.path.exists(out): continue
    con.execute(f"""COPY (
      WITH s AS (SELECT url, themes FROM read_parquet('/workspace/news_geo_90d/parts/{kind}/*.parquet') WHERE themes LIKE '%TAX_FNCACT_%'),
      e AS (SELECT url, unnest(string_split(themes,';')) AS th FROM s),
      k AS (SELECT url, regexp_extract(th,'^([^:]*)',1) AS k, TRY_CAST(regexp_extract(th,':(\\d+)$',1) AS INTEGER) AS n FROM e)
      SELECT url, sum(coalesce(n,1))::INTEGER AS ent FROM k WHERE regexp_matches(k,'{RX}') GROUP BY url
    ) TO '{out}.tmp' (FORMAT parquet)""")
    os.replace(out+'.tmp', out)
    print(kind,'done',round(time.time()-t0),flush=True)
print('ALL DONE',flush=True)
