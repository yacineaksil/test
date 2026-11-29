#!/usr/bin/env python3
"""Bilan global de tout ce qui a été joué ou conseillé (dossier tickets/).

Chaque sélection est réglée avec les résultats ESPN, puis comparée à sa probabilité
réelle au moment du pari (cotes du marché, marge du bookmaker retirée). Le bilan
répond à trois questions :
  1. les probabilités annoncées étaient-elles justes (calibration) ?
  2. quels types de paris passent, lesquels coûtent cher ?
  3. pourquoi les tickets perdent-ils (nombre de sélections, rotation, marché) ?

Usage :
  python3 bilan_global.py                 # écrit bilans/bilan_global.md
  python3 bilan_global.py --out autre.md
"""
import argparse
import glob
import json
import math
import os
import re
import sys
from collections import defaultdict

import paris_espn as pe
import ticket_analyse as ta
import marches_derives as md
import methode

ICI = os.path.dirname(os.path.abspath(__file__))
DOSSIER = os.path.join(ICI, "tickets")
EXCLUS = {"cotes_avant_match.json"}
# tickets montrés par l'utilisateur (captures 1xBet) ; le reste vient du robot,
# sauf mention « origine » dans le fichier
UTILISATEUR = {"ticket_2026-11-25.json", "projet_A_2026-11-28.json",
               "projet_B_2026-11-28.json", "ticket_2026-11-28_soir.json"}
GRANDS = {"eng.1", "esp.1", "ita.1", "ger.1", "fra.1"}
_RE_COMBI = re.compile(r"^(1X|1N|X2|N2|12|1|2)\s*\+\s*([+-]?)(\d+(?:\.\d+)?)$")


def charger_tickets():
    res = []
    for chemin in sorted(glob.glob(os.path.join(DOSSIER, "*.json"))):
        nom = os.path.basename(chemin)
        if nom in EXCLUS or nom.startswith("test_"):
            continue
        with open(chemin, encoding="utf-8") as f:
            t = json.load(f)
        sous = t["tickets"] if "tickets" in t else [t]
        for i, s in enumerate(sous, 1):
            origine = s.get("origine") or t.get("origine") or (
                "utilisateur" if nom in UTILISATEUR else "robot")
            res.append({
                "fichier": nom if len(sous) == 1 else f"{nom} n°{i}",
                "description": s.get("description") or t.get("description") or nom,
                "origine": origine,
                # générateur : seul le ticket n°1 a été recommandé, les autres sont des variantes
                "variante": nom.startswith("genere_") and not nom.endswith("_ticket1.json"),
                "selections": s["selections"],
                "cote_totale": s.get("cote_totale") or t.get("cote_totale"),
            })
    return res


def _cle(sel):
    return (sel["ligue"], sel["date"], sel["domicile"].lower(), sel["exterieur"].lower(), sel["pari"])


def _probas_ref(m, snap):
    """Cotes d'avant-match (photo si elle existe, sinon cotes ESPN) -> (cotes, probas)."""
    cotes = (snap.get(m["id"]) or {}).get("cotes") or m.get("cotes")
    return cotes, (pe.probas_marche(cotes) if cotes else {})


def _poisson(m, snap, cond):
    cotes, probas = _probas_ref(m, snap)
    if not probas or "1" not in probas or "N" not in probas:
        return None
    lam = ta.buts_attendus(probas, (cotes or {}).get("ligne"))
    return md.proba_grille(*lam, cond) if lam else None


def _cond_resultat(code):
    return {"1": lambda h, a: h > a, "2": lambda h, a: a > h, "12": lambda h, a: h != a,
            "1X": lambda h, a: h >= a, "1N": lambda h, a: h >= a,
            "X2": lambda h, a: a >= h, "N2": lambda h, a: a >= h}[code]


