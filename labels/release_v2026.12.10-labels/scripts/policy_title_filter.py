# Release rebuild: drop rows matching the live text policy (hourly_update.py logic) and rows with null/empty/whitespace title.
import re, os, csv, gzip, json
D='/workspace/gb14_release'; I=D+'/newfinal'; O=D+'/releasefinal'; os.makedirs(O,exist_ok=True)
import pyarrow as pa, pyarrow.parquet as pq
BANNED_CI=re.compile(r'bank.?of.?america|bankofamerica|merrill|cashpro',re.I)
BANNED_CS=re.compile(r'\b(BofA|BoA|BAC|BOFA)\b')
def banned(s): return bool(s) and (BANNED_CI.search(s) is not None or BANNED_CS.search(s) is not None)
src=open('/workspace/news_geo_90d/live/hourly_update.py').read()
assert "BANNED_CI=re.compile(r'bank.?of.?america|bankofamerica|merrill|cashpro',re.I)" in src
assert "BANNED_CS=re.compile(r'\\b(BofA|BoA|BAC|BOFA)\\b')" in src
def row_banned(vals): return banned(' '.join(str(v) for v in vals if v is not None))
def no_title(t): return t is None or str(t).strip()==''
COLS=['id','url','title','topic','subtype','alt','actor_country','target_country','relation','tone','entities','conf']
S={'policy_removed':0,'policy_removed_also_no_title':0,'no_title_removed':0,'input_rows':0}
removed_urls=set(); kept_ids_p=[]
p=pq.ParquetFile(I+'/labels.parquet'); pw=None
for g in range(p.metadata.num_row_groups):
    T=p.read_row_group(g)
    strcols=[c for c in T.schema.names if pa.types.is_string(T.schema.field(c).type) or pa.types.is_large_string(T.schema.field(c).type)]
    d={c:T.column(c).to_pylist() for c in strcols}
    mask=[]
    for i in range(T.num_rows):
        S['input_rows']+=1
        pol=row_banned([d[c][i] for c in strcols]); nt=no_title(d['title'][i])
        if pol:
            S['policy_removed']+=1; S['policy_removed_also_no_title']+=nt; removed_urls.add(d['url'][i]); mask.append(False)
        elif nt:
            S['no_title_removed']+=1; removed_urls.add(d['url'][i]); mask.append(False)
        else: mask.append(True)
    K=T.filter(pa.array(mask))
    if pw is None: pw=pq.ParquetWriter(O+'/labels.parquet.tmp', T.schema, compression='zstd')
    pw.write_table(K); kept_ids_p.extend(K.column('id').to_pylist())
    print('rg',g,T.num_rows,K.num_rows,flush=True)
pw.close(); os.replace(O+'/labels.parquet.tmp',O+'/labels.parquet')
C={'policy_removed':0,'policy_removed_also_no_title':0,'no_title_removed':0}
csv_ids=[]; shards={}
for s in range(10):
    n=0
    with gzip.open('%s/labels_%02d.csv.gz'%(I,s),'rt',encoding='utf-8',newline='') as fi, gzip.open('%s/labels_%02d.csv.gz.tmp'%(O,s),'wt',compresslevel=6,newline='',encoding='utf-8') as fo:
        rd=csv.reader(fi); w=csv.writer(fo); hdr=next(rd); assert hdr==COLS; w.writerow(hdr)
        ti=hdr.index('title')
        for row in rd:
            pol=row_banned(row); nt=no_title(row[ti])
            if pol: C['policy_removed']+=1; C['policy_removed_also_no_title']+=nt; continue
            if nt: C['no_title_removed']+=1; continue
            w.writerow(row); csv_ids.append(row[0]); n+=1
    os.replace('%s/labels_%02d.csv.gz.tmp'%(O,s),'%s/labels_%02d.csv.gz'%(O,s))
    shards['labels_%02d.csv.gz'%s]=n; print('shard',s,n,flush=True)
S['csv']=C; S['kept']=len(kept_ids_p); S['csv_matches_parquet_ids']=(csv_ids==kept_ids_p)
json.dump({'shard_rows':shards,'total':len(csv_ids)},open(O+'/shard_rows.json','w'),indent=1)
def filt_csv(src,dst):
    n=0; r=0
    with gzip.open(src,'rt',encoding='utf-8',newline='') as fi, gzip.open(dst+'.tmp','wt',encoding='utf-8',newline='') as fo:
        rd=csv.reader(fi); w=csv.writer(fo,lineterminator='\n'); w.writerow(next(rd))
        for row in rd:
            if row_banned(row): r+=1; continue
            w.writerow(row); n+=1
    os.replace(dst+'.tmp',dst); return {'kept':n,'removed_policy':r}
S['filter_dropped']=filt_csv(I+'/filter_dropped.csv.gz',O+'/filter_dropped.csv.gz')
import shutil; shutil.copyfile(I+'/gold_labels.csv',O+'/gold_labels.csv')  # policy removed 0 gold rows; keep bytes identical
n=0; rpol=0; rrel=0
with open(I+'/titles_recovered.csv',encoding='utf-8',newline='') as fi, open(O+'/titles_recovered.csv.tmp','w',encoding='utf-8',newline='') as fo:
    rd=csv.reader(fi); w=csv.writer(fo,lineterminator='\n'); hdr=next(rd); w.writerow(hdr); ui=hdr.index('url')
    for row in rd:
        if row_banned(row): rpol+=1; continue
        if row[ui] in removed_urls: rrel+=1; continue
        w.writerow(row); n+=1
os.replace(O+'/titles_recovered.csv.tmp',O+'/titles_recovered.csv')
S['titles_recovered']={'kept':n,'removed_policy':rpol,'removed_with_release_rows':rrel}
json.dump(S,open(D+'/release_filter_stats.json','w'),indent=1); print(json.dumps(S,indent=1)); print('RELEASE_FILTER_DONE',flush=True)
