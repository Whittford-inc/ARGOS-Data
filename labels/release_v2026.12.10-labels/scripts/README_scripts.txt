Scripts used to build release v2026.12.10-labels:
- fetch_full.py: polite page-title fetch for rows whose source title was missing (robots.txt and crawl delay honoured).
- clean_titles.py: cleans fetched titles and rejects generic ones.
- ent_extract.py: extracts entertainment-actor theme scores used by the filter.
- filter_merge.py: merges recovered titles and applies the sports, fashion and entertainment filter with threat keep-overrides.
- build_shards.py: writes the filtered CSV shards and labels.parquet.
- validate_new.py: validates the filtered output (row counts, ids, order, urls, CSV vs parquet).
- make_stats.py: computes the summary counts shown in README.md.
- make_assets.sh: builds filter_dropped.csv.gz, titles_recovered.csv and the parquet parts.
