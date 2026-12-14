# Sports, fashion and entertainment filter audit

Generated 2026-12-14 17:16 ET over 5 batches (287,294 built rows; 12,291 dropped by this filter; 259,025 kept and labelled).

Rules are checked in this order and the first match is recorded. A matched row is still KEPT when its headline has threat words (attack, killed, arrest, fraud, police, riot, war, sanction, hack, flood, outbreak and similar, in several languages), its GDELT categories include terrorism, war_conflict, protest, cyber, disaster, crime or migration, or its URL has threat words.

| rule | dropped |
|---|---:|
| url_path | 6,856 |
| domain | 1,965 |
| themes | 1,683 |
| headline | 997 |
| themes+headline | 438 |
| subdomain | 352 |

| rule matched but kept (reason) | rows |
|---|---:|
| url_path (kept: threat_category) | 1,130 |
| url_path (kept: threat_headline) | 265 |
| domain (kept: threat_category) | 240 |
| themes+headline (kept: threat_category) | 235 |
| headline (kept: threat_headline) | 127 |
| domain (kept: threat_headline) | 121 |
| themes+headline (kept: threat_headline) | 57 |
| subdomain (kept: threat_category) | 57 |
| themes (kept: threat_headline) | 26 |
| url_path (kept: threat_url) | 26 |
| subdomain (kept: threat_headline) | 14 |
| domain (kept: threat_url) | 8 |
| themes (kept: threat_url) | 2 |

## 20 random dropped rows

