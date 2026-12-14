# Sports, fashion and entertainment filter audit

Generated 2026-12-14 16:39 ET over 2 batches (145,018 built rows; 5,699 dropped by this filter; 133,786 kept and labelled).

Rules are checked in this order and the first match is recorded. A matched row is still KEPT when its headline has threat words (attack, killed, arrest, fraud, police, riot, war, sanction, hack, flood, outbreak and similar, in several languages), its GDELT categories include terrorism, war_conflict, protest, cyber, disaster, crime or migration, or its URL has threat words.

| rule | dropped |
|---|---:|
| url_path | 3,091 |
| themes | 882 |
| domain | 843 |
| headline | 476 |
| themes+headline | 222 |
| subdomain | 185 |

| rule matched but kept (reason) | rows |
|---|---:|
| url_path (kept: threat_category) | 589 |
| themes+headline (kept: threat_category) | 165 |
| url_path (kept: threat_headline) | 141 |
| domain (kept: threat_category) | 89 |
| headline (kept: threat_headline) | 64 |
| domain (kept: threat_headline) | 49 |
| themes+headline (kept: threat_headline) | 41 |
| subdomain (kept: threat_category) | 23 |
| subdomain (kept: threat_headline) | 11 |
| themes (kept: threat_headline) | 10 |
| url_path (kept: threat_url) | 8 |
| themes (kept: threat_url) | 2 |
| domain (kept: threat_url) | 1 |

## 20 random dropped rows

| rule | url | title |
|---|---|---|
| url_path | https://www.razon.com.mx:443/entretenimiento/2026/12/10/el-dios-leon-entra-en-modo-bestia-donde-ver-el-drama-viral-animado/ | El Dios León entra en modo bestia: ¿Dónde ver el drama viral animado? |
| themes+headline | https://www.wandsworthguardian.co.uk/news/national/uk-today/26808847.musical-genius-american-pie-singer-don-mclean-dies-aged-81/ | Musical genius American Pie singer Don McLean dies aged 81 |
| url_path | https://www.speedweek.com/a/motogp/fan-party-marco-bezzecchi-aprilia-saisonausklang | Perfekter Saisonausklang: Fan-Party für Aprilia-Held Marco Bezzecchi - MotoGP |
| headline | https://www.985kissfm.net/2026/12/11/nba-all-star-music-festival-taps-lil-wayne-and-kaskade-for-2027-phoenix-show/ | NBA All-Star Music Festival Taps Lil Wayne and Kaskade for 2027 Phoenix Show |
| url_path | https://lineadirectaportal.com/entretenimiento/luis-miguel-arrasa-en-taquilla-y-confirma-sexto-concierto-en-el-estadio-gnp-seguros-de-cdmx-2026-12-10__1750660 | Luis Miguel arrasa en taquilla y confirma sexto concierto en el Estadio GNP Seguros de CDMX |
| themes | https://www.dainiktribuneonline.com/news/trending/anupam-kher-once-again-brought-honor-to-the-nation-receiving-the-best-supporting-actor-award-in-london-honored-for-this-film/ | अनुपम खेर ने फिर बढ़ाया देश का मान, लंदन में मिला बेस्ट सपोर्टिंग एक्टर का अवॉर्ड; इस फिल्म के लिए हुए सम्मानित |
| domain | https://www.billboard.com/music/music-news/post-malone-jack-harlow-new-music-friday-guide-1236402149/ | Post Malone Leads Best New Music: Friday Music Guide |
| subdomain | https://cinema.dinamalar.com/news/bollywood/salman-khan-maatrubhumi-fails-miserably/142755 | படுதோல்வி அடைந்த சல்மான் கானின் மாத்ருபூமி |
| url_path | https://www.daily.co.jp/gossip/2026/12/11/0021127001.shtml | 水ダウ「名探偵津田」赤いお守りに、あっ！酷似した袋を持ってたまさか人物いた　台湾・王一族と「戸隠村」が繋がるのか/芸能/デイリースポーツ online |
| url_path | https://www.iltalehti.fi/nhl/a/89f97b2c-6922-436e-ac11-00d4eec07671 | Kultaleijona sai odotetun puhelun – Sitten alkoi melkoinen rumba |
| url_path | https://www.abc.es/espana/castilla-la-mancha/toledo/deportes/junta-patrocinara-100000-euros-hermanas-plaza-competir-20261211105753-nt.html | La Junta patrocinará con 100.000 euros a las hermanas Plaza para competir en el Dakar |
| url_path | https://kathimerini.com.cy/gr/goodlife/showbiz/ntaiana-apokalyfthike-o-agorastis-toy-thrylikoy-forematos-tis-ekdikisis | Νταϊάνα: Αποκαλύφθηκε ο αγοραστής του θρυλικού «φορέματος της εκδίκησης» |
| themes | https://www.agara.co.jp/article/725397 | 藤本隆宏、念願の蒸着に感激「夢のような話」　安井謙太郎との再会に喜び、長田光平の涙のシーンに脱帽：紀伊民報AGARA｜和歌山県のニュースサイト |
| url_path | https://www.excelsior.com.mx/espectaculos/nicki-nicole-explora-sororidad-y-rabia-femenina-proximo-album-jazmines-para | Nicki Nicole explora la sororidad y la rabia femenina en su próximo álbum, 'Jazmines para ti' |
| themes | https://www.prnasia.com/lightnews/lightnews-1-77-101217.shtml | 《复仇者联盟5》豪华主创阵容集结上海-美通社PR-Newswire |
| headline | https://puranoticia.pnt.cl/regiones/millonario-contrabando-de-camisetas-de-futbol-incautan-falsificaciones-de | Millonario contrabando de camisetas de fútbol: incautan falsificaciones de Colo-Colo, la U y la UC que eran transportadas a Santiago |
| headline | https://listindiario.com/el-deporte/20261211/pivot-dominicano-angel-delgado-regresa-liga-espanola-ficha-lleida_933425.html | El pívot dominicano Ángel Delgado regresa a la Liga española y ficha por el Lleida |
| domain | https://kotaku.com/capcom-finally-stopped-holding-out-and-revealed-the-next-ace-attorney-game-2001007409 | Capcom Finally Stopped Holding Out And Revealed The Next Ace Attorney Game |
| url_path | https://www.diariovasco.com/culturas/musica/euskadiko-orkestra-espera-respuesta-demandas-20261211072256-nt.html | La Euskadiko Orkestra espera «respuesta» a sus demandas |
| url_path | https://www.ndr.de/kultur/film/serie-smillas-gespuer-fuer-schnee-interessant-misslungen,smilla-104.html | Elyas M'Barek überzeugt in misslungener Serie |

