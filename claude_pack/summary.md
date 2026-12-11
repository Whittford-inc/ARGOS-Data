# Geotagged global news articles, past 90 days

Built Dec 10, 2026, about 7:45 PM ET. Window requested: Sep 11, 2026 00:00 ET to Dec 10, 2026 23:59 ET.

**Total unique geotagged articles (after URL normalization, dedupe and junk filtering): 19,937,259**

- Countries represented (primary location): 238
- First seen range (UTC): 2026-09-11T04:00:00Z to 2026-12-11T01:09:29Z. GDELT files were available through Dec 10, 2026 6:30 PM ET when pulled, so the last evening of Dec 10 ET is not included.
- Non-English articles: 13,717,696 of 19,924,718 with a known source language (68.8%). Another 9,995 came from the GDELT Translingual event stream without a language code, so the overall non-English share is about 68.9%.

## Dedupe and cleaning (before and after)

| stage | GKG English | GKG Translingual | Events English | Events Translingual | RSS | total |
|---|---:|---:|---:|---:|---:|---:|
| Raw unique URLs (exact match) | 6,852,349 | 14,397,909 | 2,583 | 10,013 | 1,222 | 21,264,076 |
| After URL normalization | 6,390,946 | 14,168,244 | 2,581 | 10,000 | 1,196 | 20,572,967 |
| After same-domain same-title dedupe | 6,226,860 | 13,728,279 | 2,581 | 10,000 | 1,194 | 19,968,914 |
| After junk page filter (final) | 6,205,963 | 13,717,561 | 2,546 | 9,995 | 1,194 | 19,937,259 |

The Translingual share stays at about 69% after dedupe. GDELT Translingual covers about 65 languages and, in this period, produced more unique article URLs than the English stream (about 150k to 160k per day versus about 70k). No single domain is above 1.2% of the total, and the largest domains are real news sites or national news aggregators (for example zazoom.it, baomoi.com, naslovi.net), which are kept.

## Top 20 domains (final)

| # | domain | articles | share |
|---:|---|---:|---:|
| 1 | zazoom.it | 227,616 | 1.14% |
| 2 | 163.com | 156,206 | 0.78% |
| 3 | indiatimes.com | 127,810 | 0.64% |
| 4 | haberler.com | 110,096 | 0.55% |
| 5 | inewsgr.com | 99,525 | 0.50% |
| 6 | globo.com | 77,795 | 0.39% |
| 7 | yam.com | 70,606 | 0.35% |
| 8 | naslovi.net | 64,590 | 0.32% |
| 9 | sina.com.cn | 64,102 | 0.32% |
| 10 | ltn.com.tw | 62,235 | 0.31% |
| 11 | news.mail.ru | 62,184 | 0.31% |
| 12 | baomoi.com | 62,051 | 0.31% |
| 13 | news.yam.md | 56,026 | 0.28% |
| 14 | baidu.com | 55,627 | 0.28% |
| 15 | cfi.net.cn | 47,536 | 0.24% |
| 16 | antaranews.com | 47,054 | 0.24% |
| 17 | udn.com | 46,290 | 0.23% |
| 18 | finanznachrichten.de | 45,968 | 0.23% |
| 19 | ansa.it | 45,680 | 0.23% |
| 20 | aol.co.uk | 44,259 | 0.22% |

## Articles per category (an article can have several)

| category | articles | share of total |
|---|---:|---:|
| other | 6,744,425 | 33.8% |
| economy | 4,510,901 | 22.6% |
| crime | 3,426,838 | 17.2% |
| health | 3,381,937 | 17.0% |
| geopolitics | 3,209,773 | 16.1% |
| war_conflict | 3,092,907 | 15.5% |
| disaster | 1,846,408 | 9.3% |
| tech | 1,540,412 | 7.7% |
| environment | 1,464,433 | 7.3% |
| elections | 1,254,438 | 6.3% |
| protest | 861,481 | 4.3% |
| religion | 780,744 | 3.9% |
| local_politics | 656,407 | 3.3% |
| migration | 515,879 | 2.6% |
| terrorism | 502,944 | 2.5% |
| cyber | 340,510 | 1.7% |

