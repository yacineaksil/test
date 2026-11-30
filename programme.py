#!/usr/bin/env python3
"""Programme d'une journée : toutes les rencontres, jugées avec la méthode (REGLES.md).

Pour chaque match (football : jour de Paris ; sports US : la nuit américaine de ce jour,
de ~18h00 à ~06h00 heure de Paris), le robot donne :
  - les chances du marché (DraftKings via ESPN, marge retirée, méthode « puissance ») ;
  - la sélection autorisée la mieux payée qui atteint 75 % (R3, R6) ;
  - les drapeaux rouges automatiques : cote qui monte (R5), changement d'entraîneur
    chez l'adversaire dans l'actu ESPN (R5), blessures dans l'actu, garde-fou US ;
  - la cote minimale à accepter chez le bookmaker (R7 : marge de 3 % au plus).
À la fin : les tickets conformes (1 à 3 sélections, ≥ 40 % de chances prudentes, R4).

Usage :
  python3 programme.py                          # demain
  python3 programme.py --jour 2026-11-30 --sans-actu
"""
import argparse
import itertools
import math
import os
import sys
from datetime import date, timedelta

import paris_espn as pe
import ticket_analyse as ta
import ticket_generer as tg
import methode as me

ICI = os.path.dirname(os.path.abspath(__file__))
LIBELLE_US_NUIT = "nuit américaine"


def matchs_du_jour(jour, ligues):
    res = []
    for lg in ligues:
        try:
            if pe.est_deux_issues(lg):
                evs = pe.scoreboard(lg, jour).get("events") or []
                res += [pe.match_depuis_event(e, lg) for e in evs]
            else:
                res += pe.matchs_du_jour_paris(lg, jour)
        except RuntimeError as e:
            print(f"⚠️ {lg} : {e}", file=sys.stderr)
    vus, uniques = set(), []
    for m in res:
        if (m["ligue"], m["id"]) not in vus:
            vus.add((m["ligue"], m["id"]))
            uniques.append(m)
    return sorted(uniques, key=lambda m: m["debut_utc"])


def options(m):
    """Sélections autorisées par la méthode, sans les paris refusés par l'utilisateur."""
    return [o for o in _options(m) if o[0] not in me.PARIS_REFUSES]


def _options(m):
    """Sélections autorisées par la méthode : (code, cote DraftKings, probabilité, source)."""
    c, p = m.get("cotes") or {}, m.get("probas") or {}
    if not c or "1" not in c or not p:
        return []
    if m.get("deux_issues"):
        return [(o[0], o[1], o[2], "marché") for o in tg.options_us(m, {"ml"})]
    opts = [("1", c["1"], p["1"], "marché"), ("2", c["2"], p["2"], "marché")]
    for code, a, b in (("1N", "1", "N"), ("N2", "N", "2")):
        if c.get(a) and c.get(b) and code in p:
            opts.append((code, 1 / (1 / c[a] + 1 / c[b]), p[code], "marché (double chance reconstituée)"))
    ln = c.get("ligne")
    if ln is not None:
        # « moins de » à la ligne du marché ; « plus de » seulement à la ligne du marché (R6)
        if c.get("moins") and f"-{ln}" in p:
            opts.append((f"-{ln}", c["moins"], p[f"-{ln}"], "marché"))
        if c.get("plus") and f"+{ln}" in p:
            opts.append((f"+{ln}", c["plus"], p[f"+{ln}"], "marché"))
        # moins de 3,5 buts quand le marché est sur 2,5 : loi de Poisson calée sur le marché
        if ln == 2.5 and p.get("1") and p.get("N"):
            lam = ta.buts_attendus(p, ln)
            if lam:
                q = ta.proba_total_poisson("-3.5", lam)
                opts.append(("-3.5", None, q, "Poisson calé sur le marché"))
    return opts


def cote_ouverture_dc(code, m):
    o = (m.get("cotes") or {}).get("ouverture") or {}
    a, b = ("1", "N") if code == "1N" else ("N", "2")
    if o.get(a) and o.get(b):
        return 1 / (1 / o[a] + 1 / o[b])
    return None


