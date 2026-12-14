import pyarrow.parquet as pq, pyarrow.csv as pcsv, pyarrow as pa, pyarrow.compute as pc, numpy as np, gzip, json, collections, sys
D='/workspace/gb14_release'; O=D+'/newfinal'; W=D+'/work'
L='/workspace/news_geo_90d/labels/final/labels.parquet'
TOP16={'cyber','terrorism','war_conflict','geopolitics','crime','protest','elections','local_politics','migration','disaster','environment','health','economy','tech','religion','other'}
EXP=['id','url','title','topic','subtype','alt','actor_country','target_country','relation','tone','entities','conf']
C=collections.Counter(); topics=collections.Counter(); idarr=[]
p=pq.ParquetFile(O+'/labels.parquet'); orig=pq.ParquetFile(L)
C['parquet_rows']=p.metadata.num_rows
for g in range(p.metadata.num_row_groups):
    t=p.read_row_group(g); u=t.column('url')
    C['url_null']+=u.null_count; C['url_empty']+=pc.sum(pc.equal(u,'')).as_py() or 0
    C['url_not_http']+=t.num_rows-(pc.sum(pc.starts_with(u,'http')).as_py() or 0)
    for x in pc.value_counts(t.column('topic')).to_pylist(): topics[x['values']]+=x['counts']
    C['topic_prob_null']+=t.column('topic_prob').null_count
    tt=t.column('title'); C['title_missing']+=tt.null_count+(pc.sum(pc.equal(pc.fill_null(tt,''),'')).as_py() or 0)
    C['model_not_teacher']+=t.num_rows-(pc.sum(pc.equal(t.column('model'),'teacher')).as_py() or 0)
    idarr.append(np.array([int(x,16) for x in t.column('id').to_pylist()],dtype=np.uint64))
ids=np.concatenate(idarr); C['unique_ids']=int(len(np.unique(ids)))
C['topic_invalid']=sum(1 for k in topics if k not in TOP16)
# order/subset check against original row groups (same grouping of 10 RGs per shard is not preserved in parquet RGs, so check via kept_rg files)
sub=0; ordok=True
for g in range(100):
    k=pq.read_table('%s/kept_rg_%03d.parquet'%(W,g),columns=['id']).column('id'); o=orig.read_row_group(g,columns=['id']).column('id')
    idx=pc.index_in(k,value_set=o)
    if idx.null_count: sub+=1
    a=np.array(idx.to_pylist()); 
    if len(a)>1 and not (np.diff(a)>0).all(): ordok=False
C['rg_with_ids_not_in_original']=sub; C['order_preserved']=ordok
# csv shards vs parquet
pos=0; pt=None; rowsf=0
for s in range(10):
    n=0
    with gzip.open('%s/labels_%02d.csv.gz'%(O,s),'rb') as f:
        rd=pcsv.open_csv(f, read_options=pcsv.ReadOptions(block_size=64<<20), convert_options=pcsv.ConvertOptions(column_types={c:pa.string() for c in EXP}, strings_can_be_null=False))
        if rd.schema.names!=EXP: C['bad_header']+=1
        for b in rd:
            t=pa.Table.from_batches([b]); k=t.num_rows; n+=k
            ids_csv=np.array([int(x,16) for x in t.column('id').to_pylist()],dtype=np.uint64)
            if not np.array_equal(ids_csv, ids[pos:pos+k]): C['csv_id_mismatch']+=1
            pos+=k
            C['csv_url_not_http']+=k-(pc.sum(pc.starts_with(t.column('url'),'http')).as_py() or 0)
            C['csv_title_missing']+=pc.sum(pc.equal(t.column('title'),'')).as_py() or 0
    C['csv_shard_%02d_rows'%s]=n; rowsf+=n
C['csv_rows_total']=rowsf
# content equality csv vs parquet for urls/titles by streaming again
pit=p.iter_batches(batch_size=500000, columns=['id','url','title','topic','conf']); 
buf=None
for s in range(10):
    with gzip.open('%s/labels_%02d.csv.gz'%(O,s),'rb') as f:
        rd=pcsv.open_csv(f, read_options=pcsv.ReadOptions(block_size=64<<20), convert_options=pcsv.ConvertOptions(column_types={c:pa.string() for c in EXP}, strings_can_be_null=False))
        for b in rd:
            t=pa.Table.from_batches([b])
            need=t.num_rows; got=0
            while got<need:
                if buf is None or buf.num_rows==0: buf=pa.Table.from_batches([next(pit)])
                k=min(need-got,buf.num_rows); a=t.slice(got,k); q=buf.slice(0,k); buf=buf.slice(k)
                for c in ('id','url','topic','conf'):
                    if not a.column(c).combine_chunks().equals(q.column(c).combine_chunks()): C['csv_vs_parquet_diff_'+c]+=1
                qt=pc.utf8_trim_whitespace(pc.replace_substring_regex(pc.fill_null(q.column('title'),''),'[\\r\\n]+',' '))
                C['csv_vs_parquet_title_diff']+=pc.sum(pc.not_equal(a.column('title'),qt)).as_py() or 0
                got+=k
res={'counts':dict(C),'topics':dict(topics)}
json.dump(res,open(D+'/validate_new.json','w'),indent=1); print(json.dumps(res,indent=1))