## Articles per region (primary location)

| region | articles | share |
|---|---:|---:|
| Europe | 7,977,224 | 40.0% |
| North America | 3,429,190 | 17.2% |
| Latin America and Caribbean | 1,890,764 | 9.5% |
| East Asia | 1,838,822 | 9.2% |
| Middle East | 1,562,639 | 7.8% |
| South Asia | 1,152,061 | 5.8% |
| Africa | 731,551 | 3.7% |
| Southeast Asia | 730,454 | 3.7% |
| Oceania | 407,488 | 2.0% |
| Central Asia and Caucasus | 161,629 | 0.8% |
| Other/Unmapped | 51,320 | 0.3% |
| Other | 4,113 | 0.0% |
| Unmapped | 4 | 0.0% |

Other/Unmapped means GDELT used a location code with no ISO country (for example open ocean or disputed areas).

## Top 25 countries (primary location)

| # | country | ISO | region | articles |
|---:|---|---|---|---:|
| 1 | US | US | North America | 3,051,717 |
| 2 | China | CN | East Asia | 1,061,219 |
| 3 | UK | GB | Europe | 1,023,076 |
| 4 | Russia | RU | Europe | 996,863 |
| 5 | India | IN | South Asia | 919,389 |
| 6 | Italy | IT | Europe | 833,832 |
| 7 | Germany | DE | Europe | 720,532 |
| 8 | Spain | ES | Europe | 610,872 |
| 9 | Türkiye | TR | Middle East | 584,991 |
| 10 | Ukraine | UA | Europe | 572,291 |
| 11 | France | FR | Europe | 538,260 |
| 12 | Brazil | BR | Latin America and Caribbean | 467,885 |
| 13 | Greece | GR | Europe | 388,463 |
| 14 | Mexico | MX | Latin America and Caribbean | 380,541 |
| 15 | Canada | CA | North America | 364,180 |
| 16 | Australia | AU | Oceania | 343,312 |
| 17 | Israel | IL | Middle East | 314,989 |
| 18 | Argentina | AR | Latin America and Caribbean | 299,436 |
| 19 | Japan | JP | East Asia | 268,363 |
| 20 | Sweden | SE | Europe | 265,514 |
| 21 | Vietnam | VN | Southeast Asia | 253,318 |
| 22 | Indonesia | ID | Southeast Asia | 252,910 |
| 23 | Taiwan | TW | East Asia | 248,377 |
| 24 | Iran | IR | Middle East | 240,968 |
| 25 | Romania | RO | Europe | 207,974 |

Every country and category count is in counts_by_country_by_category.csv.

## Top 25 source languages

| language (ISO 639-3) | articles | share |
|---|---:|---:|
| eng | 6,207,022 | 31.1% |
| spa | 2,205,203 | 11.1% |
| zho | 1,280,494 | 6.4% |
| rus | 1,109,036 | 5.6% |
| deu | 1,010,521 | 5.1% |
| ita | 946,562 | 4.7% |
| tur | 709,755 | 3.6% |
| ell | 660,596 | 3.3% |
| fra | 613,542 | 3.1% |
| por | 591,919 | 3.0% |
| ara | 430,488 | 2.2% |
| ron | 342,458 | 1.7% |
| ukr | 333,460 | 1.7% |
| vie | 270,406 | 1.4% |
| ind | 251,892 | 1.3% |
| srp | 240,008 | 1.2% |
| kor | 237,124 | 1.2% |
| hin | 208,118 | 1.0% |
| pol | 190,995 | 1.0% |
| sqi | 185,023 | 0.9% |
| bul | 132,324 | 0.7% |
| jpn | 128,764 | 0.6% |
| fin | 127,618 | 0.6% |
| hrv | 119,856 | 0.6% |
| hun | 112,809 | 0.6% |

## By source and geotag method

