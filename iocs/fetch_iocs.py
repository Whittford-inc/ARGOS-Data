#!/usr/bin/env python3
"""Refreshable cache of public indicators of compromise (keyless public sources only).

One command, idempotent:   python3 fetch_iocs.py            (build only)
                           python3 fetch_iocs.py --push     (build, commit, normal push)
Options: --no-download (reuse raw files), --skip-news, --base-only (skip enrichment columns' heavy joins)
Work dir (raw downloads, scratch DB): $IOC_WORK (default /workspace/ioc_cache).
Policy file with the organisation-name filter: $IOC_WORK/policy_terms.txt (one regex per line, case-insensitive).
Requires python3.9+ and git. pyarrow is optional (only for the news link-up step).
"""
import os, sys, re, csv, gzip, json, io, ssl, time, uuid, bisect, hashlib, sqlite3, subprocess, shutil, tarfile, zipfile
import ipaddress, urllib.request, urllib.parse, datetime, glob, collections, argparse, resource
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = HERE
REPO = os.path.dirname(HERE)
WORK = os.environ.get('IOC_WORK', '/workspace/ioc_cache')
RAW = os.path.join(WORK, 'raw')
STATE = os.path.join(WORK, 'state')
DB = os.path.join(WORK, 'work.db')
PROV = os.path.join(WORK, 'provenance.tsv')
UA = 'Mozilla/5.0 (ioc-cache refresh; contact via repository owner)'
NOW = datetime.datetime.now(datetime.timezone.utc)
NOW_ISO = NOW.strftime('%Y-%m-%dT%H:%M:%SZ')
TODAY = NOW.strftime('%Y-%m-%d')
MAXPART = 85 * 1024 * 1024
for d in (RAW, STATE):
    os.makedirs(d, exist_ok=True)

def log(*a):
    print(time.strftime('%H:%M:%S'), *a, flush=True)

def sha256_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()

# ----------------------------------------------------------------------------- sources
GH = 'https://github.com/'
URLS = {
 'feodo_ipblocklist.csv': 'https://feodotracker.abuse.ch/downloads/ipblocklist.csv',
 'feodo_aggr.csv': 'https://feodotracker.abuse.ch/downloads/ipblocklist_aggressive.csv',
 'sslbl_certs.csv': 'https://sslbl.abuse.ch/blacklist/sslblacklist.csv',
 'sslbl_ips.csv': 'https://sslbl.abuse.ch/blacklist/sslipblacklist.csv',
 'sslbl_ja3.csv': 'https://sslbl.abuse.ch/blacklist/ja3_fingerprints.csv',
 'tor_exit.txt': 'https://check.torproject.org/torbulkexitlist',
 'circl_manifest.json': 'https://www.circl.lu/doc/misp/feed-osint/manifest.json',
 'misp_threat_actor.json': 'https://raw.githubusercontent.com/MISP/misp-galaxy/main/clusters/threat-actor.json',
 'mitre_enterprise.json': 'https://raw.githubusercontent.com/mitre/cti/master/enterprise-attack/enterprise-attack.json',
 'kev.json': 'https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json',
 'aws_ranges.json': 'https://ip-ranges.amazonaws.com/ip-ranges.json',
 'goog.json': 'https://www.gstatic.com/ipranges/goog.json',
 'gcp_cloud.json': 'https://www.gstatic.com/ipranges/cloud.json',
 'cf_v4.txt': 'https://www.cloudflare.com/ips-v4',
 'cf_v6.txt': 'https://www.cloudflare.com/ips-v6',
 'fastly.json': 'https://api.fastly.com/public-ip-list',
 'ip2asn.tsv.gz': 'https://iptoasn.com/data/ip2asn-combined.tsv.gz',
 'publicsuffix.dat': 'https://publicsuffix.org/list/public_suffix_list.dat',
}
REPOS = {
 'firehol_blocklist-ipsets': GH + 'firehol/blocklist-ipsets.git',
 'mitchellkrogza_Phishing.Database': GH + 'mitchellkrogza/Phishing.Database.git',
 'eset_malware-ioc': GH + 'eset/malware-ioc.git',
 'pan-unit42_iocs': GH + 'pan-unit42/iocs.git',
 'volexity_threat-intel': GH + 'volexity/threat-intel.git',
 'Cisco-Talos_IOCs': GH + 'Cisco-Talos/IOCs.git',
 'misp-warninglists': GH + 'MISP/misp-warninglists.git',
}
# source id -> (display name, reliability 0-100, redistributable yes/no/check, licence/terms note, homepage)
SRC = {
 'abusech_feodo': ('abuse.ch Feodo Tracker botnet C2 blocklists', 90, 'check', 'Terms linked from the file header (https://feodotracker.abuse.ch/blocklist/); no licence text was found on the pages fetched, so treat as check', 'https://feodotracker.abuse.ch/'),
 'abusech_sslbl': ('abuse.ch SSLBL (certificate SHA1, JA3, botnet C2 IP lists)', 85, 'check', 'Terms linked from the file header (https://sslbl.abuse.ch/blacklist/); no licence text was found on the pages fetched, so treat as check', 'https://sslbl.abuse.ch/'),
 'circl_osint': ('CIRCL OSINT feed (MISP format)', 60, 'check', 'No licence statement found on the feed pages; events are community OSINT with their own TLP tags and original authors', 'https://www.circl.lu/doc/misp/feed-osint/'),
 'phishingdb': ('Phishing.Database (active domains, links, IPs)', 60, 'yes', 'MIT License (LICENSE file in the repository)', GH + 'mitchellkrogza/Phishing.Database'),
 'eset': ('ESET malware-ioc', 85, 'yes', 'BSD 2-clause style licence (LICENSE file in the repository)', GH + 'eset/malware-ioc'),
 'unit42': ('Palo Alto Networks Unit 42 IOCs', 85, 'yes', 'MIT License (LICENSE file in the repository)', GH + 'pan-unit42/iocs'),
 'volexity': ('Volexity threat-intel', 85, 'yes', 'BSD 2-clause licence (LICENSE.txt in the repository)', GH + 'volexity/threat-intel'),
 'talos': ('Cisco Talos IOCs', 85, 'yes', 'CC0 1.0 (LICENSE file in the repository)', GH + 'Cisco-Talos/IOCs'),
 'tor_exit': ('Tor Project bulk exit list (context, not malicious)', 20, 'check', 'Public list published by the Tor Project; no licence text found on the list page', 'https://check.torproject.org/torbulkexitlist'),
}
# FireHOL ipset files: file -> (category, reliability, redistributable, upstream maintainer / note)
FH = {}
def _fh(names, cat, rel, red, note):
    for n in names.split():
        FH[n] = (cat, rel, red, note)
_fh('firehol_level1.netset', 'attacker', 70, 'check', 'FireHOL aggregate; each upstream list keeps its own terms')
_fh('firehol_level2.netset', 'attacker', 65, 'check', 'FireHOL aggregate; each upstream list keeps its own terms')
_fh('firehol_level3.netset', 'attacker', 55, 'check', 'FireHOL aggregate; each upstream list keeps its own terms')
_fh('firehol_level4.netset', 'attacker', 45, 'check', 'FireHOL aggregate; each upstream list keeps its own terms')
_fh('firehol_abusers_30d.netset firehol_abusers_1d.netset', 'attacker', 50, 'check', 'FireHOL aggregate')
_fh('firehol_webclient.netset', 'malware_infra', 55, 'check', 'FireHOL aggregate')
_fh('firehol_webserver.netset', 'attacker', 50, 'check', 'FireHOL aggregate')
_fh('spamhaus_drop.netset spamhaus_edrop.netset', 'attacker_netblock', 85, 'check', 'Spamhaus DROP/EDROP: free of charge to use per the Spamhaus page; redistribution terms not stated there')
_fh('dshield_30d.netset', 'attacker', 65, 'check', 'DShield / SANS ISC; terms not verified')
_fh('et_block.netset', 'attacker_netblock', 70, 'check', 'Proofpoint Emerging Threats block list via FireHOL; terms not verified')
_fh('et_compromised.ipset', 'compromised_host', 70, 'check', 'Proofpoint Emerging Threats compromised IPs via FireHOL; terms not verified')
_fh('feodo.ipset feodo_badips.ipset', 'c2', 85, 'check', 'abuse.ch Feodo Tracker via FireHOL')
_fh('c2_tracker.ipset', 'c2', 65, 'check', 'C2-Tracker (montysecurity) via FireHOL; no licence file found')
_fh('cybercrime.ipset vxvault.ipset iblocklist_malc0de.netset iblocklist_abuse_palevo.netset iblocklist_abuse_spyeye.netset iblocklist_abuse_zeus.netset', 'malware_infra', 55, 'check', 'via FireHOL; terms not verified')
_fh('blocklist_de.ipset blocklist_de_apache.ipset blocklist_de_bots.ipset blocklist_de_bruteforce.ipset blocklist_de_ftp.ipset blocklist_de_imap.ipset blocklist_de_mail.ipset blocklist_de_sip.ipset blocklist_de_ssh.ipset blocklist_de_strongips.ipset', 'attacker', 60, 'check', 'blocklist.de report feeds; terms not verified')
_fh('bruteforceblocker.ipset ciarmy.ipset cybercure.ipset greensnow.ipset botvrij_dst.ipset iblocklist_cruzit_web_attacks.netset', 'attacker', 55, 'check', 'via FireHOL; terms not verified')
_fh('ipsum.ipset', 'attacker', 55, 'yes', 'stamparm/ipsum, public domain (Unlicense text fetched from the repository)')
_fh('maltrail_scanners.ipset', 'scanner', 50, 'check', 'stamparm/maltrail derived list via FireHOL')
_fh('abuseipdb_30d.ipset', 'attacker', 50, 'check', 'AbuseIPDB mirror via FireHOL; terms not verified')
_fh('blocklist_net_ua.ipset myip.ipset sblam.ipset graphiclineweb.netset cleantalk_30d.ipset botscout_30d.ipset stopforumspam_365d.ipset stopforumspam_toxic.netset', 'abuse', 40, 'check', 'via FireHOL; terms not verified')
_fh('php_commenters_30d.ipset php_dictionary_30d.ipset php_harvesters_30d.ipset php_spammers_30d.ipset', 'spam', 40, 'check', 'Project Honey Pot via FireHOL; terms not verified')
_fh('socks_proxy_30d.ipset sslproxies_30d.ipset', 'anonymizer_proxy', 30, 'check', 'Free Proxy List via FireHOL; context, not malicious per se')
_fh('dm_tor.ipset et_tor.ipset tor_exits_30d.ipset iblocklist_onion_router.netset', 'tor_exit', 20, 'check', 'Tor exit lists via FireHOL; context, not malicious')
PHISH = [('phishing-domains-ACTIVE.txt', 'domain'), ('phishing-links-ACTIVE.txt', 'url'), ('phishing-IPs-ACTIVE.txt', 'ipv4')]

# ----------------------------------------------------------------------------- policy & validation
def load_policy():
    p = os.path.join(WORK, 'policy_terms.txt')
    if not os.path.exists(p):
        sys.exit('policy_terms.txt missing in ' + WORK + ' (organisation-name filter); refusing to build without it')
    pats = [l.strip() for l in open(p) if l.strip() and not l.startswith('#')]
    return re.compile('|'.join('(?:%s)' % x for x in pats), re.I)
POLICY = load_policy()
STATS = collections.Counter()

DOC_DOMAINS = ('example.com', 'example.net', 'example.org', 'example.edu')
DOC_TLDS = {'test', 'invalid', 'example', 'localhost', 'local', 'localdomain', 'internal', 'lan', 'home', 'corp', 'arpa'}
EICAR = {'44d88612fea8a8f36de82e1278abb02f', '3395856ce81f2b7382dee72602f798b642f14140',
         '275a021bbfb6489e54d471899f7db9d1663fc695ec2fe2a2c4538aabf651fd0f'}
EMPTY_HASH = {'d41d8cd98f00b204e9800998ecf8427e', 'da39a3ee5e6b4b0d3255bfef95601890afd80709',
              'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'}
HEX = {32: re.compile(r'^[0-9a-f]{32}$'), 40: re.compile(r'^[0-9a-f]{40}$'), 64: re.compile(r'^[0-9a-f]{64}$')}
DOM_RE = re.compile(r'^(?=.{4,253}$)(?:[a-z0-9_](?:[a-z0-9_-]{0,61}[a-z0-9_])?\.)+(?:[a-z]{2,63}|xn--[a-z0-9-]{2,59})$')
EMAIL_RE = re.compile(r'^[a-z0-9._%+\-]{1,64}@([a-z0-9.\-]{4,253})$')
TLDS = set()
def load_tlds():
    p = os.path.join(RAW, 'publicsuffix.dat')
    if os.path.exists(p):
        for l in open(p, encoding='utf8', errors='ignore'):
            l = l.strip()
            if l and not l.startswith('//') and '.' not in l.lstrip('*!'):
                TLDS.add(l.lstrip('*!').encode('idna').decode() if not l.isascii() else l.lstrip('*!'))
def valid_domain(d):
    if not DOM_RE.match(d):
        return False
    tld = d.rsplit('.', 1)[1]
    if tld in DOC_TLDS or (TLDS and tld not in TLDS):
        return False
    if d in DOC_DOMAINS or d.endswith(tuple('.' + x for x in DOC_DOMAINS)):
        return False
    return True
def norm_ip(s):
    try:
        ip = ipaddress.ip_address(s.strip())
    except ValueError:
        return None
    if not ip.is_global:
        return None
    return ip
def norm(t, v):
    """Return normalised (type, value) or None. Counts drop reasons."""
    v = v.strip()
    if not v:
        return None
    if t in ('ipv4', 'ipv6'):
        ip = norm_ip(v)
        if ip is None:
            STATS['drop_ip_invalid_or_nonglobal'] += 1; return None
        return ('ipv4' if ip.version == 4 else 'ipv6'), str(ip)
    if t == 'ip-cidr':
        try:
            n = ipaddress.ip_network(v, strict=False)
        except ValueError:
            STATS['drop_ip_invalid_or_nonglobal'] += 1; return None
        if n.prefixlen == n.max_prefixlen:
            return norm('ipv4' if n.version == 4 else 'ipv6', str(n.network_address))
        if not (n.network_address.is_global and n.broadcast_address.is_global) or n.prefixlen < (8 if n.version == 4 else 16):
            STATS['drop_ip_invalid_or_nonglobal'] += 1; return None
        return 'ip-cidr', str(n)
    if t == 'domain':
        d = v.lower().rstrip('.')
        if d.startswith('*.'):
            d = d[2:]
        if not valid_domain(d):
            STATS['drop_domain_invalid_or_doc'] += 1; return None
        return 'domain', d
    if t == 'url':
        if len(v) > 2048 or re.search(r'\s', v):
            STATS['drop_url_invalid'] += 1; return None
        try:
            u = urllib.parse.urlsplit(v)
            host = (u.hostname or '').lower()
        except ValueError:
            STATS['drop_url_invalid'] += 1; return None
        if re.search(r'[\[\]]', u.path + u.query) or u.scheme.lower() not in ('http', 'https', 'ftp') or not host:
            STATS['drop_url_invalid'] += 1; return None
        if not (valid_domain(host) or norm_ip(host.strip('[]'))):
            STATS['drop_url_invalid'] += 1; return None
        netloc = u.netloc
        if '@' in netloc:
            ui, hp = netloc.rsplit('@', 1); netloc = ui + '@' + hp.lower()
        else:
            netloc = netloc.lower()
        return 'url', urllib.parse.urlunsplit((u.scheme.lower(), netloc, u.path, u.query, u.fragment))
    if t in ('md5', 'sha1', 'sha256', 'ssl_sha1', 'ja3'):
        h = v.lower()
        ln = {'md5': 32, 'sha1': 40, 'sha256': 64, 'ssl_sha1': 40, 'ja3': 32}[t]
        if not HEX[ln].match(h) or len(set(h)) == 1:
            STATS['drop_hash_invalid'] += 1; return None
        if h in EICAR or h in EMPTY_HASH:
            STATS['drop_hash_test_or_empty'] += 1; return None
        return t, h
    if t == 'email':
        m = EMAIL_RE.match(v.lower())
        if not m or not valid_domain(m.group(1)):
            STATS['drop_email_invalid'] += 1; return None
        return 'email', v.lower()
    return None

