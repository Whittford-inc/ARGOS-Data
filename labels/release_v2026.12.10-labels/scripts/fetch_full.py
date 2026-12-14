# Resumable full fetch of page titles for rows with missing titles.
# Same rules as fetch_titles.py: robots.txt respected per domain, <=2 req/s per domain, 32 workers, 10 s timeout,
# UA news-geo-research/1.0, first ~64 KB only, html-unescape. Checkpoint = append-only JSONL, one line per finished URL.
import os, sys, csv, json, time, threading, re, html, signal, collections
import urllib.robotparser as rp
from urllib.parse import urlsplit
from concurrent.futures import ThreadPoolExecutor
import requests
from bs4 import BeautifulSoup
from charset_normalizer import from_bytes
import pyarrow.parquet as pq

D='/workspace/gb14_release'
CKPT=D+'/fetch_full_ckpt.jsonl'; RCACHE=D+'/fetch_full_robots'; STATUS=D+'/fetch_full_status.txt'
os.makedirs(RCACHE, exist_ok=True)
UA='news-geo-research/1.0'; TIMEOUT=10; MAXB=65536; MIN_INTERVAL=0.5; WORKERS=int(os.environ.get('WORKERS','32'))
csv.field_size_limit(10**9)

rows=pq.read_table(D+'/missing_titles.parquet').to_pylist()
done={}
def load_ckpt():
    if os.path.exists(CKPT):
        with open(CKPT) as f:
            for line in f:
                try: r=json.loads(line); done[r['url']]=r
                except Exception: pass
load_ckpt()
# seed with the 500-row sample (same settings), so those pages are not requested twice
if not os.path.exists(CKPT) and os.path.exists(D+'/fetch_sample500_log.csv'):
    with open(D+'/fetch_sample500_log.csv', newline='') as f, open(CKPT,'a') as o:
        for r in csv.DictReader(f):
            r['seeded_from_sample']=True; o.write(json.dumps(r, ensure_ascii=False)+'\n'); done[r['url']]=r
todo=[r for r in rows if r['url'] not in done]
bydom=collections.defaultdict(list)
for r in todo: bydom[urlsplit(r['url']).netloc.lower()].append(r)

ck_lock=threading.Lock(); ck=open(CKPT,'a')
robots={}; rlock=threading.Lock()
dom_last={}; dlocks={d:threading.Lock() for d in bydom}
sess_local=threading.local()
stop=threading.Event()
def sess():
    if not hasattr(sess_local,'s'):
        s=requests.Session(); s.headers['User-Agent']=UA; sess_local.s=s
    return sess_local.s
dom_interval={}
def crawl_delay(p):
    ds=[]
    for ua in (UA, '*'):
        try:
            v=p.crawl_delay(ua)
            if v is not None: ds.append(float(v))
        except Exception: pass
    try:
        rr=p.request_rate(UA) or p.request_rate('*')
        if rr and rr.requests: ds.append(float(rr.seconds)/float(rr.requests))
    except Exception: pass
    return max(ds) if ds else 0.0
def throttle(dom):
    iv=max(MIN_INTERVAL, dom_interval.get(dom,0))
    with dlocks[dom]:
        now=time.monotonic(); wait=dom_last.get(dom,0)+iv-now
        if wait>0: time.sleep(wait)
        dom_last[dom]=time.monotonic()
def safe(dom): return re.sub(r'[^A-Za-z0-9._-]','_',dom)
def get_robots(dom, scheme):
    with rlock:
        if dom in robots: return robots[dom]
    fn=os.path.join(RCACHE, safe(dom)+'.json')
    if os.path.exists(fn):
        try:
            c=json.load(open(fn)); status=c['status']
            p=rp.RobotFileParser()
            if c.get('disallow_all'): p.disallow_all=True
            elif c.get('allow_all'): p.allow_all=True
            else: p.parse(c.get('text','').splitlines())
            dom_interval[dom]=crawl_delay(p)
            with rlock: robots[dom]=(p,status)
            return p,status
        except Exception: pass
    throttle(dom)
    p=rp.RobotFileParser(); status='?'; c={'status':None}
    try:
        r=sess().get(f'{scheme}://{dom}/robots.txt', timeout=TIMEOUT, allow_redirects=True)
        status=r.status_code
        if r.status_code in (401,403): p.disallow_all=True; c['disallow_all']=True
        elif 400<=r.status_code<500: p.allow_all=True; c['allow_all']=True
        elif r.status_code>=500: p.disallow_all=True; status=f'{r.status_code}_5xx_skip'; c['disallow_all']=True
        else:
            txt=r.text[:500000]; p.parse(txt.splitlines()); c['text']=txt
        c['status']=status
        json.dump(c, open(fn+'.tmp','w')); os.replace(fn+'.tmp', fn)
    except Exception as e:
        status='err:'+type(e).__name__; p.disallow_all=True   # not cached: retried on next run only for unfinished URLs
    dom_interval[dom]=crawl_delay(p)
    with rlock: robots[dom]=(p,status)
    return p,status

