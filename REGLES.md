# La méthode : les règles générales tirées de tout ce qu'on a joué

Version du 29/11/2026. Les chiffres viennent de `bilans/bilan_global.md`, produit par
`bilan_global.py` : **139 sélections et 39 tickets réglés du 25 au 29/11/2026** (football, NBA,
NFL, NHL, universités américaines). Le robot applique ces règles tout seul : `methode.py`,
le verdict à la fin de chaque `ticket_analyse.py` et `ticket_generer.py --methode`.

## Ce que disent nos résultats

- Nos sélections ont gagné **51 % du temps, alors que les cotes annonçaient 60 %**.
- Plus un ticket est long, moins il passe :

  | Taille du ticket | Tickets | Gagnés |
  |---|:-:|:-:|
  | 1 sélection | 10 | **7** |
  | 2–3 sélections | 7 | 1 |
  | 4–6 sélections | 9 | 1 |
  | 7 sélections et plus | 13 | **0** |

- Avec la même mise sur chacun des 39 tickets, on aurait récupéré 12,9 mises sur 39, soit **−67 %**.
  En jouant chaque sélection seule : −21 %.
- Si les règles ci-dessous avaient été appliquées depuis le 25/11 : **9 tickets gagnés sur 13,
  −7 %**. Ce chiffre est calculé sur les mêmes résultats qui ont servi à écrire les règles : il
  montre qu'elles sont cohérentes, pas qu'elles gagneront. Il faut le vérifier sur les jours suivants.

## Pourquoi aucune logique n'est imbattable

1. **Le hasard.** Une sélection à 80 % perd 1 fois sur 5 : Brighton ou nul (83 %) a perdu 0-1.
2. **La marge.** Sur nos cotes, le bookmaker gardait en moyenne 3,6 %, et de 6 à 13 % sur les combinés.
   Sur la durée, il gagne contre ceux qui jouent beaucoup de sélections.

La méthode ne promet pas de gagner. Elle promet de **ne jamais refaire une erreur déjà payée** et de
**perdre peu quand on perd**.

## Les 10 règles

### R1 — Le marché d'abord
La chance de référence, c'est la cote du marché, marge retirée. Nos statistiques, Opta et la
recherche web ne la remontent jamais.
*Preuves :* sur 36 matchs de C1, le marché a fait mieux que notre modèle (leçon A). Le 29/11, les
paris « confiance moyenne » de la recherche n'ont passé que 6 fois sur 15. Lyon ou nul, soutenu par
Opta (68 %), a perdu 1-3.

### R2 — Décote de prudence : −5 points
Le robot affiche aussi une chance « prudente », celle du marché moins 5 points par sélection.
*Preuve :* entre 70 et 80 % annoncés, nos sélections n'ont passé que 72 % du temps. Sur l'ensemble,
c'est 51 % pour 60 % annoncés.

### R3 — 75 % minimum par sélection
*Preuves (part des sélections qui ont passé) :*

| Chance annoncée | Sous 60 % | 60–70 % | 70–80 % | 80–90 % |
|---|:-:|:-:|:-:|:-:|
| Ont passé | 32 % | 59 % | 72 % | 80 % |

### R4 — 3 sélections au maximum, et au moins 40 % de chances prudentes
Avec 2 sélections à 80 %, on a environ 56 % de chances prudentes. Avec 3 sélections à 80 %, environ
42 %. Au-delà, ou dès que la cote dépasse 10, c'est un **billet de loterie** : il se joue avec une mise
de loterie, voire pas du tout.
*Preuve :* le tableau de tailles plus haut. Les cotes 27, 95, 120, 295, 352 et 955 ont toutes perdu,
comme leurs chances (1 sur 30 à 1 sur 1 300) le prévoyaient.

### R5 — Un drapeau rouge suffit à éliminer une sélection
- **Rotation : 5 titulaires habituels ou moins.** Ces favoris n'ont passé que 2 fois sur 7 :
  Getafe 0-1, Copenhague 0-2, Benfica 0-4, Derby 0-0, QPR 1-1. Seuls Inter et PSG ont passé, à domicile.
- **La cote monte de 3 % ou plus avant le match** (le marché y croit moins) : 1 sélection passée sur 5.
- **Nouvel entraîneur ou entraîneur intérimaire chez l'adversaire.** Sur 5 cas, 3 équipes n'ont pas
  perdu : Lincoln 0-0 Wolves, Zulte gagne 1-0 à Lommel, Arezzo bat Pisa 1-0. Rennes et Estoril ont
  perdu. Le robot cherche ces mots dans l'actu ESPN des 14 derniers jours. Une info trouvée ailleurs
  (recherche web) s'ajoute à la main dans le champ `drapeaux` de la sélection.
- **Absence importante annoncée après la cote** : on relit l'actu et la compo.