DEFANG = [(re.compile(r'\[\.\]|\(\.\)|\{\.\}|\[dot\]|\(dot\)', re.I), '.'), (re.compile(r'hxxp(?=s?(?:://|\[:\]))', re.I), 'http'),
          (re.compile(r'\[://\]'), '://'), (re.compile(r'\[:\]'), ':'), (re.compile(r'\[at\]|\(at\)', re.I), '@')]
def refang(s):
    for rx, rep in DEFANG:
        s = rx.sub(rep, s)
    return s

# ----------------------------------------------------------------------------- download
MANIFEST = []   # rows: source_id, url, local_file, downloaded_utc, http_status, bytes, sha256, note
def http_get(url, dest, retries=3, timeout=300):
    last = None
    for i in range(retries):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': UA})
            with urllib.request.urlopen(req, timeout=timeout) as r, open(dest + '.tmp', 'wb') as f:
                shutil.copyfileobj(r, f)
                status = r.status
            os.replace(dest + '.tmp', dest)
            return status
        except Exception as e:
            last = e; time.sleep(2 * (i + 1))
    raise RuntimeError('download failed %s: %s' % (url, last))

def download_all():
    log('downloading plain files')
    for name, url in URLS.items():
        dest = os.path.join(RAW, name)
        try:
            st = http_get(url, dest)
        except Exception as e:
            log('WARN', e)
            if not os.path.exists(dest):
                continue
            st = 'stale-reuse'
        MANIFEST.append((name, url, 'raw/' + name, NOW_ISO, st, os.path.getsize(dest), sha256_file(dest), ''))
    for d, url in REPOS.items():
        p = os.path.join(RAW, d)
        try:
            if os.path.isdir(os.path.join(p, '.git')):
                subprocess.run(['git', '-C', p, 'fetch', '--depth', '1', '-q', 'origin'], check=True, timeout=1800)
                subprocess.run(['git', '-C', p, 'reset', '--hard', '-q', 'FETCH_HEAD'], check=True)
            else:
                shutil.rmtree(p, ignore_errors=True)
                subprocess.run(['git', 'clone', '--depth', '1', '-q', url, p], check=True, timeout=3600)
        except Exception as e:
            log('WARN repo', d, e)
            if not os.path.isdir(p):
                continue
        rev = subprocess.run(['git', '-C', p, 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()
        MANIFEST.append((d, url, 'raw/' + d, NOW_ISO, 'git', 0, '', 'commit ' + rev))
    # CIRCL events: fetch new or changed events only
    cdir = os.path.join(RAW, 'circl'); os.makedirs(cdir, exist_ok=True)
    seen_p = os.path.join(STATE, 'circl_ts.json')
    seen = json.load(open(seen_p)) if os.path.exists(seen_p) else {}
    man = json.load(open(os.path.join(RAW, 'circl_manifest.json')))
    todo = [u for u, m in man.items() if seen.get(u) != m.get('timestamp') or not os.path.exists(os.path.join(cdir, u + '.json'))]
    log('circl events to fetch', len(todo), 'of', len(man))
    def get(u):
        try:
            http_get('https://www.circl.lu/doc/misp/feed-osint/%s.json' % u, os.path.join(cdir, u + '.json'), timeout=120)
            return u, True
        except Exception as e:
            return u, False
    with ThreadPoolExecutor(4) as ex:
        for u, ok in ex.map(get, todo):
            if ok:
                seen[u] = man[u].get('timestamp')
    json.dump(seen, open(seen_p, 'w'))

USED = {}   # file path -> source id (for manifest of parsed files)
def used(path, sid):
    USED[path] = sid

# ----------------------------------------------------------------------------- alias maps (actors, software)
def alnum_key(s):
    return re.sub(r'[^a-z0-9]', '', s.lower())
STOP_ALIASES = set(alnum_key(x) for x in '''lotus snake equation carbon ghost shadow cobalt black dragon hades rocket bear panda kitten spider tiger leopard
chollima group gold blue red green silver iron tin zinc nickel bronze platinum copper cobalt night storm sand fox wolf eagle dust cloud mint
agent bot loader dropper backdoor trojan stealer rat miner worm virus tool shell windows linux system update service manager client server
helper monitor sample test fake legacy mail net cmd ping reg at sc tasklist netstat route ipconfig powershell python java ruby php perl
stuxnet2 sandbox rover reaper wizard hunter mirage phoenix titan atlas apollo mercury venus saturn jupiter neptune pluto zeus'''.split())
STOP_ALIASES -= {alnum_key('zeus')}   # Zeus is a real family name
# Aliases that are everyday words or file and host names: "PDF page 2" is not Elise, whose aliases include Page.
STOP_ALIASES |= set('page photo james homeunix winexe'.split())
# Real names that are also everyday words. In running text they count only when capitalised,
# so "Break the silence" is not Silence and a .ninja address is not Ninja. Explicit labels still match.
CASED_ALIASES = set('silence ninja sysupdate mantis maze pony play octopus havoc wiper pinkpanther'.split())
class Aliases:
    """alias key (alnum, lowercase) -> (kind, canonical). kinds: actor, software"""
    def __init__(self):
        self.map = {}
        self.actor_group = {}    # canonical actor -> MITRE group id
        self.actor_tech = {}     # canonical actor -> set(technique ids)
        self.soft_id = {}        # canonical software -> S id
        self.soft_tech = {}
        self.maxn = 4
    def add(self, kind, name, canon, force=False):
        k = alnum_key(name)
        if len(k) < 4 and not (len(k) >= 3 and any(c.isdigit() for c in k)):
            return
        if k in STOP_ALIASES:
            return
        if k in self.map and not force:
            return
        self.map[k] = (kind, canon)
    def find(self, text):
        """greedy longest n-gram match over word tokens -> list of (kind, canonical, matched_text)"""
        toks = re.findall(r'[A-Za-z0-9]+', text)
        out = []; i = 0
        while i < len(toks):
            hit = None
            for n in range(min(self.maxn, len(toks) - i), 0, -1):
                k = ''.join(toks[i:i + n]).lower()
                v = self.map.get(k)
                if v and k in CASED_ALIASES and ' '.join(toks[i:i + n]).islower():
                    v = None
                if v:
                    hit = (v[0], v[1], ' '.join(toks[i:i + n]), n); break
            if hit:
                out.append(hit[:3]); i += hit[3]
            else:
                i += 1
        return out
AL = Aliases()

def load_attack_and_galaxy():
    mit = json.load(open(os.path.join(RAW, 'mitre_enterprise.json')))['objects']
    used(os.path.join(RAW, 'mitre_enterprise.json'), 'mitre')
    byid = {o['id']: o for o in mit}
    def ext(o):
        for r in o.get('external_references', []):
            if r.get('source_name') == 'mitre-attack':
                return r.get('external_id')
    ok = lambda o: not o.get('revoked') and not o.get('x_mitre_deprecated')
    tech = {o['id']: ext(o) for o in mit if o['type'] == 'attack-pattern' and ok(o)}
    groups = {o['id']: o for o in mit if o['type'] == 'intrusion-set' and ok(o)}
    softs = {o['id']: o for o in mit if o['type'] in ('malware', 'tool') and ok(o)}
    uses = collections.defaultdict(set)
    for o in mit:
        if o['type'] == 'relationship' and o.get('relationship_type') == 'uses' and not o.get('revoked'):
            s, t = o['source_ref'], o['target_ref']
            if t in tech and (s in groups or s in softs):
                uses[s].add(tech[t])
    # software first (so names like Cobalt Strike resolve as software), then actors
    for sid, o in softs.items():
        nm = o['name']; AL.soft_id[nm] = ext(o); AL.soft_tech[nm] = uses.get(sid, set())
        for a in [nm] + list(o.get('x_mitre_aliases', [])):
            AL.add('software', a, nm)
        AL.add('software', ext(o) or '', nm)
    gkeys = {}
    for gid, o in groups.items():
        nm = o['name']; AL.actor_group[nm] = ext(o); AL.actor_tech[nm] = uses.get(gid, set())
        names = [nm] + [a for a in o.get('aliases', []) if a != nm]
        for a in names:
            k = alnum_key(a)
            gkeys.setdefault(k, set()).add(nm)
    for k, s in gkeys.items():
        if len(s) == 1 and k not in STOP_ALIASES and not (len(k) < 4 and not (len(k) >= 3 and any(c.isdigit() for c in k))):
            AL.map[k] = ('actor', next(iter(s)))
    for nm, gid in AL.actor_group.items():
        if gid:
            AL.map.setdefault(alnum_key(gid), ('actor', nm))
    # MISP galaxy threat actors: attach to a MITRE group when names overlap, else own canonical
    mp = os.path.join(RAW, 'misp_threat_actor.json')
    used(mp, 'misp_galaxy')
    for v in json.load(open(mp))['values']:
        names = [v['value']] + list(v.get('meta', {}).get('synonyms', []))
        keys = [alnum_key(n) for n in names]
        owners = collections.Counter(AL.map[k][1] for k in keys if k in AL.map and AL.map[k][0] == 'actor')
        canon = None
        if owners:
            canon = owners.most_common(1)[0][0]
        else:
            canon = v['value']
        for n in names:
            AL.add('actor', n, canon)
        AL.map.setdefault(alnum_key(v['value']), ('actor', canon)) if alnum_key(v['value']) not in STOP_ALIASES else None
    log('alias keys', len(AL.map), 'groups', len(AL.actor_group), 'software', len(AL.soft_id))

KEV = set()
def load_kev():
    p = os.path.join(RAW, 'kev.json')
    if os.path.exists(p):
        used(p, 'kev')
        for v in json.load(open(p)).get('vulnerabilities', []):
            KEV.add(v['cveID'].upper())
CVE_RE = re.compile(r'CVE-\d{4}-\d{4,7}', re.I)

# ----------------------------------------------------------------------------- false-positive context
TRANCO = {}
CIDR_WL = []      # (listname, starts[], ends[]) for v4
CIDR_WL6 = []
STR_WL = collections.defaultdict(list)    # value -> [listnames]
STRICT_WL = re.compile(r'^(public-dns|rootserver|root-|umbrella|common-ioc|empty-hashes|eicar|ti-falsepositives|windows-binary|nioc-filehash|mozilla-|crl-|lots-project)', re.I)
CLOUD4 = []   # (start, end, label)
CLOUD6 = []
def _iv(net):
    return int(net.network_address), int(net.broadcast_address)
def load_fp():
    wl = os.path.join(RAW, 'misp-warninglists', 'lists')
    for d in sorted(os.listdir(wl)) if os.path.isdir(wl) else []:
        try:
            j = json.load(open(os.path.join(wl, d, 'list.json')))
        except Exception:
            continue
        name = d
        if name.startswith('tranco'):
            continue
        if j.get('type') == 'cidr':
            v4, v6 = [], []
            for c in j['list']:
                try:
                    n = ipaddress.ip_network(c.strip(), strict=False)
                except ValueError:
                    continue
                (v4 if n.version == 4 else v6).append(_iv(n))
            for arr, dest in ((v4, CIDR_WL), (v6, CIDR_WL6)):
                if arr:
                    arr.sort(); dest.append((name, [a for a, b in arr], [b for a, b in arr], max(b for a, b in arr)))
        elif j.get('type') in ('string', 'hostname'):
            for s in j['list']:
                s = s.strip().lower()
                if s and len(STR_WL[s]) < 3:
                    STR_WL[s].append(name)
    # cloud / CDN ranges
    def add(cidr, label):
        try:
            n = ipaddress.ip_network(cidr, strict=False)
        except ValueError:
            return
        (CLOUD4 if n.version == 4 else CLOUD6).append(_iv(n) + (label,))
    try:
        for p in json.load(open(os.path.join(RAW, 'aws_ranges.json')))['prefixes']:
            add(p['ip_prefix'], 'aws:' + p.get('service', ''))
        for p in json.load(open(os.path.join(RAW, 'aws_ranges.json')))['ipv6_prefixes']:
            add(p['ipv6_prefix'], 'aws:' + p.get('service', ''))
        for fn, lab in (('goog.json', 'google'), ('gcp_cloud.json', 'google-cloud')):
            for p in json.load(open(os.path.join(RAW, fn)))['prefixes']:
                add(p.get('ipv4Prefix') or p.get('ipv6Prefix'), lab)
        for fn, lab in (('cf_v4.txt', 'cloudflare'), ('cf_v6.txt', 'cloudflare')):
            for l in open(os.path.join(RAW, fn)):
                if l.strip():
                    add(l.strip(), lab)
        fj = json.load(open(os.path.join(RAW, 'fastly.json')))
        for c in fj.get('addresses', []) + fj.get('ipv6_addresses', []):
            add(c, 'fastly')
    except Exception as e:
        log('WARN cloud ranges', e)
    for fn in ('aws_ranges.json', 'goog.json', 'gcp_cloud.json', 'cf_v4.txt', 'cf_v6.txt', 'fastly.json'):
        used(os.path.join(RAW, fn), 'cloud_ranges')
    CLOUD4.sort(); CLOUD6.sort()
    log('wl cidr lists', len(CIDR_WL), 'wl strings', len(STR_WL), 'cloud', len(CLOUD4), len(CLOUD6))

def ip_int(ip):
    return int(ipaddress.ip_address(ip))
def wl_ip_hits(n, v6):
    hits = []
    for name, st, en, mx in (CIDR_WL6 if v6 else CIDR_WL):
        i = bisect.bisect_right(st, n) - 1
        if i >= 0 and en[i] >= n:
            hits.append(name)
        elif i >= 1:  # overlapping earlier ranges
            j = i - 1
            while j >= 0 and j > i - 4:
                if en[j] >= n:
                    hits.append(name); break
                j -= 1
    return hits
def cloud_hit(n, v6):
    arr = CLOUD6 if v6 else CLOUD4
    i = bisect.bisect_right(arr, (n, 1 << 200, '')) - 1
    for j in range(i, max(i - 6, -1), -1):
        if arr[j][0] <= n <= arr[j][1]:
            return arr[j][2]
    return None
POP_RX = re.compile(r'^(cisco_top|cloudflare-top|netapi-top|moz-top|majestic|alexa|google-chrome-crux)', re.I)
HOST_RX = re.compile(r'(datacenter|vpn|cloud|azure|aws|amazon|^google|oracle|ovh|hetzner|linode|vultr|digitalocean|leaseweb|rackspace|scaleway|fastly|akamai|stackpath|imperva|sucuri|zscaler|icloud|^apple|microsoft|alibaba|tencent|huawei|^ibm|salesforce|telegram|^github|snowflake|cachefly|cdn77|bunny|gcore|godaddy|coreweave|openai|wikimedia)', re.I)
def pop_tier(n):
    m = re.search(r'top(\d+)(k|m)?$', n)
    if m:
        return int(m.group(1)) * (1000 if m.group(2) == 'k' else 1000000 if m.group(2) == 'm' else 1)
    return 1000000
def tier_label(t):
    return 'popular_top1k' if t <= 1000 else 'popular_top10k' if t <= 10000 else 'popular_top100k' if t <= 100000 else 'popular_top1m'
def classify(names):
    """names: warning-list names that matched -> (flag, detail, strict)"""
    pop = [n for n in names if POP_RX.match(n)]
    host = [n for n in names if HOST_RX.search(n) and n not in pop]
    other = [n for n in names if n not in pop and n not in host]
    if other:
        return 'warninglist', ';'.join(other[:3]), bool([x for x in other if STRICT_WL.match(x)])
    if pop:
        t = min(pop_tier(n) for n in pop)
        return tier_label(t), ';'.join(pop[:3]), t <= 10000
    if host:
        return 'cloud_cdn', ';'.join(host[:3]), False
    return 'none', '', False
def host_of(t, v):
    if t == 'domain':
        return v
    if t == 'url':
        return (urllib.parse.urlsplit(v).hostname or '').lower()
    if t == 'email':
        return v.split('@', 1)[1]
def fp_check(t, v):
    """returns (flag, detail, strict_benign)"""
    if t in ('ipv4', 'ipv6', 'ip-cidr'):
        ipstr = v.split('/')[0]
        n = ip_int(ipstr); v6 = ':' in ipstr
        h = wl_ip_hits(n, v6)
        if h:
            f, d, s = classify(h)
            return f, d, s and t != 'ip-cidr'
        c = cloud_hit(n, v6)
        if c:
            return 'cloud_cdn', c, False
        return 'none', '', False
    if t in ('domain', 'url', 'email'):
        h = host_of(t, v)
        hs = [h] + ([h[4:]] if h.startswith('www.') else [])
        names = []
        for x in hs:
            names += STR_WL.get(x, [])
        if names:
            f, d, s = classify(names)
            return f, d, (s and t == 'domain')
        return 'none', '', False
    if t in ('md5', 'sha1', 'sha256'):
        names = STR_WL.get(v, [])
        if names:
            return classify(names)
    return 'none', '', False

# ----------------------------------------------------------------------------- IP -> ASN / country
ASN4 = ([], [], []); ASN6 = ([], [], [])
def load_asn():
    p = os.path.join(RAW, 'ip2asn.tsv.gz')
    if not os.path.exists(p):
        return
    used(p, 'ip2asn')
    with gzip.open(p, 'rt', encoding='utf8', errors='ignore') as f:
        for line in f:
            a = line.rstrip('\n').split('\t')
            if len(a) < 5 or a[2] == '0':
                continue
            try:
                s = ipaddress.ip_address(a[0]); e = ipaddress.ip_address(a[1])
            except ValueError:
                continue
            tgt = ASN4 if s.version == 4 else ASN6
            tgt[0].append(int(s)); tgt[1].append(int(e)); tgt[2].append((a[2], a[3] if a[3] != 'None' else '', a[4]))
    # files are sorted by start; make sure
    for tgt in (ASN4, ASN6):
        idx = sorted(range(len(tgt[0])), key=lambda i: tgt[0][i])
        for k in range(3):
            tgt[k][:] = [tgt[k][i] for i in idx]
def asn_lookup(ipstr):
    ip = ipaddress.ip_address(ipstr); n = int(ip)
    tgt = ASN4 if ip.version == 4 else ASN6
    i = bisect.bisect_right(tgt[0], n) - 1
    if i >= 0 and tgt[1][i] >= n:
        return tgt[2][i]
    return ('', '', '')

# ----------------------------------------------------------------------------- source registry (final)
# id -> (display name, reliability, redistributable, licence id, terms / evidence, homepage)
SRC = {
 'abusech_feodo': ('abuse.ch Feodo Tracker botnet C2 blocklists', 90, 'yes', 'CC0-1.0', 'abuse.ch Terms of Use section 3.4: Feodo Tracker, SSL Blacklist and YARAify are free to use under Creative Commons principles (CC0) for commercial and non-commercial purposes (https://abuse.ch/terms-of-use/)', 'https://feodotracker.abuse.ch/'),
 'abusech_sslbl': ('abuse.ch SSL Blacklist (certificate SHA1 and JA3 lists)', 85, 'yes', 'CC0-1.0', 'abuse.ch Terms of Use section 3.4 (CC0 for SSL Blacklist), https://abuse.ch/terms-of-use/', 'https://sslbl.abuse.ch/'),
 'phishingdb': ('Phishing.Database active domains, links and IPs', 60, 'yes', 'MIT', 'MIT License, copyright Mitchell Krog, Nissar Chababy and Phishing.Database contributors (LICENSE file in the source repository)', 'https://github.com/Phishing-Database/Phishing.Database'),
 'ipsum': ('stamparm/ipsum aggregated malicious IP list', 55, 'yes', 'Unlicense', 'Public domain dedication (Unlicense text in the LICENSE file of the source repository)', 'https://github.com/stamparm/ipsum'),
 'eset': ('ESET malware-ioc', 85, 'yes', 'BSD-2-Clause', 'BSD 2-clause style licence, copyright ESET spol. s r.o. (LICENSE file in the source repository)', 'https://github.com/eset/malware-ioc'),
 'unit42': ('Palo Alto Networks Unit 42 IOCs', 85, 'yes', 'MIT', 'MIT License, copyright Palo Alto Networks (LICENSE file in the source repository)', 'https://github.com/pan-unit42/iocs'),
 'volexity': ('Volexity threat-intel', 85, 'yes', 'BSD-2-Clause', 'BSD 2-clause licence, copyright Volexity, Inc. (LICENSE.txt in the source repository)', 'https://github.com/volexity/threat-intel'),
 'talos': ('Cisco Talos IOCs', 85, 'yes', 'CC0-1.0', 'CC0 1.0 Universal (LICENSE file in the source repository)', 'https://github.com/Cisco-Talos/IOCs'),
 # restricted: used only to count exclusions, never published
 'circl_osint': ('CIRCL OSINT feed (MISP format)', 60, 'check', '', 'Excluded: no licence or redistribution statement found on the feed pages (https://www.circl.lu/doc/misp/feed-osint/)', 'https://www.circl.lu/doc/misp/feed-osint/'),
 'tor_exit': ('Tor Project bulk exit list', 20, 'check', '', 'Excluded: no licence statement on the list page; also context data rather than malicious indicators', 'https://check.torproject.org/torbulkexitlist'),
}
def src_info(sid):
    if sid in SRC:
        return SRC[sid]
    if sid.startswith('firehol:'):
        return ('FireHOL list ' + sid[8:], 50, 'check', '', 'Excluded: upstream maintainer terms not stated or not verified (FireHOL publishes lists that remain the property of their maintainers)', 'https://iplists.firehol.org/')
    return (sid, 0, 'check', '', '', '')
IPSUM_URL = 'https://raw.githubusercontent.com/stamparm/ipsum/master/ipsum.txt'
URLS['ipsum.txt'] = IPSUM_URL
FIREHOL_COUNT_ONLY = '''firehol_level1.netset firehol_level2.netset firehol_level3.netset firehol_level4.netset firehol_abusers_30d.netset firehol_webclient.netset
firehol_webserver.netset spamhaus_drop.netset spamhaus_edrop.netset dshield_30d.netset et_block.netset et_compromised.ipset c2_tracker.ipset cybercrime.ipset vxvault.ipset
iblocklist_malc0de.netset iblocklist_abuse_palevo.netset iblocklist_abuse_spyeye.netset iblocklist_abuse_zeus.netset blocklist_de.ipset bruteforceblocker.ipset ciarmy.ipset
cybercure.ipset greensnow.ipset botvrij_dst.ipset iblocklist_cruzit_web_attacks.netset maltrail_scanners.ipset abuseipdb_30d.ipset blocklist_net_ua.ipset myip.ipset sblam.ipset
graphiclineweb.netset cleantalk_30d.ipset botscout_30d.ipset stopforumspam_365d.ipset stopforumspam_toxic.netset dm_tor.ipset et_tor.ipset tor_exits_30d.ipset
iblocklist_onion_router.netset feodo.ipset feodo_badips.ipset'''.split()

def to_iso(s):
    s = (s or '').strip()
    if not s or s.lower() in ('none', 'n/a', 'null', '-'):
        return ''
    if re.fullmatch(r'\d{9,10}', s):
        return datetime.datetime.fromtimestamp(int(s), datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    m = re.match(r'(\d{4}-\d{2}-\d{2})(?:[ T](\d{2}:\d{2}:\d{2}))?', s)
    if m:
        return m.group(1) + ('T' + m.group(2) + 'Z' if m.group(2) else '')
    return ''

# ----------------------------------------------------------------------------- threat-actor tagging improvements (2026-12-17)
# Tier 1 only: the source itself names the actor (folder, README title, row description, README section).
# No malware-family-to-actor inference.
ACTOR_REPORT_RULES = {
    # (source id, report tag) -> actor
    ('unit42', 'Gamaredon'): 'Gamaredon Group',
    ('unit42', 'SolarStorm'): 'APT29',          # MITRE alias SolarStorm
    ('eset', 'gamaredon'): 'Gamaredon Group',
    ('eset', 'nukesped_lazarus'): 'Lazarus Group',
    ('eset', 'dukes'): 'APT29',                  # MITRE alias The Dukes
    ('eset', 'donot'): 'Donot Team',
    ('eset', 'asylum_ambuscade'): 'Asylum Ambuscade',
    ('eset', 'aridspy'): 'APT-C-23',             # MITRE alias Arid Viper (ESET README title)
    ('volexity', '2026-12-10 StormBamboo'): 'StormBamboo',
    ('volexity', '2024-08-02 StormBamboo'): 'StormBamboo',
    ('volexity', '2023-09-22 EvilBamboo'): 'EvilBamboo',
    ('volexity', '2026-06-04 VerdantBamboo'): 'VerdantBamboo',
    ('volexity', '2021-12-06 - XEGroup'): 'XEGroup',
    ('volexity', '2022-07-28 SharpTongue SharpTongue Deploys Clever Mail-Stealing Browser Extension SHARPEXT'): 'SharpTongue',
    ('volexity', '2024-06-13 DISGOMOJI'): 'UTA0137',
    ('talos', 'uat-12643-suspected-north-korea-aligned-actor-blends-blockchain-resilience-with-targeted-infostealing'): 'UAT-12643',
}
# Volexity reports whose rows name different actors in the row description: use the row description only
ACTOR_NOTE_REPORTS = {('volexity', '2025-02-13 Device Code Phishing'), ('volexity', '2026-09-09 Chrome'), ('volexity', '2026-09-21 Chrome-part-2')}
QUARTERLY_SECTION_ACTORS = {
    'Winnti Group': 'Winnti Group', 'Gamaredon': 'Gamaredon Group', 'Gamaredon group': 'Gamaredon Group', 'OilRig': 'OilRig',
    'The Dukes': 'APT29', 'Lazarus: 2 TOY GUYS campaign': 'Lazarus Group', 'Mustang Panda': 'Mustang Panda', 'Zebrocy (Sednit)': 'APT28',
}
NON_ACTOR_LABELS = {'Greatness', 'Dark Utilities', 'paid_memes', 'BazarCall', 'HenBox', 'Malicious NOD Detection',
                    'Realtek SDK CVE-2021-35394', 'CVE-2023-23397', 'IcedID Malware', 'Qakbot Malware', 'Astaroth Malware'}
ACTOR_CANON = {'gamaredon': 'Gamaredon Group', 'lazarus': 'Lazarus Group', 'turla group': 'Turla'}
ACTOR_STATS = collections.Counter()
_QUARTERLY = None

def quarterly_index():
    """indicator (lowercase hash, domain or IP) -> set of ESET quarterly_reports section headings"""
    global _QUARTERLY
    if _QUARTERLY is not None:
        return _QUARTERLY
    idx = collections.defaultdict(set)
    base = os.path.join(RAW, 'eset_malware-ioc', 'quarterly_reports')
    if os.path.isdir(base):
        for qr in sorted(glob.glob(os.path.join(base, '20*'))):
            rdme = os.path.join(qr, 'README.adoc')
            if not os.path.exists(rdme): continue
            sec = None; local = collections.defaultdict(set)
            for l in open(rdme, encoding='utf8', errors='ignore'):
                if l.startswith('== '):
                    sec = l[3:].strip(); continue
                if not sec: continue
                for h in re.findall(r'(?i)\b(?:[0-9a-f]{64}|[0-9a-f]{40}|[0-9a-f]{32})\b', l):
                    local[h.lower()].add(sec)
                ll = refang(l)
                for u in re.findall(r'(?i)\b(?:[a-z0-9-]+\.)+[a-z]{2,}\b|\b\d{1,3}(?:\.\d{1,3}){3}\b', ll):
                    u = u.lower()
                    if 'welivesecurity' in u or 'eset.' in u: continue
                    local[u].add(sec)
            cols = {}
            for hsh in ('md5', 'sha1', 'sha256'):
                fp = os.path.join(qr, 'samples.' + hsh)
                cols[hsh] = [x.strip().lower() for x in open(fp) if x.strip()] if os.path.exists(fp) else []
            if len(cols['md5']) == len(cols['sha1']) == len(cols['sha256']):
                for m5, s1, s2 in zip(cols['md5'], cols['sha1'], cols['sha256']):
                    if s1 in local:
                        local[m5] |= local[s1]; local[s2] |= local[s1]
            for kval, secs in local.items():
                idx[kval] |= secs
    _QUARTERLY = idx
    return idx

def actor_key(s):
    return re.sub(r'\s+', ' ', s.strip().lower())

def is_non_actor(label):
    if label in NON_ACTOR_LABELS: return True
    if re.search(r'(?i)\bmalware$', label.strip()): return True
    if re.search(r'(?i)\bCVE-\d{4}-\d+', label): return True
    return False

def actor_improvements(t, v, srcs, acts_c, fams_c, related, tag_items, note):
    reports = set(x[7:] for x in tag_items if x.startswith('report:'))
    srcset = set(srcs)
    # cleanup of non-actor labels
    keep = []
    for a in acts_c:
        if is_non_actor(a):
            ACTOR_STATS['nonactor_label_removed:' + a] += 1
            if a not in related: related.append(a)
            base = re.sub(r'(?i)\s+malware$', '', a).strip()
            if base != a:
                hit = AL.map.get(alnum_key(base))
                if hit and hit[0] == 'software' and hit[1] not in fams_c: fams_c.append(hit[1])
        else:
            keep.append(a)
    # canonicalise and dedupe
    out = []
    for a in keep:
        c = ACTOR_CANON.get(actor_key(a), a)
        if c != a: ACTOR_STATS['alias_canonicalised:' + a] += 1
        if any(actor_key(c) == actor_key(o) for o in out):
            ACTOR_STATS['duplicate_actor_merged'] += 1; continue
        out.append(c)
    # Tier 1 additions only when no actor is linked yet
    if not out:
        found = []
        for rp in reports:
            for s in srcset:
                a = ACTOR_REPORT_RULES.get((s, rp))
                if a and a not in found: found.append(a)
        for s, rp in ACTOR_NOTE_REPORTS:
            if rp in reports and s in srcset:
                ids = sorted(set(re.findall(r'\bUTA\d{4}\b', note or '')))
                for a in ids:
                    if a not in found: found.append(a)
        if 'quarterly_reports' in reports and 'eset' in srcset:
            qi = quarterly_index(); key = v.lower(); secs = qi.get(key)
            if not secs and t == 'url':
                secs = qi.get(re.sub(r'^[a-z]+://', '', key).split('/')[0].split(':')[0])
            if secs:
                qa = sorted(set(QUARTERLY_SECTION_ACTORS[x] for x in secs if x in QUARTERLY_SECTION_ACTORS))
                if len(qa) == 1 and qa[0] not in found: found.append(qa[0])
        for a in found:
            out.append(a); ACTOR_STATS['tier1_added:' + a] += 1
    return out

# ----------------------------------------------------------------------------- sink (sqlite)
class Sink:
    def __init__(self):
        if os.path.exists(DB):
            os.remove(DB)
        self.c = sqlite3.connect(DB)
        self.c.execute('pragma journal_mode=off'); self.c.execute('pragma synchronous=off')
        self.c.execute('create table obs(t,v,src,cat,fam,act,tags,first,last,ref,note,off)')
        self.buf = []
        self.prov = open(PROV, 'w', encoding='utf8')
        self.n = collections.Counter()
    def add(self, t, raw, src, cat='', fam='', act='', tags='', first='', last='', ref='', note='', off=0, pfile=None, rawtok=None):
        r = norm(t, raw) if t != 'auto' else self.auto(raw)
        if not r:
            self.n['invalid:' + src] += 1
            return False
        t2, v = r
        text = ' '.join((cat, fam, act, tags, ref, note))
        info = src_info(src)
        if info[2] == 'yes':
            self.n['obs:' + src] += 1
            self.prov.write('%s\t%s\t%s\t%s\n' % (pfile or '', (rawtok if rawtok is not None else raw).replace('\t', ' ').replace('\n', ' '), t2, v.replace('\t', ' ')))
        else:
            tags = fam = act = note = ref = ''
        self.buf.append((t2, v, src, cat, fam, act, tags, first, last, ref, note[:300], off))
        if len(self.buf) >= 50000:
            self.flush()
        return True
    def auto(self, raw):
        s = refang(raw.strip())
        if re.fullmatch(r'[0-9a-fA-F]{64}', s): return norm('sha256', s)
        if re.fullmatch(r'[0-9a-fA-F]{40}', s): return norm('sha1', s)
        if re.fullmatch(r'[0-9a-fA-F]{32}', s): return norm('md5', s)
        if re.match(r'(?i)(https?|ftp)://', s): return norm('url', s)
        if '/' in s and re.match(r'^[0-9a-f:.]+/\d+$', s, re.I): return norm('ip-cidr', s)
        if re.fullmatch(r'\d{1,3}(\.\d{1,3}){3}', s): return norm('ipv4', s)
        if ':' in s and re.fullmatch(r'[0-9a-fA-F:]+', s): return norm('ipv6', s)
        if '@' in s: return norm('email', s)
        return norm('domain', s)
    def flush(self):
        if self.buf:
            self.c.executemany('insert into obs values (?,?,?,?,?,?,?,?,?,?,?,?)', self.buf)
            self.buf = []
    def close(self):
        self.flush(); self.prov.close()
        self.c.execute('create index ix on obs(t,v)'); self.c.commit()

def rel(p):
    return os.path.relpath(p, RAW)

# ----------------------------------------------------------------------------- collectors
def snap_date(path):
    return TODAY

def col_feodo(S):
    for fn in ('feodo_ipblocklist.csv', 'feodo_aggr.csv'):
        p = os.path.join(RAW, fn)
        if not os.path.exists(p): continue
        used(p, 'abusech_feodo')
        rows = [l for l in open(p, encoding='utf8', errors='ignore') if l.strip() and not l.startswith('#')]
        rd = csv.DictReader(rows)
        for r in rd:
            ip = r.get('dst_ip', '').strip()
            if not ip: continue
            S.add('ipv4' if ':' not in ip else 'ipv6', ip, 'abusech_feodo', cat='c2', fam=(r.get('malware') or '').strip(),
                  first=to_iso(r.get('first_seen_utc')), last=to_iso(r.get('last_online')),
                  ref='https://feodotracker.abuse.ch/browse/host/%s/' % ip, note='port ' + (r.get('dst_port') or '').strip() + ', status ' + (r.get('c2_status') or '').strip(),
                  off=1 if (r.get('c2_status') or '').strip().lower() == 'offline' else 0, pfile=p, rawtok=ip)

def col_sslbl(S):
    p = os.path.join(RAW, 'sslbl_certs.csv')
    if os.path.exists(p):
        used(p, 'abusech_sslbl')
        for l in open(p, encoding='utf8', errors='ignore'):
            if l.startswith('#') or not l.strip(): continue
            a = next(csv.reader([l]))
            if len(a) < 3: continue
            reason = a[2].strip(); fam = re.sub(r'\s*C&C\s*$', '', reason).strip()
            S.add('ssl_sha1', a[1], 'abusech_sslbl', cat='c2', fam=fam, tags=reason, first=to_iso(a[0]),
                  ref='https://sslbl.abuse.ch/ssl-certificates/sha1/%s/' % a[1].strip().lower(), pfile=p, rawtok=a[1].strip())
    p = os.path.join(RAW, 'sslbl_ja3.csv')
    if os.path.exists(p):
        used(p, 'abusech_sslbl')
        for l in open(p, encoding='utf8', errors='ignore'):
            if l.startswith('#') or not l.strip(): continue
            a = next(csv.reader([l]))
            if len(a) < 4: continue
            S.add('ja3', a[0], 'abusech_sslbl', cat='c2', tags=a[3].strip(), first=to_iso(a[1]), last=to_iso(a[2]),
                  ref='https://sslbl.abuse.ch/ja3-fingerprints/%s/' % a[0].strip().lower(), pfile=p, rawtok=a[0].strip())
    p = os.path.join(RAW, 'sslbl_ips.csv')
    if os.path.exists(p):
        used(p, 'abusech_sslbl')
        for l in open(p, encoding='utf8', errors='ignore'):
            if l.startswith('#') or not l.strip(): continue
            a = next(csv.reader([l]))
            if len(a) >= 2:
                S.add('auto', a[1], 'abusech_sslbl', cat='c2', first=to_iso(a[0]), pfile=p, rawtok=a[1].strip())

def col_ipsum(S):
    p = os.path.join(RAW, 'ipsum.txt')
    if not os.path.exists(p): return
    used(p, 'ipsum')
    for l in open(p, encoding='utf8', errors='ignore'):
        if l.startswith('#') or not l.strip(): continue
        a = l.split()
        S.add('ipv4', a[0], 'ipsum', cat='attacker', last=TODAY, ref='https://github.com/stamparm/ipsum',
              note=('listed on %s blocklists' % a[1]) if len(a) > 1 else '', pfile=p, rawtok=a[0])

def col_phish(S):
    d = os.path.join(RAW, 'mitchellkrogza_Phishing.Database')
    for fn, t in PHISH:
        p = os.path.join(d, fn)
        if not os.path.exists(p): continue
        used(p, 'phishingdb')
        for l in open(p, encoding='utf8', errors='ignore'):
            s = l.strip()
            if s and not s.startswith('#'):
                S.add(t, s, 'phishingdb', cat='phishing', last=TODAY, ref='https://github.com/Phishing-Database/Phishing.Database', pfile=p, rawtok=s)

# ---- generic text scanning for vendor repositories
URL_RX = re.compile(r'(?:https?|ftp)://[^\s"\'<>`,]+', re.I)
H_RX = re.compile(r'(?<![0-9A-Fa-f])(?:[0-9A-Fa-f]{64}|[0-9A-Fa-f]{40}|[0-9A-Fa-f]{32})(?![0-9A-Fa-f])')
IP_RX = re.compile(r'(?<![\d.])(?:\d{1,3}\.){3}\d{1,3}(?![\d.]*\d)')
BAREDOM_RX = re.compile(r'^[a-z0-9_][a-z0-9_.-]*\.[a-z]{2,63}$', re.I)
REFHOSTS = ('github.com', 'githubusercontent.com', 'twitter.com', 'x.com', 'virustotal.com', 'attack.mitre.org', 'mitre.org', 'welivesecurity.com', 'talosintelligence.com',
            'unit42.paloaltonetworks.com', 'paloaltonetworks.com', 'volexity.com', 'linkedin.com', 'youtube.com', 'wikipedia.org', 'any.run', 'hybrid-analysis.com',
            'bleepingcomputer.com', 'microsoft.com', 'blog.talosintelligence.com', 'cisa.gov', 'us-cert.gov', 'securelist.com', 'mandiant.com', 'cloud.google.com')
def is_ref_url(u):
    try:
        h = (urllib.parse.urlsplit(u).hostname or '').lower()
    except ValueError:
        return True
    return any(h == x or h.endswith('.' + x) for x in REFHOSTS)
CIDR_RX = re.compile(r'(?<![\d.])((?:\d{1,3}\.){3}\d{1,3})/(\d{1,2})(?!\d)')
VER_BEFORE = re.compile(r'(?i)(version|ver|build|release|rev|v)[\s.:]*$')
NOT_TLD = set('sh py pl zip mov rs cc md so exe dll bat ps1 js vbs jar doc docx xls xlsx pdf txt log dat bin tmp cfg conf json xml html php asp aspx lnk iso img msi sys ini cs rb go'.split())
def scan_line(line, allow_bare_domain=False, hashes_only=False):
    """yield (type, raw_token_after_refang), rest_of_line"""
    s = refang(line)
    rest = s
    out = []
    for m in URL_RX.finditer(s):
        u = m.group(0).rstrip('.,;:)]}')
        if not hashes_only and not is_ref_url(u):
            out.append(('url', u))
        rest = rest.replace(m.group(0), ' ')
    for m in H_RX.finditer(rest):
        h = m.group(0)
        out.append(({32: 'md5', 40: 'sha1', 64: 'sha256'}[len(h)], h))
    rest2 = H_RX.sub(' ', rest)
    if not hashes_only:
        # address ranges in reports (for example victim ISP ranges) are not treated as indicators
        rest3 = CIDR_RX.sub(' ', rest2)
        for m in IP_RX.finditer(rest3):
            if VER_BEFORE.search(rest3[max(0, m.start() - 12):m.start()]):
                continue
            out.append(('ipv4', m.group(0)))
        rest4 = IP_RX.sub(' ', rest3)
        if allow_bare_domain:
            for tok in re.split(r'[\s,;|"\'`()\[\]{}<>]+', rest4):
                tok = tok.strip('.:/')
                if BAREDOM_RX.match(tok) and tok.rsplit('.', 1)[1].lower() not in NOT_TLD:
                    out.append(('domain', tok))
    return out, re.sub(r'\s+', ' ', rest2).strip()

def scan_cells(S, sid, p, lines, ctx, delim):
    for row in csv.reader(lines, delimiter=delim):
        cells = [x.strip() for x in row]
        for i, cell in enumerate(cells):
            if not cell: continue
            out, _ = scan_line(cell, allow_bare_domain=(' ' not in cell))
            if not out: continue
            others = ' | '.join(x for j, x in enumerate(cells) if j != i and x)[:200]
            for t, tok in out:
                S.add(t, tok, sid, cat=ctx.get('cat', 'malware_ioc'), fam=ctx.get('fam', ''), act=ctx.get('act', ''), tags=ctx.get('tags', ''),
                      first=ctx.get('first', ''), ref=ctx.get('ref', ''), note=others, pfile=p, rawtok=tok)
def scan_file(S, sid, p, lines, ctx):
    if p.lower().endswith('.csv'):
        return scan_cells(S, sid, p, lines, ctx, ',')
    body = [l for l in lines if l.strip()]
    if body and sum(1 for l in body if '\t' in l) / len(body) > 0.5:
        return scan_cells(S, sid, p, lines, ctx, '\t')
    pl = pure_list(lines)
    for l in lines:
        add_scan(S, sid, p, l, ctx, allow_dom=pl)

CTX_CVE = lambda *a: ';'.join(sorted(set(x.upper() for s in a for x in CVE_RE.findall(s or ''))))
def add_scan(S, sid, p, line, ctx, allow_dom=False, defanged_ok=True):
    out, rest = scan_line(line, allow_dom)
    for t, tok in out:
        note = rest[:200] if rest and rest != tok else ''
        S.add(t, tok, sid, cat=ctx.get('cat', 'malware_ioc'), fam=ctx.get('fam', ''), act=ctx.get('act', ''), tags=ctx.get('tags', ''),
              first=ctx.get('first', ''), ref=ctx.get('ref', ''), note=note, pfile=p, rawtok=tok)

def pure_list(lines):
    body = [l.strip() for l in lines if l.strip() and not l.lstrip().startswith(('#', '//'))]
    if not body: return False
    return sum(1 for l in body if len(l.split()) == 1) / len(body) > 0.8

def blob_url(repo, d, p):
    commit = subprocess.run(['git', '-C', d, 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()
    return GH + repo + '/blob/' + commit + '/' + urllib.parse.quote(os.path.relpath(p, d))
def tree_url(repo, d, p):
    commit = subprocess.run(['git', '-C', d, 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()
    return GH + repo + '/tree/' + commit + '/' + urllib.parse.quote(os.path.relpath(p, d))

def stix_file(S, sid, p, ctx):
    try:
        j = json.load(open(p, encoding='utf8', errors='ignore'))
    except Exception:
        return False
    objs = j.get('objects') if isinstance(j, dict) else None
    if not objs: return False
    report = ''; names = collections.defaultdict(set); date = ''
    for o in objs:
        if not isinstance(o, dict): continue
        ty = o.get('type')
        if ty == 'report':
            report = o.get('name', ''); date = to_iso(o.get('published') or o.get('created') or '')
        elif ty in ('malware', 'tool', 'intrusion-set', 'threat-actor', 'campaign'):
            names[ty].add(o.get('name', ''))
        elif ty == 'x-misp-attribute' and o.get('x_misp_type') in ('threat-actor', 'malware-type', 'campaign-name', 'vulnerability'):
            names[o.get('x_misp_type')].add(str(o.get('x_misp_value', '')))
    labels = set()
    for o in objs:
        if isinstance(o, dict) and o.get('type') == 'report':
            labels |= set(x.strip() for x in o.get('labels', []) if x.strip() and not x.startswith('misp:') and not x.startswith('tlp'))
    act = ';'.join(sorted(names['intrusion-set'] | names['threat-actor']))
    fam = ';'.join(sorted(names['malware'] | names['tool']))
    tags = ';'.join(x for x in [report] + sorted(labels) + sorted(names['campaign'] | names['campaign-name'] | names['vulnerability']) if x)
    n = 0
    for o in objs:
        if not isinstance(o, dict) or o.get('type') != 'indicator': continue
        pat = o.get('pattern', '')
        for prop, val in re.findall(r"([A-Za-z0-9_:.\-']+)\s*=\s*'((?:[^'\\]|\\.)*)'", pat):
            prop = prop.lower().replace("'", '')
            t = None
            if 'hashes' in prop:
                t = {'md5': 'md5', 'sha-1': 'sha1', 'sha1': 'sha1', 'sha-256': 'sha256', 'sha256': 'sha256'}.get(prop.split('.')[-1])
            elif prop.startswith('ipv4-addr'): t = 'ipv4'
            elif prop.startswith('ipv6-addr'): t = 'ipv6'
            elif prop.startswith('domain-name'): t = 'domain'
            elif prop.startswith('url'): t = 'url'
            elif prop.startswith('email-addr'): t = 'email'
            if t:
                c = dict(ctx); c.update(fam=fam, act=act, tags=(ctx.get('tags', '') + ';' + tags).strip(';'), first=ctx.get('first') or to_iso(o.get('valid_from') or date))
                S.add(t, val.replace("\\'", "'"), sid, cat=ctx.get('cat', 'malware_ioc'), fam=c['fam'], act=c['act'], tags=c['tags'], first=c['first'],
                      ref=ctx.get('ref', ''), note=(o.get('description') or '')[:200], pfile=p, rawtok=val.replace("\\'", "'"))
                n += 1
    return True

def walk_files(d, exts, skipdirs=('.git',)):
    for root, dirs, files in os.walk(d):
        dirs[:] = [x for x in dirs if x not in skipdirs]
        for f in sorted(files):
            if f.lower().endswith(exts):
                yield os.path.join(root, f)

def col_eset(S):
    d = os.path.join(RAW, 'eset_malware-ioc')
    if not os.path.isdir(d): return
    for top in sorted(os.listdir(d)):
        tp = os.path.join(d, top)
        if not os.path.isdir(tp) or top.startswith('.'): continue
        ctx = dict(cat='malware_ioc', tags='report:' + top, ref=tree_url('eset/malware-ioc', d, tp))
        for p in walk_files(tp, ('.adoc', '.sha256', '.sha1', '.md5', '.txt', '.csv')):
            used(p, 'eset')
            lines = open(p, encoding='utf8', errors='ignore').read().splitlines()
            heading = ''
            hashes_only = p.endswith(('.sha256', '.sha1', '.md5'))
            for l in lines:
                if l.startswith('='):
                    heading = l.strip('= ').lower(); continue
                if hashes_only:
                    add_scan(S, 'eset', p, l, ctx); continue
                netsec = bool(re.search(r'network|domain|c&c|c2|ioc|infrastructure|url|ip', heading))
                tbl = l.startswith('|')
                add_scan(S, 'eset', p, l, ctx, allow_dom=(netsec and tbl))

def col_unit42(S):
    d = os.path.join(RAW, 'pan-unit42_iocs')
    if not os.path.isdir(d): return
    unit42_paths = list(walk_files(d, ('.txt', '.text', '.csv', '.json', '.ioc', '.tsv')))
    # extensionless IOC files in Unit 42 SolarStorm/ (SolarWinds compromise, APT29 alias SolarStorm)
    ss = os.path.join(d, 'SolarStorm')
    if os.path.isdir(ss):
        unit42_paths += [os.path.join(ss, f) for f in sorted(os.listdir(ss)) if '.' not in f and os.path.isfile(os.path.join(ss, f))]
    for p in unit42_paths:
        bn = os.path.basename(p)
        if bn.lower() in ('requirements.txt', 'license', 'readme.txt'): continue
        rp = os.path.relpath(p, d); parts = rp.split(os.sep)
        report = parts[0] if len(parts) > 1 else os.path.splitext(parts[0])[0]
        m = re.match(r'(\d{4}-\d{2}-\d{2})', bn)
        ctx = dict(cat='malware_ioc', tags='report:' + report + (';' + 'file:' + bn if len(parts) > 1 else ''), ref=blob_url('pan-unit42/iocs', d, p), first=m.group(1) if m else '')
        if os.path.getsize(p) > 60 * 1024 * 1024: continue
        used(p, 'unit42')
        if p.endswith('.json') and stix_file(S, 'unit42', p, ctx):
            continue
        lines = open(p, encoding='utf8', errors='ignore').read().splitlines()
        scan_file(S, 'unit42', p, lines, ctx)

def col_volexity(S):
    d = os.path.join(RAW, 'volexity_threat-intel')
    if not os.path.isdir(d): return
    for p in walk_files(d, ('.txt', '.csv')):
        rp = os.path.relpath(p, d); parts = rp.split(os.sep)
        if len(parts) < 3 or parts[-1].lower() in ('requirements.txt',) or 'license' in parts[-1].lower(): continue
        report = parts[1]; m = re.match(r'(\d{4}-\d{2}-\d{2})', report)
        ctx = dict(cat='malware_ioc', tags='report:' + report, ref=tree_url('volexity/threat-intel', d, os.path.join(d, parts[0], parts[1])), first=m.group(1) if m else '')
        used(p, 'volexity')
        lines = open(p, encoding='utf8', errors='ignore').read().splitlines()
        if p.endswith('.csv') and lines:
            rd = list(csv.reader(lines))
            hdr = [h.strip().lower() for h in rd[0]] if rd else []
            if 'value' in hdr and 'entity_type' in hdr:
                vi, ti = hdr.index('value'), hdr.index('entity_type'); di = hdr.index('description') if 'description' in hdr else None
                for r in rd[1:]:
                    if len(r) <= max(vi, ti): continue
                    et = r[ti].strip().lower(); val = r[vi].strip(); desc = r[di].strip() if di is not None and di < len(r) else ''
                    t = {'file': None, 'hostname': 'domain', 'domain': 'domain', 'ip': 'auto', 'ipv4': 'ipv4', 'ipaddress': 'auto', 'url': 'url', 'email': 'email'}.get(et)
                    if et == 'file': t = 'auto'
                    if t and et == 'file' and ',' in val:
                        # Volexity lists sha256,sha1,md5 of one sample in a single cell
                        for part in (x.strip() for x in val.split(',')):
                            if re.fullmatch(r'(?i)([0-9a-f]{32}|[0-9a-f]{40}|[0-9a-f]{64})', part):
                                S.add('auto', part, 'volexity', cat='malware_ioc', tags=ctx['tags'] + ';entity:' + et, first=ctx['first'], ref=ctx['ref'], note=desc, pfile=p, rawtok=part)
                        continue
                    if t:
                        S.add(t, val, 'volexity', cat='malware_ioc', tags=ctx['tags'] + ';entity:' + et, first=ctx['first'], ref=ctx['ref'], note=desc, pfile=p, rawtok=val)
                continue
        scan_file(S, 'volexity', p, lines, ctx)

def col_talos(S):
    d = os.path.join(RAW, 'Cisco-Talos_IOCs')
    if not os.path.isdir(d): return
    for p in walk_files(d, ('.json', '.txt')):
        rp = os.path.relpath(p, d); parts = rp.split(os.sep)
        if len(parts) < 3 or not re.match(r'\d{4}$', parts[0]): continue
        base = os.path.splitext(p)[0]
        m = re.match(r'(\d{4})/(\d{2})', rp)
        ctx = dict(cat='malware_ioc', tags='report:' + os.path.splitext(parts[-1])[0], ref=blob_url('Cisco-Talos/IOCs', d, p), first='')
        if p.endswith('.txt') and os.path.exists(base + '.json'): continue
        used(p, 'talos')
        if p.endswith('.json'):
            if not stix_file(S, 'talos', p, ctx):
                for l in open(p, encoding='utf8', errors='ignore').read().splitlines():
                    add_scan(S, 'talos', p, l, ctx, allow_dom=False)
        else:
            lines = open(p, encoding='utf8', errors='ignore').read().splitlines()
            scan_file(S, 'talos', p, lines, ctx)

# ---- restricted sources: parsed only so excluded counts can be reported; their values are never published
def col_restricted(S):
    d = os.path.join(RAW, 'firehol_blocklist-ipsets')
    for fn in FIREHOL_COUNT_ONLY:
        p = os.path.join(d, fn)
        if os.path.exists(p):
            for l in open(p, encoding='utf8', errors='ignore'):
                s = l.strip()
                if s and not s.startswith('#'):
                    S.add('ip-cidr' if '/' in s else 'ipv4', s, 'firehol:' + fn.rsplit('.', 1)[0])
    p = os.path.join(RAW, 'tor_exit.txt')
    if os.path.exists(p):
        for l in open(p, encoding='utf8', errors='ignore'):
            if l.strip(): S.add('ipv4', l.strip(), 'tor_exit')
    cdir = os.path.join(RAW, 'circl'); mp = os.path.join(RAW, 'circl_manifest.json')
    if os.path.isdir(cdir) and os.path.exists(mp):
        TY = {'ip-src': 'auto', 'ip-dst': 'auto', 'domain': 'domain', 'hostname': 'domain', 'url': 'url', 'md5': 'md5', 'sha1': 'sha1', 'sha256': 'sha256',
              'email-src': 'email', 'email-dst': 'email', 'ja3-fingerprint-md5': 'ja3', 'x509-fingerprint-sha1': 'ssl_sha1'}
        def atts(e):
            for a in e.get('Attribute', []): yield a
            for o in e.get('Object', []) or []:
                for a in o.get('Attribute', []): yield a
        for u in json.load(open(mp)):
            fp = os.path.join(cdir, u + '.json')
            if not os.path.exists(fp): continue
            try: e = json.load(open(fp))['Event']
            except Exception: continue
            for a in atts(e):
                ty = a.get('type', ''); val = str(a.get('value', ''))
                if '|' in ty:
                    parts = ty.split('|'); vals = val.split('|')
                    ty = parts[-1] if parts[0] in ('filename', 'domain', 'hostname') and parts[-1] in TY else parts[0]
                    val = vals[-1] if ty == parts[-1] else vals[0]
                if ty in TY:
                    S.add(TY[ty], val, 'circl_osint')

# ----------------------------------------------------------------------------- output writers
class PartWriter:
    def __init__(self, dirpath, prefix, header):
        self.dir, self.prefix, self.header = dirpath, prefix, header
        self.idx = -1; self.files = []; self.rows = 0; self.f = None
        self._open()
    def _open(self):
        if self.f:
            self._close()
        self.idx += 1
        p = os.path.join(self.dir, '%s_part%02d.csv.gz' % (self.prefix, self.idx))
        self.raw = open(p, 'wb'); self.gz = gzip.GzipFile(fileobj=self.raw, mode='wb', compresslevel=6, mtime=0)
        self.f = io.TextIOWrapper(self.gz, encoding='utf8', newline='')
        self.w = csv.writer(self.f); self.w.writerow(self.header); self.path = p; self.n = 0
    def _close(self):
        self.f.flush(); self.f.detach(); self.gz.close(); self.raw.close(); self.files.append(self.path)
    def write(self, row):
        self.w.writerow(row); self.rows += 1; self.n += 1
        if self.n % 5000 == 0:
            self.f.flush()
            if self.raw.tell() > MAXPART:
                self._open()
    def close(self):
        if self.f:
            self._close(); self.f = None
        if self.n == 0 and self.files and self.rows == 0:
            pass
        return self.files

class RotatingGz:
    """write text chunks to gzip parts, rotating by compressed size"""
    def __init__(self, dirpath, prefix, ext, head='', tail='', limit=MAXPART):
        self.dir, self.prefix, self.ext, self.head, self.tail, self.limit = dirpath, prefix, ext, head, tail, limit
        self.idx = -1; self.files = []; self.cur = None; self.count = 0
    def _open(self):
        self.idx += 1
        p = os.path.join(self.dir, '%s_part%02d.%s.gz' % (self.prefix, self.idx, self.ext))
        self.raw = open(p, 'wb'); self.gz = gzip.GzipFile(fileobj=self.raw, mode='wb', compresslevel=6, mtime=0)
        self.cur = p; self.n = 0; self.first = True
        self.gz.write(self.head.encode())
    def _close(self):
        self.gz.write(self.tail.encode()); self.gz.close(); self.raw.close(); self.files.append(self.cur); self.cur = None
    def write(self, s, sep=''):
        if self.cur is None:
            self._open()
        self.gz.write(((sep if not self.first else '') + s).encode()); self.first = False; self.n += 1; self.count += 1
        if self.n % 2000 == 0:
            self.gz.flush()
            if self.raw.tell() > self.limit:
                self._close()
    def close(self):
        if self.cur is not None:
            self._close()
        return self.files

COLS = ['ioc_type', 'value', 'category', 'malware_family', 'threat_actor', 'related_to', 'sources', 'licenses', 'first_seen', 'last_seen', 'status',
        'confidence', 'fp_flag', 'fp_detail', 'reference_url', 'notes', 'cves', 'cve_kev', 'attack_group_id', 'attack_software_id', 'attack_techniques',
        'asn', 'as_name', 'country', 'n_sources']
TYPES = ['ipv4', 'ipv6', 'ip-cidr', 'domain', 'url', 'md5', 'sha1', 'sha256', 'ssl_sha1', 'ja3', 'email', 'other']
EXPORT_TYPES = {'ipv4', 'ipv6', 'ip-cidr', 'domain', 'url', 'md5', 'sha1', 'sha256', 'ssl_sha1', 'email'}

_match_cache = {}
def match_names(text):
    if not text:
        return ()
    r = _match_cache.get(text)
    if r is None:
        r = AL.find(text)
        if len(_match_cache) < 200000:
            _match_cache[text] = r
    return r
def clean_name(x):
    return re.sub(r'\s*-\s*[GS]\d{4}$', '', x).strip()
def split_items(s):
    return [x.strip() for x in re.split(r'[;]', s or '') if x.strip()]
def parse_iso(s):
    try:
        return datetime.datetime.strptime(s[:10], '%Y-%m-%d').replace(tzinfo=datetime.timezone.utc)
    except Exception:
        return None

def confidence(rel, nsrc, age, fpflag, strict, off):
    c = rel + min(24, 8 * (nsrc - 1))
    c += 0 if age is None and False else 0
    if age is None: c -= 10
    elif age <= 30: c -= 0
    elif age <= 90: c -= 5
    elif age <= 365: c -= 15
    else: c -= 30
    c -= {'warninglist': 30, 'cloud_cdn': 10, 'popular_top1k': 40, 'popular_top10k': 30, 'popular_top100k': 15, 'popular_top1m': 5}.get(fpflag, 0)
    if strict: c -= 20
    if off: c -= 15
    return max(0, min(100, int(round(c))))

def merge_all(prev, stats):
    db = sqlite3.connect(DB)
    db.execute('create table if not exists pub(t,v)')
    db.execute('delete from pub')
    main_w = {}
    fp_w = PartWriter(OUT_FP, 'ioc_likely_false_positive', COLS)
    export = open(os.path.join(WORK, 'export_tmp.jsonl'), 'w', encoding='utf8')
    newstate = {}
    cnt = collections.Counter(); per_src = collections.Counter(); per_cat = collections.Counter()
    actors = collections.Counter(); fams = collections.Counter(); tagc = collections.Counter(); cvec = collections.Counter()
    fpc = collections.Counter(); statc = collections.Counter(); excl = collections.Counter(); excl_total = collections.Counter()
    known = unknown = 0
    changes = dict(added=collections.Counter(), removed=collections.Counter(), newly_stale=collections.Counter(), new_actors=collections.Counter(), new_fams=collections.Counter())
    pubbuf = []
    for t in TYPES:
        cur = db.execute('select v,src,cat,fam,act,tags,first,last,ref,note,off from obs where t=? order by v', (t,))
        w = None
        prev_t = prev.get(t, {})
        seen_now = {}
        grp = []; curv = None
        def process(v, grp):
            nonlocal w, known, unknown
            yes = [g for g in grp if src_info(g[1])[2] == 'yes']
            if not yes:
                for s in set(g[1] for g in grp):
                    excl[s] += 1
                excl_total[t] += 1
                return
            srcs = sorted(set(g[1] for g in yes))
            cats = sorted(set(g[2] for g in yes if g[2]))
            fam_raw = [clean_name(x) for g in yes for x in split_items(g[3])]
            act_raw = [clean_name(x) for g in yes for x in split_items(g[4])]
            tag_items = []
            for g in yes:
                for x in split_items(g[5]):
                    if x not in tag_items: tag_items.append(x)
            note = next((g[9] for g in yes if g[9]), '')
            firsts = [g[6] for g in yes if g[6]]; lasts = [g[7] for g in yes if g[7]]
            refs = []
            for g in yes:
                if g[8] and g[8] not in refs: refs.append(g[8])
            off_all = all(g[10] for g in yes)
            # families and actors
            fams_c = []; acts_c = []; aliases = []
            def addf(x):
                if x and x not in fams_c: fams_c.append(x)
            def adda(x):
                if x and x not in acts_c: acts_c.append(x)
            for f in fam_raw:
                hit = AL.map.get(alnum_key(f))
                if hit and hit[0] == 'software':
                    addf(hit[1]);
                    if hit[1] != f: aliases.append(f)
                elif hit and hit[0] == 'actor':
                    adda(hit[1]); aliases.append(f)
                else:
                    addf(f)
            for a in act_raw:
                hit = AL.map.get(alnum_key(a))
                if hit and hit[0] == 'actor':
                    adda(hit[1])
                    if hit[1] != a: aliases.append(a)
                else:
                    adda(a)
            for kind, canon, mt in match_names(' ; '.join(tag_items + [note] + fam_raw + act_raw)):
                if kind == 'actor': adda(canon)
                else: addf(canon)
                if mt.lower() != canon.lower(): aliases.append(mt)
            demoted = []
            acts_c = actor_improvements(t, v, srcs, acts_c, fams_c, demoted, tag_items, note)
            related = list(demoted)
            for x in tag_items + aliases:
                if x and x not in related and x not in fams_c and x not in acts_c: related.append(x)
            related = related[:40]
            cves = sorted(set(m.upper() for m in CVE_RE.findall(' '.join(tag_items + [note] + refs + fam_raw))))
            for c in cves:
                if c not in related: related.append(c)
            kev = ('yes' if any(c in KEV for c in cves) else 'no') if cves else ''
            gids = sorted(set(AL.actor_group[a] for a in acts_c if AL.actor_group.get(a)))
            sids = sorted(set(AL.soft_id[f] for f in fams_c if AL.soft_id.get(f)))
            techs = set()
            for a in acts_c: techs |= AL.actor_tech.get(a, set())
            for f in fams_c: techs |= AL.soft_tech.get(f, set())
            # false-positive context (local data only informs strict exclusion)
            flag, detail, strict = fp_check(t, v)
            asn = as_name = country = ''
            if t in ('ipv4', 'ipv6', 'ip-cidr'):
                asn, country, as_name = asn_lookup(v.split('/')[0])
            first = min(firsts) if firsts else ''; last = max(lasts) if lasts else ''
            basis = parse_iso(last or first)
            age = (NOW - basis).days if basis else None
            if off_all or (age is not None and age > 90): status = 'stale'
            elif age is not None: status = 'active'
            else: status = 'unknown'
            rel_ = max(src_info(s)[1] for s in srcs)
            conf = confidence(rel_, len(srcs), age, flag, strict, off_all)
            lic = sorted(set(src_info(s)[3] for s in srcs))
            row = [t, v, ';'.join(cats), ';'.join(fams_c), ';'.join(acts_c) if acts_c else 'unknown', ';'.join(related)[:1500], ';'.join(srcs), ';'.join(lic),
                   first, last, status, conf, flag, detail, ' '.join(r.replace(' ', '%20') for r in refs[:3]), note, ';'.join(cves), kev, ';'.join(gids), ';'.join(sids),
                   ';'.join(sorted(techs)), asn, as_name, country, len(srcs)]
            if POLICY.search(' '.join(str(x) for x in row)):
                stats['dropped_policy_filter'] += 1
                return
            if strict:
                fp_w.write(row); cnt['fp'] += 1
                return
            if w is None:
                w = PartWriter(OUT, 'ioc_' + t.replace('-', '_'), COLS)
            w.write(row)
            pubbuf.append((t, v))
            cnt[t] += 1
            for s in srcs: per_src[s] += 1
            for c in cats: per_cat[c] += 1
            statc[status] += 1; fpc[flag] += 1
            if acts_c:
                known += 1
                for a in acts_c: actors[a] += 1
            else:
                unknown += 1
            for f in fams_c: fams[f] += 1
            for x in tag_items: tagc[x] += 1
            for c in cves: cvec[c] += 1
            newstate[(t, v)] = status
            pv = prev_t.get(v)
            if pv is None:
                changes['added'][t] += 1
                for a in acts_c: changes['new_actors'][a] += 1
                for f in fams_c: changes['new_fams'][f] += 1
            elif pv == 'active' and status == 'stale':
                changes['newly_stale'][t] += 1
            if t in EXPORT_TYPES and (acts_c or fams_c or cves) and flag != 'warninglist':
                export.write(json.dumps(dict(t=t, v=v, cat=cats, fam=fams_c, act=acts_c, rel=related[:15], src=srcs, first=first, last=last, conf=conf,
                                             ref=refs[:2], cves=cves, status=status)) + '\n')
            if len(pubbuf) >= 50000:
                db.executemany('insert into pub values (?,?)', pubbuf); pubbuf.clear()
        for row in cur:
            if row[0] != curv:
                if grp: process(curv, grp)
                grp = []; curv = row[0]
            grp.append(tuple(row))
        if grp: process(curv, grp)
        # normalise group tuple indices: g = (v, src, cat, fam, act, tags, first, last, ref, note, off)
        if w: w.close()
        for v in prev_t:
            if (t, v) not in newstate:
                changes['removed'][t] += 1
        log('merged', t, cnt[t])
    db.executemany('insert into pub values (?,?)', pubbuf)
    db.execute('create index if not exists ipub on pub(t,v)'); db.commit(); db.close()
    export.close(); fp_w.close()
    return dict(cnt=cnt, per_src=per_src, per_cat=per_cat, actors=actors, fams=fams, tags=tagc, cves=cvec, fp=fpc, status=statc, excl=excl, excl_total=excl_total,
                known=known, unknown=unknown, changes=changes, newstate=newstate)

# ----------------------------------------------------------------------------- exports (STIX 2.1, MISP feed)
NS = uuid.UUID('5d1e2a74-6b0c-4f3e-9a55-3c1a0c9f7e01')
def u5(s):
    return str(uuid.uuid5(NS, s))
def stix_ts(s, default):
    if not s: return default
    if len(s) == 10: s += 'T00:00:00'
    return s.rstrip('Z') + '.000Z'
def esc(v):
    return v.replace('\\', '\\\\').replace("'", "\\'")
def stix_pattern(t, v):
    if t in ('ipv4', 'ip-cidr') and ':' not in v: return "[ipv4-addr:value = '%s']" % esc(v)
    if t in ('ipv6', 'ip-cidr'): return "[ipv6-addr:value = '%s']" % esc(v)
    if t == 'domain': return "[domain-name:value = '%s']" % esc(v)
    if t == 'url': return "[url:value = '%s']" % esc(v)
    if t == 'email': return "[email-addr:value = '%s']" % esc(v)
    if t == 'md5': return "[file:hashes.MD5 = '%s']" % v
    if t == 'sha1': return "[file:hashes.'SHA-1' = '%s']" % v
    if t == 'sha256': return "[file:hashes.'SHA-256' = '%s']" % v
    if t == 'ssl_sha1': return "[x509-certificate:hashes.'SHA-1' = '%s']" % v
    return None
class StixWriter(RotatingGz):
    def _open(self):
        self.head = '{"type":"bundle","id":"bundle--%s","objects":[' % uuid.uuid4()
        self.emitted = set()
        super()._open()
def write_exports(stats):
    p = os.path.join(WORK, 'export_tmp.jsonl')
    ts = NOW.strftime('%Y-%m-%dT%H:%M:%S.000Z')
    sw = StixWriter(OUT_STIX, 'stix_indicators', 'json', head='', tail=']}')
    groups = collections.defaultdict(list)
    n_ind = 0
    def emit(obj):
        sw.write(json.dumps(obj, separators=(',', ':'), ensure_ascii=False), sep=',')
    for line in open(p, encoding='utf8'):
        r = json.loads(line)
        pat = stix_pattern(r['t'], r['v'])
        if not pat: continue
        iid = 'indicator--' + u5('%s:%s' % (r['t'], r['v']))
        vf = stix_ts(r['first'] or r['last'], ts)
        ind = {'type': 'indicator', 'spec_version': '2.1', 'id': iid, 'created': ts, 'modified': ts, 'name': '%s: %s' % (r['t'], r['v'])[:200],
               'pattern': pat, 'pattern_type': 'stix', 'valid_from': vf, 'labels': [c for c in r['cat']] or ['malicious-activity'], 'confidence': r['conf']}
        if r['ref']:
            ind['external_references'] = [{'source_name': ','.join(r['src']), 'url': u} for u in r['ref'][:2]]
        if r['rel']:
            ind['description'] = 'Related to: ' + '; '.join(r['rel'])[:500]
        # SDOs needed
        extra = []
        for a in r['act']:
            if a == 'unknown': continue
            sid = 'threat-actor--' + u5('actor:' + a)
            extra.append(('threat-actor', sid, a))
        for f in r['fam']:
            sid = 'malware--' + u5('malware:' + f)
            extra.append(('malware', sid, f))
        if sw.cur is None: sw._open()
        for ty, sid, nm in extra:
            if sid not in sw.emitted:
                sw.emitted.add(sid)
                o = {'type': ty, 'spec_version': '2.1', 'id': sid, 'created': ts, 'modified': ts, 'name': nm}
                if ty == 'malware': o['is_family'] = True
                if ty == 'threat-actor': o['threat_actor_types'] = ['unknown']
                emit(o)
        emit(ind); n_ind += 1
        for ty, sid, nm in extra:
            emit({'type': 'relationship', 'spec_version': '2.1', 'id': 'relationship--' + u5(iid + sid), 'created': ts, 'modified': ts,
                  'relationship_type': 'indicates', 'source_ref': iid, 'target_ref': sid})
        groups[('actor', r['act'][0]) if r['act'] else ('family', r['fam'][0]) if r['fam'] else ('cve', r['cves'][0])].append(r)
    stats['files_stix'] = sw.close(); stats['stix_indicators'] = n_ind
    # MISP feed format, one event per actor / family / cve group (<= 20000 attributes per event)
    MT = {'ipv4': ('ip-dst', 'Network activity'), 'ipv6': ('ip-dst', 'Network activity'), 'ip-cidr': ('ip-dst', 'Network activity'), 'domain': ('domain', 'Network activity'),
          'url': ('url', 'Network activity'), 'md5': ('md5', 'Payload delivery'), 'sha1': ('sha1', 'Payload delivery'), 'sha256': ('sha256', 'Payload delivery'),
          'ssl_sha1': ('x509-fingerprint-sha1', 'Network activity'), 'email': ('email-src', 'Payload delivery')}
    org = {'name': 'IOC cache', 'uuid': u5('org')}
    idx = 0; raw = None; tf = None; man = {}; files = []; n_events = 0
    def open_tar():
        nonlocal raw, tf, man, idx
        p = os.path.join(OUT_MISP, 'misp_feed_part%02d.tar.gz' % idx); idx += 1
        raw = open(p, 'wb'); tf = tarfile.open(fileobj=raw, mode='w|gz'); man = {}; files.append(p)
    def add_bytes(name, data):
        ti = tarfile.TarInfo(name); ti.size = len(data); ti.mtime = int(NOW.timestamp())
        tf.addfile(ti, io.BytesIO(data))
    def close_tar():
        add_bytes('manifest.json', json.dumps(man).encode()); tf.close(); raw.close()
    open_tar()
    for key, rows in sorted(groups.items(), key=lambda kv: (kv[0][0], kv[0][1])):
        for ci in range(0, len(rows), 20000):
            chunk = rows[ci:ci + 20000]
            ev_uuid = u5('event:%s:%s:%d' % (key[0], key[1], ci))
            info = '%s %s' % (key[0], key[1]) + (' (part %d)' % (ci // 20000 + 1) if len(rows) > 20000 else '')
            tags = []
            if key[0] == 'actor': tags.append({'name': 'misp-galaxy:threat-actor="%s"' % key[1], 'colour': '#0088cc'})
            if key[0] == 'family': tags.append({'name': 'ioc-cache:malware-family="%s"' % key[1], 'colour': '#cc0000'})
            atts = []
            for r in chunk:
                ty, cat = MT[r['t']]
                a = {'uuid': u5('attr:%s:%s:%s' % (ev_uuid, r['t'], r['v'])), 'type': ty, 'category': cat, 'value': r['v'], 'to_ids': True,
                     'comment': '; '.join(r['rel'])[:300], 'timestamp': str(int(NOW.timestamp()))}
                if r['first']: a['first_seen'] = stix_ts(r['first'], ts)
                if r['last']: a['last_seen'] = stix_ts(r['last'], ts)
                atts.append(a)
            date = (max((r['first'] or r['last'] for r in chunk if (r['first'] or r['last'])), default=TODAY))[:10]
            ev = {'Event': {'uuid': ev_uuid, 'info': info, 'date': date, 'analysis': '2', 'threat_level_id': '3', 'published': True,
                            'timestamp': str(int(NOW.timestamp())), 'Orgc': org, 'Tag': tags, 'Attribute': atts}}
            data = json.dumps(ev, ensure_ascii=False).encode()
            add_bytes(ev_uuid + '.json', data)
            man[ev_uuid] = {'info': info, 'date': date, 'timestamp': str(int(NOW.timestamp())), 'analysis': 2, 'threat_level_id': 3, 'Orgc': org, 'Tag': tags}
            n_events += 1
            if raw.tell() > MAXPART:
                close_tar(); open_tar()
    close_tar()
    stats['files_misp'] = files; stats['misp_events'] = n_events

# ----------------------------------------------------------------------------- provenance
def verify_provenance(stats):
    """every published value must come from a raw record: (1) each provenance token must be present in its raw file, (2) every published row must have a verified token"""
    log('provenance check')
    srt = PROV + '.sorted'
    subprocess.run('LC_ALL=C sort -S 400M -t "$(printf "\\t")" -k1,1 -o %s %s' % (srt, PROV), shell=True, check=True)
    db = sqlite3.connect(DB)
    db.execute('drop table if exists pok'); db.execute('create table pok(t,v)')
    bad = 0; checked = 0; cur_file = None; toks = []
    buf = []
    def check(fname, items):
        nonlocal bad, checked
        path = fname
        try:
            raw = open(path, 'rb').read()
        except Exception:
            bad += len(items); return
        text = raw.decode('utf8', errors='ignore')
        if path.endswith('.json'):
            try:
                strings = []
                def walk(o):
                    if isinstance(o, str): strings.append(o)
                    elif isinstance(o, dict):
                        for k, x in o.items(): walk(x)
                    elif isinstance(o, list):
                        for x in o: walk(x)
                walk(json.loads(text))
                text = '\n'.join(strings) + '\n' + text
            except Exception:
                pass
        SPL = re.compile(r"""[\s,;|"'()<>\[\]{}]+""")
        tokset = set(SPL.split(text)); tokset.update(x.strip() for x in text.split(chr(10)))
        rtext = None; rtok = None
        ok_rows = []
        for t, v, rawtok in items:
            found = rawtok in tokset
            if not found:
                found = rawtok in text
            if not found:
                if rtext is None:
                    rtext = chr(10).join(refang(x) for x in text.split(chr(10))); rtok = set(SPL.split(rtext))
                found = rawtok in rtok or rawtok in rtext
            checked += 1
            if found: ok_rows.append((t, v))
            else:
                bad += 1
                if bad <= 40: log('PROV-FAIL', os.path.basename(path), repr(rawtok[:150]), t)
        db.executemany('insert into pok values (?,?)', ok_rows)
    with open(srt, encoding='utf8', errors='ignore') as f:
        for line in f:
            a = line.rstrip('\n').split('\t')
            if len(a) < 4: continue
            if a[0] != cur_file:
                if cur_file is not None: check(cur_file, buf)
                cur_file = a[0]; buf = []
            buf.append((a[2], a[3], a[1]))
        if cur_file is not None: check(cur_file, buf)
    db.execute('create index ipok on pok(t,v)'); db.commit()
    missing = db.execute('select count(*) from pub p where not exists (select 1 from pok o where o.t=p.t and o.v=p.v)').fetchone()[0]
    total = db.execute('select count(*) from pub').fetchone()[0]
    db.close()
    os.remove(srt)
    stats['prov_tokens_checked'] = checked; stats['prov_tokens_failed'] = bad
    stats['prov_published_rows'] = total; stats['prov_published_without_raw_record'] = missing
    log('provenance: checked', checked, 'failed', bad, 'published', total, 'without record', missing)
    return bad == 0 and missing == 0

# ----------------------------------------------------------------------------- news link-up (optional, needs pyarrow and the local ARGOS label files)
LABELS_GLOB = '/workspace/news_geo_90d/labels/final/labels_*.csv.gz'
def news_linkup(res, stats, topn=50):
    try:
        import pyarrow as pa, pyarrow.csv as pcsv, pyarrow.compute as pc
    except Exception as e:
        log('news: pyarrow missing', e); return
    if not glob.glob(LABELS_GLOB):
        log('news: label files not found, skipping'); return
    actors = collections.Counter(); fams = collections.Counter()
    actors = res['actors']; fams = res['fams']
    present = set(actors) | set(fams)
    present -= {'Havoc', 'Silence', 'Watchdog', 'TURNEDUP', 'Earth Lusca', 'Cactus', 'Wiper', 'Systeminfo', 'PowerLess', 'CyberCrime group', 'Malware', 'Ransomware', 'Play', 'Steal', 'Net', 'Reg'}
    kinds = {a: 'threat_actor' for a in actors}
    for x in fams: kinds.setdefault(x, 'malware_family')
    GENERIC = set('''malware ransomware play steal net reg cmd dok donot spark shark royal milan epic pony maze solar ninja kevin mango chaos
    disco elite shadow storm ghost lotus snake carbon dragon bear panda kitten spider tiger leopard wolf eagle fox cloud dust cobalt
    agent bot loader dropper trojan stealer rat miner worm virus tool shell black white red blue green gold silver iron night sand
    mythic loki hydra octopus pteranodon gorbagelise cleaver magic patchwork lazarus emotet wannacry mimikatz meterpreter empire covenant
    '''.split())
    canon_keys = {alnum_key(n): n for n in present}
    sub = Aliases(); sub.maxn = 4
    def distinctive(alias_text, canon):
        k = alnum_key(alias_text)
        if k == alnum_key(canon):
            # canonical name itself: reject generic single words
            if len(canon.split()) == 1 and (k in GENERIC or len(k) < 5) and not any(ch.isdigit() for ch in k):
                return False
            return True
        # alias: must be multi-word, or contain a digit, or be long and not generic
        if k in GENERIC or k in STOP_ALIASES: return False
        if len(alias_text.split()) >= 2: return True
        if any(ch.isdigit() for ch in k) and len(k) >= 4: return True
        return len(k) >= 8
    kept = collections.Counter()
    for k, (kind, canon) in AL.map.items():
        if canon in present and distinctive(k, canon):
            sub.map[k] = (kind, canon); kept[canon] += 1
    for n in present:
        if distinctive(n, n):
            sub.map[alnum_key(n)] = ('actor' if kinds[n] == 'threat_actor' else 'software', n)
    log('names present', len(present), 'alias keys kept', len(sub.map))
    def exact_case(txt, mt, canon):
        # the matched words must appear in the title with the same capitalisation as the name or alias is written
        forms = {mt}
        for nm in [canon] + [k for k, (kd, c) in AL.map.items() if c == canon and alnum_key(mt) == k]:
            pass
        pat = r'(?<![A-Za-z0-9])' + r'[\W_]*'.join(re.escape(w) for w in re.findall(r'[A-Za-z0-9]+', mt)) + r'(?![A-Za-z0-9])'
        for m in re.finditer(pat, txt):
            got = re.findall(r'[A-Za-z0-9]+', m.group(0))
            if [g.lower() for g in got] != [w.lower() for w in re.findall(r'[A-Za-z0-9]+', mt)]: continue
            if all(g[0].isupper() or g[0].isdigit() or g.isupper() for g in got if g):
                # reject all-lowercase generic; require capitalised occurrence
                if any(ch.isupper() for ch in m.group(0)):
                    return True
        return False
    hits = collections.defaultdict(list); seen = collections.defaultdict(set)
    opts = pcsv.ConvertOptions(include_columns=['url', 'title', 'topic', 'entities', 'conf'], strings_can_be_null=True)
    prio = {'high': 0, 'medium': 1, 'low': 2}
    files = sorted(glob.glob(LABELS_GLOB))
    for fp in files:
        rd = pcsv.open_csv(fp, convert_options=opts, read_options=pcsv.ReadOptions(block_size=32 << 20))
        for batch in rd:
            tb = pa.Table.from_batches([batch]).filter(pc.equal(pa.Table.from_batches([batch])['topic'], 'cyber'))
            for url, title, topic, ents, conf in zip(*(tb[c].to_pylist() for c in ('url', 'title', 'topic', 'entities', 'conf'))):
                txt = title or ''
                for kind, canon, mt in sub.find(txt):
                    if not distinctive(mt, canon): continue
                    if not exact_case(txt, mt, canon): continue
                    if url in seen[canon]: continue
                    L = hits[canon]
                    if len(L) < 400:
                        seen[canon].add(url); L.append((prio.get(conf or 'low', 2), url, title or '', topic))
        log('scanned', os.path.basename(fp))
    out = os.path.join(OUT, 'actor_family_news.csv.gz')
    n = 0; pol = 0
    with gzip.open(out, 'wt', encoding='utf8', newline='') as fh:
        w = csv.writer(fh); w.writerow(['name', 'kind', 'attack_id', 'news_url', 'title', 'date', 'topic'])
        for canon in sorted(hits):
            for key, url, title, topic in sorted(hits[canon], key=lambda x: x[0])[:50]:
                if POLICY.search(canon + ' ' + url + ' ' + title): pol += 1; continue
                title = title.replace('\u2014', '-').replace('\u2013', '-')
                w.writerow([canon, kinds.get(canon, ''), AL.actor_group.get(canon) or AL.soft_id.get(canon) or '', url, title, '', topic]); n += 1
    log('news rows', n, 'names', len(hits), 'policy dropped', pol)

    stats['news_rows'] = n; stats['news_names'] = len(hits)

# ----------------------------------------------------------------------------- manifest, README, changes, checksums, push
def write_manifest():
    rows = list(MANIFEST)
    for p, sid in sorted(USED.items()):
        if sid in ('abusech_feodo', 'abusech_sslbl', 'ipsum') or not os.path.exists(p):
            if sid not in ('abusech_feodo', 'abusech_sslbl', 'ipsum'): continue
        if not p.startswith(RAW): continue
        # plain downloaded files are already listed once; list files inside cloned repositories individually
        if os.path.dirname(p) == RAW: continue
        rows.append((sid, SRC.get(sid, ('', 0, '', '', '', ''))[5] if sid in SRC else '', rel(p), NOW_ISO, 'file', os.path.getsize(p), sha256_file(p), ''))
    keep_ids = set(SRC) | {'mitre', 'misp_galaxy', 'kev', 'tranco', 'cloud_ranges', 'ip2asn'}
    out = []
    for r in rows:
        name = r[0]
        if name.startswith(('firehol', 'tor_exit', 'circl', 'misp-warninglists')) and not name.startswith('misp-warninglists'):
            continue          # restricted sources are never published and not listed
        if name in ('tranco.zip',):
            continue
        out.append(r)
    with open(os.path.join(OUT, 'SOURCES_MANIFEST.csv'), 'w', newline='', encoding='utf8') as f:
        w = csv.writer(f); w.writerow(['source', 'source_url', 'raw_file', 'downloaded_utc', 'http_status', 'bytes', 'sha256', 'note'])
        for r in out: w.writerow(r)
    return len(out)

def fmt_size(n):
    return '%.1f MB' % (n / 1048576) if n >= 1048576 else '%.1f KB' % (n / 1024)

def write_licenses():
    parts = ['# Licences and attribution notices for included data\n\nEvery indicator in this folder comes from at least one source below that permits redistribution. Indicators whose only sources do not clearly permit redistribution are not published.\n']
    def add(title, path, limit=6000, text=None):
        if text is None:
            if not os.path.exists(path): return
            text = open(path, encoding='utf8', errors='ignore').read()
        parts.append('\n## %s\n\n~~~text\n%s\n~~~\n' % (title, text.strip()[:limit]))
    add('Phishing.Database (MIT)', os.path.join(RAW, 'mitchellkrogza_Phishing.Database', 'LICENSE'))
    add('ESET malware-ioc (BSD 2-clause style)', os.path.join(RAW, 'eset_malware-ioc', 'LICENSE'))
    add('Palo Alto Networks Unit 42 IOCs (MIT)', os.path.join(RAW, 'pan-unit42_iocs', 'LICENSE'))
    add('Volexity threat-intel (BSD 2-clause)', os.path.join(RAW, 'volexity_threat-intel', 'LICENSE.txt'))
    add('Cisco Talos IOCs (CC0 1.0)', os.path.join(RAW, 'Cisco-Talos_IOCs', 'LICENSE'), limit=1800)
    add('stamparm/ipsum (Unlicense)', os.path.join(RAW, 'ipsum_LICENSE.txt'))
    add('abuse.ch Feodo Tracker and SSL Blacklist (CC0)', '', text='Feodo Tracker, SSL Blacklist and YARAify are free to use without limitations according to Creative Commons principles (CC0) for both commercial and non-commercial purposes. (abuse.ch Terms of Use, section 3.4, https://abuse.ch/terms-of-use/). Data is provided as is, on a best effort basis.')
    mt = os.path.join(RAW, 'mitre_LICENSE.txt')
    if os.path.exists(mt):
        t = open(mt, encoding='utf8', errors='ignore').read()
        add('MITRE ATT&CK (group, software and technique identifiers)', '', text=t.split('CAPEC')[0])
    add('MISP galaxies (actor names and aliases)', os.path.join(RAW, 'misp_galaxy_LICENSE.md'), limit=1200)
    add('MISP warning-lists (false-positive flags)', '', text='MISP warning-lists are licensed under CC0 1.0 Universal (Public Domain Dedication), per the README of the warning-lists project.')
    add('iptoasn.com (ASN and country context)', '', text='ip2asn data is published by iptoasn.com under the Public Domain Dedication and License (PDDL v1.0).')
    add('CISA Known Exploited Vulnerabilities catalog (cve_kev flag)', '', text='Published by the US Cybersecurity and Infrastructure Security Agency as a public catalog (https://www.cisa.gov/known-exploited-vulnerabilities-catalog).')
    open(os.path.join(OUT, 'LICENSES.md'), 'w', encoding='utf8').write(''.join(parts))

def top(counter, n):
    return counter.most_common(n)

def write_readme(res, stats, prov_ok, files_info):
    ET = NOW.astimezone(datetime.timezone(datetime.timedelta(hours=-5))) if False else None
    try:
        from zoneinfo import ZoneInfo
        et = NOW.astimezone(ZoneInfo('America/New_York')).strftime('%Y-%m-%d %H:%M %Z')
    except Exception:
        et = NOW_ISO
    cnt = res['cnt']; total = sum(cnt[t] for t in TYPES)
    L = []
    A = L.append
    A('# IOC cache: redistributable public indicators of compromise\n')
    A('Pull date: %s (%s).  Total unique indicators published: **%s** (plus %s in likely_false_positives/).\n' % (et, NOW_ISO, format(total, ','), format(cnt['fp'], ',')))
    A('Every row was taken verbatim from a downloaded public source file. Nothing is synthetic, sampled or invented, and documentation or test indicators (example domains, reserved or private IP ranges, EICAR and empty-file hashes) are excluded. See "Provenance check" below.\n')
    A('## Licensing: only redistributable data is included\n')
    A('An indicator is published only if at least one of its sources clearly permits redistribution (verified from that source\'s own licence or terms page). For such rows only the redistributable sources, references and tags are shown. Indicators whose sources are all restricted or unclear are not in this folder at all. Full licence texts and required attribution notices are in LICENSES.md.\n')
    A('### Included sources\n')
    A('| id | source | licence | rows with this source | evidence and attribution |')
    A('|---|---|---|---|---|')
    for sid, v in SRC.items():
        if v[2] != 'yes': continue
        A('| %s | [%s](%s) | %s | %s | %s |' % (sid, v[0], v[5], v[3], format(res['per_src'].get(sid, 0), ','), v[4]))
    A('\nEnrichment data used for the extra columns: MITRE ATT&CK (group, software and technique IDs; "© The MITRE Corporation. This work is reproduced and distributed with the permission of The MITRE Corporation."), MISP galaxies threat-actor cluster (CC0, actor names and aliases), MISP warning-lists (CC0, false-positive flags), cloud and CDN published address ranges (AWS, Google, Cloudflare, Fastly), iptoasn.com ip2asn (PDDL, ASN and country) and the CISA Known Exploited Vulnerabilities catalog.\n')
    A('### Excluded sources (never published)\n')
    A('Parsed only locally so the number of excluded indicators can be reported. Their values never appear in these files.\n')
    A('| source | reason | unique indicators excluded |')
    A('|---|---|---|')
    exs = collections.defaultdict(int); reasons = {}
    for s, n in res['excl'].items():
        key = 'firehol (all lists, per-list below)' if s.startswith('firehol:') else s
        reasons[key] = src_info(s)[4] if not s.startswith('firehol:') else 'Terms of the upstream list maintainers are not stated or not verified (for example Spamhaus DROP, DShield, blocklist.de, Emerging Threats, AbuseIPDB mirror, StopForumSpam). FireHOL itself is GPL v2 but the lists remain the property of their maintainers.'
        exs[key] += n
    for k in sorted(exs):
        A('| %s | %s | %s |' % (k, reasons[k], format(exs[k], ',')))
    A('| CIRCL OSINT feed attributes that also appear in an included source | attribution from the excluded source is dropped, the indicator stays | (not counted as excluded) |')
    A('| abuse.ch URLhaus, ThreatFox, MalwareBazaar | Bulk exports now require an Auth-Key (legacy URLs return HTTP 410 since 21 October 2026) and the project wants no keys or accounts | not fetched |')
    A('| OpenPhish community feed | robots.txt disallows the feed URL | not fetched |')
    A('| Proofpoint Emerging Threats rules site | robots.txt disallows all crawling | not fetched |')
    A('')
    A('Per-list exclusion counts for FireHOL lists (unique indicators that appear in no included source):\n')
    for s, n in sorted(res['excl'].items()):
        if s.startswith('firehol:'): A('- %s: %s' % (s[8:], format(n, ',')))
    A('\nTotal excluded indicator values by type: ' + ', '.join('%s %s' % (t, format(n, ',')) for t, n in sorted(res['excl_total'].items())) + '.\n')
    A('## Files\n')
    A('One gzip CSV family per indicator type, split into parts of at most about 85 MB (under the 100 MB per-file limit of the hosting service). Rows are sorted by value. SHA256SUMS lists every file.\n')
    A('| file | rows | size |')
    A('|---|---|---|')
    for fn, rows, size in files_info:
        A('| %s | %s | %s |' % (fn, rows, size))
    A('')
    A('## Columns\n')
    A('| column | meaning |')
    A('|---|---|')
    for c, d in [
        ('ioc_type', 'ipv4, ipv6, ip-cidr, domain, url, md5, sha1, sha256, ssl_sha1 (certificate SHA1), ja3, email'),
        ('value', 'normalised indicator (hashes and domains lowercase, valid public IPs only)'),
        ('category', 'what the source says it is: c2, phishing, attacker, malware_ioc, and so on (semicolon list)'),
        ('malware_family', 'family named by a source, normalised to the MITRE ATT&CK software name when it matches an alias'),
        ('threat_actor', 'actor linked by a source (campaign or report names, MISP galaxy and ATT&CK aliases normalised to one canonical name). The literal value **unknown** means no included source links the indicator to an actor'),
        ('related_to', 'semicolon list of everything the sources relate it to: report or campaign name, source labels, CVE ids, aliases as written by the source. Source-derived only'),
        ('sources, licenses', 'included source ids and their licence ids'),
        ('first_seen, last_seen', 'UTC dates from the source where given. For list snapshots (Phishing.Database, ipsum) last_seen is the pull date, meaning it was listed at pull time. Vendor report rows use the report date as first_seen when the path gives one'),
        ('status', 'active, stale (last_seen, or first_seen when there is no last_seen, older than 90 days, or the source marks it offline) or unknown (no date at all)'),
        ('confidence', '0 to 100, formula below'),
        ('fp_flag, fp_detail', 'none; warninglist (matches a MISP warning-list such as public DNS resolvers, sinkholes or known scanners; list names in fp_detail); popular_top1k, popular_top10k, popular_top100k, popular_top1m (domain or host on a public popularity list); or cloud_cdn (hosting, cloud or CDN address range). Flagged rows stay in the main files. Clearly benign domains and hashes (public DNS, root servers, top-10k popular domains, common false-positive lists) are moved to likely_false_positives/'),
        ('reference_url', 'link to the source record, report or repository path (up to three, space separated)'),
        ('notes', 'text the source gives for the record'),
        ('cves, cve_kev', 'CVE ids found in source tags or text; cve_kev is yes when any is in the CISA KEV catalog, no when none is, blank when no CVE'),
        ('attack_group_id, attack_software_id, attack_techniques', 'MITRE ATT&CK group and software IDs for the actor and family, and the technique IDs those groups or software are documented to use'),
        ('asn, as_name, country', 'network context for IP rows from iptoasn.com, country code only'),
        ('n_sources', 'number of included sources listing the indicator')]:
        A('| %s | %s |' % (c, d))
    A('\n### Confidence and status formula\n')
    A('confidence = highest reliability among the included sources (abuse.ch 85 to 90, vendor repositories 85, Phishing.Database 60, ipsum 55) + 8 per additional independent source (maximum +24), then minus a recency penalty based on age of last_seen (or first_seen): 0 for 30 days or less, 5 up to 90 days, 15 up to 365 days, 30 beyond, 10 when no date; minus 30 for a warning-list hit, 10 for a cloud or CDN range, 40, 30, 15 or 5 for popular_top1k, top10k, top100k or top1m, 20 more when moved to likely_false_positives, 15 when every source marks it offline. Clamped to 0 to 100.\n')
    A('## Counts\n')
    A('| ioc_type | rows |'); A('|---|---|')
    for t in TYPES:
        if cnt[t]: A('| %s | %s |' % (t, format(cnt[t], ',')))
    A('\n| source | rows |'); A('|---|---|')
    for s, n in res['per_src'].most_common(): A('| %s | %s |' % (s, format(n, ',')))
    A('\nStatus: ' + ', '.join('%s %s' % (k, format(v, ',')) for k, v in res['status'].most_common()) + '.')
    A('False-positive flags: ' + ', '.join('%s %s' % (k, format(v, ',')) for k, v in res['fp'].most_common()) + '.')
    A('\nIndicators with a named threat actor: **%s**; threat_actor = unknown: **%s**.\n' % (format(res['known'], ','), format(res['unknown'], ',')))
    A('### Top 20 threat actors\n'); A('| actor | indicators |'); A('|---|---|')
    for a, n in top(res['actors'], 20): A('| %s | %s |' % (a, format(n, ',')))
    A('\n### Top 20 malware families\n'); A('| family | indicators |'); A('|---|---|')
    for a, n in top(res['fams'], 20): A('| %s | %s |' % (a, format(n, ',')))
    A('\n### Top 30 related_to values\n'); A('| value | indicators |'); A('|---|---|')
    for a, n in top(res['tags'], 30):
        A('| %s | %s |' % (a.replace('|', '/')[:120], format(n, ',')))
    A('\n### Top 15 CVEs\n'); A('| CVE | indicators | in KEV |'); A('|---|---|---|')
    for a, n in top(res['cves'], 15): A('| %s | %s | %s |' % (a, format(n, ','), 'yes' if a in KEV else 'no'))
    A('\n## Other exports\n')
    A('- stix/: STIX 2.1 bundles (indicator objects with patterns, plus threat-actor and malware objects and indicates relationships) for indicators that carry an actor, family or CVE. %s indicators.' % format(stats.get('stix_indicators', 0), ','))
    A('- misp/: MISP feed format, tar.gz parts with one event per actor, family or CVE group and a manifest.json per part (%s events).' % format(stats.get('misp_events', 0), ','))
    if stats.get('news_rows'):
        A('- actor_family_news.csv.gz: news articles from the ARGOS labelled news dataset that name each actor or family (columns name, kind, attack_id, news_url, title, date, topic). %s rows for %s names. The label files carry no publication date, so date is blank; cyber-topic and high-confidence rows are listed first.' % (format(stats['news_rows'], ','), format(stats['news_names'], ',')))
    A('\n## Provenance check\n')
    A('Before every publish the build re-reads each raw source file and confirms every recorded source token is present in it, and that every published row maps to a verified token. Result for this build: **%s**. Tokens checked: %s, failed: %s. Published rows: %s, without a raw-file record: %s.\n' % ('PASS' if prov_ok else 'FAIL', format(stats.get('prov_tokens_checked', 0), ','), stats.get('prov_tokens_failed', 0), format(stats.get('prov_published_rows', 0), ','), stats.get('prov_published_without_raw_record', 0)))
    A('Raw downloads are described in SOURCES_MANIFEST.csv (source URL, download time in UTC, size, SHA-256, repository commit).\n')
    A('Dropped before publishing (counts only): ' + ', '.join('%s %s' % (k.replace('drop_', ''), format(v, ',')) for k, v in sorted(STATS.items())) + '; rows removed by the organisation-name filter: %s.\n' % format(stats.get('dropped_policy_filter', 0), ','))
    A('## Refresh\n')
    A('Run  python3 iocs/fetch_iocs.py --push  (see the header of the script). It re-downloads every source, rebuilds all files, writes CHANGES_<date>.md, and commits and pushes normally (pull with rebase, never forced). The script reads its organisation-name filter from $IOC_WORK/policy_terms.txt, which is kept outside the repository.\n')
    open(os.path.join(OUT, 'README.md'), 'w', encoding='utf8').write('\n'.join(L).replace('\u2014', '-').replace('\u2013', '-'))

def write_changes(res, prev_total):
    ch = res['changes']
    L = ['# Changes for %s\n' % TODAY, '| ioc_type | added | removed | newly stale |', '|---|---|---|---|']
    for t in TYPES:
        if res['cnt'][t] or ch['removed'][t] or ch['added'][t]:
            L.append('| %s | %d | %d | %d |' % (t, ch['added'][t], ch['removed'][t], ch['newly_stale'][t]))
    L.append('\nTop new malware families: ' + (', '.join('%s (%d)' % x for x in ch['new_fams'].most_common(10)) or 'none'))
    L.append('\nTop new threat actors: ' + (', '.join('%s (%d)' % x for x in ch['new_actors'].most_common(10)) or 'none'))
    L.append('\nTotal published rows: %d (previous run: %s).\n' % (sum(res['cnt'][t] for t in TYPES), prev_total if prev_total is not None else 'first run, everything counts as added'))
    open(os.path.join(OUT, 'CHANGES_%s.md' % TODAY), 'w', encoding='utf8').write('\n'.join(L))

def load_prev():
    prev = {}; total = None
    for t in TYPES:
        p = os.path.join(STATE, 'prev_%s.tsv.gz' % t)
        if os.path.exists(p):
            d = {}
            for l in gzip.open(p, 'rt', encoding='utf8'):
                v, s = l.rstrip('\n').rsplit('\t', 1); d[v] = s
            prev[t] = d; total = (total or 0) + len(d)
    return prev, total
def save_prev(newstate):
    by = collections.defaultdict(list)
    for (t, v), s in newstate.items(): by[t].append((v, s))
    for t in TYPES:
        with gzip.open(os.path.join(STATE, 'prev_%s.tsv.gz' % t), 'wt', encoding='utf8') as f:
            for v, s in sorted(by.get(t, [])): f.write('%s\t%s\n' % (v, s))

def sha_sums():
    lines = []
    for root, dirs, files in os.walk(OUT):
        for f in sorted(files):
            if f == 'SHA256SUMS' or root.endswith('__pycache__'): continue
            p = os.path.join(root, f); lines.append('%s  %s' % (sha256_file(p), os.path.relpath(p, OUT)))
    open(os.path.join(OUT, 'SHA256SUMS'), 'w').write('\n'.join(sorted(lines, key=lambda x: x.split('  ', 1)[1])) + '\n')

def push():
    g = lambda *a, **k: subprocess.run(['git', '-C', REPO] + list(a), capture_output=True, text=True, **k)
    if not g('ls-files').stdout.strip():
        g('sparse-checkout', 'init', '--cone'); g('sparse-checkout', 'set', 'iocs'); r = g('checkout', 'main'); log(r.stderr.strip()[:200])
    ident = ['-c', 'user.name=Micah', '-c', 'user.email=Langford.micah@gmail.com']
    g('add', '-A', 'iocs')
    r = subprocess.run(['git', '-C', REPO] + ident + ['commit', '-q', '-m', 'IOC cache refresh %s' % TODAY, '--author', 'Micah <Langford.micah@gmail.com>'], capture_output=True, text=True)
    log('commit', r.stdout.strip()[:200], r.stderr.strip()[:200])
    for attempt in range(4):
        r = subprocess.run(['git', '-C', REPO] + ident + ['pull', '--rebase', '-q', 'origin', 'main'], capture_output=True, text=True)
        if r.returncode: log('pull', r.stderr[:300])
        r = g('push', 'origin', 'main')
        log('push rc', r.returncode, r.stderr.strip()[-200:])
        if r.returncode == 0: break
        time.sleep(5)
    log('HEAD', g('rev-parse', 'HEAD').stdout.strip())

# ----------------------------------------------------------------------------- main
OUT_FP = os.path.join(OUT, 'likely_false_positives'); OUT_STIX = os.path.join(OUT, 'stix'); OUT_MISP = os.path.join(OUT, 'misp')
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--push', action='store_true'); ap.add_argument('--no-download', action='store_true')
    ap.add_argument('--skip-news', action='store_true'); ap.add_argument('--skip-exports', action='store_true')
    a = ap.parse_args()
    t0 = time.time()
    for d in (OUT_FP, OUT_STIX, OUT_MISP):
        shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    for f in glob.glob(os.path.join(OUT, 'ioc_*_part*.csv.gz')) + glob.glob(os.path.join(OUT, 'CHANGES_%s.md' % TODAY)):
        os.remove(f)
    for u, n in (('https://raw.githubusercontent.com/stamparm/ipsum/master/LICENSE', 'ipsum_LICENSE.txt'), ('https://raw.githubusercontent.com/mitre/cti/master/LICENSE.txt', 'mitre_LICENSE.txt'),
                 ('https://raw.githubusercontent.com/MISP/misp-galaxy/main/LICENSE.md', 'misp_galaxy_LICENSE.md')):
        URLS.setdefault(n, u)
    if not a.no_download:
        download_all()
    load_tlds(); load_attack_and_galaxy(); load_kev(); load_fp(); load_asn()
    prev, prev_total = load_prev()
    S = Sink()
    for fn in (col_feodo, col_sslbl, col_ipsum, col_phish, col_eset, col_unit42, col_volexity, col_talos, col_restricted):
        log('collect', fn.__name__); fn(S)
    S.close()
    log('observations', dict(S.n.most_common(30)))
    stats = collections.Counter()
    res = merge_all(prev, stats)
    ok = verify_provenance(stats)
    if not ok:
        log('PROVENANCE FAILED; not publishing'); sys.exit(2)
    if not a.skip_exports:
        write_exports(stats)
    if not a.skip_news:
        try: news_linkup(res, stats)
        except Exception as e: log('news step failed', repr(e))
    write_licenses()
    nman = write_manifest()
    files_info = []
    for root, dirs, files in sorted(os.walk(OUT)):
        dirs[:] = [d for d in dirs if d != '__pycache__']
        for f in sorted(files):
            if f.endswith(('.csv.gz', '.json.gz', '.tar.gz')):
                p = os.path.join(root, f)
                rows = ''
                files_info.append((os.path.relpath(p, OUT), rows, fmt_size(os.path.getsize(p))))
    # row counts per part
    cnt_rows = {}
    for fn, _, sz in files_info:
        p = os.path.join(OUT, fn)
        if fn.endswith('.csv.gz'):
            with gzip.open(p, 'rt', encoding='utf8') as fh: cnt_rows[fn] = sum(1 for _ in fh) - 1
    files_info = [(fn, format(cnt_rows[fn], ',') if fn in cnt_rows else '', sz) for fn, _, sz in files_info]
    write_readme(res, stats, ok, files_info)
    write_changes(res, prev_total)
    sha_sums()
    save_prev(res['newstate'])
    json.dump({'built_utc': NOW_ISO, 'counts': dict(res['cnt']), 'sources': dict(res['per_src']), 'known_actor': res['known'], 'unknown_actor': res['unknown'],
               'excluded_per_source': dict(res['excl']), 'provenance': {k: v for k, v in stats.items() if k.startswith('prov_')}}, open(os.path.join(OUT, 'stats.json'), 'w'), indent=1)
    sha_sums()
    log('done in %.0fs, peak RSS %.0f MB' % (time.time() - t0, resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024))
    if a.push:
        push()

if __name__ == '__main__':
    main()
