# Leçons tirées des bilans

Ce fichier garde la trace de ce que chaque bilan a appris et de ce qui a été changé en
conséquence. Les sections « Bilan automatique » en fin de fichier sont ajoutées (ou remplacées)
par `ucl_bilan.py --date AAAA-MM-JJ` ; les leçons rédigées à la main restent au-dessus.

Rappel : 9 matchs par soir, c'est un échantillon minuscule. Une leçon n'est retenue que si elle
est confirmée par le backtest sur plusieurs journées, pas sur une anecdote.

---

## 25 novembre 2026 (5e journée, 2e soir)

Sources : `pronostics/pronos_2026-11-25.json` (pronostics publiés : mélange 70 % cotes / 30 %
stats, vérifiés avec les compositions officielles) contre `resultats/ucl_2026-11-25.json`.
Bilan détaillé : `bilans/bilan_2026-11-25.md`.

### Leçon A — Quand il y a des cotes, n'utiliser que les cotes

**Constat.**

| 25/11 (9 matchs) | 1N2 justes | Brier 1N2 |
|---|:-:|:-:|
| Publié (mélange 70/30) | 5/9 | 0,580 |
| Marché seul (cotes DraftKings, marge retirée) | 5/9 | **0,518** |
| Modèle statistique seul | 4/9 | 0,796 |

Le backtest (données strictement antérieures à chaque date, cotes ESPN relues après match) va
dans le même sens sur les 4 soirées disponibles :

| 36 matchs (03/11, 04/11, 24/11, 25/11) | 1N2 justes | Brier 1N2 |
|---|:-:|:-:|
| Modèle statistique seul | 20/36 | 0,607 |
| Mélange 70/30 (ancien défaut) | 26/36 | 0,479 |
| **Cotes seules (nouveau défaut)** | **27/36** | **0,442** |

Le marché est meilleur à chaque soirée prise séparément (Brier 0,403 / 0,391 / 0,457 / 0,518
contre 0,453 / 0,402 / 0,481 / 0,579 pour le mélange). Avec la règle d'origine du backtest
(données antérieures au 03/11 pour les deux soirs) : 0,397 contre 0,429.

**Changement.** `ucl_predict.py` utilise désormais par défaut les **cotes seules** (1N2 +
plus/moins → buts attendus implicites) dès qu'ESPN publie des cotes ; le modèle statistique ne
sert que quand il n'y en a pas. L'ancien mélange reste disponible avec `--melange`, le modèle
seul avec `--sans-cotes`. Le JSON garde les trois variantes (`proba_1n2_variantes`) et indique
la source utilisée (`source_probas`) pour que les bilans suivants puissent continuer à les
comparer.

### Leçon B — Le modèle statistique gonfle le nombre de buts

**Constat (25/11).** 33,1 buts prévus (publié) pour 25 marqués ; « les deux équipes marquent »
prévu en moyenne à 64 % (≈ 6/9), arrivé 4/9 ; +2,5 buts prévu 70 %, arrivé 5/9.

**Vérification (backtest, mêmes 36 matchs).**

| | Buts prévus | Buts réels | +2,5 prévu / réel | BTTS prévu / réel |
|---|:-:|:-:|:-:|:-:|
| Modèle statistique seul | 145,1 | 117 | 75 % / 61 % | 71 % / 50 % |
| Mélange 70/30 | 131,9 | 117 | 70 % / 61 % | 65 % / 50 % |
| Cotes seules | 128,5 | 117 | 68 % / 61 % | 62 % / 50 % |

Par soirée (cotes seules / mélange / réel) : 03/11 32,3 / 33,4 / 26 ; 04/11 30,9 / 31,7 / 44 ;
24/11 33,2 / 33,8 / 22 ; 25/11 32,1 / 33,0 / 25.

