# Bilan global — tout ce qui a été joué ou conseillé

Généré par `bilan_global.py` à partir de 56 tickets du dossier `tickets/` (140 sélections différentes : 139 réglées, 1 pas encore jouées, 0 remboursées, annulées ou introuvables).
Probabilité « attendue » = cote du marché (DraftKings via ESPN) au moment du pari, marge retirée ; pour les marchés que DraftKings ne publie pas (double chance hors 1N2, les deux marquent, totaux sur une autre ligne), loi de Poisson calée sur ces cotes.

## 1. Les probabilités annoncées étaient-elles justes ?

- **139 sélections réglées : 71 gagnées (51 %) pour 82.7 attendues (60 %).** Score de Brier 0.221 (0 = parfait ; 0,25 = pile ou face).
- Cotes du marché directement publiées : 45/93 gagnées (48 %) pour 60 % attendu.

| Probabilité annoncée | Sélections | Gagnées | Attendu (marché) | Écart |
|---|:-:|:-:|:-:|:-:|
| moins de 40 % | 18 | 5 (28 %) | 5.8 (32 %) | -0.8 |
| 40–50 % | 21 | 5 (24 %) | 9.3 (44 %) | -4.3 |
| 50–60 % | 26 | 11 (42 %) | 14.5 (56 %) | -3.5 |
| 60–70 % | 32 | 19 (59 %) | 20.7 (65 %) | -1.7 |
| 70–80 % | 32 | 23 (72 %) | 24.3 (76 %) | -1.3 |
| 80–90 % | 10 | 8 (80 %) | 8.3 (83 %) | -0.3 |

## 2. Par type de pari

| Type de pari | Sélections | Gagnées | Attendu (marché) | Écart |
|---|:-:|:-:|:-:|:-:|
| Victoire sèche | 54 | 28 (52 %) | 31.3 (58 %) | -3.3 |
| Vainqueur (sport US) | 29 | 19 (66 %) | 18.5 (64 %) | +0.5 |
| Double chance | 16 | 12 (75 %) | 11.9 (75 %) | +0.1 |
| Moins de … buts | 10 | 6 (60 %) | 6.0 (60 %) | -0.0 |
| Plus de … buts | 8 | 3 (38 %) | 5.8 (72 %) | -2.8 |
| Total de points (sport US) | 6 | 1 (17 %) | 3.1 (52 %) | -2.1 |
| Match nul | 6 | 0 (0 %) | 1.6 (27 %) | -1.6 |
| Combiné résultat + les deux marquent | 6 | 2 (33 %) | 2.3 (39 %) | -0.3 |
| Handicap (sport US) | 2 | 0 (0 %) | 0.9 (45 %) | -0.9 |
| Victoire « 2 buts d'avance » | 1 | 0 (0 %) | 0.6 (63 %) | -0.6 |
| Combiné résultat + buts | 1 | 0 (0 %) | 0.7 (70 %) | -0.7 |

- Prix payé : en moyenne, la cote jouée rapporte **-3.4 %** par rapport au juste prix (93 sélections avec cote de marché) : c'est la marge du bookmaker.

| Sport | Sélections | Gagnées | Attendu (marché) | Écart |
|---|:-:|:-:|:-:|:-:|
| Football | 102 | 51 (50 %) | 60.3 (59 %) | -9.3 |
| Sports US | 37 | 20 (54 %) | 22.5 (61 %) | -2.5 |

| Football : niveau de la compétition | Sélections | Gagnées | Attendu (marché) | Écart |
|---|:-:|:-:|:-:|:-:|
| 5 grands championnats (D1) | 44 | 21 (48 %) | 25.5 (58 %) | -4.5 |
| Autres championnats (D2, D3, petits pays, MLS…) | 38 | 19 (50 %) | 22.2 (58 %) | -3.2 |
| Coupes d'Europe | 20 | 11 (55 %) | 12.5 (63 %) | -1.5 |

| Qui a choisi la sélection | Sélections | Gagnées | Attendu (marché) | Écart |
|---|:-:|:-:|:-:|:-:|
| Proposée par le robot | 111 | 58 (52 %) | 65.6 (59 %) | -7.6 |
| Ticket de l'utilisateur | 28 | 13 (46 %) | 17.1 (61 %) | -4.1 |

