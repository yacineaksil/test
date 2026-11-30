#!/usr/bin/env python3
"""La méthode : les règles générales tirées de tout ce qu'on a joué (voir REGLES.md).

Chaque seuil vient des résultats réels de nos tickets (bilans/bilan_global.md :
138 sélections et 39 tickets réglés du 25 au 29/11/2026). Le module juge des
sélections déjà analysées par ticket_analyse.analyser() :

  juger_selection(r)  -> liste de (niveau, règle, message), niveau ∈ ❌ / ⚠️ / ✅
  juger_ticket(res)   -> verdict du ticket et version conforme proposée
  rapport_methode(res) -> texte à ajouter au rapport d'analyse

La méthode ne promet aucun gain : elle refuse ce qui nous a déjà coûté cher.

Usage direct : python3 methode.py tickets/mon_ticket.json [--sans-actu]
"""
import argparse
import json
import math
import sys

import paris_espn as pe

# --- Seuils (REGLES.md) ---------------------------------------------------------
PROBA_MIN = 0.75          # R3 : chance du marché par sélection (70–80 % : 71 % gagnées ; < 60 % : 32 %)
DECOTE = 0.05             # R2 : nos sélections ont gagné ~8 points de moins qu'annoncé
PROBA_TICKET_MIN = 0.40   # R4 : chance « prudente » minimale d'un ticket joué normalement
MAX_SELECTIONS = 3        # R4 : 1 sélection 7/10 gagnés ; 4 et plus : 1/22
DERIVE_MAX = 0.03         # R5 : cote montée de 3 % ou plus avant le match : 1 gagné sur 5
TITULAIRES_MIN = 6        # R5 : favori à 5 titulaires habituels ou moins : 2 gagnés sur 7
MARGE_ALERTE = 0.03       # R7 : 1xBet garde plus de 3 % sur la sélection
MARGE_MAX = 0.06          # R7 : plus de 6 % : refusée
COTE_LOTERIE = 10.0       # R9 : au-delà, c'est un billet de loterie, quelle que soit sa composition

# Paris que l'utilisateur ne veut plus jouer (préférence, pas statistique)
PARIS_REFUSES = {"-3.5": "moins de 3,5 buts : tu ne veux plus ce pari (demande du 30/11)"}

MOTS_ENTRAINEUR = ("sacked", "fired", "dismissed", "interim", "caretaker", "new manager", "new coach",
                   "new head coach", "parts ways", "part ways", "relieved of his duties", "appointed as",
                   "limogé", "intérim", "nouvel entraîneur")

REGLES = {
    "R1": "le marché d'abord",
    "R2": "décote de prudence",
    "R3": "75 % minimum par sélection",
    "R4": "3 sélections maximum, ticket à 40 % minimum",
    "R5": "les drapeaux rouges éliminent",
    "R6": "marchés interdits",
    "R7": "le prix compte",
    "R8": "attendre les compositions",
    "R9": "la mise",
}


def prudente(p):
    return max(0.0, p - DECOTE) if p else 0.0


def _base(code):
    return pe.decomposer_code(code or "")[0]


def _equipe_jouee(r):
    """(id, nom) de l'équipe sur laquelle on parie, et de son adversaire."""
    m = r["match"]
    if _base(r["code"]) in ("2", "N2"):
        return (m["id_exterieur"], m["exterieur"]), (m["id_domicile"], m["domicile"])
    return (m["id_domicile"], m["domicile"]), (m["id_exterieur"], m["exterieur"])


def alertes_entraineur(r, jours=14):
    """Titres ESPN récents sur un changement d'entraîneur chez l'adversaire."""
    m = r.get("match")
    if not m or _base(r["code"]) not in ("1", "2", "1N", "N2"):
        return []
    _, (tid, nom) = _equipe_jouee(r)
    return pe.alertes_actu(m["ligue"], tid, nom, jours=jours, mots=MOTS_ENTRAINEUR)