## 20 random kept rows labelled "other"

| url | title |
|---|---|
| https://www.film-news.co.uk/news/UK/130965/Dirty-Dancing-2-is-making-progress-says-Jennifer-Grey | Dirty Dancing 2 is making progress, says Jennifer Grey |
| https://pulsoslp.com.mx/opinion/los-top-100-de-2026-argentina-y-californiaen-la-cumbre/2116897 | Los Top 100 de 2026: Argentina y Californiaen la cumbre |
| https://www.munhwa.com:443/article/11638127 | 이럴 거면 기증하지…길바닥에 버려진 햄버거, 왜?[이슈] |
| https://www.cqnews.net/web/content_1580951771408105472.html | 从"适应期"到"中考梦"：九堂课串起九年成长--玛瑙学校一至九年级家长夜校专场举行-华龙网-重庆市委市政府官方新闻门户 |
| http://www.op-online.de/leben/einfach-tasty/gloegg-grog-und-eggnog-als-waermende-alternativen-zu-gluehwein-zr-94633939.html | Glögg, Grog und Eggnog als wärmende Alternativen zu Glühwein |
| https://www.prensa-latina.cu/2026/12/10/brasileno-calderano-a-cuartos-en-torneo-de-hong-kong-de-tenis-de-mesa/ | Brasileño Calderano a cuartos en torneo de Hong Kong de tenis de mesa |
| https://severpost.ru/read/217249/ | В Заполярье приходят настоящие морозы |
| https://www.163.com/dy/article/LDSMBPIL0549BAP0.html | 主客表现：埃尔切近7场主场不胜，塞维利亚客胜皇家社会 |
| https://www.tips.at/nachrichten/linz/land-leute/745302-seniorenbund-ooe-praesentiert-jahresmotto-2027-begegnungen-staerken-gemeinschaft | Seniorenbund OÖ präsentiert Jahresmotto 2027: Begegnungen stärken Gemeinschaft |
| https://mospravda.ru/2026/12/11/89135/ | Петербургские истории: день с гидом, который знает город без карты |
| https://www.ilfattoquotidiano.it/2026/12/11/mg4-urban-lelettrica-diventa-unopera-darte-pop-al-gazometro-di-roma/8598926/ | MG4 Urban, l'art car di Marco Lodola al Gazometro di Roma |
| https://www.ksmb.com/2026/12/11/tame-impala-from-psychedelic-rock-to-global-pop-culture/ | Tame Impala: From Psychedelic Rock to Global Pop Culture |
| https://www.bangla.24livenewspaper.com/post-165176 | ভরিতে ৫ হাজার টাকা কমলো সোনার দাম - 24 Live Newspaper |
| https://www.9tv.co.il/item/310025 | Одного лозунга "Только не Биби" больше недостаточно: что Айзенкот должен доказать |
| https://www.huffingtonpost.gr/culture/six-rings-i-patision-apokta-ena-neo-concept-store/ | Six Rings: Η Πατησίων αποκτά ένα νέο concept store |
| https://www.jawapos.com/sepak-bola-indonesia/2612110368/shin-tae-yong-tegaskan-persija-tak-boleh-lengah-hadapi-bali-united | Shin Tae-yong Tegaskan Persija Tak Boleh Lengah Hadapi Bali United |
| https://www.heraldo.es/noticias/ocio-y-cultura/2026/12/11/museo-huesca-invita-retroceder-1-000-anos-hasta-origen-reino-aragon-con-piezas-ineditas-espana-2076312.html | El Museo de Huesca invita a retroceder 1.000 años hasta el origen del Reino de Aragón con piezas inéditas en España |
| https://www.ok.co.uk/royal/prince-harry-meghan-markle-appearance-37967953 | Harry and Meghan make public appearance amid suspected passport security breach |
| https://www.motorward.com/xido-Met-lico-3W-470-Ohmios-5-Uxcell-448340 | 40 Resistencias De Película De Óxido Metálico – 3W, 470 Ohmios, ±5%, Uxcell Resistencias De óxido Metálico 3W |
| https://www.bursadabugun.com/haber/uludag-da-kayak-sezonu-acilmadan-kizak-sezonu-acildi-1970430.html | Uludağ'da kayak sezonu açılmadan kızak sezonu açıldı |

## Other clearly non-threat content still in the data (candidates only, NOT filtered)

Counted by URL section or headline pattern among kept rows; overlaps possible.

| candidate | rows |
|---|---:|
| autos_reviews | 271 |
| travel_deals | 143 |
| horoscopes | 87 |
| recipes | 76 |
| shopping_deals | 64 |
| lottery_puzzles | 55 |
