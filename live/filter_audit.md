# Sports, fashion and entertainment filter audit

Generated 2026-12-14 17:52 ET over 8 batches (401,131 built rows; 18,184 dropped by this filter; 362,453 kept and labelled).

Rules are checked in this order and the first match is recorded. A matched row is still KEPT when its headline has threat words (attack, killed, arrest, fraud, police, riot, war, sanction, hack, flood, outbreak and similar, in several languages), its GDELT categories include terrorism, war_conflict, protest, cyber, disaster, crime or migration, or its URL has threat words.

| rule | dropped |
|---|---:|
| url_path | 10,116 |
| domain | 3,014 |
| themes | 2,394 |
| headline | 1,494 |
| themes+headline | 673 |
| subdomain | 493 |

| rule matched but kept (reason) | rows |
|---|---:|
| url_path (kept: threat_category) | 1,600 |
| domain (kept: threat_category) | 394 |
| url_path (kept: threat_headline) | 386 |
| themes+headline (kept: threat_category) | 283 |
| domain (kept: threat_headline) | 198 |
| headline (kept: threat_headline) | 143 |
| themes+headline (kept: threat_headline) | 83 |
| subdomain (kept: threat_category) | 74 |
| themes (kept: threat_headline) | 40 |
| url_path (kept: threat_url) | 32 |
| subdomain (kept: threat_headline) | 15 |
| domain (kept: threat_url) | 13 |
| themes (kept: threat_url) | 4 |
| headline (kept: threat_url) | 2 |
| themes+headline (kept: threat_url) | 1 |

## 20 random dropped rows