| Jour du match | Sélections | Gagnées | Attendu (marché) | Écart |
|---|:-:|:-:|:-:|:-:|
| 2026-11-25 | 13 | 7 (54 %) | 8.1 (62 %) | -1.1 |
| 2026-11-26 | 8 | 5 (62 %) | 5.0 (62 %) | +0.0 |
| 2026-11-27 | 13 | 5 (38 %) | 7.4 (57 %) | -2.4 |
| 2026-11-28 | 71 | 38 (54 %) | 42.1 (59 %) | -4.1 |
| 2026-11-29 | 34 | 16 (47 %) | 20.2 (59 %) | -4.2 |

## 3. Les signaux d'avant-match ont-ils compté ?

| Composition du favori joué | Sélections | Gagnées | Attendu (marché) | Écart |
|---|:-:|:-:|:-:|:-:|
| équipe type (≥ 8/11) | 36 | 20 (56 %) | 20.5 (57 %) | -0.5 |
| rotation partielle (6–7/11) | 10 | 6 (60 %) | 6.0 (60 %) | +0.0 |
| favori à forte rotation (≤ 5/11 titulaires habituels) | 7 | 2 (29 %) | 4.4 (63 %) | -2.4 |

  - Viktoria Plzen 4-0 Benfica : Victoire Benfica (3/11, 63 %) → ❌
  - Paris Saint-Germain 2-0 Lorient : Victoire Paris Saint-Germain (5/11, 78 %) → ✅
  - Derby County 0-0 Watford : Victoire Derby County (5/11, 42 %) → ❌
  - Queens Park Rangers 1-1 Sheffield United : Victoire Queens Park Rangers (5/11, 46 %) → ❌
  - Iberia 1999 1-0 Getafe : Victoire Getafe (3/11, 63 %) → ❌
  - Inter D'Escaldes 2-0 F.C. København : Victoire F.C. København (3/11, 74 %) → ❌
  - Internazionale 4-0 Genoa : Victoire Internazionale (4/11, 76 %) → ✅

| Mouvement de la cote avant le match (football) | Sélections | Gagnées | Attendu (marché) | Écart |
|---|:-:|:-:|:-:|:-:|
| cote stable | 18 | 7 (39 %) | 9.5 (53 %) | -2.5 |
| cote en baisse de 3 % ou plus (le marché y croit plus) | 11 | 7 (64 %) | 7.2 (65 %) | -0.2 |
| cote en hausse de 3 % ou plus (le marché y croit moins) | 5 | 1 (20 %) | 2.9 (59 %) | -1.9 |

## 4. Les tickets

| Taille du ticket | Tickets réglés | Gagnés | Gagnés attendus |
|---|:-:|:-:|:-:|
| 1 sélection | 10 | 7 | 7.5 |
| 2–3 sélections | 7 | 1 | 2.2 |
| 4–6 sélections | 9 | 1 | 1.3 |
| 7–10 sélections | 11 | 0 | 0.4 |
| 11 sélections et plus | 2 | 0 | 0.0 |

(Variantes du générateur exclues : seul le ticket n°1 de chaque génération a été recommandé.)