**Conclusion honnête.** Passer aux cotes seules réduit bien les buts prévus (−3,4 sur 36 matchs,
−0,9 sur le 25/11) et améliore légèrement le Brier BTTS (0,285 contre 0,293), mais **l'écart
reste** : le marché lui-même a prévu ~10 % de buts de trop sur ces 4 soirées (et 30 % de trop peu
le 04/11). Le 25/11 était une soirée pauvre en buts, pas seulement une erreur de modèle. Aucun
coefficient correcteur n'a été ajouté (4 soirées ne suffisent pas) ; les colonnes
`buts_att_*` de `historique/historique.csv` permettront de le revoir.

### Leçon C — Buteurs : élargir les données, penaltys, titulaires

**Constat.** Les 10 buteurs les plus probables (≈ 35 % en moyenne) ont donné 3 buteurs (Suárez
x2, Álvarez, Adeyemi) : calibration à peu près correcte. Mais beaucoup de buteurs réels n'étaient
même pas candidats : Isak x2, Gordon x2, Wirtz, Sørloth, Muriqi, Ueda… des joueurs à 0-1 but en
C1 (≈ 4 matchs de C1 seulement). 5 buts sur penalty (Suárez, Bruno Fernandes, Dembélé, Sucic,
Malen ; Suárez en a aussi manqué un) sur 24 buts hors csc (25 au total dont 1 csc). Lautaro et
Malen sont entrés en jeu et ont marqué.

**Changements.**

1. **Toutes compétitions.** Les buteurs sont calculés sur tous les matchs officiels de la saison
   (championnat, coupes nationales, supercoupes, C1, qualifications ; amicaux exclus) : ESPN
   `site.api.espn.com/apis/site/v2/sports/soccer/all/teams/<id>/schedule?season=2026` puis
   `…/soccer/<ligue>/summary?event=<id>` (keyEvents + compositions), mis en cache dans `cache/`.
   Ces données sont datées : le backtest n'utilise que les matchs antérieurs à chaque date.
   (Les points d'accès « athlete » `site.web.api.espn.com/…/athletes/<id>/stats|overview` sont
   bloqués depuis cet environnement ; `site.api.espn.com/apis/common/v3/…/athletes/<id>/overview`
   répond mais donne des totaux à date du jour, donc inutilisables en backtest.) Limites : pas de
   championnat pour Slavia Prague, Shakhtar et Sabah (seulement C1/qualifs) ; certains matchs de
   coupe n'ont pas de composition (ignorés pour les parts de buts).
2. **Tireur de penalty.** Tout joueur qui a tiré (marqué ou manqué) un penalty pour l'équipe cette
   saison est signalé « tireur de penalty » et reçoit un bonus modeste : + 0,25 x (penaltys obtenus
   par l'équipe par match) x (sa part des penaltys de l'équipe), ajouté à son taux de buts. Effet
   mesuré au backtest : quasi nul sur le Brier (0,0734 sans bonus, 0,0732 avec), mais 11 des 12
   penaltys tirés lors des 4 soirées l'ont été par un joueur signalé (6/6 le 25/11).
3. **Titulaires seulement** une fois la composition publiée (`ucl_verif.py`) : les remplaçants
   passent dans une ligne « Sur le banc » avec la probabilité x0,35. Avant la compo, la probabilité
   est pondérée par les titularisations des 5 derniers matchs.
4. **Facteur banc : inchangé (0,35).** Deux remplaçants buteurs (Lautaro, Malen) sont deux
   anecdotes, pas une preuve. Le backtest donne d'ailleurs : 253 candidats sur le banc, 11,7 buteurs
   attendus avec x0,35, **11 réels** — aucun motif de changer. (Côté titulaires : 61,5 attendus,
   73 réels, soit une légère sous-estimation à surveiller.) `historique/buteurs.csv` garde les
   lignes « banc » pour recalibrer plus tard sur un vrai échantillon.

**Résultat au backtest** (36 matchs, 2 buteurs listés par équipe, compo officielle appliquée) :

| | Listés ayant marqué | Attendu | Buts marqués par un listé | Brier (tous les joueurs entrés en jeu) | Log-loss |
|---|:-:|:-:|:-:|:-:|:-:|
| Ancien (C1 seule, remplaçants gardés x0,35) | 27/139 | 30,6 | 34/113 | 0,0791 | 0,323 |
| Nouveau (toutes compétitions, penalty, titulaires) | 32/141 | 34,8 | 42/113 | **0,0732** | **0,267** |

