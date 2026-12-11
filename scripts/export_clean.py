import duckdb, html
con=duckdb.connect('/workspace/news_geo_90d/meta/work.duckdb')
con.execute("SET memory_limit='9GB'; SET threads=8; SET temp_directory='/workspace/news_geo_90d/meta/duck_tmp'; SET preserve_insertion_order=false")
def unesc(s): return html.unescape(s) if s is not None and '&' in s else s
con.create_function('unesc', unesc, ['VARCHAR'], 'VARCHAR', null_handling='special')
con.execute("""COPY (SELECT url,unesc(title) title,published_utc,source_domain,categories,primary_place,country_code,country_name,region,adm1,lat,lon,all_locations,themes,tone,language,geotag_method,source_dataset,snippet FROM d4)
 TO '/workspace/news_geo_90d/meta/final_clean.parquet' (FORMAT PARQUET, COMPRESSION ZSTD)""")
print('exported', con.execute("select count(*) from '/workspace/news_geo_90d/meta/final_clean.parquet'").fetchone())