| Ticket | Origine | Sélections | Cote | Chance au départ | Résultat |
|---|---|:-:|:-:|:-:|---|
| 25/11 C1 — option 1 « double chance » prudente | robot | 4 | 1.64 | 1 sur 2 | ✅ gagné (4/4) |
| 25/11 C1 — option 2 « 4 grands favoris » | robot | 4 | 2.58 | 1 sur 3 | ❌ perdu (3/4) |
| 25/11 C1 — ticket « factuel » sur les 9 matchs (cote ~95) | robot | 9 | 95.30 | 1 sur 163 | ❌ perdu (4/9) |
| 28/11 soir — conseil isolé : Cambuur ou nul | robot | 1 | 1.31 | 72 % | ✅ gagné (1/1) |
| 28/11 soir — conseil isolé : Valladolid ou nul | robot | 1 | 1.23 | 77 % | ✅ gagné (1/1) |
| 28/11 soir — conseil isolé : Strasbourg ou nul | robot | 1 | 1.38 | 68 % | ✅ gagné (1/1) |
| 28/11 soir — conseil isolé : Osnabrück–Hannover plus de 1,5 buts | robot | 1 | 1.24 | 76 % | ❌ perdu (0/1) |
| 28/11 soir — remplaçant proposé : Nice–Troyes plus de 1,5 buts | robot | 1 | 1.26 | 80 % | ✅ gagné (1/1) |
| 28/11 soir — remplaçant proposé : Le Mans–Lille moins de 3,5 buts | robot | 1 | 1.32 | 71 % | ✅ gagné (1/1) |
| 29/11 — « le plus solide » : Liverpool ou nul à Everton | robot | 1 | 1.21 | 78 % | ✅ gagné (1/1) |
| 29/11 — option : Brighton ou nul | robot | 1 | 1.16 | 83 % | ❌ perdu (0/1) |
| 29/11 — option : Tottenham ou nul | robot | 1 | 1.26 | 75 % | ✅ gagné (1/1) |
| 29/11 — option : Hoffenheim ou nul | robot | 1 | 1.26 | 74 % | ❌ perdu (0/1) |
| 29/11 — ticket de l'utilisateur : 3 doubles chances (cote 3,11) | utilisateur | 3 | 3.11 | 1 sur 4 | ❌ perdu (1/3) |
| 29/11 — ticket de l'utilisateur : 2 victoires sèches (cote 4,85) | utilisateur | 2 | 4.85 | 1 sur 5 | ❌ perdu (0/2) |
| 29/11 — même ticket + Hoffenheim gagne (cote 8,53), élément ajouté sur conseil | robot | 3 | 8.53 | 1 sur 10 | ❌ perdu (0/3) |
| Ticket généré n°1 (7 sélections, cote ~27.5) | robot | 7 | 26.17 | 1 sur 32 | ❌ perdu (6/7) |
| Ticket généré n°1 (2 sélections, cote ~2.5) | robot | 2 | 2.38 | 1 sur 2 | ❌ perdu (1/2) |
| Ticket généré n°1 (2 sélections, cote ~2.5) | robot | 2 | 2.38 | 1 sur 2 | ❌ perdu (1/2) |
| Ticket généré n°1 (2 sélections, cote ~2.6) | robot | 2 | 2.48 | 1 sur 3 | ❌ perdu (0/2) |
| Ticket généré n°1 (4 sélections, cote ~8.0) | robot | 4 | 7.67 | 1 sur 8 | ❌ perdu (1/4) |
| Ticket généré n°1 (4 sélections, cote ~8.0) | robot | 4 | 7.63 | 1 sur 9 | ❌ perdu (1/4) |
| Ticket généré n°1 (4 sélections, cote ~8.0) | robot | 4 | 7.64 | 1 sur 9 | ❌ perdu (2/4) |
| Ticket généré n°1 (7 sélections, cote ~27.5) | robot | 7 | 26.23 | 1 sur 34 | ❌ perdu (3/7) |
| Ticket généré n°1 (7 sélections, cote ~27.5) | robot | 7 | 26.15 | 1 sur 32 | ❌ perdu (2/7) |
| Ticket généré n°1 (7 sélections, cote ~27.5) | robot | 7 | 26.20 | 1 sur 33 | ❌ perdu (4/7) |
| Ticket généré n°1 (14 sélections, cote ~300.0) | robot | 14 | 295.30 | 1 sur 425 | ❌ perdu (9/14) |
| Ticket généré n°1 (6 sélections, cote ~300.0) | robot | 6 | 294.95 | 1 sur 418 | ❌ perdu (2/6) |
| Ticket généré n°1 (6 sélections, cote ~1000.0) | robot | 6 | 955.12 | 1 sur 1300 | ❌ perdu (1/6) |
| NBA nuit du 27 au 28/11 — ticket intermediaire (garde-fou strict ; sans Dallas ni San Antonio : Kyrie et Fox incertains) | robot | 4 | 7.41 | 1 sur 9 | ❌ perdu (1/4) |
| NBA nuit du 27 au 28/11 — ticket meme_niveau (garde-fou strict ; sans Dallas ni San Antonio : Kyrie et Fox incertains) | robot | 7 | 25.54 | 1 sur 33 | ❌ perdu (3/7) |
| NBA nuit du 27 au 28/11 — ticket prudent (garde-fou strict ; sans Dallas ni San Antonio : Kyrie et Fox incertains) | robot | 2 | 2.31 | 1 sur 3 | ✅ gagné (2/2) |
| Ton ticket A (6 sélections, pas encore joué) | utilisateur | 6 | 120.69 | 1 sur 211 | ❌ perdu (2/6) |
| Ton ticket B (8 sélections, pas encore joué) | utilisateur | 8 | 352.27 | 1 sur 696 | ❌ perdu (3/8) |
| Ton ticket B optimisé : mêmes 8 matchs, marchés les moins chers (cote ~296) | robot | 8 | 296.10 | 1 sur 422 | ❌ perdu (3/8) |
| Combiné 7 sélections joué le 25/11/2026 | utilisateur | 7 | 27.49 | 1 sur 37 | ❌ perdu (4/7) |
| Ticket du 28/11 au soir (10 sélections, cote 7,877) — joué | utilisateur | 10 | 7.88 | 1 sur 15 | ❌ perdu (6/10) |
| Ticket ~295, uniquement des sélections à plus de 60 % (14 sélections, sam. 28 – dim. 29/11) — Sturm Graz remplacé par Magdeburg | robot | 14 | 295.38 | 1 sur 409 | ❌ perdu (10/14) |
| Ticket « parfait » du 29/11 (argent fictif) — 8 sélections, une par match, marché + recherche + leçons | robot | 8 | 8.05 | 1 sur 10 | ❌ perdu (7/8) |

