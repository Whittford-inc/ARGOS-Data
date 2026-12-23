# ARGOS-Data

The open dataset behind [Argos Sentinel](https://github.com/Whittford-inc/argos-sentinel): global news tagged by place and topic, and public threat indicators cleared for redistribution.

| Collection | What it holds | Where |
|---|---|---|
| **90-day news dataset** | 19.9 million geotagged article records, Sep 11 to Dec 10, 2026 | [Release v2026.12.10](../../releases/tag/v2026.12.10), samples in [`claude_pack/`](claude_pack) |
| **News labels** | Machine-made topic, actor, target and tone labels for 19.0 million of those articles | [Release v2026.12.10-labels](../../releases/tag/v2026.12.10-labels), [notes](labels/release_v2026.12.10-labels/README.md) |
| **Live news** | Labeled articles that continue the 90-day set, Dec 10 to Dec 15, 2026 | [`live/`](live) |
| **Threat indicators** | Public indicators of compromise in CSV, STIX and MISP formats, each traced to its source and license | [`iocs/`](iocs), [licenses](iocs/LICENSES.md) |

News records are metadata only, with no article bodies. Tags and labels are automatic and can be wrong; see [Known caveats](#known-caveats).

---

## The 90-day geotagged news dataset

A dataset of **19,937,259 unique news article URLs**, each tagged with a location (place, country, latitude and longitude) and one or more topic categories. Coverage is global and includes English and about 65 other languages. Only metadata is stored: no article bodies.

## Date range

Sep 11, 2026 00:00 ET to Dec 10, 2026 about 8:09 PM ET (GDELT first-seen times 2026-09-11T04:00Z to 2026-12-11T01:09Z). Source files were available up to Dec 10, 2026 6:30 PM ET when they were pulled.

## Counts

| Measure | Value |
|---|---:|
| Unique geotagged articles (deduped) | 19,937,259 |
| Countries (primary location) | 238 |
| Non-English share | about 68.9% |

By category (an article can have several):

| category | articles |
|---|---:|
| other | 6,744,425 |
| economy | 4,510,901 |
| crime | 3,426,838 |
| health | 3,381,937 |
| geopolitics | 3,209,773 |
| war_conflict | 3,092,907 |
| disaster | 1,846,408 |
| tech | 1,540,412 |
| environment | 1,464,433 |
| elections | 1,254,438 |
| protest | 861,481 |
| religion | 780,744 |
| local_politics | 656,407 |
| migration | 515,879 |
| terrorism | 502,944 |
| cyber | 340,510 |

By region: Europe 7.98M, North America 3.43M, Latin America and Caribbean 1.89M, East Asia 1.84M, Middle East 1.56M, South Asia 1.15M, Africa 0.73M, Southeast Asia 0.73M, Oceania 0.41M, Central Asia and Caucasus 0.16M. Top countries: United States, China, United Kingdom, Russia, India, Italy, Germany, Spain, Türkiye, Ukraine.

## Columns (full dataset)

url, title, published_utc (UTC first-seen time), source_domain, categories (semicolon list), primary_place, country_code (ISO 3166-1 alpha-2), adm1 (GDELT ADM1 code), lat, lon, all_locations (up to 10 places with coordinates), themes (up to 15 GDELT themes), tone (GDELT average tone), geotag_method (gdelt, gdelt_event, gazetteer), source_dataset, country_name, region, language (ISO 639-3), snippet (RSS only).

## Contents of this repository

- `claude_pack/`: 22 small files (each under 20 MB), plain CSV, Markdown and GeoJSON:
  - `summary.md`: methods, dedupe table, counts by category, region, country and language, daily volume and source gaps.
  - `counts_by_category_by_day.csv`, `counts_by_country_by_category.csv`, `counts_by_region_by_week.csv`, `top_domains.csv` (top 500).
  - `sample_<category>.csv`: one stratified sample per category (about 47k to 58k rows, spread across days and countries).
  - `map_points_sample.geojson`: 32,292 sampled points for mapping.
- `scripts/`: the pipeline scripts (see Rebuild below).

The full dataset is published as assets of the [v2026.12.10 release](../../releases/tag/v2026.12.10).

## Sources

- GDELT 2.0 raw 15-minute files (https://data.gdeltproject.org/gdeltv2/): Global Knowledge Graph (GKG) and Events export files, for both the English stream and the Translingual stream. Free, no key needed. About 34,900 files were processed.
- 85 public RSS feeds from outlets in Africa, Latin America, the Middle East, South, East and Southeast Asia, Europe, Oceania and North America, plus cyber, tech and religion outlets. Only feeds allowed by each site's robots.txt were read. RSS adds 1,194 geotagged articles, mostly from recent days.
- Country codes and regions come from the open country-codes table (datasets/country-codes).

## Method

1. Download every 15-minute GKG and Events file in the window and keep only the needed columns (`scripts/fetch_gdelt.py`).
2. For each GKG article, pick the primary location: the country mentioned most often, and within it the first sub-national place (city or province), or the country itself. Assign categories from GDELT theme tags with mention-count thresholds (`scripts/enrich.py`). Geopolitics needs diplomacy, sanctions, leadership or security themes plus places in at least two countries. local_politics needs local government themes with a single-country, sub-national location.
3. Deduplicate by URL, join Events data (fallback location and event codes for protest, armed conflict and cross-border diplomacy), and merge the RSS supplement, geotagged by matching place names in titles and descriptions against places from the GDELT data (`scripts/build_final.py`, `scripts/fetch_rss.py`).
4. Normalize URLs (lowercase scheme and host, strip www, tracking parameters such as utm_*, fbclid and gclid, AMP suffixes, fragments and trailing slashes), collapse the same story on sister subdomains, remove repeats with the same publisher and title, and drop homepages and tag, category, author, search and pagination pages (`scripts/finalize_dedupe.py`, `scripts/export_clean.py`).
5. Write the outputs and summaries (`scripts/make_pack.py`, `scripts/write_summary.py`, `scripts/summary_stats.py`).

## Known caveats

- Category tags are automatic and sometimes noisy, for example an entertainment story with health terms tagged health.
- Occasional mis-geolocation: GDELT picks places mentioned in the text, which may not be where the story happened.
- `published_utc` is when GDELT or the feed first saw the article, not necessarily the publisher's date.
- Only articles with at least one location are included.
- A few 15-minute source files from the evening of Dec 10, 2026 were missing (HTTP 404). Every day still has articles.

## Reassemble the full data from the release

```
gh release download v2026.12.10 -p 'articles_90d.parquet.part*' -p SHA256SUMS
cat articles_90d.parquet.part00 articles_90d.parquet.part01 > articles_90d.parquet
sha256sum -c SHA256SUMS
```

The per-category files `by_category/*.csv.gz` are also release assets.

## Rebuild

```
pip install duckdb pyarrow
# create /workspace/news_geo_90d/{meta,parts,rss} and put masterfilelist.txt and
# masterfilelist-translation.txt (from data.gdeltproject.org/gdeltv2) and country-codes.csv in meta/
python3 scripts/fetch_gdelt.py 10
python3 scripts/enrich.py 8
python3 scripts/fetch_rss.py
python3 scripts/build_final.py all
python3 scripts/finalize_dedupe.py   # or export_clean.py
python3 scripts/make_pack.py
python3 scripts/write_summary.py
```

The scripts use fixed paths under `/workspace/news_geo_90d`. `scripts/rss_feeds.txt` lists the RSS feeds.

## Live folder (hourly updates after the 90-day window)

The live/ folder extends the dataset forward in time from Dec 10, 2026 7:00 PM ET (GDELT slot 2026-12-11 00:00 UTC), right after the last file in the 90-day pull.

- Backfill: live/<start>_to_<end>ET_backfill_partNN.csv.gz covers Dec 10, 2026 7:00 PM ET up to the time in the file name.
- Hourly: live/<YYYY-MM-DD>_<HHMM>ET_partNN.csv.gz holds the new rows from each hourly run (time = end of the GDELT window covered, ET). Each run also writes live/STATUS_<YYYY-MM-DD>_<HHMM>ET.md with row counts and the window.
- Rows are built exactly like the 90-day set (GDELT 2.0 GKG and Events export files, English and Translingual streams, same geotagging, category rules, URL normalisation, same-publisher same-title dedupe and junk page filter) and are deduped by normalised URL against the 90-day set and every earlier live file, so no article repeats. Own-source rows are described below.
- Sports, fashion and entertainment news (celebrity, movies, TV, music, games and esports, lifestyle) is removed before labelling, using URL sections, known sports and entertainment sites, GDELT entertainment and sports role themes and headline keywords. Anything with threat or security relevance (violence, crime, terrorism, cyber, conflict, unrest, disasters, health threats, sanctions, geopolitics) is kept even when it sits in a sports or entertainment section. See live/filter_audit.md for counts per rule and samples.
- Every row is labelled with the same ens3 teacher and the same confidence thresholds as the 90-day labels (conf high at topic_prob >= 0.70, medium >= 0.50, else low).
- Columns: url, title (the headline, used as the short description; blank only when GDELT has no title for an Events-only URL), published_utc, source_domain, country_code, country_name, region, adm1, primary_place, lat, lon, all_locations, categories (GDELT rule categories), themes, gdelt_tone (GDELT average tone), geotag_method, source_dataset, language, id (first 16 hex of md5(url)), topic, subtype, alt, actor_country, target_country, relation, tone (label tone, -5 to 5), entities, conf, topic_prob, source.
- Own sources: every hourly run also polls public RSS and Atom feeds that need no key and whose robots.txt allows it (world and regional news outlets, plus security news and advisory sites such as CISA, BleepingComputer, The Record, SecurityWeek, Krebs on Security, The Hacker News, Dark Reading, Cisco Talos, Unit 42 and Securelist). English items published inside the window are normalised and deduped against the 90-day set, every earlier live row and the GDELT rows, pass the same sports, fashion and entertainment filter and the same text policy filter, and are labelled by the same ens3 teacher from the headline alone, so country, region, coordinates, categories and themes are blank for them and actor and target countries are filled only when the model derives them from the headline. The last column, source, is gdelt for GDELT rows and own:<feed domain> for own-source rows (source_dataset is own_rss). Backfill files pushed before this column was added hold only GDELT rows and have no source column.
- Every file is under 50 MB.
