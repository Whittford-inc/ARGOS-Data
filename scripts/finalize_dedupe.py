#!/usr/bin/env python3
# Replaces table final with the deduped/cleaned version (d3 -> junk filter -> html-unescaped titles).
import duckdb, json, html, time
con=duckdb.connect('/workspace/news_geo_90d/meta/work.duckdb')
con.execute("SET memory_limit='9GB'; SET threads=8; SET temp_directory='/workspace/news_geo_90d/meta/duck_tmp'; SET preserve_insertion_order=false; SET lambda_syntax='ENABLE_SINGLE_ARROW'")
q=lambda s: con.execute(s).fetchall()
junk=r"(^|/)(tags?|search|categor(y|ies)|topics?|authors?|labels?|keywords?|sections?|archives?|feeds?|rss|login|subscribe|newsletters?|contact|about|privacy|terms)(/[^/0-9]{0,40})?/?$|/page/[0-9]+/?$"
con.execute(f"""CREATE OR REPLACE TABLE d4 AS SELECT * FROM d3 WHERE NOT ((p2 IN ('','/') AND q2='') OR regexp_matches(lower(p2), '{junk}') OR (regexp_matches(lower(p2),'/(search|index)\\.(php|html?|aspx?)$') AND q2='') OR regexp_matches(lower(q2),'(^|&)(q|s|query|search|keyword|keywords|tag|searchterm)='))""")
st=json.load(open('/workspace/news_geo_90d/meta/dedupe_stats.json'))
st['after_junk_filter']=dict(q("select source_dataset,count(*) from d4 group by 1"))
json.dump(st,open('/workspace/news_geo_90d/meta/dedupe_stats.json','w'),indent=1)
print(st['after_junk_filter'],flush=True)
def unesc(s): return html.unescape(s) if s is not None and '&' in s else s
con.create_function('unesc', unesc, ['VARCHAR'], 'VARCHAR', null_handling='special')
con.execute("ALTER TABLE final RENAME TO final_raw") if q("select count(*) from information_schema.tables where table_name='final_raw'")[0][0]==0 else con.execute("DROP TABLE IF EXISTS final")
con.execute("""CREATE TABLE final AS SELECT url,unesc(title) title,published_utc,source_domain,categories,primary_place,country_code,country_name,region,adm1,lat,lon,all_locations,themes,tone,language,geotag_method,source_dataset,snippet
   FROM d4 ORDER BY published_utc""")
print('final', q('select count(*), count(distinct url) from final'), flush=True)