def juger(m, avec_actu):
    """Choisit la sélection et liste les drapeaux. Renvoie un dict."""
    opts = options(m)
    d = {"m": m, "opts": opts, "choix": None, "drapeaux": [], "alertes": [], "verdict": "❌"}
    if not opts:
        d["raison"] = "pas de cote DraftKings : impossible à vérifier (R1)"
        return d
    deux = m.get("deux_issues")
    favori = max((o for o in opts if o[0] in ("1", "2")), key=lambda o: o[2])
    d["favori"] = favori
    ok = [o for o in opts if o[2] >= me.PROBA_MIN]
    if not ok:
        meilleure = max(opts, key=lambda o: o[2])
        d["raison"] = (f"aucune sélection à 75 % (la plus sûre : {pe.libelle_pari(meilleure[0], m)} "
                       f"{pe.fmt_pct(meilleure[2])})")
        return d
    # la mieux payée parmi celles qui atteignent 75 % (cote juste = 1 / probabilité)
    choix = max(ok, key=lambda o: 1 / o[2])
    d["choix"] = choix
    code, cote, p, source = choix
    # R5 — la cote monte
    if not deux:
        o = cote_ouverture_dc(code, m) if code in ("1N", "N2") else (
            pe.cote_ouverture(code, m) if code in ("1", "2") else None)
        now = cote if code in ("1", "2", "1N", "N2") else None
        if o and now and now >= o * (1 + me.DERIVE_MAX):
            d["drapeaux"].append(f"le marché y croit moins (cote {o:.2f} → {now:.2f})")
        d["ouverture"] = o
    # R5 — changement d'entraîneur chez l'adversaire / blessures (actu ESPN)
    if avec_actu and code in ("1", "2", "1N", "N2"):
        r = {"match": m, "code": code}
        for al in me.alertes_entraineur(r):
            d["drapeaux"].append(f"changement d'entraîneur possible chez l'adversaire : « {al['titre']} » ({al['date']})")
        (tid, nom), _ = me._equipe_jouee(r)
        for al in pe.alertes_actu(m["ligue"], tid, nom):
            d["alertes"].append(f"[{nom}] « {al['titre']} » ({al['date']})")
    if deux and m["ligue"] not in ("nfl", "ncaaf"):
        # lignes du jour (NBA, NHL, NCAA basket) : même règle que le football ; la NFL ouvre des semaines avant
        o = pe.cote_ouverture(code, m)
        if o and cote and cote >= o * (1 + me.DERIVE_MAX):
            d["drapeaux"].append(f"le marché y croit moins (cote {o:.2f} → {cote:.2f})")
    if deux and avec_actu:
        for ic, txt in ta.garde_fou_us(m, code, avec_actu=True):
            if ic in ("⚠️", "❌"):
                d["alertes"].append(txt)
    if source.startswith("Poisson"):
        d["alertes"].append("chance calculée (loi de Poisson calée sur le marché), pas lue directement")
    d["verdict"] = "❌" if d["drapeaux"] else ("⚠️" if d["alertes"] else "✅")
    if d["drapeaux"]:
        d["raison"] = "drapeau rouge : " + d["drapeaux"][0]
    return d


def tickets_conformes(candidats):
    """Meilleures combinaisons de 1 à 3 sélections (≥ 40 % de chances prudentes)."""
    res = []
    for n in (1, 2, 3):
        for combo in itertools.combinations(candidats, n):
            if len({c["m"]["id"] for c in combo}) < n:
                continue
            pp = math.prod(me.prudente(c["choix"][2]) for c in combo)
            if pp < me.PROBA_TICKET_MIN:
                continue
            juste = math.prod(1 / c["choix"][2] for c in combo)
            res.append((juste, pp, combo))
    if not res:
        return None, None
    mieux_paye = max(res, key=lambda x: x[0])
    deux = [x for x in res if len(x[2]) == 2]
    plus_sur = max(deux, key=lambda x: x[1]) if deux else max(res, key=lambda x: x[1])
    return plus_sur, mieux_paye


def heure(m):
    return m["debut_paris"].strftime("%d/%m %Hh%M")


def ligne_choix(d):
    m = d["m"]
    code, cote, p, _ = d["choix"]
    mini = (1 - me.MARGE_ALERTE) / p
    return (f"{pe.libelle_pari(code, m)} — {pe.fmt_pct(p)} au marché ({pe.fmt_pct(me.prudente(p))} prudent), "
            f"juste prix {1 / p:.2f}, **cote mini {mini:.2f}**")


