# IOC cache: redistributable public indicators of compromise

Pull date: 2026-12-14 19:09 EST (2026-12-15T00:09:40Z).  Total unique indicators published: **2,156,047** (plus 93 in likely_false_positives/).

Every row was taken verbatim from a downloaded public source file. Nothing is synthetic, sampled or invented, and documentation or test indicators (example domains, reserved or private IP ranges, EICAR and empty-file hashes) are excluded. See "Provenance check" below.

## Licensing: only redistributable data is included

An indicator is published only if at least one of its sources clearly permits redistribution (verified from that source's own licence or terms page). For such rows only the redistributable sources, references and tags are shown. Indicators whose sources are all restricted or unclear are not in this folder at all. Full licence texts and required attribution notices are in LICENSES.md.

### Included sources

| id | source | licence | rows with this source | evidence and attribution |
|---|---|---|---|---|
| abusech_feodo | [abuse.ch Feodo Tracker botnet C2 blocklists](https://feodotracker.abuse.ch/) | CC0-1.0 | 7,600 | abuse.ch Terms of Use section 3.4: Feodo Tracker, SSL Blacklist and YARAify are free to use under Creative Commons principles (CC0) for commercial and non-commercial purposes (https://abuse.ch/terms-of-use/) |
| abusech_sslbl | [abuse.ch SSL Blacklist (certificate SHA1 and JA3 lists)](https://sslbl.abuse.ch/) | CC0-1.0 | 11,510 | abuse.ch Terms of Use section 3.4 (CC0 for SSL Blacklist), https://abuse.ch/terms-of-use/ |
| phishingdb | [Phishing.Database active domains, links and IPs](https://github.com/Phishing-Database/Phishing.Database) | MIT | 1,174,273 | MIT License, copyright Mitchell Krog, Nissar Chababy and Phishing.Database contributors (LICENSE file in the source repository) |
| ipsum | [stamparm/ipsum aggregated malicious IP list](https://github.com/stamparm/ipsum) | Unlicense | 154,990 | Public domain dedication (Unlicense text in the LICENSE file of the source repository) |
| eset | [ESET malware-ioc](https://github.com/eset/malware-ioc) | BSD-2-Clause | 21,078 | BSD 2-clause style licence, copyright ESET spol. s r.o. (LICENSE file in the source repository) |
| unit42 | [Palo Alto Networks Unit 42 IOCs](https://github.com/pan-unit42/iocs) | MIT | 773,732 | MIT License, copyright Palo Alto Networks (LICENSE file in the source repository) |
| volexity | [Volexity threat-intel](https://github.com/volexity/threat-intel) | BSD-2-Clause | 1,629 | BSD 2-clause licence, copyright Volexity, Inc. (LICENSE.txt in the source repository) |
| talos | [Cisco Talos IOCs](https://github.com/Cisco-Talos/IOCs) | CC0-1.0 | 11,406 | CC0 1.0 Universal (LICENSE file in the source repository) |

Enrichment data used for the extra columns: MITRE ATT&CK (group, software and technique IDs; "© The MITRE Corporation. This work is reproduced and distributed with the permission of The MITRE Corporation."), MISP galaxies threat-actor cluster (CC0, actor names and aliases), MISP warning-lists (CC0, false-positive flags), cloud and CDN published address ranges (AWS, Google, Cloudflare, Fastly), iptoasn.com ip2asn (PDDL, ASN and country) and the CISA Known Exploited Vulnerabilities catalog.

### Excluded sources (never published)

Parsed only locally so the number of excluded indicators can be reported. Their values never appear in these files.

| source | reason | unique indicators excluded |
|---|---|---|
| circl_osint | Excluded: no licence or redistribution statement found on the feed pages (https://www.circl.lu/doc/misp/feed-osint/) | 472,593 |
| firehol (all lists, per-list below) | Terms of the upstream list maintainers are not stated or not verified (for example Spamhaus DROP, DShield, blocklist.de, Emerging Threats, AbuseIPDB mirror, StopForumSpam). FireHOL itself is GPL v2 but the lists remain the property of their maintainers. | 1,230,526 |
| tor_exit | Excluded: no licence statement on the list page; also context data rather than malicious indicators | 50 |
| CIRCL OSINT feed attributes that also appear in an included source | attribution from the excluded source is dropped, the indicator stays | (not counted as excluded) |
| abuse.ch URLhaus, ThreatFox, MalwareBazaar | Bulk exports now require an Auth-Key (legacy URLs return HTTP 410 since 21 October 2026) and the project wants no keys or accounts | not fetched |
| OpenPhish community feed | robots.txt disallows the feed URL | not fetched |
| Proofpoint Emerging Threats rules site | robots.txt disallows all crawling | not fetched |

Per-list exclusion counts for FireHOL lists (unique indicators that appear in no included source):

- abuseipdb_30d: 90,344
- blocklist_de: 957
- blocklist_net_ua: 163,852
- botscout_30d: 2,674
- botvrij_dst: 128
- c2_tracker: 2,461
- ciarmy: 2,005
- cleantalk_30d: 37,385
- cybercrime: 507
- cybercure: 79,896
- dm_tor: 87
- dshield_30d: 74
- et_block: 1,638
- et_compromised: 1
- et_tor: 275
- firehol_abusers_30d: 171,189
- firehol_level1: 4,604
- firehol_level2: 1,520
- firehol_level3: 2,715
- firehol_level4: 146,839
- firehol_webclient: 506
- firehol_webserver: 138
- graphiclineweb: 2,568
- greensnow: 99
- iblocklist_abuse_palevo: 12
- iblocklist_abuse_spyeye: 83
- iblocklist_abuse_zeus: 177
- iblocklist_cruzit_web_attacks: 14,002
- iblocklist_malc0de: 21
- iblocklist_onion_router: 107
- maltrail_scanners: 14,198
- myip: 3
- sblam: 797
- spamhaus_drop: 1,622
- spamhaus_edrop: 336
- stopforumspam_365d: 486,329
- stopforumspam_toxic: 60
- tor_exits_30d: 252
- vxvault: 65

Total excluded indicator values by type: domain 321,686, email 555, ip-cidr 19,112, ipv4 915,867, ipv6 269, ja3 1, md5 34,748, sha1 22,528, sha256 26,748, ssl_sha1 32, url 20,735.

## Files

One gzip CSV family per indicator type, split into parts of at most about 85 MB (under the 100 MB per-file limit of the hosting service). Rows are sorted by value. SHA256SUMS lists every file.

| file | rows | size |
|---|---|---|
| actor_family_news.csv.gz | 256 | 19.0 KB |
| ioc_domain_part00.csv.gz | 435,208 | 5.4 MB |
| ioc_email_part00.csv.gz | 3 | 1.1 KB |
| ioc_ipv4_part00.csv.gz | 174,286 | 2.2 MB |
| ioc_ja3_part00.csv.gz | 97 | 4.9 KB |
| ioc_md5_part00.csv.gz | 8,346 | 484.0 KB |
| ioc_sha1_part00.csv.gz | 9,506 | 773.9 KB |
| ioc_sha256_part00.csv.gz | 726,194 | 38.0 MB |
| ioc_ssl_sha1_part00.csv.gz | 11,413 | 531.0 KB |
| ioc_url_part00.csv.gz | 790,994 | 20.8 MB |
| likely_false_positives/ioc_likely_false_positive_part00.csv.gz | 93 | 5.5 KB |
| misp/misp_feed_part00.tar.gz |  | 3.3 MB |
| stix/stix_indicators_part00.json.gz |  | 7.6 MB |

## Columns

| column | meaning |
|---|---|
| ioc_type | ipv4, ipv6, ip-cidr, domain, url, md5, sha1, sha256, ssl_sha1 (certificate SHA1), ja3, email |
| value | normalised indicator (hashes and domains lowercase, valid public IPs only) |
| category | what the source says it is: c2, phishing, attacker, malware_ioc, and so on (semicolon list) |
| malware_family | family named by a source, normalised to the MITRE ATT&CK software name when it matches an alias |
| threat_actor | actor linked by a source (campaign or report names, MISP galaxy and ATT&CK aliases normalised to one canonical name). The literal value **unknown** means no included source links the indicator to an actor |
| related_to | semicolon list of everything the sources relate it to: report or campaign name, source labels, CVE ids, aliases as written by the source. Source-derived only |
| sources, licenses | included source ids and their licence ids |
| first_seen, last_seen | UTC dates from the source where given. For list snapshots (Phishing.Database, ipsum) last_seen is the pull date, meaning it was listed at pull time. Vendor report rows use the report date as first_seen when the path gives one |
| status | active, stale (last_seen, or first_seen when there is no last_seen, older than 90 days, or the source marks it offline) or unknown (no date at all) |
| confidence | 0 to 100, formula below |
| fp_flag, fp_detail | none; warninglist (matches a MISP warning-list such as public DNS resolvers, sinkholes or known scanners; list names in fp_detail); popular_top1k, popular_top10k, popular_top100k, popular_top1m (domain or host on a public popularity list); or cloud_cdn (hosting, cloud or CDN address range). Flagged rows stay in the main files. Clearly benign domains and hashes (public DNS, root servers, top-10k popular domains, common false-positive lists) are moved to likely_false_positives/ |
| reference_url | link to the source record, report or repository path (up to three, space separated) |
| notes | text the source gives for the record |
| cves, cve_kev | CVE ids found in source tags or text; cve_kev is yes when any is in the CISA KEV catalog, no when none is, blank when no CVE |
| attack_group_id, attack_software_id, attack_techniques | MITRE ATT&CK group and software IDs for the actor and family, and the technique IDs those groups or software are documented to use |
| asn, as_name, country | network context for IP rows from iptoasn.com, country code only |
| n_sources | number of included sources listing the indicator |

### Confidence and status formula

confidence = highest reliability among the included sources (abuse.ch 85 to 90, vendor repositories 85, Phishing.Database 60, ipsum 55) + 8 per additional independent source (maximum +24), then minus a recency penalty based on age of last_seen (or first_seen): 0 for 30 days or less, 5 up to 90 days, 15 up to 365 days, 30 beyond, 10 when no date; minus 30 for a warning-list hit, 10 for a cloud or CDN range, 40, 30, 15 or 5 for popular_top1k, top10k, top100k or top1m, 20 more when moved to likely_false_positives, 15 when every source marks it offline. Clamped to 0 to 100.

## Counts

| ioc_type | rows |
|---|---|
| ipv4 | 174,286 |
| domain | 435,208 |
| url | 790,994 |
| md5 | 8,346 |
| sha1 | 9,506 |
| sha256 | 726,194 |
| ssl_sha1 | 11,413 |
| ja3 | 97 |
| email | 3 |

| source | rows |
|---|---|
| phishingdb | 1,174,273 |
| unit42 | 773,732 |
| ipsum | 154,990 |
| eset | 21,078 |
| abusech_sslbl | 11,510 |
| talos | 11,406 |
| abusech_feodo | 7,600 |
| volexity | 1,629 |

Status: active 1,330,532, unknown 792,560, stale 32,955.
False-positive flags: none 2,054,733, cloud_cdn 58,161, warninglist 28,128, popular_top1m 9,971, popular_top100k 3,560, popular_top10k 1,199, popular_top1k 295.

Indicators with a named threat actor: **41,587**; threat_actor = unknown: **2,114,460**.

### Top 20 threat actors

| actor | indicators |
|---|---|
| SilverTerrier | 23,173 |
| TA551 | 3,080 |
| Greatness | 1,062 |
| Groundbait | 913 |
| Asylum Ambuscade | 730 |
| TA866 | 730 |
| MuddyWater | 564 |
| Turla | 546 |
| YoroTrooper | 478 |
| APT32 | 443 |
| APT28 | 439 |
| Windigo | 433 |
| Evilnum | 431 |
| Winnti Group | 383 |
| POLONIUM | 333 |
| RTM | 331 |
| Machete | 314 |
| Intellexa, Cytrox | 302 |
| Mustang Panda | 297 |
| BITTER | 288 |

### Top 20 malware families

| family | indicators |
|---|---|
| QakBot | 4,536 |
| Emotet | 3,206 |
| IcedID | 3,103 |
| TrickBot | 2,376 |
| AsyncRAT | 1,565 |
| Cobalt Strike | 1,385 |
| Dridex | 1,312 |
| Vidar | 976 |
| Bumblebee | 882 |
| Lumma Stealer | 867 |
| QuasarRAT | 837 |
| DarkGate | 754 |
| Ryuk | 733 |
| OffLoader | 589 |
| Agent Tesla | 577 |
| ConnectWise | 522 |
| Chaos | 477 |
| DCRAT | 445 |
| Malware | 422 |
| Bandook | 412 |

### Top 30 related_to values

| value | indicators |
|---|---|
| report:cryptocurrency_miners | 629,125 |
| file:samples.csv | 629,125 |
| report:luminositylink | 50,531 |
| file:LL Hashes.csv | 43,557 |
| report:silverterrier | 23,173 |
| file:domains19.csv | 23,165 |
| file:luminositylink_configs.csv | 20,787 |
| file:domains18.csv | 18,530 |
| report:golang_malware_results | 10,700 |
| report:magnitude | 8,303 |
| Threat-Report | 8,124 |
| Talos_Intel_Blog | 6,777 |
| file:domains17.csv | 6,250 |
| file:magek_domains.txt | 6,089 |
| report:6908_of_8712_coin_mining_urls_in_pandb | 5,710 |
| report:keybase | 5,541 |
| file:keybase_panels.txt | 5,216 |
| file:hashes.txt | 4,917 |
| report:squirtdanger | 4,106 |
| file:squirtdanger_samples.csv | 3,972 |
| report:stantinko | 3,855 |
| report:psencmds | 3,854 |
| file:ps_encodedcommand_data.txt | 3,854 |
| report:notepadcase | 3,238 |
| report:TA551 | 2,866 |
| report:rarog | 2,637 |
| file:Domain_listing.txt | 2,579 |
| report:stix2-reports | 2,577 |
| file:domains.csv | 2,570 |
| report:emotet-coming-in-hot | 2,493 |

### Top 15 CVEs

| CVE | indicators | in KEV |
|---|---|---|
| CVE-2026-142748 | 42 | yes |
| CVE-2026-145705 | 42 | no |
| CVE-2024-3400 | 27 | yes |
| CVE-2017-0199 | 20 | yes |
| CVE-2021-35394 | 14 | yes |
| CVE-2021-32305 | 13 | no |
| CVE-2019-11510 | 12 | yes |
| CVE-2023-23397 | 10 | yes |
| CVE-2017-8570 | 10 | yes |
| CVE-2023-48788 | 8 | yes |
| CVE-2025-8088 | 8 | yes |
| CVE-2015-5119 | 7 | yes |
| CVE-2017-11882 | 5 | yes |
| CVE-2026-85046 | 3 | yes |
| CVE-2023-43770 | 3 | yes |

## Other exports

- stix/: STIX 2.1 bundles (indicator objects with patterns, plus threat-actor and malware objects and indicates relationships) for indicators that carry an actor, family or CVE. 70,523 indicators.
- misp/: MISP feed format, tar.gz parts with one event per actor, family or CVE group and a manifest.json per part (497 events).
- actor_family_news.csv.gz: news articles from the ARGOS labelled news dataset that name each actor or family (columns name, kind, attack_id, news_url, title, date, topic). 256 rows for 34 names. Only cyber-topic articles whose headline contains the name or a distinctive alias, written with a capital letter, are linked; common-word names and aliases are skipped because they match unrelated headlines. The label files carry no publication date, so date is blank; higher-confidence rows are listed first. Some matches can still be loose, so treat the links as leads.

## Provenance check

Before every publish the build re-reads each raw source file and confirms every recorded source token is present in it, and that every published row maps to a verified token. Result for this build: **PASS**. Tokens checked: 2,250,489, failed: 0. Published rows: 2,156,047, without a raw-file record: 0.

Raw downloads are described in SOURCES_MANIFEST.csv (source URL, download time in UTC, size, SHA-256, repository commit).

Dropped before publishing (counts only): domain_invalid_or_doc 9,481, email_invalid 7, hash_test_or_empty 11, ip_invalid_or_nonglobal 519, url_invalid 4,496; rows removed by the organisation-name filter: 5,582.

## Refresh

Run  python3 iocs/fetch_iocs.py --push  (see the header of the script). It re-downloads every source, rebuilds all files, writes CHANGES_<date>.md, and commits and pushes normally (pull with rebase, never forced). The script reads its organisation-name filter from $IOC_WORK/policy_terms.txt, which is kept outside the repository.
