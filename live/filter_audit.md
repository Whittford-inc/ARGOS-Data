# Sports, fashion and entertainment filter audit

Generated 2026-12-14 18:28 ET over 11 batches (522,638 built rows; 24,437 dropped by this filter; 473,073 kept and labelled).

Rules are checked in this order and the first match is recorded. A matched row is still KEPT when its headline has threat words (attack, killed, arrest, fraud, police, riot, war, sanction, hack, flood, outbreak and similar, in several languages), its GDELT categories include terrorism, war_conflict, protest, cyber, disaster, crime or migration, or its URL has threat words.

| rule | dropped |
|---|---:|
| url_path | 13,325 |
| domain | 4,033 |
| themes | 3,265 |
| headline | 2,233 |
| themes+headline | 905 |
| subdomain | 676 |

| rule matched but kept (reason) | rows |
|---|---:|
| url_path (kept: threat_category) | 2,102 |
| url_path (kept: threat_headline) | 529 |
| domain (kept: threat_category) | 516 |
| themes+headline (kept: threat_category) | 348 |
| domain (kept: threat_headline) | 260 |
| headline (kept: threat_headline) | 159 |
| themes+headline (kept: threat_headline) | 115 |
| subdomain (kept: threat_category) | 88 |
| themes (kept: threat_headline) | 69 |
| url_path (kept: threat_url) | 41 |
| domain (kept: threat_url) | 19 |
| subdomain (kept: threat_headline) | 16 |
| themes (kept: threat_url) | 10 |
| headline (kept: threat_url) | 3 |
| themes+headline (kept: threat_url) | 2 |

## 20 random dropped rows

| rule | url | title |
|---|---|---|
| url_path | https://www.speedweek.com/a/motogp/100-km-dei-campioni-marini-pole-rossi-platz-7 | 100 km dei Campioni: Marini auf Pole, Gastgeber Rossi startet von Platz 7 - MotoGP |
| url_path | https://comicbook.com/gaming/news/playstation-ps-plus-free-game-new-december-2026/ | PlayStation Plus 4th Free Game of December 2026 Now Available |
| themes | https://www.zazoom.it/2026-12-13/centomilacarie-tra-i-protagonisti-del-77-festival-di-sanremo-con-felici-con-poco/20050546/ | Centomilacarie tra i protagonisti del 77° Festival di Sanremo con Felici con poco |
| themes | https://www.heraldo.es/noticias/ocio-y-cultura/2026/12/11/muere-don-mclean-american-pie-81-anos-paro-cardiaco-2076252.html | Muere Don McLean, autor de 'American Pie' |
| url_path | https://www.trtspor.com.tr:443/haber/futbol/reisin-fenerbahce-maci-11inde-kimler-olacak-34478368 | Reis'in Fenerbahçe maçı 11'inde kimler olacak? |
| url_path | https://www.storm.mg/lifestyle/11190041 | 吳慷仁余文樂都輸了！2026陸劇「最帥反派男角色」TOP10冠軍是他：陰鬱破碎感太犯規，讓人三觀跟著五官走 / 魏甫丞 / 風生活 |
| domain | https://deadline.com/2026/12/bbc-studios-audio-hires-1237248086/ | Ex-Spotify & Sony Exec Among Trio Of BBC Studios Audio Hires |
| url_path | https://www.tiemposur.com.ar/deporte/la-copa-ciudad-reunio-a-mas-de-600-corredores-en-las-calles-de-rio-gallegos | La Copa Ciudad reunió a más de 600 corredores en las calles de Río Gallegos |
| url_path | https://www.tgrthaber.com/magazin/muhtesem-yuzyilin-yildizlari-yillar-sonra-bulustu-nur-fettahoglunun-nebahat-cehre-i-3376570 | Muhteşem Yüzyıl'ın yıldızları yıllar sonra buluştu! Nur Fettahoğlu'nun Nebahat Çehre itirafı şoke etti |
| themes | https://www.lalsace.fr/societe/2026/12/13/la-fille-du-chanteur-americain-don-mclean-pourrait-ne-rien-toucher-de-son-heritage | États-Unis. La fille du chanteur américain Don McLean pourrait ne rien toucher de son héritage |
| url_path | https://www.haberankara.com/spor/ankara-takimlarinin-futboldaki-mac-programi-325664 | Ankara takımlarının futboldaki maç programı |
| subdomain | https://ge.globo.com/futebol/futebol-internacional/noticia/2026/12/11/sorteio-da-copa-do-mundo-feminina-2027-horario-e-onde-assistir-ao-vivo.ghtml | Sorteio da Copa do Mundo Feminina 2027: Onde assistir e potes |
| domain | https://www.sporx.com/www.sporx.com/basketbol-liglerinde-hafta-sonu-heyecani-iste-mac-programi-SXHBQ1186166SXQ | Basketbol liglerinde hafta sonu heyecaný! Ýþte maç programý |
| url_path | https://www.wlz-online.de/magazin/einfach-tasty/knuspriger-entenbraten-mit-kruste-rezept-fuer-besonderes-festessen-zr-94634457.html | Knuspriger Entenbraten mit Kruste: Rezept für besonderes Festessen |
| url_path | https://www.khaskhabar.com/entertainment/bollywood/bollywood-news-mahhi-vij-puts-an-end-to-reconciliation-rumors-with-jay-says-we-are-just-good-friends-news-hindi-1-867567-KKN.html | Mahhi Vij puts an end to reconciliation rumors with Jay; says, We are just good friends. |
| url_path | https://www.otempo.com.br/entretenimento/2026/12/11/leo-foguete-comenta-polemica-sobre-vitoria-de-simone-mendes | Léo Foguete comenta polêmica sobre vitória de Simone Mendes |
| headline | https://naslovi.net/2026-12-12/rts/vembanjama-i-sparsi-opet-ostali-bez-trofeja-boston-osvojio-nba-kup/42729050 | Vembanjama i Sparsi opet ostali bez trofeja – Boston osvojio NBA kup |
| url_path | https://www.rtl.de/unterhaltung/stars/heated-rivalry-weihnachtsfilm-ueber-kip-und-scott-kommt-2027-id31636376.html | "Heated Rivalry": Weihnachtsfilm über Kip und Scott kommt 2027 |
| themes | https://www.wikitree.co.kr/articles/1182866 | '혹하는 로맨스' 정경호·전여빈 곁에 최우진·조민국까지…ENA 라인업 윤곽 잡혔다 |
| url_path | https://republika.mk/scena/film/makedonski-film-na-golemo-platno-besplatna-proekczija-na-balkanot-ne-e-mrtov-na-aleksandar-popovski-na-14-dekemvri-vo-sinepleks/ | „Македонски филм. На големо платно": Бесплатна проекција на „Балканот не е мртов" на Александар Поповски на 14 декември во Синеплекс |