def juger_selection(r, avec_actu=True):
    """Règles appliquées à une sélection analysée par ticket_analyse.analyser()."""
    J = []
    sel, m, code = r["sel"], r.get("match"), r.get("code")
    p = r.get("p_depart")
    if m is None:
        return [("❌", "R1", "match introuvable sur ESPN : aucune cote de marché pour vérifier")]
    deux = pe.est_deux_issues(sel["ligue"])
    base = _base(code)
    t = pe.type_pari(code, deux)
    source = str(r.get("source", ""))

    # R6 — marchés qui nous ont coûté cher, et paris refusés par l'utilisateur
    if base in PARIS_REFUSES:
        J.append(("❌", "R6", PARIS_REFUSES[base]))
    if t is None:
        J.append(("❌", "R6", "pari combiné (résultat + buts, les deux marquent, 2 buts d'avance) ou inconnu : "
                              "1xBet y garde 6 à 13 % et ces paris n'ont passé que 2 fois sur 8"))
    elif base == "N":
        J.append(("❌", "R6", "match nul : 0 gagné sur 6 ; pari à 25–30 % par nature"))
    elif not deux and t == "total" and base.startswith("+"):
        ligne = (m.get("cotes") or {}).get("ligne")
        if float(base[1:]) <= 1.5 or not source.startswith("marché") or (ligne and float(base[1:]) != ligne):
            J.append(("❌", "R6", "« plus de … buts » hors ligne du marché (souvent plus de 1,5) : 3 perdus sur 5 à "
                                  "~80 % annoncés ; le calcul sous-estime les 0-0 et 1-0"))
        else:
            J.append(("⚠️", "R6", "« plus de … buts » : 3 gagnés sur 8 la semaine du 25/11 ; préférer une double chance"))

    # R1 / R3 — probabilité du marché
    if not p:
        J.append(("❌", "R1", "pas de probabilité de marché : on ne joue pas à l'aveugle"))
    else:
        if not (source.startswith("marché") or "Poisson" in source or "estimée" in source):
            J.append(("⚠️", "R1", f"probabilité estimée ({source}), pas lue directement dans les cotes"))
        if source.startswith("estimée depuis ta cote"):
            J.append(("⚠️", "R1", "probabilité tirée de ta propre cote, faute de cote de marché publiée"))
        if p < PROBA_MIN:
            J.append(("❌", "R3", f"chance du marché {pe.fmt_pct(p)} < {pe.fmt_pct(PROBA_MIN)} "
                                  + ("(sous 60 %, nos sélections n'ont gagné que 32 % du temps)" if p < 0.6 else
                                     "(entre 60 et 75 %, environ 1 sélection sur 3 a perdu)")))

    # R5 — drapeaux rouges
    o, c = r.get("cote_ouverture"), r.get("cote_marche")
    if o and c and not deux and c >= o * (1 + DERIVE_MAX):
        J.append(("❌", "R5", f"le marché y croit moins : cote {o:.2f} → {c:.2f} depuis l'ouverture "
                              f"(ces sélections : 1 gagnée sur 5)"))
    rot = r.get("rotation")
    if rot and rot.get("communs", 11) < TITULAIRES_MIN:
        J.append(("❌", "R5", f"l'équipe jouée n'aligne que {rot['communs']}/11 titulaires habituels "
                              f"(forte rotation : 2 gagnées sur 7, Getafe, Copenhague, Benfica)"))
    for d in sel.get("drapeaux") or []:
        J.append(("❌", "R5", f"drapeau rouge signalé : {d}"))
    if avec_actu and r.get("etat") in ("a_venir", "en_cours"):
        for al in alertes_entraineur(r):
            J.append(("❌", "R5", f"changement d'entraîneur possible chez l'adversaire : « {al['titre']} » "
                                  f"({al['date']}) — une équipe qui change d'entraîneur réagit souvent "
                                  f"(Lincoln, Zulte, Arezzo : 3 sur 5 n'ont pas perdu)"))
    if r.get("alertes"):
        J.append(("⚠️", "R5", f"{len(r['alertes'])} article(s) ESPN récents sur des blessures ou suspensions : à lire"))

    # R7 — prix
    v = r.get("valeur")
    if v is not None and source.startswith("marché"):
        marge = -v
        if marge > MARGE_MAX:
            J.append(("❌", "R7", f"trop cher : le bookmaker garde {100 * marge:.0f} % sur cette sélection"))
        elif marge > MARGE_ALERTE:
            J.append(("⚠️", "R7", f"le bookmaker garde {100 * marge:.0f} % : cherche une meilleure cote "
                                  f"(juste prix {1 / p:.2f})"))

    # R8 — compositions
    if (r.get("etat") == "a_venir" and not deux and rot is None and base in ("1", "2", "1N", "N2")):
        J.append(("⚠️", "R8", "composition pas encore vérifiée : relancer l'analyse 1 h avant le coup d'envoi"))

    if not any(niv == "❌" for niv, _, _ in J):
        J.insert(0, ("✅", "", f"conforme ({pe.fmt_pct(p)} au marché, {pe.fmt_pct(prudente(p))} en version prudente)"))
    return J