| source | geotag method | articles |
|---|---|---:|
| gdelt_gkg_translingual | gdelt | 13,717,560 |
| gdelt_gkg | gdelt | 6,192,681 |
| gdelt_gkg | gdelt_event | 13,282 |
| gdelt_events_translingual | gdelt_event | 9,995 |
| gdelt_events | gdelt_event | 2,546 |
| rss_feed | gazetteer | 1,194 |
| gdelt_gkg_translingual | gdelt_event | 1 |

## Daily volume (UTC date first seen)

| date | articles |
|---|---:|
| 2026-09-11 | 223,089 |
| 2026-09-12 | 162,606 |
| 2026-09-13 | 147,168 |
| 2026-09-14 | 238,389 |
| 2026-09-15 | 257,480 |
| 2026-09-16 | 260,664 |
| 2026-09-17 | 256,163 |
| 2026-09-18 | 242,818 |
| 2026-09-19 | 157,236 |
| 2026-09-20 | 149,806 |
| 2026-09-21 | 235,084 |
| 2026-09-22 | 254,333 |
| 2026-09-23 | 259,930 |
| 2026-09-24 | 257,491 |
| 2026-09-25 | 234,989 |
| 2026-09-26 | 156,522 |
| 2026-09-27 | 145,323 |
| 2026-09-28 | 233,877 |
| 2026-09-29 | 254,151 |
| 2026-09-30 | 257,278 |
| 2026-10-01 | 257,092 |
| 2026-10-02 | 232,888 |
| 2026-10-03 | 154,304 |
| 2026-10-04 | 142,194 |
| 2026-10-05 | 233,661 |
| 2026-10-06 | 248,271 |
| 2026-10-07 | 247,715 |
| 2026-10-08 | 255,596 |
| 2026-10-09 | 242,102 |
| 2026-10-10 | 162,381 |
| 2026-10-11 | 144,358 |
| 2026-10-12 | 227,439 |
| 2026-10-13 | 253,929 |
| 2026-10-14 | 259,101 |
| 2026-10-15 | 259,028 |
| 2026-10-16 | 245,423 |
| 2026-10-17 | 156,584 |
| 2026-10-18 | 145,085 |
| 2026-10-19 | 236,657 |
| 2026-10-20 | 252,221 |
| 2026-10-21 | 263,211 |
| 2026-10-22 | 255,033 |
| 2026-10-23 | 241,812 |
| 2026-10-24 | 157,190 |
| 2026-10-25 | 146,551 |
| 2026-10-26 | 237,821 |
| 2026-10-27 | 250,184 |
| 2026-10-28 | 254,369 |
| 2026-10-29 | 255,071 |
| 2026-10-30 | 240,912 |
| 2026-10-31 | 155,356 |
| 2026-11-01 | 143,199 |
| 2026-11-02 | 228,021 |
| 2026-11-03 | 250,570 |
| 2026-11-04 | 261,212 |
| 2026-11-05 | 254,120 |
| 2026-11-06 | 242,275 |
| 2026-11-07 | 158,220 |
| 2026-11-08 | 143,011 |
| 2026-11-09 | 229,055 |
| 2026-11-10 | 253,234 |
| 2026-11-11 | 248,889 |
| 2026-11-12 | 253,134 |
| 2026-11-13 | 238,839 |
| 2026-11-14 | 155,110 |
| 2026-11-15 | 139,323 |
| 2026-11-16 | 229,366 |
| 2026-11-17 | 251,793 |
| 2026-11-18 | 256,881 |
| 2026-11-19 | 255,271 |
| 2026-11-20 | 238,650 |
| 2026-11-21 | 156,111 |
| 2026-11-22 | 142,179 |
| 2026-11-23 | 228,834 |
| 2026-11-24 | 248,146 |
| 2026-11-25 | 254,014 |
| 2026-11-26 | 239,948 |
| 2026-11-27 | 224,303 |
| 2026-11-28 | 153,610 |
| 2026-11-29 | 145,947 |
| 2026-11-30 | 234,445 |
| 2026-12-01 | 255,716 |
| 2026-12-02 | 257,308 |
| 2026-12-03 | 257,030 |
| 2026-12-04 | 242,947 |
| 2026-12-05 | 156,356 |
| 2026-12-06 | 143,077 |
| 2026-12-07 | 227,033 |
| 2026-12-08 | 241,360 |
| 2026-12-09 | 250,472 |
| 2026-12-10 | 250,303 |
| 2026-12-11 | 11 |

