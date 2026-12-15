# Sports, fashion and entertainment filter audit

Generated 2026-12-14 20:20 ET over 12 batches (559,310 built rows; 25,967 dropped by this filter; 505,750 kept and labelled).

Rules are checked in this order and the first match is recorded. A matched row is still KEPT when its headline has threat words (attack, killed, arrest, fraud, police, riot, war, sanction, hack, flood, outbreak and similar, in several languages), its GDELT categories include terrorism, war_conflict, protest, cyber, disaster, crime or migration, or its URL has threat words.

| rule | dropped |
|---|---:|
| url_path | 14,151 |
| domain | 4,323 |
| themes | 3,408 |
| headline | 2,352 |
| themes+headline | 967 |
| subdomain | 766 |

| rule matched but kept (reason) | rows |
|---|---:|
| url_path (kept: threat_category) | 2,315 |
| url_path (kept: threat_headline) | 624 |
| domain (kept: threat_category) | 554 |
| themes+headline (kept: threat_category) | 501 |
| domain (kept: threat_headline) | 288 |
| themes+headline (kept: threat_headline) | 201 |
| headline (kept: threat_headline) | 180 |
| subdomain (kept: threat_category) | 92 |
| themes (kept: threat_headline) | 75 |
| url_path (kept: threat_url) | 45 |
| domain (kept: threat_url) | 22 |
| subdomain (kept: threat_headline) | 17 |
| themes (kept: threat_url) | 11 |
| headline (kept: threat_url) | 3 |
| themes+headline (kept: threat_url) | 2 |

## 20 random dropped rows

| rule | url | title |
|---|---|---|
| url_path | https://www.orientaldaily.com.my/news/entertainment/2026/12/12/870031 | 刘以豪、渡边直美组"最不可能CP"！　《怎么可能我家的祖先是你家的鬼》明年1月7日全马上映 / 娱乐 |
| domain | https://www.estadiodeportivo.com/futbol/primera-division/horario-canal-y-donde-ver-en-tv-y-online-el-elche-sevilla-de-laliga-20261211-552193.html | Horario, canal y dónde ver en TV y online el Elche - Sevilla de LaLiga |
| domain | https://deadline.com/print-article/1237248992/ | Deadline |
| themes | https://www.jaenoticia.com.br/noticias/2026/12/10/154298-cantor-arapiraquense-everly-pires-grava-audiovisual-em-goiania-com-participacoes-especiais | Cantor arapiraquense Everly Pires grava audiovisual em Goiânia com participações especiais |
| themes+headline | https://www.wirralglobe.co.uk/news/national/uk-today/26808847.musical-genius-american-pie-singer-don-mclean-dies-aged-81/ | Musical genius American Pie singer Don McLean dies aged 81 |
| url_path | https://www.perthnow.com.au/lifestyle/travel/aussie-returns-home-after-12-years-traversing-the-globe-c-23291045 | Aussie returns home after 12 years traversing the globe |
| url_path | https://www.moneycontrol.com/entertainment/ramayana-box-office-collection-day-36-ranbir-kapoor-s-film-adds-rs-1-95-crore-worldwide-collection-nears-rs-1-927-crore-article-14101473.html | Ramayana Box Office collection Day 36: Ranbir Kapoor's film adds Rs 1.95 crore, worldwide collection nears Rs 1,927 crore |
| url_path | https://www.vanguardia.com/deportes/futbol/2026/12/12/fiermarin-y-la-final-contra-santa-fe-es-una-revancha-personal/ | Cristopher Fiermarín y la final contra Santa Fe: "Es una revancha personal" |
| headline | https://cubbiescrib.com/mlb-insider-leaves-door-cracked-on-pair-of-potential-cubs-free-agent-reunions | MLB insider leaves door cracked on pair of potential Cubs free agent reunions |
| themes | https://www.dainiktribuneonline.com/news/trending/anupam-kher-once-again-brought-honor-to-the-nation-receiving-the-best-supporting-actor-award-in-london-honored-for-this-film/ | अनुपम खेर ने फिर बढ़ाया देश का मान, लंदन में मिला बेस्ट सपोर्टिंग एक्टर का अवॉर्ड; इस फिल्म के लिए हुए सम्मानित |
| url_path | https://www.rionegro.com.ar/deportes/liga-femenina-independiente-quedo-como-escolta-y-tiene-una-minima-chance-de-ir-al-final-four-4835454/ | Liga Femenina: Independiente quedó como escolta y tiene una mínima chance de ir al Final Four |
| url_path | https://www.liputan6.com/bola/read/8352961/judo-indonesia-bidik-prestasi-dunia-ditantang-koni-tambah-wakil-di-olimpiade-2028 | Judo Indonesia Bidik Prestasi Dunia, Ditantang KONI Tambah Wakil di Olimpiade 2028 |
| headline | https://www.nownews.com/news/6899982 | 恩比德正負值-30！76人主帥轟全隊「還在放假」 詹皇抱怨休太久 / NBA / 運動 |
| url_path | https://www.laverdad.es/culturas/tv/carlos-amor-cultura-necesaria-aire-respiramos-20261211000819-ntrc.html | Carlos del Amor: «La cultura es necesaria como el aire que respiramos» |
| domain | https://deadline.com/print-article/1237248975/ | Deadline |
| url_path | https://www.deperu.com/tv/k2rpCEkMlII.en-vivo-las-mananitas-a-la-virgen-de-guadalupe-desde-la-basilica-lr.UC-B7Xv56uNRDkj0vC3QW8Cg.html | Video: EN VIVO  Las mañanitas a La Virgen de Guadalupe desde la Basílica  LR por RTV |
| domain | https://www.billboard.com/music/chart-beat/don-mclean-chart-hits-billboard-american-pie-1236402531/ | Don McLean Billboard Chart History: 'American Pie' & More |
| url_path | https://lasillarota.com/deportes/2026/12/11/pumas-vs-america-femenil-horario-y-donde-ver-la-semifinal-de-ida-541427.html | Pumas vs. América Femenil: horario y dónde ver la semifinal de ida |
| url_path | https://formula.hu/f1/2026/12/11/mivel-ervelhet-a-mclaren-a-felulvizsgalatnal | Mivel érvelhet a McLaren a felülvizsgálatnál? |
| url_path | https://www.biobiochile.cl/noticias/deportes/adlp/2026/12/13/se-va-a-enojar-el-hueon-fernando-gonzalez-sapeo-hilarante-anecdota-con-massu-en-roland-garros.shtml | González contò hilarante anécdota con Massú en Roland Garros |

