#!/bin/bash
set -euo pipefail
cd /workspace/gb14_release
N=newfinal
# dropped rows
{ echo "id,url,title,rule"; for i in $(seq -w 0 99); do cat work/dropped_rg_0$i.csv; done; } | python3 -c "
import sys,csv
r=csv.reader(sys.stdin); w=csv.writer(sys.stdout,lineterminator='\n')
hdr=next(r); w.writerow(hdr); n=0
for row in r:
    if row==hdr: continue
    w.writerow(row); n+=1
print('dropped rows written',n, file=sys.stderr)
" | gzip -6 > $N/filter_dropped.csv.gz.tmp
mv $N/filter_dropped.csv.gz.tmp $N/filter_dropped.csv.gz
# recovered titles restricted to kept rows
nice -n 10 python3 - <<'PY'
import duckdb
c=duckdb.connect(); c.execute("SET memory_limit='3GB'"); c.execute("SET temp_directory='/workspace/gb14_release/duck_tmp'"); c.execute("SET threads=2")
N='/workspace/gb14_release/newfinal'
c.execute("CREATE TEMP TABLE f AS SELECT url,title FROM read_csv('/workspace/gb14_release/fetched_titles_full.csv', header=true, all_varchar=true)")
print('fetched', c.execute("select count(*), count(distinct url) from f").fetchone())
q="""COPY (SELECT f.url, f.title, 'page_fetch' AS source FROM (SELECT url, title FROM read_parquet('%s/labels.parquet')) k JOIN f USING (url) ORDER BY k.url)
TO '%s/titles_recovered.csv.tmp' (FORMAT csv, HEADER true)"""%(N,N)
c.execute(q)
print('recovered in kept', c.execute("select count(*) from read_csv('%s/titles_recovered.csv.tmp', header=true, all_varchar=true)"%N).fetchone())
print('kept rows whose title equals recovered', c.execute("select count(*) from read_parquet('%s/labels.parquet') k JOIN f USING (url) where k.title=f.title"%N).fetchone())
PY
mv $N/titles_recovered.csv.tmp $N/titles_recovered.csv
# split parquet
split -b 1500000000 -d -a 2 $N/labels.parquet $N/labels.parquet.part
cat $N/labels.parquet.part* | sha256sum > $N/rejoined.sha
sha256sum $N/labels.parquet
cat $N/rejoined.sha
cp /workspace/news_geo_90d/labels/gold_full.csv $N/gold_labels.csv
echo ASSETS_DONE
