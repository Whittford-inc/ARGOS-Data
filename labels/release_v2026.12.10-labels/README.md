# ARGOS news topic labels (SPEC v2) - 90-day geotagged news dataset

Machine-generated labels for 19,014,439 articles from the 90-day geotagged news dataset (Sep 11 to Dec 10, 2026). All 19,937,259 articles were labelled; 922,820 sports, fashion and entertainment articles were then removed (see Filter), leaving 19,014,439 rows. One row per article, same relative order and ids as the input shards.
Generated 2026-12-14 15:37 ET.

## Files
- `labels_XX.csv.gz` - columns `id,url,title,topic,subtype,alt,actor_country,target_country,relation,tone,entities,conf`, one shard per input shard (input_XX.csv.gz), same row order and ids, header on each shard. `url` is the article URL and `title` the headline as stored in the source dataset (blank when the source has no title).
- labels_00.csv.gz (226 MB)
- labels_01.csv.gz (227 MB)
- labels_02.csv.gz (225 MB)
- labels_03.csv.gz (227 MB)
- labels_04.csv.gz (228 MB)
- labels_05.csv.gz (227 MB)
- labels_06.csv.gz (227 MB)
- labels_07.csv.gz (228 MB)
- labels_08.csv.gz (229 MB)
- labels_09.csv.gz (213 MB)
- `labels.parquet` - same 12 columns as the CSV shards (`id,url,title,topic,subtype,alt,actor_country,target_country,relation,tone,entities,conf`) plus `topic_prob` (model probability of the chosen topic, 0-1) and `model` (`teacher` or `student`, which model produced the row). `tone` is int8 and `topic_prob` float32; in the CSV shards every field is text.
- Because `labels.parquet` is larger than the 2 GB release-asset limit, it is published split by bytes into `labels.parquet.part00`, `labels.parquet.part01`, ... (each under 1.9 GB). Rejoin the parts in order, then open the result as a normal parquet file:
  - Linux/macOS: `cat labels.parquet.part* > labels.parquet`
  - Windows (cmd): `copy /b labels.parquet.part00 + labels.parquet.part01 labels.parquet`
  - Python: `open('labels.parquet','wb').write(b''.join(open(p,'rb').read() for p in sorted(glob.glob('labels.parquet.part*'))))`
  - Check the result against `SHA256SUMS` (`sha256sum -c SHA256SUMS`).
- `gold_labels.csv` - the hand-labelled gold set used for training and evaluation.
- `titles_recovered.csv` - url,title,source for the 55,999 rows whose title was missing in the source data and was filled in from the article page (source is always `page_fetch`). Remove these rows' titles if you want only source-dataset titles.
- `filter_dropped.csv.gz` - id,url,title,rule for every article removed by the sports, fashion and entertainment filter (922,820 rows), for audit.
- `SHA256SUMS` - SHA-256 of every asset (and of the rejoined labels.parquet).

## Fields
- **topic** - one of cyber, terrorism, war_conflict, geopolitics, crime, protest, elections, local_politics, migration, disaster, environment, health, economy, tech, religion, other.
- **subtype** - cyber only: incident, vuln, actor, policy, industry.
- **alt** - optional second topic (rarely filled; see metrics).
- **actor_country / target_country** - ISO alpha-2 (XX = non-state or multinational actor), only for interstate/state-actor stories where both are named in the headline; never inferred from the geotag.
- **relation** - cooperation, aid, trade, diplomacy, dispute, sanction, threat, military_action, cyber_operation, espionage, other (blank when no country pair).
- **tone** - integer -5..5 for the event itself.
- **entities** - up to 3 named organisations, groups or threat actors (`;`-separated), from a gazetteer (MITRE ATT&CK groups/software, curated organisations, gold labels).
- **conf** - high / medium / low, from calibrated held-out thresholds on topic_prob (below).
- **id** - first 16 hex characters of md5(url); unique across all rows.
- **url** - the article URL (always present, http or https).
- **title** - the headline from the source dataset.
- **topic_prob** - parquet only: model probability of the chosen topic (observed range 0.128 to 1.000).
- **model** - parquet only: which model produced the row (`teacher` for every row in this release).

## Method
1. **Gold set**: 14,368 hand-labelled headlines (stratified sample plus targeted weak-topic sampling). Two held-out sets never used for training: HO1 (877 rows, fixed) and HO2 (1,521 rows); training rows whose normalised title duplicates an eval title were removed.
2. **Teacher (ens3)**: three multilingual sentence-embedding models run as int8 ONNX on CPU (multilingual-e5-base, paraphrase-multilingual-mpnet-base-v2, gte-multilingual-base; titles truncated to 48 tokens, mean pooling, length-sorted batches) concatenated with GDELT category multi-hot and GDELT theme tf-idf features; logistic-regression heads for topic, cyber subtype, alt topic, interstate gate and relation, ridge regression for tone.
3. **Student**: hashed character 2-4-gram and word 1-2-gram features of the title plus GDELT category/theme tokens, SGD logistic regression distilled from teacher pseudo-labels on embedded unlabelled rows plus the gold training rows (weighted).
4. **Labelling run**: every row was labelled by the ens3 teacher (the distilled student reached only 0.66 held-out accuracy, 0.76 only when routing ~60% of rows to the teacher, so it was not used). Chunks are processed per input row group and checkpointed.
5. **Countries** come from a multilingual country lexicon (names, demonyms, capitals and government metonyms) applied to the headline; a pair is emitted only when the interstate gate fires, the topic is not one of the domestic/non-relational topics, and two distinct countries/actors are named. Order is order of mention.
6. **Entities** come from the gazetteer lookup on the headline.