Le 25/11 seul : 7/35 dans les deux cas, buts couverts 9 → 10 sur 24. Le nouveau calcul aurait
listé Isak (~39 %, 2 buts), Muriqi, Ueda, Upamecano, Gabriel Jesus, Suárez et Bruno Fernandes ;
il aurait raté Adeyemi et Álvarez (peu de buts cette saison toutes compétitions) et, par
construction, Lautaro et Malen (sur le banc). Le gain est réel mais modeste : marquer reste
très aléatoire.

### Ce qui a marché : le vérificateur

Les 14 joueurs retirés (Yamal, Kane, Doué, Davies, Cunha, Mendoza, Lookman, etc.) n'ont pas joué :
14/14 confirmés par les feuilles de match. Rien à changer.

### Tickets (rappel, non stockés dans les fichiers)

Le ticket « double chance » prudent (Barça, Atlético, PSG ou nul, Inter ou nul) est passé ; le
ticket 4 favoris (PSG nul), le ticket factuel 9 matchs (5/9) et le ticket « value » du modèle ont
perdu. Une soirée ne dit rien de la valeur d'une méthode de ticket.

---

## 26 novembre 2026 — Ticket combiné et coupes d'Europe

### Leçon D — Coupe d'Europe : attendre la compo officielle avant de miser sur un favori