### Rendement à mise fixe (1 unité par ticket ou par sélection)

- **Tickets recommandés ou joués** (39) : 12.9 unités récupérées pour 39 misées (-67 %).
- **Chaque sélection jouée seule** (139) : 110.1 unités pour 139 misées (-21 %).

## 6. Si la méthode (REGLES.md) avait été appliquée depuis le 25/11

Attention : les règles ont été écrites à partir de ces mêmes résultats. Ce tableau vérifie qu'elles sont cohérentes ; il ne prouve pas qu'elles gagneront à l'avenir. Il faudra le refaire sur les prochains jours.

- Sélections conformes : 22, gagnées 19 (86 %), attendu 17.5 (80 %)
- Sélections refusées par la méthode : 117, gagnées 52 (44 %), attendu 65.2 (56 %)

| Ticket | Verdict | Ce que la méthode aurait joué | Résultat |
|---|:-:|---|:-:|
| 25/11 C1 — option 1 « double chance » prudente | 🎟️ | 3 sél., cote 1.37, chance prudente 51 % | ✅ |
| 25/11 C1 — option 2 « 4 grands favoris » | ❌ | 2 sél., cote 1.19, chance prudente 67 % | ✅ |
| 25/11 C1 — ticket « factuel » sur les 9 matchs (cote ~95) | ❌ | 2 sél., cote 1.19, chance prudente 67 % (déjà compté plus haut) | ✅ |
| 28/11 soir — conseil isolé : Cambuur ou nul | ❌ | rien (aucune sélection conforme) | — |
| 28/11 soir — conseil isolé : Valladolid ou nul | ✅ | 1 sél., cote 1.23, chance prudente 72 % | ✅ |
| 28/11 soir — conseil isolé : Strasbourg ou nul | ❌ | rien (aucune sélection conforme) | — |
| 28/11 soir — conseil isolé : Osnabrück–Hannover plus de 1,5 buts | ❌ | rien (aucune sélection conforme) | — |
| 28/11 soir — remplaçant proposé : Nice–Troyes plus de 1,5 buts | ❌ | rien (aucune sélection conforme) | — |
| 28/11 soir — remplaçant proposé : Le Mans–Lille moins de 3,5 buts | ❌ | rien (aucune sélection conforme) | — |
| 29/11 — « le plus solide » : Liverpool ou nul à Everton | ✅ | 1 sél., cote 1.21, chance prudente 73 % | ✅ |
| 29/11 — option : Brighton ou nul | ✅ | 1 sél., cote 1.16, chance prudente 78 % | ❌ |
| 29/11 — option : Tottenham ou nul | ❌ | rien (aucune sélection conforme) | — |
| 29/11 — option : Hoffenheim ou nul | ❌ | rien (aucune sélection conforme) | — |
| 29/11 — ticket de l'utilisateur : 3 doubles chances (cote 3,11) | ❌ | rien (aucune sélection conforme) | — |
| 29/11 — ticket de l'utilisateur : 2 victoires sèches (cote 4,85) | ❌ | rien (aucune sélection conforme) | — |
| 29/11 — même ticket + Hoffenheim gagne (cote 8,53), élément ajouté sur conseil | ❌ | rien (aucune sélection conforme) | — |
| Ticket généré n°1 (7 sélections, cote ~27.5) | ❌ | rien (aucune sélection conforme) | — |
| Ticket généré n°1 (2 sélections, cote ~2.5) | ❌ | 1 sél., cote 1.34, chance prudente 71 % | ✅ |
| Ticket généré n°1 (2 sélections, cote ~2.5) | ❌ | 1 sél., cote 1.34, chance prudente 71 % (déjà compté plus haut) | ✅ |
| Ticket généré n°1 (2 sélections, cote ~2.6) | ❌ | 1 sél., cote 1.27, chance prudente 71 % | ❌ |
| Ticket généré n°1 (4 sélections, cote ~8.0) | ❌ | 1 sél., cote 1.27, chance prudente 71 % (déjà compté plus haut) | ❌ |
| Ticket généré n°1 (4 sélections, cote ~8.0) | ❌ | rien (aucune sélection conforme) | — |
| Ticket généré n°1 (4 sélections, cote ~8.0) | ❌ | 1 sél., cote 1.24, chance prudente 75 % | ✅ |
| Ticket généré n°1 (7 sélections, cote ~27.5) | ❌ | 1 sél., cote 1.27, chance prudente 71 % (déjà compté plus haut) | ❌ |
| Ticket généré n°1 (7 sélections, cote ~27.5) | ❌ | 2 sél., cote 1.51, chance prudente 57 % | ✅ |
| Ticket généré n°1 (7 sélections, cote ~27.5) | ❌ | 2 sél., cote 1.51, chance prudente 57 % (déjà compté plus haut) | ✅ |
| Ticket généré n°1 (14 sélections, cote ~300.0) | ❌ | rien (aucune sélection conforme) | — |
| Ticket généré n°1 (6 sélections, cote ~300.0) | ❌ | rien (aucune sélection conforme) | — |
| Ticket généré n°1 (6 sélections, cote ~1000.0) | ❌ | rien (aucune sélection conforme) | — |
| NBA nuit du 27 au 28/11 — ticket intermediaire (garde-fou strict ; sans Dallas ni San Antonio : Kyrie et Fox incertains) | ❌ | 1 sél., cote 1.28, chance prudente 73 % | ❌ |
| NBA nuit du 27 au 28/11 — ticket meme_niveau (garde-fou strict ; sans Dallas ni San Antonio : Kyrie et Fox incertains) | ❌ | 2 sél., cote 1.57, chance prudente 54 % | ❌ |
| NBA nuit du 27 au 28/11 — ticket prudent (garde-fou strict ; sans Dallas ni San Antonio : Kyrie et Fox incertains) | ❌ | 1 sél., cote 1.23, chance prudente 74 % | ✅ |
| Ton ticket A (6 sélections, pas encore joué) | ❌ | rien (aucune sélection conforme) | — |
| Ton ticket B (8 sélections, pas encore joué) | ❌ | rien (aucune sélection conforme) | — |
| Ton ticket B optimisé : mêmes 8 matchs, marchés les moins chers (cote ~296) | ❌ | rien (aucune sélection conforme) | — |
| Combiné 7 sélections joué le 25/11/2026 | ❌ | rien (aucune sélection conforme) | — |
| Ticket du 28/11 au soir (10 sélections, cote 7,877) — joué | ❌ | 1 sél., cote 1.23, chance prudente 72 % (déjà compté plus haut) | ✅ |
| Ticket ~295, uniquement des sélections à plus de 60 % (14 sélections, sam. 28 – dim. 29/11) — Sturm Graz remplacé par Magdeburg | ❌ | rien (aucune sélection conforme) | — |
| Ticket « parfait » du 29/11 (argent fictif) — 8 sélections, une par match, marché + recherche + leçons | ❌ | 3 sél., cote 1.80, chance prudente 41 % | ✅ |