def regler(selections):
    """Analyse (ticket_analyse) + compléments : marchés dérivés et totaux hors ligne du marché."""
    t = {"description": "bilan global", "cote_totale": 1.0, "selections": selections}
    res = ta.analyser(t, avec_actu=False)
    snap = ta.charger_snapshot()
    derives = []
    for i, r in enumerate(res):
        sel, m = r["sel"], r.get("match")
        if m is None:
            continue
        deux = pe.est_deux_issues(sel["ligue"])
        h, a = m["score"]
        combi = _RE_COMBI.match(sel["pari"].replace(" ", ""))
        if combi and not deux:
            # « 1X + plus de 2,5 buts » : résultat ET total
            cr = _cond_resultat(combi.group(1))
            x, plus = float(combi.group(3)), combi.group(2) != "-"
            cond = (lambda h_, a_, cr=cr, x=x, plus=plus:
                    cr(h_, a_) and ((h_ + a_ > x) if plus else (h_ + a_ < x)))
            r["code"] = f"{combi.group(1)}+{'+' if plus else '-'}{combi.group(3)}"
            r["p_depart"] = _poisson(m, snap, cond) or r.get("p_depart")
            r["source"] = "Poisson calé sur le marché"
            if m["termine"]:
                r["etat"] = "gagne" if cond(h, a) else "perdu"
            continue
        if pe.type_pari(r["code"], deux) is None:
            derives.append(i)
            continue
        if (not deux and pe.type_pari(r["code"], False) == "total"
                and str(r.get("source", "")).startswith("estimée depuis ta cote")):
            # total sur une autre ligne que celle du marché : loi de Poisson calée sur le marché
            x = float(r["code"][1:])
            cond = (lambda h_, a_, x=x: h_ + a_ > x) if r["code"][0] == "+" else (lambda h_, a_, x=x: h_ + a_ < x)
            p = _poisson(m, snap, cond)
            if p:
                r["p_depart"], r["source"] = p, "Poisson calé sur le marché"
    if derives:
        t2 = {"selections": [selections[i] for i in derives]}
        for i, r2 in zip(derives, md.analyser_ticket(t2, sims=20000, avec_actu=False)):
            r = res[i]
            r["code"], r["p_depart"] = r2["code"], r2.get("p")
            r["source"] = r2.get("source", "")
            if r2.get("etat") in ("gagne", "perdu", "en_cours", "a_venir"):
                r["etat"] = r2["etat"]
            m = r.get("match")
            if m is not None and not r["p_depart"]:
                # match terminé : ESPN ne publie plus les cotes, on repart de la photo d'avant-match
                cotes, probas = _probas_ref(m, snap)
                if probas and "1" in probas and "N" in probas:
                    lam = ta.buts_attendus(probas, (cotes or {}).get("ligne"))
                    cond = md.condition(r["code"])
                    if cond and lam:
                        r["p_depart"] = md.proba_grille(*lam, cond)
                    elif lam and r["code"].endswith("2UP"):
                        r["p_depart"] = md.proba_2up(r["code"][0], *lam, sims=20000)
                    r["source"] = "Poisson calé sur le marché (photo d'avant-match)"
    return res


def type_pari(code, deux):
    base, _ = pe.decomposer_code(code or "")
    if deux:
        t = pe.type_pari(code, True)
        return {"ml": "Vainqueur (sport US)", "total": "Total de points (sport US)",
                "handicap": "Handicap (sport US)",
                "3issues": "Temps réglementaire (sport US)"}.get(t, "Autre (sport US)")
    if "BTTS" in base and base != "BTTS":
        return "Combiné résultat + les deux marquent"
    if base == "BTTS":
        return "Les deux équipes marquent"
    if base.endswith("2UP"):
        return "Victoire « 2 buts d'avance »"
    if "+" in base[1:] or "-" in base[1:]:
        return "Combiné résultat + buts"
    if base in ("1", "2"):
        return "Victoire sèche"
    if base in ("1N", "N2"):
        return "Double chance"
    if base == "N":
        return "Match nul"
    if base.startswith("+"):
        return "Plus de … buts"
    if base.startswith("-"):
        return "Moins de … buts"
    return "Autre"