### R6 — Les marchés interdits
| Marché | Résultat de la semaine | Pourquoi |
|---|---|---|
| « Plus de 1,5 buts » (et tout « plus de » hors de la ligne du marché) | 3 perdus sur 5 à ~80 % annoncés (Philadelphia 1-0, Lommel 0-1, Osnabrück 0-1) | le calcul sous-estime les 0-0 et 1-0, et c'est très mal payé (1,11 à 1,26) |
| Combinés (résultat + buts, les deux marquent, 2 buts d'avance) | 2 passés sur 8 | 1xBet y garde 6 à 13 % |
| Match nul | 0 passé sur 6 | pari à 25–30 % par nature |
| Buteurs, score exact | duo Tresoldi + Suárez perdu | pas de cote de marché pour vérifier, marge énorme |

**Retiré à ta demande (30/11) : « moins de 3,5 buts ».** Ce n'est pas une conclusion statistique (6 sur 10
pour 60 % annoncés), c'est ton choix : le robot ne le propose plus (`PARIS_REFUSES` dans `methode.py`).

Les **marchés autorisés** sont ceux qui ont tenu leurs promesses :

| Marché autorisé | Passés | Chance annoncée |
|---|:-:|:-:|
| Double chance (« ou nul ») | 12 sur 16 (75 %) | 75 % |
| Vainqueur en sport US | 19 sur 29 (66 %) | 64 % |
| Victoire d'un très gros favori (75 % et plus) | — | — |
| « Moins de … buts » (sauf moins de 3,5, retiré à ta demande) | 6 sur 10 | 60 % |

### R7 — Le prix compte
On compare la cote 1xBet au juste prix (1 ÷ chance) :
- si 1xBet garde plus de 3 %, on cherche une meilleure cote ou on saute la sélection ;
- s'il garde plus de 6 %, on refuse.

Lommel « plus de 1,5 buts » à 1,196 (7 % de marge) a perdu.

### R8 — Attendre les compositions
- **Football** : la compo sort environ 1 h avant le match. On relance l'analyse à ce moment-là, surtout
  pour une équipe qui a joué en coupe d'Europe dans la semaine (leçon D).
- **NBA** : on attend le statut officiel environ 30 min avant. « Day-To-Day » ne veut pas dire absent
  (leçon F).

### R9 — La mise : la règle la plus importante
- **Ticket conforme** : 1 à 2 % du budget de jeu, jamais plus de 5 %.
- **Billet de loterie** : 0,5 % du budget au plus.
- **On ne joue jamais pour se refaire.** Doubler 7 fois de suite, c'est 1 chance sur 150. Multiplier
  sa mise par 5 en une soirée, c'est au mieux 1 chance sur 5.
- **On s'arrête quand la perte de la semaine atteint 10 % du budget**, et on reprend la semaine suivante.

### R10 — La recherche élimine, elle ne remonte jamais une chance
Le 29/11, la recherche a bien servi quand elle a **écarté** des matchs, qui ont tous perdu pour le
favori ou la double chance qu'on aurait jouée :
- Standard bat Bruges 3-1 ;
- Dortmund perd 1-2 ;
- Real Sociedad perd 2-4 ;
- Arezzo bat Pisa 1-0 ;
- Lyon perd 1-3.

Elle a échoué quand elle a voulu **remonter** une chance :
- Union – Gand « moins de 3,5 », annoncé « plutôt 75 % » au lieu des 69 % du marché, a fini 3-1 et a
  fait perdre le ticket à 7 sur 8 ;
- NEC – Twente « les deux marquent », confiance haute, a fini 0-1.

## La procédure, dans l'ordre

1. **Lister** les matchs à venir avec leurs cotes : `ticket_generer.py --methode`.
2. **Garder** les sélections à 75 % et plus, dans un marché autorisé (R3, R6).
3. **Éliminer** au moindre drapeau rouge : rotation, cote qui monte, nouvel entraîneur, absence (R5).
   La recherche web sert ici, et seulement ici (R10).
4. **Vérifier le prix** chez 1xBet (R7).
5. **Construire** un ticket de 1 à 3 sélections, à 40 % de chances prudentes ou plus (R4).
6. **Attendre** les compositions, puis relancer `ticket_analyse.py` (R8). Le verdict est à la fin du
   rapport.
7. **Miser** 1 à 2 % du budget (R9).
8. **Faire le bilan** après les matchs : `bilan_global.py`. Une règle n'est gardée que si les
   nouveaux résultats la confirment.

## Ce que fait le robot

| Outil | Ce qu'il fait avec la méthode |
|---|---|
| `ticket_analyse.py ticket.json` | ajoute « VERDICT DE LA MÉTHODE » : ✅ conforme, 🎟️ billet de loterie ou ❌ hors méthode, avec la version conforme du ticket |
| `methode.py ticket.json` | le verdict seul |
| `ticket_generer.py --methode` | sélections à 75 % et plus, doubles chances, pas de cote en hausse, 2 sélections, cote visée ~1,7 |
| `bilan_global.py` | refait le bilan complet et dit ce que la méthode aurait joué |

Les seuils sont en tête de `methode.py`. On ne les change qu'après un bilan qui le justifie, et on note
le changement dans `LECONS.md`.