BAD=re.compile(r'^(access denied|403 forbidden|404.*|just a moment\.\.\.|attention required.*|robot check|page not found.*|error.*|home|untitled.*)$', re.I)
def extract(content, ctype):
    m=re.search(r'charset=["\']?([\w\-]+)', ctype or '', re.I)
    if not m:
        m=re.search(rb'charset=["\']?([\w\-]+)', content[:8192], re.I); enc=m.group(1).decode() if m else None
    else: enc=m.group(1)
    if not enc:
        try:
            b=from_bytes(content).best(); enc=b.encoding if b else None
        except Exception: enc=None
    try: text=content.decode(enc or 'utf-8', errors='replace')
    except LookupError: text=content.decode('utf-8', errors='replace')
    soup=BeautifulSoup(text, 'lxml')
    cands=[]
    for prop in ('og:title','twitter:title'):
        t=soup.find('meta', attrs={'property':prop}) or soup.find('meta', attrs={'name':prop})
        if t and t.get('content'): cands.append((prop, t['content']))
    if soup.title is not None:
        s=soup.title.string or soup.title.get_text()
        if s: cands.append(('title', s))
    order={'title':0,'og:title':1,'twitter:title':2}
    for src,v in sorted(cands, key=lambda x: order[x[0]]):
        v=re.sub(r'\s+',' ', html.unescape(v)).strip()
        if v and not BAD.match(v): return v, src
    return None, None

def fetch(r):
    url=r['url']; sp=urlsplit(url); dom=sp.netloc.lower()
    res={'id':r['id'],'url':url,'title':'','title_from':'','status':'','http':'','robots':''}
    p,rst=get_robots(dom, sp.scheme); res['robots']=str(rst)
    if not p.can_fetch(UA, url) or not p.can_fetch('*', url):
        res['status']='robots_unavailable' if (str(rst).startswith('err') or '5xx' in str(rst)) else 'robots_disallowed'; return res
    throttle(dom)
    try:
        with sess().get(url, timeout=TIMEOUT, stream=True, allow_redirects=True) as resp:
            res['http']=str(resp.status_code)
            if resp.status_code!=200: res['status']='http_%d'%resp.status_code; return res
            ct=resp.headers.get('Content-Type','')
            if ct and not re.search(r'html|xml|text/plain', ct, re.I): res['status']='not_html'; return res
            buf=b''
            for chunk in resp.iter_content(8192):
                buf+=chunk
                if len(buf)>=MAXB: break
                if b'</title>' in buf.lower() and len(buf)>4096: break
    except Exception as e:
        res['status']='err:'+type(e).__name__; return res
    try: t,src=extract(buf[:MAXB], ct)
    except Exception as e: t,src=None,None; res['status']='parse_err:'+type(e).__name__
    if t: res.update(title=t, title_from=src, status='ok')
    elif not res['status']: res['status']='no_title'
    return res

def save(res):
    with ck_lock:
        ck.write(json.dumps(res, ensure_ascii=False)+'\n'); ck.flush()
        done[res['url']]=res

def run_dom(d):
    for r in bydom[d]:
        if stop.is_set(): return
        try: res=fetch(r)
        except Exception as e: res={'id':r['id'],'url':r['url'],'title':'','title_from':'','status':'internal_err:'+type(e).__name__,'http':'','robots':''}
        save(res)

def on_term(sig, frm): stop.set()
signal.signal(signal.SIGTERM, on_term); signal.signal(signal.SIGINT, on_term)
t0=time.time(); start_done=len(done); total=len(rows)
def status_writer():
    while not stop.is_set():
        n=len(done); el=time.time()-t0; rate=(n-start_done)/el if el>0 else 0
        c=collections.Counter(v['status'] for v in list(done.values()))
        eta=(total-n)/rate/60 if rate>0 else -1
        with open(STATUS+'.tmp','w') as f:
            f.write(f"state: RUNNING\npid: {os.getpid()}\ndone: {n}/{total}\nok: {c.get('ok',0)}\nrate_rows_per_s: {rate:.2f}\neta_min: {eta:.0f}\nupdated: {time.strftime('%Y-%m-%d %H:%M:%S ET')}\nstatus_counts: {json.dumps(dict(c.most_common()))}\n")
        os.replace(STATUS+'.tmp', STATUS)
        time.sleep(20)
threading.Thread(target=status_writer, daemon=True).start()
print(time.strftime('%H:%M:%S'), 'start; already done', start_done, 'todo', len(todo), 'domains', len(bydom), flush=True)
with ThreadPoolExecutor(WORKERS) as ex:
    list(ex.map(run_dom, sorted(bydom, key=lambda d: -len(bydom[d]))))
stop.set(); ck.close()
n=len(done); c=collections.Counter(v['status'] for v in list(done.values()))
state='DONE' if n>=total else 'STOPPED'
with open(STATUS,'w') as f:
    f.write(f"state: {state}\npid: {os.getpid()}\ndone: {n}/{total}\nok: {c.get('ok',0)}\nupdated: {time.strftime('%Y-%m-%d %H:%M:%S ET')}\nstatus_counts: {json.dumps(dict(c.most_common()))}\n")
print(time.strftime('%H:%M:%S'), state, n, '/', total, flush=True)