2026-12-11 (UTC) holds only the first hours, which are still Dec 10 in ET.

## Date coverage and source gaps

- English GKG: 8,719 of 8,719 15-minute files used, 0 missing.
- Translingual GKG: 8,716 of 8,719 15-minute files used, 3 missing. Missing by UTC day: 2026-12-10 (3).
- English Events: 8,717 of 8,719 15-minute files used, 2 missing. Missing by UTC day: 2026-12-10 (2).
- Translingual Events: 8,716 of 8,719 15-minute files used, 3 missing. Missing by UTC day: 2026-12-10 (3).
- The few missing files at the end of Dec 10 were listed by GDELT but returned HTTP 404 when fetched.
- Every day in the window has articles. No day is empty.

## Columns

url, title, published_utc (GDELT first-seen time, UTC), source_domain, categories (semicolon list), primary_place, country_code (ISO 3166-1 alpha-2), adm1 (GDELT ADM1 code), lat, lon, all_locations (up to 10 places with coordinates), themes (up to 15 GDELT themes), tone (GDELT average tone), geotag_method, source_dataset, country_name, region, language (ISO 639-3), snippet (RSS only).

## Methods

The backbone is the GDELT 2.0 raw file archive (data.gdeltproject.org), which is free and needs no key or account. For every 15-minute slot in the window we downloaded the Global Knowledge Graph (GKG) and Events export files for both the English stream and the Translingual stream (machine-translated coverage of about 65 languages), about 34,900 files, and kept only the needed columns. The GKG gives each article URL, its page title, publisher domain, source language, tone, themes and every place GDELT geocoded in the text with coordinates. The primary location is the country mentioned most often, and within that country the first sub-national place mentioned (city or province), or the country itself if no smaller place is named. Articles with no GKG location fall back to the most frequent Events "action location" for that URL.

Categories come from GDELT theme tags with mention-count thresholds (for example, war_conflict needs at least 3 mentions of armed conflict, military or similar themes, and cyber needs a cyber attack or hacking theme). Geopolitics needs diplomacy, sanctions, leadership or security themes plus places in at least two countries, and local_politics needs local government themes (mayor, governor, council) with a single-country, sub-national location. Event codes add protest (CAMEO 14), war_conflict (CAMEO 18 to 20) and geopolitics (cooperation or coercion between actors from different countries). Articles that match nothing are "other". The categories are automatic and approximate, so expect some noise (for example an entertainment story with health terms tagged health).

URLs were normalized (scheme, host case, www, tracking parameters such as utm_*, fbclid and gclid, AMP suffixes, fragments and trailing slashes) and deduped. Copies of the same story on sister subdomains (for example radio station sites) were collapsed, and repeat copies with the same publisher and the same title were removed. Homepages, tag, category, author, search and pagination pages were dropped.

A small supplement comes from 85 public RSS feeds across Africa, Latin America, the Middle East, South, East and Southeast Asia, Europe, Oceania and North America, plus cyber, tech and religion outlets. Only feeds allowed by the site robots.txt were read (several were skipped for that reason, and Google News RSS is disallowed by its robots.txt, so it was not used). RSS covers only recent days. RSS items were geotagged by matching place names in the title or description against a place list built from the GDELT locations in this dataset. Only metadata was collected: no article bodies were downloaded.

## Files

Full dataset (on the box, /workspace/news_geo_90d/):
- articles_90d.parquet: 2,834 MB
- articles_90d.csv.gz: 4,630 MB
- articles_90d_sample.geojson: 27 MB
- by_category/*.csv.gz: one file per category, 74 MB to 1.1 GB each

Upload pack (/workspace/news_geo_90d/claude_pack/, plain CSV, MD and GeoJSON, each under 20 MB): summary, count tables, top 500 domains, one stratified sample per category (spread across every day and country) and a map sample.