## Held-out metrics
Topic (ens3 teacher, final model trained on all 14,368 gold rows; metrics from the same model trained without the held-out rows, two disjoint held-out sets):

| set | n | accuracy | macro-F1 |
|---|---|---|---|
| HO1 (fixed) | 877 | 0.780 | 0.751 |
| HO2 | 1,521 | 0.765 | 0.721 |
| combined | 2,398 | 0.771 | 0.764 |

Calibration of topic_prob on the combined held-out set (conf thresholds: high >= 0.70, medium 0.50-0.70, low < 0.50):

| topic_prob >= | coverage | accuracy |
|---|---|---|
| 0.3 | 0.989 | 0.775 |
| 0.5 | 0.882 | 0.813 |
| 0.6 | 0.777 | 0.851 |
| 0.7 | 0.675 | 0.885 |
| 0.8 | 0.577 | 0.914 |
| 0.9 | 0.430 | 0.955 |

Per-topic F1 (combined held-out): crime 0.76, cyber 0.91, disaster 0.82, economy 0.76, elections 0.72, environment 0.74, geopolitics 0.77, health 0.83, local_politics 0.64, migration 0.66, other 0.83, protest 0.74, religion 0.80, tech 0.76, terrorism 0.76, war_conflict 0.74.

Other fields (held-out):
- cyber subtype: accuracy 0.79, macro-F1 0.79 (n=96 gold cyber rows).
- interstate gate (country pair present or not): at threshold 0.8 precision 0.75, recall 0.81; used threshold 0.8.
- country pair (actor,target exact match, lexicon + gate): precision 0.55, recall 0.32. Weak: expect many missed pairs.
- relation given a true pair: accuracy 0.70, macro-F1 0.65 (n=270).
- tone: MAE 0.58, exact 0.50 (integer -5..5).
- entities (gazetteer lookup, exact name match): precision 0.62, recall 0.36.
- alt: almost never filled in gold (F1 on non-blank 0.03), so alt is effectively blank.


## Output summary
Topic distribution (after the filter):

| topic | rows | share |
|---|---|---|
| other | 5327516 | 28.0% |
| economy | 2965744 | 15.6% |
| crime | 2100273 | 11.0% |
| local_politics | 1964883 | 10.3% |
| geopolitics | 1127589 | 5.9% |
| tech | 955691 | 5.0% |
| disaster | 923394 | 4.9% |
| war_conflict | 798894 | 4.2% |
| health | 792202 | 4.2% |
| elections | 661247 | 3.5% |
| environment | 498630 | 2.6% |
| protest | 246352 | 1.3% |
| religion | 220584 | 1.2% |
| cyber | 171580 | 0.9% |
| terrorism | 135562 | 0.7% |
| migration | 124298 | 0.7% |

- conf: high 69.3%, medium 18.6%, low 12.1%
- rows by model: teacher 100.0%
- rows with a country pair: 4.0%; rows with entities: 16.9%
- validation (row counts, ids unique and in input order, valid values for every field, urls present, csv and parquet identical): all checks passed

## Title coverage
- 18,983,224 of 19,014,439 rows (99.8%) have a title; 31,215 rows (0.2%) have none (1,742 null and 29,473 empty strings in `labels.parquet`; blank in the CSV shards).
- The source dataset lacked a title for 90,721 of the 19,937,259 articles. For those, the title was looked up on the article page itself (the page title or og:title, read only where the site's robots.txt allows and its crawl delay allowed it, at most 2 requests per second per site, first 64 KB of each page). Titles were html-unescaped, trimmed and cleaned of the trailing site name; titles shared by 3 or more URLs on one site, equal to the site name, or shorter than 8 characters were discarded as generic.
- Result: 59,047 titles recovered (65.1% of the 90,721 articles); 55,999 of those rows remain after the filter. Recovered titles are listed in `titles_recovered.csv`. No title was invented; rows still without a title stay blank. Sites that forbid crawling, or whose robots.txt could not be read, were skipped, and pages on sites asking for a crawl delay too long to honour (17,203 rows) were not fetched.
- Every row has a URL, so rows without a title can still be identified by `url` or `id`.

## Filter (sports, fashion, entertainment)
Articles about sports, fashion and entertainment (celebrity, film, TV, music, games, lifestyle) were removed after labelling. The rule set matches known sports and entertainment sites, URL sections such as /sport/ or /entertainment/, sub-domains such as sport.* and entertainment.*, entertainment-actor themes, and headline keywords. Anything with threat or security relevance is kept even inside those sections: threat words in the headline or URL (attacks, killings, arrests, fraud, war, protests, cyber incidents, disasters, outbreaks and similar), and any article whose labelled topic is cyber, terrorism, war and conflict, protest, crime, disaster, geopolitics or migration.
- Rows before the filter: 19,937,259. Removed: 922,820 (4.6%). Kept: 19,014,439.
- Removed by rule: url_path 509,741, domain 153,490, themes 116,371, headline 76,814, themes+headline 44,205, subdomain 22,199.
- Kept by the threat override although the rule matched: 201,429.
- Removed rows by labelled topic: other 858,936, economy 18,922, health 14,155, local_politics 11,099, tech 9,504, religion 4,566, elections 3,585, environment 2,053.
- The removed rows are listed with their url and title in `filter_dropped.csv.gz`.

## Caveats
- Labels are machine-generated; topic accuracy is about 77% overall and about 88% on conf=high rows. Filter on `conf` or `topic_prob` for precision-sensitive use.
- Country pairs and entities are lexicon-based and have modest recall; relation is reliable mainly when the pair is right.
- alt is almost always blank because the gold set rarely uses it.