def tranche(p):
    for lo, hi, nom in ((0, .4, "moins de 40 %"), (.4, .5, "40–50 %"), (.5, .6, "50–60 %"),
                        (.6, .7, "60–70 %"), (.7, .8, "70–80 %"), (.8, .9, "80–90 %"),
                        (.9, 1.01, "90 % et plus")):
        if lo <= p < hi:
            return nom
    return "?"


def pct(x):
    return f"{100 * x:.0f} %"


def construire(tickets):
    uniques, ordre = {}, []
    for t in tickets:
        for s in t["selections"]:
            k = _cle(s)
            if k not in uniques:
                uniques[k] = s
                ordre.append(k)
    print(f"{len(tickets)} tickets, {len(ordre)} sélections différentes : réglage avec ESPN…", file=sys.stderr)
    res = regler([uniques[k] for k in ordre])
    par_cle = dict(zip(ordre, res))

    # qui a choisi la sélection : l'utilisateur si elle figure sur un de ses tickets
    choisi_par = defaultdict(set)
    for t in tickets:
        for s in t["selections"]:
            choisi_par[_cle(s)].add(t["origine"])
    for k, r in par_cle.items():
        r["origine_point"] = ("Ticket de l'utilisateur" if "utilisateur" in choisi_par[k]
                              else "Proposée par le robot")

    # une même sélection écrite avec deux orthographes = un seul point de données
    points, vus = [], set()
    for k in ordre:
        r = par_cle[k]
        m = r.get("match")
        ident = (m["id"], r["code"]) if m else k
        r["ident"] = ident
        if ident in vus:
            continue
        vus.add(ident)
        points.append(r)
    return tickets, par_cle, points


def stats_groupes(points, cle_fn):
    g = defaultdict(lambda: [0, 0, 0.0, 0.0, 0])  # n, gagnés, somme p, somme valeur, n valeur
    for r in points:
        k = cle_fn(r)
        if k is None:
            continue
        x = g[k]
        x[0] += 1
        x[1] += r["etat"] == "gagne"
        x[2] += r["p_depart"]
        if r.get("valeur") is not None and "marché" in str(r.get("source", "")):
            x[3] += r["valeur"]
            x[4] += 1
    return g


def table_groupes(g, titre, ordre=None):
    L = [f"| {titre} | Sélections | Gagnées | Attendu (marché) | Écart |", "|---|:-:|:-:|:-:|:-:|"]
    cles = ordre or sorted(g, key=lambda k: -g[k][0])
    for k in cles:
        if k not in g:
            continue
        n, w, sp, _, _ = g[k]
        L.append(f"| {k} | {n} | {w} ({pct(w / n)}) | {sp:.1f} ({pct(sp / n)}) | {w - sp:+.1f} |")
    return "\n".join(L)