| rule | url | title |
|---|---|---|
| domain | https://www.ole.com.ar/instituto/diegoflores-instituto-marcelobielsa-altacordoba-copasudamericana-torneoclausura-diegososa-leonelmosevich-jonathangalvan-gustavuabregu-francomoyano-jonasacevedo-matiastissera-hernandelafuente_0_AuD9BoZoe7.html | Diego Flores sigue en Instituto: el DT que hizo historia extendió su contrato para el gran sueño internacional |
| domain | https://pt.ign.com/the-witcher-4-1/165405/he-witcher-4-cd-projekt-red-detalha-papel-de-ciri-geralt-e-lady-gaga | The Witcher 4: CD Projekt Red detalha papel de Ciri, Geralt e Lady Gaga |
| headline | https://www.notiziegeopolitiche.net/bruxelles-litalia-e-visegrad-fanno-saltare-la-riforma-del-mercato-delle-emissioni-ue-tutto-rinviato-al-2027/ | Bruxelles, l'Italia e Visegrád fanno saltare la riforma del mercato delle emissioni Ue: tutto rinviato al 2027 – Notizie Geopolitiche |
| themes | https://www.heute.at/s/helene-fischer-liess-schladming-beben-die-besten-bilder-120295814 | Atemlos im Schnee – Helene Fischer ließ Schladming beben! Die besten Bilder |
| url_path | https://www.espressonews.gr/showbiz/537002/neos-erotas-stin-elliniki-sooympiz-to-fili-gnoston-ithopoion/ | Νέος έρωτας στην ελληνική σόουμπιζ; Το φιλί γνωστών ηθοποιών |
| themes | https://www.hessenschau.de/kultur/tokio-hotel-ikkimel-und-take-that-das-sind-unsere-konzert-tipps-2027-v1,konzerte-2027-hessen-ikkimel-bis-take-that-100.html | Tokio Hotel, Ikkimel und Take That: Das sind unsere Konzert-Tipps 2027 |
| url_path | https://www.elpais.com.uy/ovacion/futbol/asi-fue-el-voto-ignacio-ruglio-en-las-elecciones-de-penarol-junto-a-su-familia-y-al-grito-de-dale-campeon | Así fue el voto de Ignacio Ruglio en las elecciones de Peñarol: junto a su familia y al grito de "dale campeón" |
| subdomain | https://ent.ltn.com.tw/news/breakingnews/5670013 | 產後半年甩肉20kg！張齡予接主持「消風一圈」曝瘦身秘訣 |
| domain | https://www.tuttomercatoweb.com/i-fatti-del-giorno/urna-rio-de-janeiro-sorride-italia-svelate-avversarie-cammino-mondiale-2302883 | L'urna di Rio de Janeiro sorride all'Italia: svelate le avversarie e il cammino Mondiale |
| domain | http://www.gazzetta.it/Formula-1/12-12-2026/emerson-fittipaldi-80-anni-a-tutta-velocita-rallentare-si-fermarsi-mai.shtml | Emerson Fittipaldi, 80 anni a tutta velocità: "Rallentare sì, fermarsi mai" |
| url_path | https://zena.blic.rs/moda/nina-senicar-u-svilenom-odelu-zasenila-sve-na-gala-veceri-u-la-u-izgleda-bogovski/l9lb46x | Nina Seničar u svilenom odelu zasenila sve na gala večeri u LA-u: Izgleda bogovski |
| url_path | https://www.liputan6.com/bola/read/8352945/persija-vs-bali-united-sudah-mulai-dapatkan-link-live-streaming-bri-super-league | Persija vs Bali United Sudah Mulai, Dapatkan Link Live Streaming BRI Super League |
| headline | https://www.cbsnews.com/news/josh-allen-ending-buffalo-bills-super-bowl-drought/ | Josh Allen says he has "vivid dreams" of ending the Buffalo Bills' Super Bowl drought |
| url_path | https://www.thestar.com.my/lifestyle/culture/2026/12/11/british-multimedia-artist-simeon-barclay-wins-prestigious-turner-prize | British multimedia artist Simeon Barclay wins prestigious Turner Prize |
| themes | https://www.camer.be/presse/media/cameroun-alain-foka-la-crtv-et-les-40-de-louest-qui-dit-vrai | Cameroun - Alain Foka, la CRTV et les 40 % de l'Ouest : qui dit vrai ? |
| url_path | https://weaintgotnohistory.sbnation.com/premier-league/174744/chelsea-fans-preferred-lineup-against-manchester-city-the-next-strongest-xi | Chelsea fans' preferred lineup against Manchester City: The Next Strongest XI |
| headline | https://www.hoytamaulipas.net/notas/635858/Conquista-australiana-Hana-Bath-oro-en-Grand-Prix-de-Patinaje-Artistico.html | Conquista australiana Hana Bath oro en Grand Prix de Patinaje Artístico |
| url_path | https://www.sponichi.co.jp/entertainment/news/2026/12/11/kiji/20261211s00041000268000c.html | 3児の母・矢沢心「ボディメイクを始めて4年」全身ショット披露　半年前公表した体重と「ほぼ変わらず」 - スポニチ Sponichi Annex 芸能 |
| url_path | https://www.pastemagazine.com/music/eternal-poptimist/its-the-decade-of-the-deluxe-album | It's the decade of the deluxe album |
| url_path | https://www.moneycontrol.com/entertainment/ramayana-box-office-collection-day-36-ranbir-kapoor-s-film-adds-rs-1-95-crore-worldwide-collection-nears-rs-1-927-crore-article-14101473.html | Ramayana Box Office collection Day 36: Ranbir Kapoor's film adds Rs 1.95 crore, worldwide collection nears Rs 1,927 crore |

## 20 random kept rows labelled "other"