| Favori | Titulaires habituels alignés* | Cote (veille → coup d'envoi) | Résultat |
|---|---|---|---|
| Getafe (à Iberia 1999) | 3/11 | 1,47 → 1,56 | ❌ 1-0 |
| Copenhague (à Inter d'Escaldes) | 3/11 | 1,24 → 1,33 | ❌ 2-0, aucun tir de tout le match |
| Atalanta (à Borac) | 6/11 | 1,45 → 1,43 | ✅ 2-3 (mené 2-0 à la pause, Borac fini à 9) |
| Midtjylland (à Pafos) | 6/11 | pas de cote | ✅ 0-2 |
| Marseille (c. Levski) | 7/11 | 1,48 → 1,39 | ✅ 1-0 |
| Monaco (à Hearts) | 8/11 | 1,67 → 1,54 | ✅ 2-3 |

\* titulaires du dernier match de championnat présents dans le onze (`ticket_analyse.py`).

- Les deux favoris qui ont le plus tourné (3/11) ont perdu. Le marché n'a que légèrement
  corrigé leurs cotes : il ne suffit pas de suivre la cote, il faut voir la compo.
- La recherche web de la veille (agent « garde-fou actu ») annonçait déjà ces rotations.
- 6 matchs ne prouvent rien statistiquement : à confirmer dans les prochains bilans
  (noter à chaque fois titulaires habituels vs résultat).
- Changements faits :
  - `ticket_generer.py` : `--min-titulaires 6` par défaut — compo publiée et favori sous
    6 titulaires habituels → sélection écartée ; coupe d'Europe sans compo → avertissement
    « ne valider qu'après la compo » ;
  - `ticket_analyse.py` : même avertissement avant la compo, et le bilan liste les favoris
    à forte rotation (≤ 5/11).

### Ticket du 25/11 (7 sélections, cote 27,49)
- 4 sélections gagnées (Inter, West Brom, Midtjylland, Atalanta), 2 perdues (Getafe,
  Copenhague) → ticket perdu avant même Lincoln–Wolves.
- Probabilité au départ ≈ 2,6 % ; les deux sélections perdues étaient les deux plus
  fortes rotations de la soirée.

## 27 novembre 2026 — Passage aux sports américains

### Leçon E — Hockey : le « 1X2 » n'est pas le vainqueur ; ESPN retire les cotes au coup d'envoi

**Constat (données réelles).**

- Dans la nuit du 25 au 26/11, 2 des 14 matchs NHL étaient à égalité après 60 minutes
  (Islanders-Blues 2-2, Blue Jackets-Devils 2-2), décidés aux tirs au but. « Vainqueur
  Islanders » (moneyline, prolongation incluse) a gagné, « 1X2. V1 Islanders » (60 minutes, le
  sens du 1X2 chez les bookmakers européens) a perdu. Même cote affichée, paris différents :
  sur un match NHL équilibré, le nul après 60 minutes vaut ~23 %.
- Pour les sports US, le tableau ESPN (`scoreboard`) **retire les cotes dès le coup d'envoi** ; le
  résumé (`summary` → `pickcenter`) garde les cotes de clôture et ajoute des cotes en direct.
- Les cotes d'ouverture ne sont pas toujours fiables : NFL ouverte des semaines avant (total
  Patriots-Chargers 45,5 → 35,5), et handicap d'ouverture de signe inversé sur Knicks-Heat et
  Spurs-Lakers (Knicks favoris à -198 au moneyline mais +5,5 au handicap).

**Changements.**

- Un « 1X2 », un nul ou une double chance sur un sport US devient un pari « temps
  réglementaire » (`1 TR`, `N TR`…), réglé sur le score après 60 minutes (somme des périodes
  réglementaires). Sa probabilité est **estimée** (moneyline + total du marché, Poisson recalé
  sur ~23 % de nuls en NHL) et l'analyse l'écrit en toutes lettres : ce n'est pas une cote de
  marché.
- Matchs en cours ou terminés : cotes de clôture lues dans le `pickcenter` du résumé si la photo
  d'avant-match manque.
- Handicap d'ouverture ignoré quand son signe contredit le moneyline d'ouverture ; pour la NFL,
  le mouvement du marché rappelle que l'ouverture est ancienne.

## 28 novembre 2026 — Première nuit NBA (tickets du 27/11)

Résultats : ticket prudent ✅ (cote 2,31 : plus de 219,5 points Grizzlies–Wolves, victoire de Denver),
ticket intermédiaire ❌ (1/4), ticket « même niveau » ❌ (3/7).

### Leçon F — NBA : « incertain » (Day-To-Day) n'est pas « absent »
| Équipe écartée par le garde-fou strict | Joueur incertain | Résultat de l'équipe |
|---|---|---|
| Knicks | Towns (a joué) | ❌ perdu 105-108 |
| Heat | Giannis (a joué) | ✅ gagné 108-105 |
| 76ers | Embiid | ✅ gagné 111-87 |
| Mavericks | Kyrie Irving | ✅ gagné 113-109 |
| Spurs | De'Aaron Fox | ✅ gagné 99-96 |

- 4 équipes écartées sur 5 ont gagné : exclure d'office une équipe dont une star est « Day-To-Day » était
  trop prudent. Le marché intègre déjà la probabilité qu'elle joue.
- À faire : en NBA, attendre le statut officiel (~30 min avant le match) et n'écarter que si la star est
  déclarée **absente** après la publication de la cote. (Le garde-fou « coupe d'Europe / rotation » du
  football reste valable : ce n'est pas le même mécanisme.)

### Leçon G — Le mouvement de la ligne de points est un signal
- Les deux paris « plus de points » dont la ligne avait baissé avant le match ont perdu :
  76ers–Pacers (234,5 → 228,5 ; total réel 198) et Mavericks–Suns (227,5 → 225,5 ; total 222).
- Le « plus de 219,5 » de Grizzlies–Wolves (ligne 223,5 → 220,5) est passé de justesse (223).
- Règle : ne pas garder un pari « plus/moins » dont la ligne a bougé de 2 points ou plus contre lui ;
  le recalculer sur la nouvelle ligne.
- Une seule nuit : à confirmer.

### Rappel variance
- Boston, favori à 76 %, a perdu 86-87 à domicile contre Atlanta : même un favori à 3 contre 1 perd 1 fois sur 4.
- Le ticket à 2 sélections (39 %) est passé ; ceux à 4 et 7 sélections non, conformément aux probabilités.

## 28 novembre 2026 — Lincoln 0-0 Wolves

- Ticket du 25/11 : bilan final 4 sélections gagnées sur 7 (Inter, West Brom, Midtjylland, Atalanta) ;
  perdues : Getafe et Copenhague (fortes rotations, leçon D) puis Wolves (0-0 à Lincoln).
- Ticket « 60 % » (14 sélections, cote 295) : perdu dès la 1re sélection, Wolves (64 %, nul 0-0).
- Signal à retenir : l'agent « red flags » avait classé ce match en alerte MINEURE pour « effet intérim »
  (Lincoln venait de limoger ses entraîneurs, 5 défaites de suite). Une équipe en crise avec un entraîneur
  par intérim peut réagir le match suivant. Un seul cas : à suivre (noter à chaque fois « nouvel
  entraîneur / intérim » et le résultat).
- Rappel : une sélection à 64 % échoue 1 fois sur 3 ; un ticket de 14 sélections à ~63 % ne passe
  qu'environ 1 fois sur 390, et la plupart du temps il tombe dès les premières sélections.

## 28 novembre 2026 (soir) — Samedi : favoris et marchés combinés

- Sélections « à plus de 60 % » jouées samedi après-midi : 2 sur 5 passées (Leeds 3-0, Leicester 1-0) ;
  perdues : Wolves (0-0), Birmingham (2-4), Stockport (1-2). Attendu ≈ 3,2 sur 5 : mauvais jour pour les
  favoris, mais dans la variance normale (5 matchs).
- Tickets A/B de l'utilisateur : les 6 « pas de nul + les deux équipes marquent » → 2 passés (Málaga 3-4,
  Paderborn 8-1) pour ≈ 2,3 attendus selon notre estimation : l'estimation (Poisson calé sur les cotes)
  est cohérente ; le problème de ce marché reste la marge du bookmaker (6 à 13 %), pas la prévision.
- Betis (61 %, 2UP) a perdu 0-1 contre Rayo ; Hertha (69 %) a gagné 4-0.
- Ticket B optimisé (mêmes matchs, marchés les moins chers) : 3/8, perdu.
- Bilan de la semaine : les tickets prudents (cote 1,5 à 2,5 : jeudi « 2 favoris + 2 doubles chances »,
  NBA prudent) ont gagné ; tous les tickets à grosse cote (27, 95, 295, 352) ont perdu, comme le
  prévoyaient leurs probabilités (1 sur 35 à 1 sur 700).

## 28 novembre 2026 (nuit) — Ticket de 10 sélections (cote 7,9) perdu

- Perdu à cause de **Real Madrid 1-2 Alavés** (sélection « 1X + plus de 2,5 buts », ~72 %) et de
  **Lommel 0-1 Zulte** (« plus de 1,5 buts », ~78 %, la sélection la plus mal payée du ticket).
- Real : 74 % de possession, 24 tirs (7 cadrés), 41 centres (8 réussis), 13 corners, 6 arrêts du gardien
  adverse ; Alavés en 5-3-2 très bas, but en contre à la 22e, puis à bout portant à la 61e. Rappel : même un
  favori à 88 % perd 1 fois sur 8 ; un bloc bas qui marque en premier change tout le match.
- Les 7 autres sélections sont passées (Inter 4-0 malgré la rotation : le marché avait vu juste à 80 %).
- Chiffres de la soirée : ticket à ~15 % de chances, perdu comme dans 85 % des cas.
- Nouvel outil : `analyse_match.py` reconstitue un match (systèmes, style, carte des tirs, temps forts,
  buts, joueurs clés) à partir des données ESPN — pas de vidéo ni de suivi des joueurs.

## 29 novembre 2026 — Ticket « parfait » (argent fictif) et bilan global

- Ticket de 8 sélections choisies match par match (marché + recherche web + leçons), cote ≈ 8,
  ≈ 1 chance sur 10 : **7 sur 8 passées, perdu sur Union – Gand « moins de 3,5 buts » (3-1)**.
  Fenerbahçe 3-0, Arsenal 2-2, Roma 4-0, Celta 1-2, Gil Vicente 4-1, Como 3-0, Porto 2-0.
- La sélection perdue est celle dont j'avais **remonté** la chance avec la recherche (« plutôt 75 % »
  au lieu des 69 % du marché, deux meilleures défenses, trois nuls de suite entre elles). L'autre pari
  remonté de la même façon (Celta « moins de 3,5 ») est passé de justesse (3 buts).