def rapport(jour, juges, avec_actu):
    L = [f"# Programme du {jour.strftime('%d/%m/%Y')} — toutes les rencontres, jugées avec la méthode", ""]
    avec_cote = [d for d in juges if d["opts"]]
    L.append(f"{len(juges)} rencontres trouvées sur ESPN, dont {len(avec_cote)} avec des cotes DraftKings. "
             f"Football : matchs du {jour.strftime('%d/%m')} (heure de Paris) ; sports US : la nuit du "
             f"{jour.strftime('%d/%m')} au {(jour + timedelta(days=1)).strftime('%d/%m')} (heure de Paris).")
    L.append(f"Cotes relevées le {pe.vers_paris(pe.maintenant_utc()).strftime('%d/%m à %H:%M')} (heure de Paris). "
             f"« Cote mini » = la cote en dessous de laquelle le bookmaker garde plus de 3 % (R7) : en dessous, "
             f"on saute la sélection.")
    L.append("")
    ok = [d for d in juges if d["verdict"] in ("✅", "⚠️")]
    L.append(f"## ✅ Les sélections qui passent la méthode ({len(ok)})")
    L.append("")
    if not ok:
        L.append("Aucune : demain, la méthode dit de ne rien jouer.")
    for d in ok:
        m = d["m"]
        L.append(f"- {d['verdict']} **{heure(m)} — {m['domicile']} – {m['exterieur']}** ({m['competition']}) : "
                 + ligne_choix(d))
        for a in d["alertes"][:4]:
            L.append(f"    - ⚠️ {a}")
        if not m.get("deux_issues"):
            L.append("    - ℹ️ composition à vérifier 1 h avant le coup d'envoi (R8)")
    L.append("")
    plus_sur, mieux = tickets_conformes([d for d in ok])
    if plus_sur:
        L.append("## 🎟️ Tickets conformes")
        L.append("")
        for titre, (juste, pp, combo) in (("Le plus sûr", plus_sur), ("Le mieux payé (3 sélections au plus)", mieux)):
            L.append(f"**{titre}** : cote juste ≈ {juste:.2f}, chance prudente {pe.fmt_pct(pp)}")
            for c in sorted(combo, key=lambda c: c["m"]["debut_utc"]):
                m = c["m"]
                L.append(f"  - {heure(m)} {m['domicile']} – {m['exterieur']} : {pe.libelle_pari(c['choix'][0], m)} "
                         f"(cote mini {(1 - me.MARGE_ALERTE) / c['choix'][2]:.2f})")
            L.append("")
        L.append("Mise : 1 à 2 % du budget de jeu (R9). Relancer l'analyse 1 h avant chaque match (R8).")
        L.append("")
    L.append("## ❌ Écartées par un drapeau rouge")
    L.append("")
    rouges = [d for d in juges if d["choix"] and d["verdict"] == "❌"]
    for d in rouges:
        m = d["m"]
        L.append(f"- {heure(m)} {m['domicile']} – {m['exterieur']} ({m['competition']}) : "
                 f"{pe.libelle_pari(d['choix'][0], m)} {pe.fmt_pct(d['choix'][2])} → {d['raison']}")
    if not rouges:
        L.append("- aucune")
    L.append("")
    L.append("## Toutes les autres rencontres (aucune sélection à 75 %)")
    L.append("")
    par_comp = {}
    for d in juges:
        if d["choix"] is None:
            par_comp.setdefault(d["m"]["competition"], []).append(d)
    for comp, ds in par_comp.items():
        L.append(f"**{comp}**")
        for d in ds:
            m = d["m"]
            if d.get("favori"):
                code, _, p, _ = d["favori"]
                fav = f"favori {m['domicile'] if code == '1' else m['exterieur']} {pe.fmt_pct(p)}"
            else:
                fav = "pas de cote"
            L.append(f"- {heure(m)} {m['domicile']} – {m['exterieur']} : {fav} — {d.get('raison', '')}")
        L.append("")
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    demain = pe.vers_paris(pe.maintenant_utc()).date() + timedelta(days=1)
    ap.add_argument("--jour", default=demain.isoformat(), help="AAAA-MM-JJ (défaut : demain)")
    ap.add_argument("--ligues", default="tout", help="codes ou groupes (usa, foot, tout) ; défaut : tout")
    ap.add_argument("--sans-actu", action="store_true", help="ne pas lire l'actualité ESPN (plus rapide)")
    ap.add_argument("--depuis", type=int, default=6,
                    help="football : premier coup d'envoi accepté (heure de Paris, défaut 6 h ; les matchs "
                         "d'Amérique du Sud de 0 h à 5 h appartiennent à la soirée de la veille)")
    ap.add_argument("--out", default=None, help="fichier Markdown (défaut : pronostics/programme_<jour>.md)")
    args = ap.parse_args()
    pe.METHODE_DEMARGE = "puissance"
    jour = date.fromisoformat(args.jour)
    ligues = [l for l in pe.developper_ligues(args.ligues) if l not in ("mlb", "wnba")]
    juges = []
    for m in matchs_du_jour(jour, ligues):
        if m["etat"] != "pre":
            continue
        if not m.get("deux_issues") and m["debut_paris"].hour < args.depuis:
            continue
        juges.append(juger(m, not args.sans_actu))
    txt = rapport(jour, juges, not args.sans_actu)
    out = args.out or os.path.join(ICI, "pronostics", f"programme_{jour.isoformat()}.md")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        f.write(txt + "\n")
    print(txt)
    print(f"\nÉcrit : {out}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