def rapport(tickets, par_cle, points):
    L = ["# Bilan global — tout ce qui a été joué ou conseillé", ""]
    regles = [r for r in points if r.get("etat") in ("gagne", "perdu") and r.get("p_depart")]
    marche = [r for r in regles if "marché" in str(r.get("source", ""))]
    en_cours = [r for r in points if r.get("etat") in ("a_venir", "en_cours")]
    L.append(f"Généré par `bilan_global.py` à partir de {len(tickets)} tickets du dossier `tickets/` "
             f"({len(points)} sélections différentes : {len(regles)} réglées, {len(en_cours)} pas encore jouées, "
             f"{len(points) - len(regles) - len(en_cours)} remboursées, annulées ou introuvables).")
    L.append("Probabilité « attendue » = cote du marché (DraftKings via ESPN) au moment du pari, marge retirée ; "
             "pour les marchés que DraftKings ne publie pas (double chance hors 1N2, les deux marquent, "
             "totaux sur une autre ligne), loi de Poisson calée sur ces cotes.")
    L.append("")

    # 1. calibration
    L.append("## 1. Les probabilités annoncées étaient-elles justes ?")
    L.append("")
    n, w = len(regles), sum(r["etat"] == "gagne" for r in regles)
    sp = sum(r["p_depart"] for r in regles)
    brier = sum((r["p_depart"] - (r["etat"] == "gagne")) ** 2 for r in regles) / max(n, 1)
    L.append(f"- **{n} sélections réglées : {w} gagnées ({pct(w / n)}) pour {sp:.1f} attendues ({pct(sp / n)}).** "
             f"Score de Brier {brier:.3f} (0 = parfait ; 0,25 = pile ou face).")
    if marche:
        nm, wm = len(marche), sum(r["etat"] == "gagne" for r in marche)
        spm = sum(r["p_depart"] for r in marche)
        L.append(f"- Cotes du marché directement publiées : {wm}/{nm} gagnées ({pct(wm / nm)}) "
                 f"pour {pct(spm / nm)} attendu.")
    L.append("")
    ordre_t = ["moins de 40 %", "40–50 %", "50–60 %", "60–70 %", "70–80 %", "80–90 %", "90 % et plus"]
    L.append(table_groupes(stats_groupes(regles, lambda r: tranche(r["p_depart"])),
                           "Probabilité annoncée", ordre_t))
    L.append("")

    # 2. types de paris
    L.append("## 2. Par type de pari")
    L.append("")
    g = stats_groupes(regles, lambda r: type_pari(r["code"], pe.est_deux_issues(r["sel"]["ligue"])))
    L.append(table_groupes(g, "Type de pari"))
    L.append("")
    vals = [r["valeur"] for r in regles if r.get("valeur") is not None and "marché" in str(r.get("source", ""))]
    if vals:
        L.append(f"- Prix payé : en moyenne, la cote jouée rapporte **{100 * sum(vals) / len(vals):+.1f} %** "
                 f"par rapport au juste prix ({len(vals)} sélections avec cote de marché) : c'est la marge du bookmaker.")
    L.append("")
    gs = stats_groupes(regles, lambda r: "Sports US" if pe.est_deux_issues(r["sel"]["ligue"]) else "Football")
    L.append(table_groupes(gs, "Sport"))
    L.append("")

    def niveau(r):
        lg = r["sel"]["ligue"]
        if pe.est_deux_issues(lg):
            return None
        if lg.startswith("uefa."):
            return "Coupes d'Europe"
        if lg in GRANDS:
            return "5 grands championnats (D1)"
        return "Autres championnats (D2, D3, petits pays, MLS…)"
    L.append(table_groupes(stats_groupes(regles, niveau), "Football : niveau de la compétition"))
    L.append("")
    L.append(table_groupes(stats_groupes(regles, lambda r: r.get("origine_point")),
                           "Qui a choisi la sélection"))
    L.append("")
    jours = sorted({r["sel"]["date"] for r in regles})
    L.append(table_groupes(stats_groupes(regles, lambda r: r["sel"]["date"]), "Jour du match", jours))
    L.append("")

    # 3. signaux
    L.append("## 3. Les signaux d'avant-match ont-ils compté ?")
    L.append("")

    def rot(r):
        x = r.get("rotation")
        if not x:
            return None
        c = x["communs"]
        return "favori à forte rotation (≤ 5/11 titulaires habituels)" if c <= 5 else (
            "rotation partielle (6–7/11)" if c <= 7 else "équipe type (≥ 8/11)")
    gr = stats_groupes(regles, rot)
    if gr:
        L.append(table_groupes(gr, "Composition du favori joué"))
        L.append("")
        forts = [r for r in regles if r.get("rotation") and r["rotation"]["communs"] <= 5]
        for r in forts:
            m = r["match"]
            L.append(f"  - {m['domicile']} {m['score'][0]}-{m['score'][1]} {m['exterieur']} : "
                     f"{pe.libelle_pari(r['code'], m)} ({r['rotation']['communs']}/11, {pct(r['p_depart'])}) → "
                     f"{'✅' if r['etat'] == 'gagne' else '❌'}")
        L.append("")

    def derive(r):
        o, c = r.get("cote_ouverture"), r.get("cote_marche")
        if not o or not c or (r.get("match") or {}).get("deux_issues"):
            return None
        q = c / o
        return ("cote en hausse de 3 % ou plus (le marché y croit moins)" if q >= 1.03 else
                "cote en baisse de 3 % ou plus (le marché y croit plus)" if q <= 0.97 else "cote stable")
    gd = stats_groupes(regles, derive)
    if gd:
        L.append(table_groupes(gd, "Mouvement de la cote avant le match (football)"))
        L.append("")

    # 4. tickets
    L.append("## 4. Les tickets")
    L.append("")
    lignes, groupes = [], defaultdict(lambda: [0, 0, 0.0])
    for t in tickets:
        rs = [par_cle[_cle(s)] for s in t["selections"]]
        etats = [r.get("etat") for r in rs]
        if any(e == "perdu" for e in etats):
            statut = "❌ perdu"
        elif all(e in ("gagne", "rembourse", "annule") for e in etats):
            statut = "✅ gagné"
        else:
            statut = "⏳ en cours"
        ps = [r.get("p_depart") for r in rs]
        p = math.prod(ps) if all(ps) else None
        cote = t.get("cote_totale") or math.prod(s["cote"] for s in t["selections"])
        ok = sum(e == "gagne" for e in etats)
        lignes.append((t, len(rs), cote, p, statut, ok))
        if t["variante"] or statut.startswith("⏳"):
            continue
        n_sel = len(rs)
        cat = ("1 sélection" if n_sel == 1 else "2–3 sélections" if n_sel <= 3 else
               "4–6 sélections" if n_sel <= 6 else "7–10 sélections" if n_sel <= 10 else "11 sélections et plus")
        x = groupes[cat]
        x[0] += 1
        x[1] += statut.startswith("✅")
        x[2] += p or 0
    L.append("| Taille du ticket | Tickets réglés | Gagnés | Gagnés attendus |")
    L.append("|---|:-:|:-:|:-:|")
    for cat in ("1 sélection", "2–3 sélections", "4–6 sélections", "7–10 sélections", "11 sélections et plus"):
        if cat in groupes:
            n_, w_, e_ = groupes[cat]
            L.append(f"| {cat} | {n_} | {w_} | {e_:.1f} |")
    L.append("")
    L.append("(Variantes du générateur exclues : seul le ticket n°1 de chaque génération a été recommandé.)")
    L.append("")
    L.append("| Ticket | Origine | Sélections | Cote | Chance au départ | Résultat |")
    L.append("|---|---|:-:|:-:|:-:|---|")
    for t, n_sel, cote, p, statut, ok in lignes:
        if t["variante"]:
            continue
        chance = f"1 sur {1 / p:.0f}" if p and p < 0.5 else (pct(p) if p else "?")
        L.append(f"| {t['description']} | {t['origine']} | {n_sel} | {cote:.2f} | {chance} | "
                 f"{statut} ({ok}/{n_sel}) |")
    L.append("")

    # rendement à mise fixe
    L.append("### Rendement à mise fixe (1 unité par ticket ou par sélection)")
    L.append("")
    regles_t = [x for x in lignes if not x[0]["variante"] and not x[4].startswith("⏳")]
    if regles_t:
        retour = sum(c for (_, _, c, _, st, _) in regles_t if st.startswith("✅"))
        L.append(f"- **Tickets recommandés ou joués** ({len(regles_t)}) : {retour:.1f} unités récupérées pour "
                 f"{len(regles_t)} misées ({100 * (retour / len(regles_t) - 1):+.0f} %).")
    simples = [r for r in regles if r["sel"].get("cote")]
    if simples:
        ret = sum(r["sel"]["cote"] for r in simples if r["etat"] == "gagne")
        L.append(f"- **Chaque sélection jouée seule** ({len(simples)}) : {ret:.1f} unités pour {len(simples)} misées "
                 f"({100 * (ret / len(simples) - 1):+.0f} %).")
    L.append("")

    # 6. la méthode, appliquée après coup
    L.append("## 6. Si la méthode (REGLES.md) avait été appliquée depuis le 25/11")
    L.append("")
    L.append("Attention : les règles ont été écrites à partir de ces mêmes résultats. Ce tableau vérifie qu'elles "
             "sont cohérentes ; il ne prouve pas qu'elles gagneront à l'avenir. Il faudra le refaire sur les "
             "prochains jours.")
    L.append("")
    ok_sel = [r for r in regles if not any(n == "❌" for n, _, _ in methode.juger_selection(r, avec_actu=False))]
    ko_sel = [r for r in regles if r not in ok_sel]
    for nom, grp in (("Sélections conformes", ok_sel), ("Sélections refusées par la méthode", ko_sel)):
        if grp:
            w_ = sum(r["etat"] == "gagne" for r in grp)
            e_ = sum(r["p_depart"] for r in grp)
            L.append(f"- {nom} : {len(grp)}, gagnées {w_} ({pct(w_ / len(grp))}), attendu {e_:.1f} ({pct(e_ / len(grp))})")
    L.append("")
    L.append("| Ticket | Verdict | Ce que la méthode aurait joué | Résultat |")
    L.append("|---|:-:|---|:-:|")
    gagnes_m, joues_m, retour_m, deja = 0, 0, 0.0, set()
    for t, n_sel, cote, p, statut, ok in lignes:
        if t["variante"] or statut.startswith("⏳"):
            continue
        rs = [par_cle[_cle(s)] for s in t["selections"]]
        if any(r.get("match") is None for r in rs):
            continue
        J = methode.juger_ticket(rs, avec_actu=False)
        if J["conforme"]:
            sel = [rs[i] for i in J["conforme"]]
            etats = [r.get("etat") for r in sel]
            c_m = math.prod(r["sel"]["cote"] for r in sel)
            res_m = ("❌" if "perdu" in etats else
                     "✅" if all(e in ("gagne", "rembourse", "annule") for e in etats) else "⏳")
            ens = frozenset(r["ident"] for r in sel)
            txt = f"{len(sel)} sél., cote {c_m:.2f}, chance prudente {pct(J['p_conforme'])}"
            if ens in deja:
                txt += " (déjà compté plus haut)"
            else:
                deja.add(ens)
                joues_m += 1
                gagnes_m += res_m == "✅"
                retour_m += c_m if res_m == "✅" else 0
        else:
            res_m, txt = "—", "rien (aucune sélection conforme)"
        L.append(f"| {t['description']} | {J['verdict'][0]} | {txt} | {res_m} |")
    L.append("")
    if joues_m:
        L.append(f"- Versions « méthode » différentes : {gagnes_m} gagnées sur {joues_m} ; {retour_m:.1f} unités "
                 f"récupérées pour {joues_m} misées ({100 * (retour_m / joues_m - 1):+.0f} %).")
    L.append("")

    # 5. pertes
    L.append("## 7. Les sélections perdues")
    L.append("")
    L.append("| Match | Pari | Chance annoncée | Score |")
    L.append("|---|---|:-:|:-:|")
    for r in sorted((r for r in regles if r["etat"] == "perdu"), key=lambda r: -r["p_depart"]):
        m = r["match"]
        lib = md.libelle(r["code"], m) if r["code"] in md.LIBELLES else pe.libelle_pari(r["code"], m) \
            if pe.type_pari(r["code"], m.get("deux_issues")) else r["sel"]["pari"]
        L.append(f"| {m['domicile']} – {m['exterieur']} ({r['sel']['date'][8:10]}/{r['sel']['date'][5:7]}) | {lib} | "
                 f"{pct(r['p_depart'])} | {m['score'][0]}-{m['score'][1]} |")
    L.append("")
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default=os.path.join(ICI, "bilans", "bilan_global.md"))
    ap.add_argument("--demarge", choices=["proportionnelle", "puissance"], default="puissance")
    args = ap.parse_args()
    pe.METHODE_DEMARGE = args.demarge
    tickets, par_cle, points = construire(charger_tickets())
    txt = rapport(tickets, par_cle, points)
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        f.write(txt + "\n")
    print(txt)
    print(f"\nBilan écrit : {args.out}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