- Les matchs **écartés** par la recherche ont donné raison à l'écart : Standard 3-1 Bruges, Dortmund 1-2,
  Real Sociedad 2-4, Arezzo (nouvel entraîneur) 1-0 Pisa, Lyon 1-3. NEC – Twente « les deux marquent »
  (confiance haute, laissé en option) : 0-1.
- Les paris conseillés par les trois agents de recherche : 12 passés sur 23 (≈ 15 attendus au marché) ;
  « confiance haute » 4 sur 5, « moyenne » 6 sur 15.
- Ce que la méthode aurait joué sur ce ticket : Roma + Gil Vicente ou nul + Fenerbahçe, cote ≈ 1,80,
  ≈ 41 % de chances prudentes → gagné.

### Leçon H — La recherche élimine, elle ne remonte jamais une chance (R10)

La seule sélection perdue du ticket est celle dont la chance avait été remontée par la recherche ;
les matchs écartés par la recherche ont tous mal tourné pour le pari qu'on aurait fait. Désormais, la
recherche web sert uniquement à trouver des drapeaux rouges (à noter dans le champ `drapeaux` de la
sélection) ; la chance reste celle du marché.

### Bilan global (`bilan_global.py`, 139 sélections et 39 tickets du 25 au 29/11)

- Chances annoncées trop optimistes : 51 % de sélections gagnées pour 60 % annoncés (écart d'environ
  2 écarts-types : un peu de malchance, mais on ne peut pas l'ignorer) → décote de 5 points (R2).
- Taille des tickets : 1 sélection 7 gagnés sur 10 ; 2–3 sélections 1 sur 7 ; 4–6 sélections 1 sur 9 ;
  7 et plus 0 sur 13. Mise fixe sur chaque ticket : −67 % ; chaque sélection jouée seule : −21 %.
- Ce qui a tenu : double chance (12/16 pour 75 % annoncés), vainqueur en sport US (19/29 pour 64 %),
  « moins de … buts » (6/10 pour 60 %). Ce qui a coûté : « plus de … buts » (3/8 pour 72 %), match nul
  (0/6), combinés (2/8), victoire de favoris qui font tourner (2/7), cotes en hausse avant le match (1/5).
- Nouvel entraîneur / intérim chez l'adversaire : 3 équipes sur 5 n'ont pas perdu (Lincoln, Zulte,
  Arezzo) → drapeau rouge (R5).
- Les règles sont écrites dans `REGLES.md` et appliquées par `methode.py`. Appliquées après coup sur
  ces 5 jours : 9 tickets gagnés sur 13, −7 % au lieu de −67 %. **Calcul fait sur les mêmes données que
  les règles : à confirmer sur les prochains jours** (relancer `bilan_global.py`).

## Bilans automatiques

<!-- bilan-auto:2026-11-25 -->
### Bilan automatique du 25/11/2026 (`ucl_bilan.py`)

- 1N2 : publié 5/9 (Brier 0.580), marché seul 5/9 (Brier 0.518), stats seules 4/9 (Brier 0.796).
- Buts : 33.1 prévus (marché 32.3) pour 25 marqués ; +2,5 prévu 70 % / réel 5/9 ; BTTS prévu 64 % / réel 4/9.
- Buteurs : 7/36 listés ont marqué (attendu 7.1) ; 9/24 buts (hors csc) par un joueur listé.
- Vérificateur : 14/14 absents retirés n'ont effectivement pas joué.
- ⚠️ Le marché seul a fait mieux que les probabilités publiées (Brier).
- ⚠️ Nombre de buts surestimé de plus de 25 %.

Détail : `bilans/bilan_2026-11-25.md`.
<!-- /bilan-auto:2026-11-25 -->