| rule | url | title |
|---|---|---|
| url_path | https://www.belfastlive.co.uk/news/tv/committed-release-date-announced-diona-35042171 | Committed release date announced as Diona Doherty leads new NI romantic comedy |
| themes+headline | https://www.glas-slavonije.hr/mozaik/film-i-tv/2026/12/12/snazna-prica-o-ocu-i-kceri-krivnji-i-ljubavi-800858/ | Film "Oni koje volimo": Snažna priča o ocu i kćeri, krivnji i ljubavi |
| themes+headline | https://www.burytimes.co.uk/news/national/uk-today/26808847.musical-genius-american-pie-singer-don-mclean-dies-aged-81/ | Musical genius American Pie singer Don McLean dies aged 81 |
| url_path | https://www.hoy.es/deportes/baloncesto/mideba-afronta-final-nuria-cabanillas-ante-joventut-20261211174148-nt.html | El Mideba Extremadura se juega su futuro en una final ante el Joventut en el Nuria Cabanillas |
| url_path | https://hitsfm.net/entertainment/14e1b5bab6efc7b4a3eeae855ae778ab | Entertainment - HITS FM |
| domain | https://www.mundodeportivo.com/futbol/fc-barcelona/20261211/1004261706/joan-laporta-claros-objetivos-2027.html | Joan Laporta tiene muy claros sus objetivos para 2027 |
| subdomain | https://bola.okezone.com/read/2026/12/11/51/3259319/media-vietnam-tantang-timnas-indonesia-buktikan-kualitas-di-level-asia-usai-masuk-guinness-world-records | Media Vietnam Tantang Timnas Indonesia Buktikan Kualitas di Level Asia Usai Masuk Guinness World Records  : Okezone Bola |
| domain | https://www.tuttomercatoweb.com/serie-a/inter-chivu-cerca-mediano-sostanza-hojbjerg-possibile-occasione-gennaio-2302928 | Inter, Chivu cerca un mediano di sostanza: Hojbjerg possibile occasione per gennaio |
| url_path | https://www.24sata.hr/lifestyle/vrijeme-za-preuredenje-u-2027-ovi-trendovi-ce-biti-totalno-out-1174780 | Vrijeme za preuređenje? U 2027. ovi trendovi će biti totalno out |
| themes+headline | https://www.wirralglobe.co.uk/news/national/uk-today/26808847.musical-genius-american-pie-singer-don-mclean-dies-aged-81/ | Musical genius American Pie singer Don McLean dies aged 81 |
| themes+headline | https://www.regionews.at/newsdetail/Ausstellung_%E2%80%9EKunst_beruehrt_%E2%80%93_Inklusion_verbindet%E2%80%9C_von_Behindertenorganisationen_und_LICHT_INS_DUNKEL_kuratiert_von_Red_Carpet_Art_Award-722235 | Österreich: Ausstellung „Kunst berührt – Inklusion verbindet" von Behindertenorganisationen und LICHT INS DUNKEL, kuratiert von Red Carpet Art Award |
| url_path | https://www.star.com.tr/spor/besnik-hasi-3-puan-icin-mutluyum-haber-2059342/ | Besnik Hasi: 3 puan için mutluyum |
| url_path | https://timesofindia.indiatimes.com/entertainment/hindi/bollywood/news/dont-think-those-boundaries-are-real-shahid-kapoor-on-moving-between-films-and-streaming/articleshow/136643508.cms | Shahid Kapoor: 'Don't think those boundaries are real': Shahid Kapoor on moving between films and streaming / Hindi Movie News |
| url_path | https://www.larazon.es/deportes/formula-1/fia-oro-fernando-alonso-estos-seran-sus-privilegios-dakar_202612126b1ce341a2718e0ca320236a.html | La FIA da un oro a Fernando Alonso: estos serán sus privilegios en el Dakar |
| domain | https://www.yardbarker.com/nfl/articles/giants_jaxson_dart_returning_from_injury_to_play_this_season_is_highly_unlikely/s1_13132_44698137 | Dart returning from injury to play this season 'is highly unlikely' |
| subdomain | https://spor.haber7.com/trabzonspor/haber/3684013-fenerbahce-maci-oncesi-salahin-son-durumu-belli-oldu | Fenerbahçe maçı öncesi Salah'ın son durumu belli oldu |
| url_path | https://www.irishexaminer.com/lifestyle/healthandwellbeing/arid-41948869.html | Tips from a GP: How to keep the bugs at bay during the Christmas rush |
| url_path | https://www.clarin.com/deportes/anthony-joshua-vs-tyson-fury-leyendas-enfrentan-anos-tarde-negocio-millonario-via-netflix-ocaso-carreras_0_FOG931hVia.html | Anthony Joshua vs Tyson Fury, las leyendas que se enfrentan cinco años tarde: un negocio millonario vía Netflix en el ocaso de sus carreras |
| url_path | https://www.todomercadoweb.es/laliga/puja-marcos-fernandez-oviedo-castellon-palmas-mallorca-girona-quieren-delantero-espanyol-552420 | Puja por Marcos Fernández: Oviedo, Castellón, Las Palmas, Mallorca y Girona quieren al delantero del Espanyol |
| domain | https://www.ole.com.ar/futbol-ascenso/dariosarmiento-colon-ascenso-final-madryn-manchestercity-estudiantesdelaplata-gabrielmilito-girona-tigre_0_BZCL137poW.html | El jugador que estuvo en el Manchester City y ahora sueña con el ascenso de Colón |

## 20 random kept rows labelled "other"

