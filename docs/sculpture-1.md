# Sculpture · Niveau 1 — Les incontournables

Vue lisible de la sélection : la source est [`data/sculpture-1.yml`](../data/sculpture-1.yml). Lieu = où l'œuvre est conservée aujourd'hui (ou son site) ; ★ = sculpteur qui a ses propres cartes ; « anonyme » = œuvre sans auteur connu, rattachée à une civilisation (carte « D'où et de quand ? » au lieu de « Qui ? »).

151 sculptures réparties entre 25 courants et civilisations (7 courants, 18 civilisations) : 81 d'auteur connu et 70 anonymes ; 100 d'Occident (Grèce et Rome comprises), 19 d'Asie, 16 d'Afrique et 16 des Amériques. 35 sculpteurs ; 38 œuvres d'entraînement, 5 paires, 15 jalons.

Les courants et civilisations portent leurs propres identifiants, jamais ceux des mouvements de peinture ni de photographie ; quand un courant répond à un mouvement de peinture, ses cartes y renvoient (« Peinture : … »).

## Les modules et les cartes

Quatre modules : `Histoire de l'art › Sculpture › 1 · Incontournables › Sculptures célèbres`, `Sculpteurs`, `Courants et civilisations`, `Chronologie` (en anglais : `Art History › Sculpture › 1 · Essentials › Famous sculptures`, `Sculptors`, `Movements and civilisations`, `Chronology`). Tags : `branch::sculpture`, `level::sculpture-1`, `kind::…`, `movement::…` et `sculpture-region::west|africa|asia|americas`.

| Module | Type de carte | Recto | Verso | Cartes |
| --- | --- | --- | --- | --- |
| Sculptures célèbres | `sculpture-sculptor` | l'image : « Qui a sculpté cette œuvre ? » (auteur connu) | le sculpteur, puis le titre, la date et le lieu | 81 |
| Sculptures célèbres | `sculpture-origin` | l'image : « D'où et de quand vient cette œuvre ? » (anonyme) | la civilisation, la région et l'époque, puis le titre et le lieu | 70 |
| Sculptures célèbres | `sculpture-title` | l'image : « Quelle est cette œuvre ? » | le titre, puis un « à retenir » | 150 |
| Sculptures célèbres | `sculpture-date` | l'image : « De quand date cette œuvre ? » (auteur connu) | la date, puis le titre et le sculpteur | 79 |
| Sculptures célèbres | `sculpture-recall` | titre et sculpteur (ou civilisation) : « à quoi ressemble cette œuvre ? » | l'image, puis la date, le courant et le lieu | 151 |
| Sculpteurs | `sculptor-origin` | « Rodin : de quel pays, et quand ? » | le pays, les dates et le courant | 31 |
| Sculpteurs | `sculptor-works` | « Rodin : quelles sculptures phares ? » | deux ou trois titres, et autant de sculptures en images | 14 |
| Sculpteurs | `sculptor-anecdote` | « Quel sculpteur ? » (ou « Quelle sculptrice ? ») suivi d'une anecdote | le sculpteur | 34 |
| Sculpteurs | `sculpture-style` | une autre œuvre : « Qui l'a sculptée ? » | le sculpteur, puis le titre, le courant et les indices de sa main | 38 |
| Sculpteurs | `sculpture-pair` | deux œuvres côte à côte : « Canova ou Thorvaldsen : qui a sculpté chacune ? » | qui est à gauche, qui est à droite, et comment les distinguer | 5 |
| Courants et civilisations | `sculpture-movement-period` | « Art gothique : quand et où ? » | la période et le lieu, et le mouvement de peinture qui lui répond s'il existe | 25 |
| Courants et civilisations | `sculpture-movement-traits` | « Art gothique : quels traits visuels ? » | trois traits qui le font reconnaître | 25 |
| Courants et civilisations | `sculpture-movement-figures` | « Sculpture baroque : quelles figures ? » (courants seulement) | ses figures, trois au plus | 7 |
| Courants et civilisations | `sculpture-movement-emblem` | une sculpture emblématique : « À quel courant ou civilisation appartient cette œuvre ? » | le courant ou la civilisation | 10 |
| Chronologie | `sculpture-event-year` | « Le David de Michel-Ange est dressé devant le Palazzo Vecchio : en quelle année ? » | l'année, le lieu et ce que cela change | 15 |
| Chronologie | `sculpture-year-event` | « Florence, 1504 : quel événement marque la sculpture ? » | l'événement et ce qu'il change | 15 |

## Les règles éditoriales

- **« Qui ? » ou « D'où et de quand ? », jamais les deux.** Une œuvre d'auteur connu a la carte « Qui a sculpté cette œuvre ? » et la carte de date (sauf quand la date se lit sur l'image : la Fontaine de Duchamp, « R. MUTT 1917 », et le Cavalier de bronze, `date_on_image`) ; une œuvre anonyme (70 sur 151) a la carte « D'où et de quand vient cette œuvre ? » et pas de carte de date, puisque l'origine répond déjà à « de quand » et que la même image reviendrait avec presque la même réponse. Une attribution traditionnelle (« attribué à Thoutmôsis », 4 œuvres) compte comme un auteur, avec la mention « attribué à ».
- **Les créateurs non personnes.** Wikidata donne parfois comme créateur un peuple ou un lieu (les Mexicas, par exemple) : cela ne rend pas l'œuvre « d'auteur » ; une œuvre anonyme ignore ces créateurs. Le champ `sculptor_name` de la sélection remet en ordre les créateurs de Wikidata (ou écarte une fonderie) mais ne nomme jamais d'autres personnes que ceux de Wikidata.
- **La région.** Chaque œuvre porte une région, `sculpture-region::…` : `west` (Europe, Grèce et Rome, Amérique du Nord moderne), `africa` (Égypte comprise), `asia` (Proche-Orient compris), `americas` (Amériques précolombiennes, Amérique latine, peuples autochtones et Rapa Nui, territoire chilien). La sélection tient deux tiers d'Occident et un tiers du reste du monde : 100, 16, 19 et 16 œuvres.
- **Les copies romaines.** Une œuvre grecque connue par une copie romaine est présentée par sa copie la plus célèbre, avec une date double : « original v. 450 av. J.-C., copie romaine du IIe s. » (7 œuvres, champ `copy_of`). Plusieurs fontes d'un même bronze (Le Penseur) comptent pour une seule œuvre.
- **Les siècles et les dates.** Les siècles s'écrivent `x00-x99` dans la sélection (`1300-1499` donne « XIVe–XVe s. ») ; une date incertaine porte « v. » (« v. 190 av. J.-C. ») ; en anglais « c. 190 BC », « 12th–15th c. ».
- **Les sculpteurs déjà peintres.** Michel-Ange, par exemple, garde son nom et ses faits de la peinture : il n'a côté sculpture ni carte « pays, dates » ni anecdote, mais ses œuvres phares, ses œuvres d'entraînement et ses paires.
- **Les images.** Une photo de l'œuvre, remplacée par une surcharge `image:` quand une autre vue montre mieux l'œuvre. Aucune image où le titre ou le nom de l'auteur se lit : une œuvre dont le titre est visible sur l'image (le George Washington de Houdon) n'a pas la carte « Quelle est cette œuvre ? » (150 cartes de titre pour 151 œuvres). Aucune carte ne montre la même image qu'une autre du niveau avec presque la même réponse.
- **Les courants et les civilisations** ont leurs propres identifiants, jamais ceux d'un mouvement de peinture ni de photographie. Un courant peut renvoyer au mouvement de peinture qui lui répond (baroque, néoclassicisme, cubisme, pop art…), dans un seul sens : écrit côté sculpture, visible seulement sur les cartes de la sculpture.

## Les nombres

La branche ajoute **750 cartes** par édition, en français comme en anglais.

| Module | Cartes |
| --- | --- |
| Sculptures célèbres | 531 |
| Sculpteurs | 122 |
| Courants et civilisations | 67 |
| Chronologie | 30 |

Avec la peinture (6 657) et la photographie (851), le deck compte **8 258 cartes** par édition. Les chiffres viennent de `make build` ; `make compare COMPARE_ARGS="--new-tag branch::sculpture"` le confirme : 7 508 notes publiées inchangées, 0 modifiée, 0 retirée, 750 nouvelles.

## Préhistoire — 40000–10000 av. J.-C., Europe, du Danube aux Pyrénées

| Sculpture | Sculpteur ou origine | Date | Lieu |
| --- | --- | --- | --- |
| L'Homme-lion | anonyme : Paléolithique supérieur (aurignacien), Jura souabe (Allemagne) | v. 38000–35000 av. J.-C. | Musée d'Ulm |
| Vénus de Willendorf | anonyme : Paléolithique supérieur (gravettien), vallée du Danube (Autriche) | v. 28000–25000 av. J.-C. | Muséum d'histoire naturelle de Vienne |
| Dame de Brassempouy | anonyme : Paléolithique supérieur (gravettien), Landes (France) | v. 23000 av. J.-C. | Musée d'Archéologie nationale, Saint-Germain-en-Laye |

## Égypte ancienne — 3100–30 av. J.-C., Vallée du Nil

| Sculpture | Sculpteur ou origine | Date | Lieu |
| --- | --- | --- | --- |
| Palette de Narmer | anonyme : Égypte, époque de l'unification | v. 3100 av. J.-C. | Musée égyptien du Caire |
| Le Scribe accroupi | anonyme : Égypte, Ancien Empire (Saqqarah) | v. 2600–2350 av. J.-C. | Musée du Louvre, Paris |
| Le Grand Sphinx de Gizeh | anonyme : Égypte, Ancien Empire (IVe dynastie) | v. 2550 av. J.-C. | Plateau de Gizeh (Égypte) |
| Khéphren trônant | anonyme : Égypte, Ancien Empire (IVe dynastie) | v. 2550 av. J.-C. | Musée égyptien du Caire |
| Mykérinos et la reine | anonyme : Égypte, Ancien Empire (IVe dynastie) | v. 2490–2472 av. J.-C. | Museum of Fine Arts, Boston |
| Hatchepsout assise | anonyme : Égypte, Nouvel Empire (XVIIIe dynastie) | v. 1479–1458 av. J.-C. | Metropolitan Museum of Art, New York |
| Colosses d'Akhenaton | anonyme : Égypte, Nouvel Empire (période amarnienne), Karnak | v. 1350 av. J.-C. | Musée égyptien du Caire |
| Buste de Néfertiti | attribué à Thoutmôsis ★ | v. 1345 av. J.-C. | Neues Museum, Berlin |
| Masque funéraire de Toutânkhamon | anonyme : Égypte, Nouvel Empire (XVIIIe dynastie), Vallée des Rois | v. 1323 av. J.-C. | Grand Musée égyptien, Gizeh |
| Le Jeune Memnon | anonyme : Égypte, Nouvel Empire (XIXe dynastie), Ramesseum de Thèbes | v. 1250 av. J.-C. | British Museum, Londres |

## Proche-Orient ancien — 3000–539 av. J.-C., Mésopotamie (Irak actuel) et Iran

| Sculpture | Sculpteur ou origine | Date | Lieu |
| --- | --- | --- | --- |
| Bélier dans un fourré | anonyme : Sumer, cimetière royal d'Ur (Irak) | v. 2600 av. J.-C. | British Museum, Londres (son jumeau est à Philadelphie) |
| Stèle de victoire de Naram-Sin | anonyme : Empire d'Akkad (Mésopotamie) | v. 2250 av. J.-C. | Musée du Louvre, Paris |
| Code de Hammurabi | anonyme : Babylonie (Mésopotamie) | v. 1792–1750 av. J.-C. | Musée du Louvre, Paris |
| Taureaux ailés de Khorsabad | anonyme : Assyrie, palais de Sargon II à Khorsabad (Irak) | v. 713–706 av. J.-C. | Musée du Louvre, Paris (cour Khorsabad) |

## Grèce archaïque et classique — 650–323 av. J.-C., Grèce et colonies grecques

| Sculpture | Sculpteur ou origine | Date | Lieu |
| --- | --- | --- | --- |
| Kouros de Kroisos | anonyme : Grèce archaïque, Attique | v. 530 av. J.-C. | Musée national archéologique d'Athènes |
| Korè au péplos | anonyme : Grèce archaïque, Acropole d'Athènes | v. 530 av. J.-C. | Musée de l'Acropole, Athènes |
| L'Aurige de Delphes | anonyme : Grèce classique (style sévère), sanctuaire de Delphes | v. 474 av. J.-C. | Musée archéologique de Delphes |
| Dieu de l'Artémision | anonyme : Grèce classique (style sévère) | v. 460 av. J.-C. | Musée national archéologique d'Athènes |
| Guerrier A de Riace | anonyme : Grèce classique, trouvé en mer en Calabre | v. 460–450 av. J.-C. | Musée national de la Grande-Grèce, Reggio de Calabre |
| Le Discobole | Myron ★ | original v. 450 av. J.-C., copie romaine du IIe s. | Musée national romain (palais Massimo), Rome |
| La Frise du Parthénon | Phidias et son atelier ★ | v. 443–437 av. J.-C. | British Museum, Londres, et musée de l'Acropole, Athènes |
| Le Doryphore | Polyclète ★ | original v. 440 av. J.-C., copie romaine de Pompéi | Musée archéologique national de Naples |
| Aphrodite de Cnide | Praxitèle ★ | original v. 350 av. J.-C., copie romaine (Vénus Colonna) | Musées du Vatican (musée Pio-Clementino) |
| Hermès portant Dionysos enfant | attribué à Praxitèle ★ | v. 340 av. J.-C. | Musée archéologique d'Olympie |
| L'Apoxyomène | Lysippe ★ | original v. 330 av. J.-C., copie romaine du Ier s. | Musées du Vatican (musée Pio-Clementino) |
| Apollon du Belvédère | attribué à Léocharès | original v. 330 av. J.-C., copie romaine du IIe s. | Musées du Vatican (cour Octogone) |
| Hercule Farnèse | Glycon d'Athènes, d'après Lysippe ★ | original v. 320 av. J.-C., copie romaine du IIIe s. | Musée archéologique national de Naples |

## Grèce hellénistique — 323–31 av. J.-C., Monde grec, d'Alexandrie à Pergame et Rhodes

| Sculpture | Sculpteur ou origine | Date | Lieu |
| --- | --- | --- | --- |
| Pugiliste au repos | anonyme : Grèce hellénistique | v. 330–50 av. J.-C. | Musée national romain (palais Massimo), Rome |
| Galate mourant | anonyme : Grèce hellénistique, royaume de Pergame (Asie Mineure) | original v. 230–220 av. J.-C., copie romaine en marbre | Musées du Capitole, Rome |
| Faune Barberini | anonyme : Grèce hellénistique | v. 220 av. J.-C. | Glyptothèque de Munich |
| Victoire de Samothrace | anonyme : Grèce hellénistique, île de Samothrace | v. 190 av. J.-C. | Musée du Louvre, Paris |
| Vénus de Milo | anonyme : Grèce hellénistique, île de Milos | v. 150–125 av. J.-C. | Musée du Louvre, Paris |
| Laocoon et ses fils | Agésandros, Athénodoros et Polydoros de Rhodes | Ier s. av. J.-C. | Musées du Vatican (musée Pio-Clementino) |

## Rome antique — 100 av. J.-C.–400 apr. J.-C., Empire romain

| Sculpture | Sculpteur ou origine | Date | Lieu |
| --- | --- | --- | --- |
| Auguste de Prima Porta | anonyme : Rome antique, début de l'Empire | v. 20 av. J.-C.–20 apr. J.-C. | Musées du Vatican (Braccio Nuovo) |
| Statue équestre de Marc Aurèle | anonyme : Rome antique, IIe siècle | v. 175 | Musées du Capitole, Rome (copie sur la place) |
| Les Tétrarques | anonyme : Rome antique, Bas-Empire (Orient romain) | v. 300 | Basilique Saint-Marc, Venise |
| Colosse de Constantin | anonyme : Rome antique, Bas-Empire | v. 312–315 | Musées du Capitole (cour du palais des Conservateurs), Rome |

## Inde ancienne et médiévale — 2600 av. J.-C.–1300 apr. J.-C., Sous-continent indien

| Sculpture | Sculpteur ou origine | Date | Lieu |
| --- | --- | --- | --- |
| Danseuse de Mohenjo-daro | anonyme : Civilisation de l'Indus, Mohenjo-daro (Pakistan) | v. 2500 av. J.-C. | Musée national, New Delhi |
| Le Roi-Prêtre de Mohenjo-daro | anonyme : Civilisation de l'Indus, Mohenjo-daro (Pakistan) | v. 2000 av. J.-C. | Musée national du Pakistan, Karachi |
| Yakshi de Didarganj | anonyme : Inde ancienne, Pataliputra (Bihar) | v. 300 av. J.-C.–200 apr. J.-C. | Bihar Museum, Patna |
| Chapiteau aux lions d'Ashoka | anonyme : Empire maurya, Sarnath (Inde) | v. 250 av. J.-C. | Musée de Sarnath (Inde) |
| Bouddha debout du Gandhara | anonyme : Art du Gandhara (Pakistan actuel), Empire kouchan | IIe–IIIe s. | Musée national de Tokyo |
| Bouddha de Sarnath prêchant | anonyme : Inde, Empire gupta, Sarnath | v. 475 | Musée de Sarnath (Inde) |
| Shiva Nataraja | anonyme : Inde du Sud, dynastie Chola (Tamil Nadu) | v. 1000 | Cleveland Museum of Art |

## Chine ancienne — 1200 av. J.-C.–900 apr. J.-C., Chine

| Sculpture | Sculpteur ou origine | Date | Lieu |
| --- | --- | --- | --- |
| Grand personnage debout de Sanxingdui | anonyme : Culture de Sanxingdui, Sichuan (Chine) | v. 1200–1100 av. J.-C. | Musée de Sanxingdui, Guanghan |
| L'Armée de terre cuite | anonyme : Chine, dynastie Qin | v. 210 av. J.-C. | Mausolée de Qin Shi Huang, près de Xi'an |
| Cheval volant de Gansu | anonyme : Chine, dynastie des Han orientaux | IIe s. | Musée provincial du Gansu, Lanzhou |
| Grand Bouddha de Leshan | anonyme : Chine, dynastie Tang (Sichuan) | 713–803 | Leshan, au confluent de trois rivières (Sichuan) |

## Olmèques — 1500–400 av. J.-C., Côte du golfe du Mexique

| Sculpture | Sculpteur ou origine | Date | Lieu |
| --- | --- | --- | --- |
| Tête colossale olmèque | anonyme : Civilisation olmèque, San Lorenzo (golfe du Mexique) | v. 1200–900 av. J.-C. | Musée national d'anthropologie, Mexico |

## Andes précolombiennes — 900 av. J.-C.–1000 apr. J.-C., Pérou et Bolivie

| Sculpture | Sculpteur ou origine | Date | Lieu |
| --- | --- | --- | --- |
| Le Lanzón | anonyme : Culture chavín, Chavín de Huántar (Pérou) | v. 900–500 av. J.-C. | Galerie souterraine du temple de Chavín de Huántar (Pérou) |
| Stèle Raimondi | anonyme : Culture chavín, Chavín de Huántar (Pérou) | v. 900–200 av. J.-C. | Musée national d'archéologie, d'anthropologie et d'histoire du Pérou, Lima |
| Monolithe Ponce | anonyme : Culture de Tiwanaku, lac Titicaca (Bolivie) | v. 500–800 | Temple de Kalasasaya, Tiwanaku (Bolivie) |

## Mayas — 250–900, Yucatán, Chiapas et Guatemala

| Sculpture | Sculpteur ou origine | Date | Lieu |
| --- | --- | --- | --- |
| Masque funéraire de Pakal | anonyme : Civilisation maya, Palenque (Chiapas, Mexique) | 683 | Musée national d'anthropologie, Mexico |
| Linteau 24 de Yaxchilan | anonyme : Civilisation maya, Yaxchilan (Chiapas, Mexique) | v. 725 | British Museum, Londres |

## Japon bouddhique — 600–1333, Nara et Kamakura (Japon)

| Sculpture | Sculpteur ou origine | Date | Lieu |
| --- | --- | --- | --- |
| Ashura du Kōfuku-ji | anonyme : Japon, époque de Nara | 734 | Pavillon des trésors nationaux du Kōfuku-ji, Nara |
| Grand Bouddha de Nara | anonyme : Japon, époque de Nara | 752 | Temple Tōdai-ji, Nara |
| Les Niō du Tōdai-ji | Unkei et Kaikei, avec Jōkaku et Tankei ★ | 1203 | Grande porte du Sud (Nandaimon), temple Tōdai-ji, Nara |
| Grand Bouddha de Kamakura | anonyme : Japon, époque de Kamakura | v. 1252 | Temple Kōtoku-in, Kamakura |

## Afrique de l'Ouest (Nok, Ife, Bénin) — 900 av. J.-C.–1897 apr. J.-C., Nigeria actuel

| Sculpture | Sculpteur ou origine | Date | Lieu |
| --- | --- | --- | --- |
| Tête nok | anonyme : Culture nok, Nigeria | v. 900 av. J.-C.–200 apr. J.-C. | Musée du quai Branly – Jacques Chirac, exposée au Louvre (pavillon des Sessions) |
| Tête d'Ife | anonyme : Royaume d'Ife (Yoruba), Nigeria | XIVe–XVe s. | British Museum, Londres |
| Masque de la reine mère Idia | anonyme : Royaume du Bénin (Edo), Nigeria | XVIe s. | British Museum, Londres |

## Afrique centrale et australe — 500–1900, Du bassin du Congo au Limpopo

| Sculpture | Sculpteur ou origine | Date | Lieu |
| --- | --- | --- | --- |
| Têtes de Lydenburg | anonyme : Âge du fer, Mpumalanga (Afrique du Sud) | v. 500 | Iziko South African Museum, Le Cap |
| Rhinocéros d'or de Mapungubwe | anonyme : Royaume de Mapungubwe, Afrique du Sud | v. 1220–1290 | Musée Mapungubwe, université de Pretoria |
| Figure de pouvoir mangaaka | anonyme : Kongo (Yombe), Afrique centrale | v. 1850–1875 | Metropolitan Museum of Art, New York |

## Rapa Nui — 1000–1700, Île de Pâques (Polynésie, Chili)

| Sculpture | Sculpteur ou origine | Date | Lieu |
| --- | --- | --- | --- |
| Hoa Hakananai'a | anonyme : Rapa Nui (île de Pâques, Chili) | v. 1000–1200 | British Museum, Londres |
| Ahu Tongariki | anonyme : Rapa Nui (île de Pâques, Chili) | v. 1250–1500 | Côte sud-est de Rapa Nui (île de Pâques) |

## Aztèques — 1325–1521, Tenochtitlan (Mexico)

| Sculpture | Sculpteur ou origine | Date | Lieu |
| --- | --- | --- | --- |
| Guerrier aigle | anonyme : Aztèques (Mexicas), Templo Mayor de Tenochtitlan | v. 1440–1469 | Musée du Templo Mayor, Mexico |
| Xochipilli | anonyme : Aztèques (Chalcas), Tlalmanalco, vallée de Mexico | v. 1450–1521 | Musée national d'anthropologie, Mexico |
| Pierre de Tizoc | anonyme : Aztèques (Mexicas), Tenochtitlan | v. 1481–1486 | Musée national d'anthropologie, Mexico |
| Coatlicue | anonyme : Aztèques (Mexicas), Tenochtitlan | v. 1487–1521 | Musée national d'anthropologie, Mexico |
| Monolithe de Tlaltecuhtli | anonyme : Aztèques (Mexicas), Templo Mayor de Tenochtitlan | v. 1500 | Musée du Templo Mayor, Mexico |
| La Pierre du Soleil | anonyme : Aztèques (Mexicas), Tenochtitlan | v. 1502–1521 | Musée national d'anthropologie, Mexico |

## Art préroman et roman — 800–1200, Europe occidentale

| Sculpture | Sculpteur ou origine | Date | Lieu |
| --- | --- | --- | --- |
| Majesté de sainte Foy | anonyme : Art préroman et roman, Rouergue (France) | IXe–Xe s. | Trésor de l'abbatiale Sainte-Foy de Conques |
| Croix de Géron | anonyme : Art ottonien, Cologne (Allemagne) | v. 965–970 | Cathédrale de Cologne |
| La Tentation d'Ève | attribué à Gislebertus | v. 1130 | Musée Rolin, Autun |
| Pièces d'échecs de Lewis | anonyme : Art roman, Scandinavie (Norvège ?) | v. 1150–1200 | British Museum, Londres, et National Museum of Scotland, Édimbourg |

## Art gothique — 1140–1500, Europe, à partir de l'Île-de-France

| Sculpture | Sculpteur ou origine | Date | Lieu |
| --- | --- | --- | --- |
| Le Cavalier de Bamberg | anonyme : Art gothique, Franconie (Allemagne) | v. 1225–1237 | Cathédrale de Bamberg |
| L'Ange au sourire | anonyme : Art gothique, Champagne (France) | v. 1240 | Cathédrale Notre-Dame de Reims (portail nord de la façade) |
| Uta de Naumbourg | Maître de Naumbourg | v. 1245–1260 | Cathédrale de Naumbourg |
| Pietà Röttgen | anonyme : Art gothique, Rhénanie (Allemagne) | v. 1300–1325 | LVR-LandesMuseum, Bonn |
| Le Puits de Moïse | Claus Sluter, avec Claus de Werve (peint par Jean Malouel) ★ | 1395–1405 | Chartreuse de Champmol, Dijon |
| Retable de Notre-Dame de Cracovie | Veit Stoss | 1477–1489 | Basilique Notre-Dame, Cracovie |

## Renaissance — 1400–1600, Italie, Florence d'abord

| Sculpture | Sculpteur | Date | Lieu |
| --- | --- | --- | --- |
| Saint Georges | Donatello ★ | v. 1415–1417 | Musée national du Bargello, Florence |
| La Porte du Paradis | Lorenzo Ghiberti ★ | 1425–1452 | Museo dell'Opera del Duomo, Florence (copie au baptistère) |
| David de bronze | Donatello ★ | v. 1440 | Musée national du Bargello, Florence |
| Le Gattamelata | Donatello ★ | 1445–1453 | Piazza del Santo, Padoue |
| Marie-Madeleine pénitente | Donatello ★ | v. 1453–1455 | Museo dell'Opera del Duomo, Florence |
| David et la tête de Goliath | Andrea del Verrocchio | v. 1466–1469 | Musée national du Bargello, Florence |
| Statue équestre du Colleone | Andrea del Verrocchio | 1480–1496 | Campo Santi Giovanni e Paolo, Venise |
| La Pietà | Michel-Ange ★ | 1498–1499 | Basilique Saint-Pierre, Vatican |
| David | Michel-Ange ★ | 1501–1504 | Galleria dell'Accademia, Florence (copie sur la place de la Seigneurie) |
| Moïse | Michel-Ange ★ | v. 1513–1515 | Église Saint-Pierre-aux-Liens, Rome |
| L'Esclave mourant | Michel-Ange ★ | 1513–1516 | Musée du Louvre, Paris |
| La Salière de François Ier | Benvenuto Cellini ★ | 1540–1543 | Kunsthistorisches Museum, Vienne |
| Persée tenant la tête de Méduse | Benvenuto Cellini ★ | 1545–1554 | Loggia dei Lanzi, Florence |
| L'Enlèvement des Sabines | Jean Bologne ★ | 1579–1583 | Loggia dei Lanzi, Florence |
| Mercure volant | Jean Bologne ★ | v. 1580 | Musée national du Bargello, Florence |

## Sculpture baroque — 1600–1760, Rome, puis toute l'Europe catholique

| Sculpture | Sculpteur | Date | Lieu |
| --- | --- | --- | --- |
| Sainte Cécile | Stefano Maderno | 1600 | Basilique Sainte-Cécile-du-Trastevere, Rome |
| L'Enlèvement de Proserpine | Le Bernin ★ | 1621–1622 | Galerie Borghèse, Rome |
| Apollon et Daphné | Le Bernin ★ | 1622–1625 | Galerie Borghèse, Rome |
| David à la fronde | Le Bernin ★ | 1623–1624 | Galerie Borghèse, Rome |
| L'Extase de sainte Thérèse | Le Bernin ★ | 1647–1652 | Chapelle Cornaro, église Santa Maria della Vittoria, Rome |
| Milon de Crotone | Pierre Puget | 1671–1682 | Musée du Louvre, Paris |
| Le Christ voilé | Giuseppe Sanmartino | 1753 | Chapelle Sansevero, Naples |

## Sculpture néoclassique — 1760–1880, Rome, Paris, Copenhague et toute l'Europe

| Sculpture | Sculpteur | Date | Lieu |
| --- | --- | --- | --- |
| Le Cavalier de bronze | Étienne Maurice Falconet ★ | 1768–1782 | Place du Sénat, Saint-Pétersbourg |
| L'Homme contrarié | Franz Xaver Messerschmidt | v. 1771–1783 | Getty Center, Los Angeles |
| George Washington | Jean-Antoine Houdon ★ | 1785–1791 | Capitole de l'État de Virginie, Richmond |
| Psyché ranimée par le baiser de l'Amour | Antonio Canova ★ | 1787–1793 | Musée du Louvre, Paris |
| Diane chasseresse | Jean-Antoine Houdon ★ | 1790 | Musée du Louvre, Paris |
| Napoléon en Mars pacificateur | Antonio Canova ★ | 1802–1806 | Apsley House, Londres |
| Jason et la Toison d'or | Bertel Thorvaldsen ★ | 1802–1803 | Musée Thorvaldsen, Copenhague |
| Pauline Borghèse en Vénus victorieuse | Antonio Canova ★ | 1805–1808 | Galerie Borghèse, Rome |
| Les Trois Grâces | Antonio Canova ★ | 1813–1816 | Musée de l'Ermitage, Saint-Pétersbourg (seconde version à Londres et Édimbourg) |
| Le Lion de Lucerne | Bertel Thorvaldsen (taillé par Lukas Ahorn) ★ | 1820–1821 | Lucerne (Suisse) |
| La Mort de Cléopâtre | Edmonia Lewis ★ | 1876 | Smithsonian American Art Museum, Washington |

## Statuaire publique — 1830–1945, Europe et Amériques

| Sculpture | Sculpteur | Date | Lieu |
| --- | --- | --- | --- |
| La Marseillaise | François Rude ★ | 1833–1836 | Arc de triomphe de l'Étoile, Paris |
| La Danse | Jean-Baptiste Carpeaux ★ | 1865–1869 | Musée d'Orsay, Paris (copie sur la façade de l'Opéra Garnier) |
| Ugolin et ses fils | Jean-Baptiste Carpeaux ★ | 1865–1867 | Metropolitan Museum of Art, New York |
| La Liberté éclairant le monde | Auguste Bartholdi (structure de Gustave Eiffel, socle de Richard Morris Hunt) ★ | 1876–1886 | Liberty Island, New York |
| La Petite Sirène | Edvard Eriksen | 1913 | Langelinie, Copenhague |
| Abraham Lincoln | Daniel Chester French | 1915–1920 | Lincoln Memorial, Washington |
| Christ Rédempteur | Paul Landowski (d'après un dessin de Carlos Oswald) | 1922–1931 | Mont Corcovado, Rio de Janeiro |
| L'Ouvrier et la Kolkhozienne | Vera Moukhina ★ | 1937 | Parc VDNKh, Moscou |

## Rodin et le tournant moderne — 1875–1918, Paris

| Sculpture | Sculpteur | Date | Lieu |
| --- | --- | --- | --- |
| La Petite Danseuse de quatorze ans | Edgar Degas | 1878–1881 | Cire à la National Gallery of Art, Washington ; bronzes posthumes au musée d'Orsay et ailleurs |
| Le Penseur | Auguste Rodin ★ | 1880–1882 | Fontes au musée Rodin (Paris), à la National Gallery of Art (Washington) et ailleurs |
| La Porte de l'Enfer | Auguste Rodin ★ | 1880–1917 | Musée Rodin, Paris (plâtre au musée d'Orsay) |
| Le Baiser | Auguste Rodin ★ | 1882–1898 | Musée Rodin, Paris |
| Les Bourgeois de Calais | Auguste Rodin ★ | 1884–1889 | Calais (et d'autres fontes, dont Londres et Paris) |
| La Valse | Camille Claudel ★ | 1889–1905 | Musée Rodin, Paris |
| L'Âge mûr | Camille Claudel ★ | 1899 | Musée d'Orsay, Paris |

## Avant-gardes et modernité — 1905–1975, Paris, puis Londres et New York

| Sculpture | Sculpteur | Date | Lieu |
| --- | --- | --- | --- |
| Formes uniques de la continuité dans l'espace | Umberto Boccioni | 1913 | Fontes posthumes, dont le MoMA et le Met (New York) et le Museo del Novecento (Milan) |
| Fontaine | Marcel Duchamp | 1917 | Original perdu ; répliques de 1964 au Centre Pompidou, à la Tate et ailleurs |
| L'Oiseau dans l'espace | Constantin Brâncuși ★ | 1923–1940 | Une série de versions en marbre et en bronze, dont le Philadelphia Museum of Art, le Met et le MoMA (New York) |
| La Colonne sans fin | Constantin Brâncuși ★ | 1937–1938 | Târgu Jiu (Roumanie) |
| Tête de taureau | Pablo Picasso | 1942 | Musée national Picasso-Paris |
| L'Homme au doigt | Alberto Giacometti ★ | 1947 | Fontes à la Tate (Londres) et au MoMA (New York), entre autres |
| Le Roi et la Reine | Henry Moore ★ | 1952–1953 | Fontes au Hirshhorn Museum (Washington), à la Tate (Londres) et au Middelheim (Anvers), entre autres |
| Figure ailée | Barbara Hepworth ★ | 1961–1963 | Façade du grand magasin John Lewis, Oxford Street, Londres |
| Forme unique | Barbara Hepworth ★ | 1961–1962 | Battersea Park, Londres (autre exemplaire au siège de l'ONU, New York) |
| Knife Edge Two Piece | Henry Moore ★ | 1962–1965 | Abingdon Street Gardens, en face du palais de Westminster, Londres |
| Le Picasso de Chicago | Pablo Picasso | 1967 | Daley Plaza, Chicago |
| Flamingo | Alexander Calder ★ | 1973–1974 | Federal Plaza, Chicago |

## Sculpture contemporaine — 1960–2026, Le monde entier

| Sculpture | Sculpteur | Date | Lieu |
| --- | --- | --- | --- |
| Le Corbeau et les premiers hommes | Bill Reid | 1978–1980 | Musée d'anthropologie de l'université de la Colombie-Britannique, Vancouver |
| La Fontaine Stravinsky | Jean Tinguely et Niki de Saint Phalle ★ | 1983 | Place Igor-Stravinsky, à côté du Centre Pompidou, Paris |
| Puppy | Jeff Koons ★ | 1992 | Musée Guggenheim de Bilbao |
| L'Ange du Nord | Antony Gormley ★ | 1998 | Gateshead (Angleterre) |
| Maman | Louise Bourgeois ★ | 1999 | Fontes au musée Guggenheim de Bilbao, au Musée des beaux-arts du Canada (Ottawa) et ailleurs |
| Cloud Gate | Anish Kapoor | 2004–2006 | Millennium Park, Chicago |

## Sculpteurs

| Sculpteur | Courant | Pays |
| --- | --- | --- |
| Thoutmôsis | Égypte ancienne | — |
| Myron | Grèce archaïque et classique | — |
| Phidias | Grèce archaïque et classique | Grèce antique (Athènes) |
| Polyclète | Grèce archaïque et classique | — |
| Praxitèle | Grèce archaïque et classique | Grèce antique (Athènes) |
| Lysippe | Grèce archaïque et classique | Grèce antique (Sicyone) |
| Unkei | Japon bouddhique | Japon |
| Claus Sluter | Art gothique | Duché de Bourgogne (né à Haarlem) |
| Lorenzo Ghiberti | Renaissance | Italie (Florence) |
| Donatello | Renaissance | Italie (Florence) |
| Michel-Ange | Renaissance | déjà appris en Peinture |
| Benvenuto Cellini | Renaissance | Italie (Florence) |
| Jean Bologne | Renaissance | Italie (né à Douai, en Flandre) |
| Le Bernin | Sculpture baroque | Italie (né à Naples, actif à Rome) |
| Étienne Maurice Falconet | Sculpture néoclassique | France |
| Jean-Antoine Houdon | Sculpture néoclassique | France |
| Antonio Canova | Sculpture néoclassique | Italie (Venise, puis Rome) |
| Bertel Thorvaldsen | Sculpture néoclassique | Danemark (actif à Rome) |
| Edmonia Lewis | Sculpture néoclassique | États-Unis (installée à Rome) |
| François Rude | Statuaire publique | France |
| Jean-Baptiste Carpeaux | Statuaire publique | France |
| Auguste Bartholdi | Statuaire publique | France (né à Colmar) |
| Vera Moukhina | Statuaire publique | URSS |
| Auguste Rodin | Rodin et le tournant moderne | France |
| Camille Claudel | Rodin et le tournant moderne | France |
| Constantin Brâncuși | Avant-gardes et modernité | Roumanie (installé à Paris) |
| Jean Arp | Avant-gardes et modernité | France et Suisse (né à Strasbourg) |
| Henry Moore | Avant-gardes et modernité | Royaume-Uni |
| Alexander Calder | Avant-gardes et modernité | États-Unis |
| Alberto Giacometti | Avant-gardes et modernité | Suisse (installé à Paris) |
| Barbara Hepworth | Avant-gardes et modernité | Royaume-Uni |
| Louise Bourgeois | Sculpture contemporaine | États-Unis (née à Paris) |
| Niki de Saint Phalle | Sculpture contemporaine | France |
| Antony Gormley | Sculpture contemporaine | Royaume-Uni |
| Jeff Koons | Sculpture contemporaine | États-Unis |

## Jalons

| Année | Lieu | Événement |
| --- | --- | --- |
| 1504 | Florence | Le David de Michel-Ange est dressé devant le Palazzo Vecchio |
| 1790 | Mexico | On déterre la Coatlicue et la Pierre du Soleil sur la grand-place |
| 1797 | Tolentino | Un traité livre à Bonaparte les antiques du Vatican |
| 1816 | Londres | Le Parlement achète les marbres du Parthénon rapportés par lord Elgin |
| 1820 | Cyclades (Grèce) | Un paysan découvre la Vénus de Milo |
| 1863 | Nord de l'Égée (Grèce) | Le consul Champoiseau découvre une Victoire ailée en morceaux |
| 1877 | Paris | L'Âge d'airain de Rodin, accusé d'être moulé sur le modèle |
| 1886 | New York | Inauguration de la statue de la Liberté |
| 1897 | Benin City | Une expédition britannique pille le palais de l'oba |
| 1898 | Paris | La Société des gens de lettres refuse le Balzac de Rodin |
| 1912 | Amarna | L'équipe de Ludwig Borchardt découvre le buste de Néfertiti |
| 1917 | New York | Un urinoir signé « R. Mutt » est refusé à l'exposition des Indépendants |
| 1928 | New York | Brâncuși gagne son procès contre les douanes américaines |
| 1972 | Rome (Vatican) | Un déséquilibré frappe la Pietà de Michel-Ange à coups de marteau |
| 1974 | Lintong (Xi'an) | Des paysans qui creusent un puits trouvent l'armée de terre cuite |
