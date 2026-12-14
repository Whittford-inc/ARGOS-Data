# Stage B: write new csv.gz shards + labels.parquet from filtered row groups (work/kept_rg_*.parquet). Never touches labels/final.
import os, csv, gzip, json, sys, time, glob
import pyarrow as pa, pyarrow.parquet as pq
D='/workspace/gb14_release'; W=D+'/work'; O=D+'/newfinal'; os.makedirs(O,exist_ok=True)
COLS=['id','url','title','topic','subtype','alt','actor_country','target_country','relation','tone','entities','conf']
pw=None; shard_rows={}; t0=time.time()
for s in range(10):
    fn='%s/labels_%02d.csv.gz'%(O,s); fo=gzip.open(fn+'.tmp','wt',compresslevel=6,newline='',encoding='utf-8'); cw=csv.writer(fo); cw.writerow(COLS); n=0
    for g in range(s*10,s*10+10):
        T=pq.read_table('%s/kept_rg_%03d.parquet'%(W,g))
        if pw is None: pw=pq.ParquetWriter(O+'/labels.parquet.tmp', T.schema, compression='zstd')
        pw.write_table(T)
        d={c:T.column(c).to_pylist() for c in COLS}
        for i in range(T.num_rows):
            cw.writerow([d['id'][i],d['url'][i],(d['title'][i] or '').replace('\r',' ').replace('\n',' ').strip()]+[d[c][i] if c!='tone' else str(d[c][i]) for c in COLS[3:]])
        n+=T.num_rows
    fo.close(); os.replace(fn+'.tmp',fn); shard_rows[os.path.basename(fn)]=n; print('shard',s,n,round(time.time()-t0),flush=True)
pw.close(); os.replace(O+'/labels.parquet.tmp',O+'/labels.parquet')
json.dump({'shard_rows':shard_rows,'total':sum(shard_rows.values())}, open(O+'/shard_rows.json','w'), indent=1)
print('STAGE_B_DONE',sum(shard_rows.values()),flush=True)