## 20 random kept rows labelled "other"

| url | title |
|---|---|
| https://radioamanecer.com.ar/192083-2/ | Estos son los ternados para los San Jerónimo del Deporte |
| https://attackofthefanboy.com/news/mamdani-mixed-up-the-nights-of-hanukkah-at-his-gracie-mansion-party-then-pointed-at-his-speechwriter-and-joked-you-know-where-to-look/ | Mamdani Hanukkah night mix-up at Gracie Mansion explained |
| https://news.southcn.com/node_e7b246dd91/a039e392aa.shtml | 博士、海归、留学生齐聚招聘会，他们这样选择 |
| https://www.portalr3.com.br/2026/12/11/resultado-timemania-2479 | Resultado da Timemania 2479: dezenas e Time do Coração |
| https://www.gmx.ch/magazine/ratgeber/essen-trinken/rosinen-muffins-puderzucker-43043828 | Rosinen-Muffins mit Puderzucker |
| https://www.hindustantimes.com/world-news/us-news/justin-sackett-mountaineering-guide-who-inspired-thousands-dies-in-tragic-enchantments-climbing-accident-101796977463040.html | Mountaineering guide, Justin Sackett, who inspired thousands, dies in tragic climbing accident in Washington |
| https://www.glasistre.hr/istra/2026/12/11/foto-cak-180-izvodaca-na-pozornici-umjetnicka-skola-u-labinu-proslavila-38-rodendan-1092899 | FOTO / Čak 180 izvođača na pozornici: Umjetnička škola u Labinu proslavila 38. rođendan |
| https://www.1tv.ru/news/2026-12-11/561339 | 95 человек стали лауреатами премии губернатора Московской области. Новости. Первый канал |
| https://news.jinghua.cn/20250501/f53960.shtml | 落云山小院游戏下载-落云山小院正版下载安装-京华手游资讯网 |
| https://kp.md/raznoe/mojka-samoobsluzhivaniya-v-kishinyove-zimoj-skolko-stoit-pomyt-mashinu-i-gde-rabotayut-avtomojki-24-7/ | Какие мойки самообслуживания в Кишинёве круглосуточные |
| https://avaz.ba/vijesti/globus/1095071/selam-gospodine-gradonacelnice-pogledajte-kako-su-se-pozdravili-gradonacelnici-londona-i-njujorka | "Selam, gospodine gradonačelniče": Pogledajte kako su se pozdravili gradonačelnici Londona i Njujorka |
| https://www.timeslive.co.za/opinion/2026-12-12-makhudu-sefara-all-cried-out-over-the-inevitable-demise-of-the-star/ | MAKHUDU SEFARA / All cried out over the inevitable demise of 'The Star' |
| https://www.surreycomet.co.uk/news/26808908.brits-rewrite-rules-fitness-flexible-personalised-workouts/ | Brits rewrite the rules of fitness for flexible, personalised workouts |
| https://www.vol.at/ex-profil-chef-im-unruhestand-christian-rainer-ist/11664182 | Christian Rainer wird 65: Kein Ruhestand in Sicht |
| https://www.diariodesevilla.es/toros/necesario-relevo_0_2008728355.html | Del muy necesario relevo |
| https://www.ara.cat/llengua/hi-milers-nens-no-tenen-l-oportunitat-amics-catala_1_5941442.html | "Hi ha milers de nens que no tenen l'oportunitat de fer amics en català" |
| https://www.foxla.com/news/florida-high-school-student-sells-ad-space-bedroom-walls-pay-college | Florida high school student sells ad space on bedroom walls to pay for college |
| http://www.atlantaleader.com/news/279501099/down-the-stretch-they-come | Down the stretch they come |
| https://thepeoplesperson.com/2026/12/11/fabrizio-romano-man-united-cool-on-rayan-ait-nouri-324823/ | Fabrizio Romano: Man United cool on Rayan Aït-Nouri |
| https://oreporter.com/noticias/felipe-fraga-tricampeao-stock-car-2026 | Felipe Fraga conquista tricampeonato da Stock Car em Interlagos |

## Other clearly non-threat content still in the data (candidates only, NOT filtered)

Counted by URL section or headline pattern among kept rows; overlaps possible.

| candidate | rows |
|---|---:|
| autos_reviews | 678 |
| travel_deals | 520 |
| horoscopes | 391 |
| recipes | 308 |
| shopping_deals | 245 |
| lottery_puzzles | 194 |