## 20 random kept rows labelled "other"

| url | title |
|---|---|
| https://www.teraz.sk/regiony/v-blizkosti-zlatych-pieskov-nasli-tel/1014874-clanok.html | V lese neďaleko Zlatých pieskov objavili mŕtveho muža |
| https://torontosun.com/opinion/cartoons/tim-dolighan-cartoon-dec-12-2026 | Tim Dolighan cartoon, Dec. 12, 2026 |
| https://www.diariopopular.com.ar/inauguran-la-nueva-plaza-colegiales-sus-principales-caracteristicas-n933801 | Inauguran la nueva plaza de Colegiales: sus principales características |
| https://navabharat.com/?p=646169 | भारतीय पुरुष और महिला टीमे एफआईएच यूथ हॉकी 5 एस वर्ल्ड कप के सेमीफाइनल में |
| https://it.blastingnews.com/cultura-spettacoli/2026/12/a-ravenna-sei-luoghi-darte-ospitano-la-mostra-tra-storia-e-contemporaneita-004218749.html | A Ravenna sei luoghi d'arte ospitano la mostra tra storia e contemporaneità |
| https://www.storm.mg/article/11189962 | 日本雅子皇后生日近照公開，迎接63歲生日，高市早苗入宮祝賀 / 溫芳瑜 / 新聞 |
| https://news.jinghua.cn/20250501/f54033.shtml | 占山为王游戏下载-占山为王手机版下载-京华手游资讯网 |
| https://www.milanotoday.it/newsletter/dossier/newsletter-11-dicembre.html |  |
| https://www.almountakhab.com/node/16233950 | الرجاء يرحل إلى القاهرة مبكرا بحثا عن استعادة التوازن أمام الأهلي |
| https://www.chibanippo.co.jp/life/oricon/1705885 | 【追悼】「宮川大助・花子」の夫婦愛 宮川花子さんが夫を"大谷翔平"に例えた意味 |
| https://www.thenewsherald.com/2026/12/11/best-stocking-stuffer-ideas-for-babies/ | Best stocking stuffer ideas for babies |
| https://news.yam.md/ro/story/97056682 | Regizorul Cristian Mungiu a obținut cetățenia Republicii Moldova. „Bun venit acasă", i-a transmis Maia Sandu |
| https://www.sun-sentinel.com/2026/12/10/heat-thrash-cavs-by-50-as-giannis-returns-still-without-a-losing-streak-since-october/ | Miami Heat too much for Cleveland Cavaliers in blowout |
| https://www.z99.ky/artist/adela/ | AdELA -  Z99 Grand Cayman |
| https://n.yam.com/Article/20261213845166 | 南大128週年校慶運動大會登場 百米神龍躍進點燃全場熱情 |
| https://373news.com/news/national/oricon/detail/2498723/ | RIKACO、毎年手作りしているクリスマスリースの"新作"を披露　60歳を機にフラワーアレンジメントのスクールへ通い「今年はグレードアップ」 / ORICON NEWS / 国内海外のニュース |
| http://www.haitisun.com/news/279499557/pravasi-rajasthani-divas-2026-celebrates-the-vision-of-viksit-rajasthan-for-viksit-bharat | Pravasi Rajasthani Divas 2026 Celebrates the Vision of Viksit Rajasthan for Viksit Bharat |
| https://alhourriah.org/article/174319 | الحرية - اكتشاف مقبرة فرعونية عمرها يزيد عن 3500 عام |
| https://news-umbria.tuttoggi.info/articolo/1966/insulti-e-minacce-al-vescovo-il-vaticanista-capozza-chiede-perdono-ma-ci-ricasca-con-i-social | Insulti e m... / Notizie Umbria: idee, dati, storie |
| https://www.haberaktuel.com/besiktas-avrupa-liginde-5-sirayi-hedefliyor-3543741 | Beşiktaş, Avrupa Ligi'nde 5. Sırayı Hedefliyor |

## Other clearly non-threat content still in the data (candidates only, NOT filtered)

Counted by URL section or headline pattern among kept rows; overlaps possible.

| candidate | rows |
|---|---:|
| autos_reviews | 693 |
| travel_deals | 548 |
| horoscopes | 435 |
| recipes | 314 |
| shopping_deals | 246 |
| lottery_puzzles | 213 |