| url | title |
|---|---|
| https://www.foot-national.com/actus/national-1-retrait-de-cinq-points-confirmes-pour-lyon-la-duchere-le-club-refuse-de-savouer-vaincu-968781 | National 1 : retrait de cinq points confirmé pour Lyon-La Duchère, qui va saisir le CNOSF |
| https://www.sopitas.com/mientras-tanto/descubren-camara-funeraria-rey-sahure-piramide-egipto/ | ¡Órale! Descubren cámara funeraria del rey Sahure en su pirámide en Egipto |
| https://www.viveresanbenedetto.it/altrigiornali/14/229388-2026 | Georgina Rodriguez può guidare, la moglie di Cristiano Ronaldo ha preso la patente • Vivere San Benedetto |
| https://economictimes.indiatimes.com/news/defence/india-malaysia-hold-11th-army-to-army-staff-talks-to-deepen-defence-cooperation/articleshow/136651576.cms |  |
| https://www.ukiahdailyjournal.com/2026/12/10/curry-flurry-punctuates-warriors-victory-over-nuggets/ | Warriors-Nuggets: Steph Curry has big game against Jokic |
| https://net.hr/danas/vijesti/popis-ljekarni-koje-rade-u-nedjelju-13-12-2026-333c47a7-f535-11f1-96ed-9600040c8f8e | Popis ljekarni koje rade u nedjelju 13.12.2026. |
| https://www.timeslive.co.za/news/south-africa/2026-12-11-makeup-helped-me-break-my-silence-gbv-survivor-turns-pain-into-art/ | 'Makeup helped me break my silence': GBV survivor turns pain into art |
| https://www.antaranews.com/berita/5914951/the-rain-rilis-lagu-baru-berjudul-sampai-bertemu-lagi | The Rain rilis lagu baru berjudul "Sampai Bertemu Lagi" |
| https://portal-kultura.ru/articles/theater/380154-mariya-vardenga-teatr-rossiyskoy-armii-nashi-geroi-stali-dostatochno-silnymi-chtoby-pokazat-svoyu-uya/ | Мария Варденга, Театр Российской армии: «Наши герои стали достаточно сильными, чтобы показать свою уязвимость» |
| https://glaszapadnesrbije.rs/47b36387-f39c-4bf9-bdcc-5d25d262e6e4/PRIJEPOLJE-I-ZLATAR-NA-JUBILARNOJ-KONFERENCIJI-U-SJENICI-SVETINJE-I-BOGATO-KULTURNO-NASLE%C4%90E-PUT-DO-NOVIH-TURISTA | PRIJEPOLJE I ZLATAR NA JUBILARNOJ KONFERENCIJI U SJENICI: SVETINJE I BOGATO KULTURNO NASLEĐE PUT DO NOVIH TURISTA |
| http://www.baltimorestar.com/news/279500328/is-your-tree-company-registered-with-the-city-aka-tree-service-explains-atlanta-2026-tree-rules | Is Your Tree Company Registered With the City? AKA Tree Service Explains Atlanta's 2026 Tree Rules |
| http://blog.udn.com/tbrdkn6327/193260821 | 想在忠泰M打造日式風格的舒適窩，該從哪裡開始？ - 何千鴻 |
| https://www.zocalo.com.mx/le-gana-el-cansancio-a-repartidor-de-mercado-libre-y-provoca-aparatoso-accidente-en-la-magisterio-seccion-38/ | Le gana el cansancio a repartidor de Mercado Libre y provoca aparatoso accidente en la Magisterio Sección 38 – Periódico Zócalo |
| https://www.genovatoday.it/eventi/presentazione-libro-beneficio-arti-gentili-accademia-ligustica-album-orazio-di-negro.html | Presentazione del libro "Al beneficio delle arti gentili. L'Accademia ligustica e l'Album di Orazio Di Negro" |
| https://sonara.net/%D9%81%D8%A7%D9%8A%D8%A7-%D9%8A%D9%88%D9%86%D8%A7%D9%86-%D8%AA%D8%AE%D8%AA%D8%AA%D9%85-2026-%D8%A8%D8%A3%D8%BA%D9%86%D9%8A%D8%A9-%D9%83%D9%84-%D8%B3%D9%86%D8%A9-%D9%88%D8%A7%D9%86%D8%AA-%D8%AD%D8%A7/ | فايا يونان تختتم 2026 بأغنية كل سنة وانت حالم من ألبومها فصول |
| https://www.1039wvbo.com/2026/12/10/two-rivers-wwii-veteran-returns-from-pearl-harbor-remembrance-trip/ | Two Rivers WWII veteran returns from Pearl Harbor remembrance trip |
| https://www.novoeste.com/noticias/85620/brasil-conhece-rivais-da-1-fase-da-copa-do-mundo-feminina-de-2027 | Brasil conhece rivais da 1ª fase da Copa do Mundo Feminina de 2027 |
| https://www.iwate-np.co.jp/article/oricon/2499256 | 岩手日報ONLINE |
| https://444.hu/2026/12/11/lanczi-tamas-az-ah-jelenteserol-sajtpapir-teny-egy-sincs-benne-legalabbis-en-nem-olvastam | Lánczi Tamás az AH jelentéséről: Sajtpapír, tény egy sincs benne, legalábbis én nem olvastam |
| https://www.express.co.uk/news/royal/2273573/harry-vs-william-fury-vs-joshua-knockout | Harry vs William just turned into Fury vs Joshua - I know who will win / Royal / News |

## Other clearly non-threat content still in the data (candidates only, NOT filtered)

Counted by URL section or headline pattern among kept rows; overlaps possible.

| candidate | rows |
|---|---:|
| autos_reviews | 517 |
| travel_deals | 401 |
| horoscopes | 309 |
| recipes | 234 |
| shopping_deals | 189 |
| lottery_puzzles | 150 |