- Versions « méthode » différentes : 9 gagnées sur 13 ; 12.1 unités récupérées pour 13 misées (-7 %).

## 7. Les sélections perdues

| Match | Pari | Chance annoncée | Score |
|---|---|:-:|:-:|
| Philadelphia Union – New England Revolution (28/11) | Plus de 1.5 buts | 85 % | 1-0 |
| Brighton & Hove Albion – Newcastle United (29/11) | Brighton & Hove Albion ou nul | 83 % | 0-1 |
| Lommel SK – Zulte-Waregem (28/11) | Plus de 1.5 buts | 79 % | 0-1 |
| Boston Celtics – Atlanta Hawks (28/11) | Victoire Boston Celtics (prolongation incluse) | 78 % | 86-87 |
| VfL Osnabruck – Hannover 96 (28/11) | Plus de 1.5 buts | 76 % | 0-1 |
| FC Groningen – Willem II (27/11) | Victoire FC Groningen | 76 % | 1-1 |
| TSG Hoffenheim – FC Augsburg (29/11) | TSG Hoffenheim ou nul | 74 % | 0-4 |
| Inter D'Escaldes – F.C. København (26/11) | Victoire F.C. København | 74 % | 2-0 |
| Stanford Cardinal – SMU Mustangs (28/11) | Victoire SMU Mustangs (prolongation incluse) | 72 % | 35-34 |
| Stockport County – Leyton Orient (28/11) | Victoire Stockport County | 72 % | 1-2 |
| Real Madrid – Alavés (28/11) | 1X+2.5 | 70 % | 1-2 |
| Borussia Dortmund – Bayer Leverkusen (29/11) | Borussia Dortmund ou nul | 70 % | 1-2 |
| Union St.-Gilloise – KAA Gent (29/11) | Moins de 3.5 buts | 69 % | 3-1 |
| Real Sociedad – Sevilla (29/11) | Real Sociedad ou nul | 69 % | 2-4 |
| Birmingham City – Bolton Wanderers (28/11) | Victoire Birmingham City | 66 % | 2-4 |
| Pennsylvania Quakers – Towson Tigers (28/11) | Victoire Pennsylvania Quakers (prolongation incluse) | 64 % | 61-72 |
| Lincoln City – Wolverhampton Wanderers (28/11) | Victoire Wolverhampton Wanderers | 64 % | 0-0 |
| Viktoria Plzen – Benfica (26/11) | Victoire Benfica | 63 % | 4-0 |
| Brighton & Hove Albion – Newcastle United (29/11) | Victoire Brighton & Hove Albion | 63 % | 0-1 |
| Iberia 1999 – Getafe (26/11) | Victoire Getafe | 63 % | 1-0 |
| Real Betis – Rayo Vallecano (28/11) | Victoire Real Betis (2UP : payé si Real Betis mène de 2 buts) | 63 % | 0-1 |
| Paris Saint-Germain – AS Roma (25/11) | Victoire Paris Saint-Germain | 62 % | 2-2 |
| Real Betis – Rayo Vallecano (28/11) | Victoire Real Betis | 61 % | 0-1 |
| Werder Bremen – Borussia Mönchengladbach (27/11) | Moins de 3.5 buts | 60 % | 3-3 |
| Real Salt Lake – Vancouver Whitecaps (28/11) | Plus de 2.5 buts | 60 % | 0-1 |
| SK Sturm Graz – WSG Swarovski Tirol (29/11) | Victoire SK Sturm Graz | 59 % | 1-2 |
| Slavia Prague – Villarreal (25/11) | Plus de 2.5 buts | 59 % | 0-1 |
| Lille – Bayern Munich (25/11) | Victoire Bayern Munich | 58 % | 2-1 |
| Minnesota Timberwolves – Memphis Grizzlies (28/11) | Victoire Minnesota Timberwolves (prolongation incluse) | 58 % | 109-114 |
| Phoenix Suns – Dallas Mavericks (28/11) | Victoire Phoenix Suns (prolongation incluse) | 58 % | 109-113 |
| Preston North End – Norwich City (28/11) | Victoire Norwich City | 57 % | 1-1 |
| Levante – Racing Santander (27/11) | Moins de 3.5 buts | 57 % | 1-3 |
| Minnesota Wild – Colorado Avalanche (27/11) | Moins de 6.5 buts | 55 % | 3-4 |
| Pittsburgh Penguins – Toronto Maple Leafs (29/11) | Plus de 6.5 buts | 55 % | 3-2 |
| Buffalo Sabres – Pittsburgh Penguins (28/11) | Victoire Buffalo Sabres (prolongation et tirs au but inclus) | 55 % | 3-6 |
| Hofstra Pride – Colgate Raiders (27/11) | Victoire Hofstra Pride (prolongation incluse) | 53 % | 49-75 |
| New York Rangers – Calgary Flames (29/11) | Plus de 5.5 buts | 53 % | 1-0 |
| TSG Hoffenheim – FC Augsburg (29/11) | Victoire TSG Hoffenheim | 53 % | 0-4 |
| Phoenix Suns – Dallas Mavericks (28/11) | Plus de 225.5 points | 50 % | 109-113 |
| Indiana Pacers – Philadelphia 76ers (28/11) | Plus de 229.5 points | 49 % | 87-111 |
| Levante – Racing Santander (27/11) | Victoire Levante | 48 % | 1-3 |
| Paris Saint-Germain – AS Roma (25/11) | Moins de 3.5 buts | 47 % | 2-2 |
| Queens Park Rangers – Sheffield United (28/11) | Victoire Queens Park Rangers | 46 % | 1-1 |
| Borussia Dortmund – Bayer Leverkusen (29/11) | Victoire Borussia Dortmund | 46 % | 1-2 |
| Brest – Paris FC (27/11) | Victoire Paris FC | 45 % | 1-0 |
| San Jose Sharks – Vegas Golden Knights (27/11) | Handicap Vegas Golden Knights -1.5 | 45 % | 4-1 |
| Edmonton Oilers – Seattle Kraken (28/11) | Handicap Edmonton Oilers -1.5 | 45 % | 2-4 |
| Al Hazem – Al Nassr (28/11) | Pas de nul + les deux équipes marquent | 44 % | 0-1 |
| Manchester United – Brentford (28/11) | Victoire Manchester United | 43 % | 0-4 |
| Real Sociedad – Sevilla (29/11) | Victoire Real Sociedad | 42 % | 2-4 |
| Derby County – Watford (28/11) | Victoire Derby County | 42 % | 0-0 |
| Preston North End – Norwich City (28/11) | Pas de nul + les deux équipes marquent | 42 % | 1-1 |
| FC Cologne – SV Elversberg (28/11) | Pas de nul + les deux équipes marquent | 41 % | 5-0 |
| Dallas Stars – Utah Mammoth (29/11) | Victoire Utah Mammoth (prolongation et tirs au but inclus) | 41 % | 7-4 |
| North Carolina Tar Heels – West Virginia Mountaineers (28/11) | Victoire North Carolina Tar Heels (prolongation incluse) | 40 % | 59-72 |
| Sporting CP – Manchester United (25/11) | Victoire Manchester United | 38 % | 2-2 |
| Northwestern Wildcats – Illinois Fighting Illini (28/11) | Victoire Illinois Fighting Illini (prolongation incluse) | 35 % | 31-17 |
| Shakhtar Donetsk – Fenerbahce (25/11) | Victoire Shakhtar Donetsk | 35 % | 0-1 |
| SC Paderborn 07 – Schalke 04 (28/11) | Victoire Schalke 04 | 35 % | 8-1 |
| Blackburn Rovers – Charlton Athletic (28/11) | Pas de nul + les deux équipes marquent | 33 % | 1-0 |
| SC Cambuur – Sparta Rotterdam (28/11) | Victoire Sparta Rotterdam | 31 % | 2-2 |
| Instituto (Córdoba) – River Plate (29/11) | Match nul | 31 % | 0-1 |
| Arsenal – Manchester City (29/11) | Victoire Manchester City | 28 % | 2-2 |
| Celta Vigo – Villarreal (29/11) | Match nul | 27 % | 1-2 |
| Fulham – AFC Bournemouth (29/11) | Match nul | 27 % | 1-2 |
| Lyon – AS Monaco (29/11) | Match nul | 27 % | 1-3 |
| Blackburn Rovers – Charlton Athletic (28/11) | Match nul | 26 % | 1-0 |
| FC Cologne – SV Elversberg (28/11) | Match nul | 25 % | 5-0 |