def juger_ticket(res, avec_actu=True):
    jug = [juger_selection(r, avec_actu) for r in res]
    n = len(res)
    ps = [r.get("p_depart") or 0 for r in res]
    p_marche = math.prod(ps)
    p_prud = math.prod(prudente(p) for p in ps)
    cote = math.prod(r["sel"]["cote"] for r in res)
    rejets = [i for i, j in enumerate(jug) if any(niv == "❌" for niv, _, _ in j)]
    if rejets:
        verdict = ("❌", f"HORS MÉTHODE : {len(rejets)} sélection(s) sur {n} enfreignent une règle")
    elif n > MAX_SELECTIONS or p_prud < PROBA_TICKET_MIN or cote >= COTE_LOTERIE:
        verdict = ("🎟️", "BILLET DE LOTERIE : les sélections sont propres, mais le ticket est trop long "
                         "ou trop peu probable pour être joué normalement")
    else:
        verdict = ("✅", "CONFORME À LA MÉTHODE")
    # version conforme : les meilleures sélections propres encore à jouer (toutes si le ticket est joué),
    # tant que le ticket reste à 40 % ou plus en version prudente
    a_jouer = [i for i in range(n) if res[i].get("etat") in ("a_venir", None)]
    retro = not a_jouer
    propres = sorted((i for i in (range(n) if retro else a_jouer) if i not in rejets),
                     key=lambda i: -(res[i].get("p_depart") or 0))
    garde, pp = [], 1.0
    for i in propres:
        q = prudente(res[i]["p_depart"])
        if len(garde) < MAX_SELECTIONS and pp * q >= PROBA_TICKET_MIN:
            garde.append(i)
            pp *= q
    return {"jugements": jug, "verdict": verdict, "n": n, "p_marche": p_marche, "p_prudente": p_prud,
            "cote": cote, "rejets": rejets, "conforme": garde, "p_conforme": pp if garde else 0.0,
            "retrospectif": retro}


def _nom(r):
    m = r.get("match")
    if not m:
        return f"{r['sel']['domicile']} - {r['sel']['exterieur']}"
    try:
        lib = pe.libelle_pari(r["code"], m) if pe.type_pari(r["code"], m.get("deux_issues")) else r["sel"]["pari"]
    except (KeyError, ValueError):
        lib = r["sel"]["pari"]
    return f"{m['domicile']} - {m['exterieur']} : {lib}"


def chance_txt(p):
    return f"{pe.fmt_pct(p)} (≈ 1 fois sur {1 / p:.0f})" if p and p < 0.5 else (pe.fmt_pct(p) if p else "?")


def rapport_methode(res, avec_actu=True):
    J = juger_ticket(res, avec_actu)
    L = ["", "VERDICT DE LA MÉTHODE (REGLES.md)"]
    for r, jug in zip(res, J["jugements"]):
        L.append(f"   {r['n']}. {_nom(r)}")
        for niv, regle, msg in jug:
            L.append(f"      {niv} {regle + ' — ' if regle else ''}{msg}")
    ic, txt = J["verdict"]
    L.append(f"   {ic} {txt}")
    L.append(f"   Ticket : {J['n']} sélection(s), cote {J['cote']:.2f}, chance {chance_txt(J['p_marche'])} au marché, "
             f"{chance_txt(J['p_prudente'])} en version prudente (−{100 * DECOTE:.0f} points par sélection)")
    if ic == "✅":
        L.append("   Mise conseillée : 1 à 2 % de ton budget de jeu, jamais plus de 5 % (R9).")
    elif ic == "🎟️":
        L.append("   Mise conseillée : une mise de loterie, 0,5 % de ton budget au plus (R9).")
    else:
        L.append("   Ne pas jouer tel quel.")
    if ic != "✅" and J["conforme"]:
        sel = [res[i] for i in J["conforme"]]
        cote = math.prod(r["sel"]["cote"] for r in sel)
        if J["retrospectif"]:
            etats = [r.get("etat") for r in sel]
            res_txt = ("❌ perdue" if "perdu" in etats else
                       "✅ gagnée" if all(e in ("gagne", "rembourse", "annule") for e in etats) else "⏳ en cours")
            L.append(f"   👉 Ce que la méthode aurait joué : {len(sel)} sélection(s), cote ≈ {cote:.2f}, "
                     f"chance prudente {chance_txt(J['p_conforme'])} → {res_txt}")
        else:
            L.append(f"   👉 Version conforme : {len(sel)} sélection(s), cote ≈ {cote:.2f}, "
                     f"chance prudente {chance_txt(J['p_conforme'])}")
        for r in sel:
            L.append(f"      • {_nom(r)} @ {r['sel']['cote']:.2f}")
    elif ic != "✅":
        L.append("   👉 Aucune sélection de ce ticket ne passe toutes les règles : ne rien jouer est aussi un choix.")
    return "\n".join(L)


def main():
    import ticket_analyse as ta
    ap = argparse.ArgumentParser(description="Juge un ticket avec la méthode (REGLES.md).")
    ap.add_argument("ticket")
    ap.add_argument("--sans-actu", action="store_true")
    ap.add_argument("--demarge", choices=["proportionnelle", "puissance"], default="puissance")
    args = ap.parse_args()
    pe.METHODE_DEMARGE = args.demarge
    with open(args.ticket, encoding="utf-8") as f:
        contenu = json.load(f)
    # un fichier peut contenir un ticket ou plusieurs (champ « tickets »)
    for t in contenu.get("tickets") or [contenu]:
        t.setdefault("cote_totale", math.prod(s["cote"] for s in t["selections"]))
        res = ta.analyser(t, avec_actu=not args.sans_actu)
        print(f"\nMéthode appliquée à : {t.get('description', args.ticket)}")
        print(rapport_methode(res, avec_actu=not args.sans_actu))
    return 0


if __name__ == "__main__":
    sys.exit(main())