| url | title |
|---|---|
| https://www.foot-national.com/actus/national-1-retrait-de-cinq-points-confirmes-pour-lyon-la-duchere-le-club-refuse-de-savouer-vaincu-968781 | National 1 : retrait de cinq points confirmé pour Lyon-La Duchère, qui va saisir le CNOSF |
| https://www.sopitas.com/mientras-tanto/descubren-camara-funeraria-rey-sahure-piramide-egipto/ | ¡Órale! Descubren cámara funeraria del rey Sahure en su pirámide en Egipto |
| https://www.viveresanbenedetto.it/altrigiornali/14/229388-2026 | Georgina Rodriguez può guidare, la moglie di Cristiano Ronaldo ha preso la patente • Vivere San Benedetto |
| https://economictimes.indiatimes.com/news/defence/india-malaysia-hold-11th-army-to-army-staff-talks-to-deepen-defence-cooperation/articleshow/136651576.cms |  |
| https://www.ukiahdailyjournal.com/2026/12/10/curry-flurry-punctuates-warriors-victory-over-nuggets/ | Warriors-Nuggets: Steph Curry has big game against Jokic |
| https://www.timeslive.co.za/news/south-africa/2026-12-11-makeup-helped-me-break-my-silence-gbv-survivor-turns-pain-into-art/ | 'Makeup helped me break my silence': GBV survivor turns pain into art |
| https://www.antaranews.com/berita/5914951/the-rain-rilis-lagu-baru-berjudul-sampai-bertemu-lagi | The Rain rilis lagu baru berjudul "Sampai Bertemu Lagi" |
| https://portal-kultura.ru/articles/theater/380154-mariya-vardenga-teatr-rossiyskoy-armii-nashi-geroi-stali-dostatochno-silnymi-chtoby-pokazat-svoyu-uya/ | Мария Варденга, Театр Российской армии: «Наши герои стали достаточно сильными, чтобы показать свою уязвимость» |
| https://glaszapadnesrbije.rs/47b36387-f39c-4bf9-bdcc-5d25d262e6e4/PRIJEPOLJE-I-ZLATAR-NA-JUBILARNOJ-KONFERENCIJI-U-SJENICI-SVETINJE-I-BOGATO-KULTURNO-NASLE%C4%90E-PUT-DO-NOVIH-TURISTA | PRIJEPOLJE I ZLATAR NA JUBILARNOJ KONFERENCIJI U SJENICI: SVETINJE I BOGATO KULTURNO NASLEĐE PUT DO NOVIH TURISTA |
| http://blog.udn.com/tbrdkn6327/193260821 | 想在忠泰M打造日式風格的舒適窩，該從哪裡開始？ - 何千鴻 |
| https://www.zocalo.com.mx/le-gana-el-cansancio-a-repartidor-de-mercado-libre-y-provoca-aparatoso-accidente-en-la-magisterio-seccion-38/ | Le gana el cansancio a repartidor de Mercado Libre y provoca aparatoso accidente en la Magisterio Sección 38 – Periódico Zócalo |
| https://www.genovatoday.it/eventi/presentazione-libro-beneficio-arti-gentili-accademia-ligustica-album-orazio-di-negro.html | Presentazione del libro "Al beneficio delle arti gentili. L'Accademia ligustica e l'Album di Orazio Di Negro" |
| https://www.1039wvbo.com/2026/12/10/two-rivers-wwii-veteran-returns-from-pearl-harbor-remembrance-trip/ | Two Rivers WWII veteran returns from Pearl Harbor remembrance trip |
| https://www.novoeste.com/noticias/85620/brasil-conhece-rivais-da-1-fase-da-copa-do-mundo-feminina-de-2027 | Brasil conhece rivais da 1ª fase da Copa do Mundo Feminina de 2027 |
| https://www.iwate-np.co.jp/article/oricon/2499256 | 岩手日報ONLINE |
| https://444.hu/2026/12/11/lanczi-tamas-az-ah-jelenteserol-sajtpapir-teny-egy-sincs-benne-legalabbis-en-nem-olvastam | Lánczi Tamás az AH jelentéséről: Sajtpapír, tény egy sincs benne, legalábbis én nem olvastam |
| https://www.express.co.uk/news/royal/2273573/harry-vs-william-fury-vs-joshua-knockout | Harry vs William just turned into Fury vs Joshua - I know who will win / Royal / News |
| https://www.nordkurier.de/wirtschaft/filialnetz-der-post-hat-luecken-die-es-nicht-geben-duerfte-5080460 | Filialnetz der Post hat Lücken, die es nicht geben dürfte |
| https://www.adn.com/alaska-life/advice/2026/12/12/dear-annie-do-i-have-still-have-to-bring-a-gift-if-its-the-brides-second-wedding/ | Dear Annie: Do I have still have to bring a gift if it's the bride's second wedding? |
| https://oregoncatalyst.com/101110-lazy-kotek-tells-work.html | Lazy Kotek tells everyone to get back to work |

## Other clearly non-threat content still in the data (candidates only, NOT filtered)

Counted by URL section or headline pattern among kept rows; overlaps possible.

| candidate | rows |
|---|---:|
| autos_reviews | 423 |
| travel_deals | 291 |
| horoscopes | 196 |
| recipes | 172 |
| shopping_deals | 137 |
| lottery_puzzles | 106 |
