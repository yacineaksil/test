#!/usr/bin/env python3
"""Reconstitution détaillée d'un match de football à partir des données ESPN :
systèmes de jeu, compos, style de chaque équipe (possession, jeu direct,
centres, pressing, contres, coups de pied arrêtés), carte des tirs, temps forts
par quart d'heure, joueurs clés et déroulé des buts.

Limite assumée : pas de vidéo ni de données de suivi des joueurs (positions,
courses). Tout vient des statistiques officielles et du commentaire action par
action publiés par ESPN.

Usage : python3 analyse_match.py esp.1 2026-11-28 "Real Madrid" "Alavés" [...]
        python3 analyse_match.py --ticket tickets/fichier.json --out analyses/x.md
"""
import argparse
import json
import os
import re
import sys
from collections import Counter, defaultdict
from datetime import date

import paris_espn as pe

ZONES = [
    ("six yard box", "dans les 6 mètres"),
    ("very close range", "à bout portant"),
    ("centre of the box", "plein axe dans la surface"),
    ("left side of the box", "côté gauche de la surface"),
    ("right side of the box", "côté droit de la surface"),
    ("difficult angle", "angle fermé"),
    ("outside the box", "hors de la surface"),
    ("more than 35 yards", "de très loin (35 m+)"),
    ("penalty", "penalty"),
]
CONTEXTES = [
    ("fast break", "contre-attaque"),
    ("following a corner", "sur corner"),
    ("set piece", "sur coup de pied arrêté"),
    ("with a cross", "sur centre"),
    ("through ball", "sur passe en profondeur"),
    ("headed pass", "sur remise de la tête"),
]


def stat(team_stats, name, defaut=None):
    for s in team_stats:
        if s.get("name") == name:
            try:
                return float(s.get("displayValue"))
            except (TypeError, ValueError):
                return defaut
    return defaut


def minute(c):
    t = ((c.get("time") or {}).get("displayValue") or "").replace("'", " ")
    r = re.findall(r"\d+", t)
    return sum(int(x) for x in r[:2]) if r else None


def equipe_de(txt, noms):
    m = re.search(r"\(([^()]+)\)", txt)
    if m:
        for n in noms:
            if pe.similarite(m.group(1), n) >= 0.75:
                return n
    for motif in (r"^Corner,\s*([^.]+)\.", r"^Offside,\s*([^.]+)\.", r"^Substitution,\s*([^.]+)\."):
        m = re.search(motif, txt)
        if m:
            for n in noms:
                if pe.similarite(m.group(1), n) >= 0.75:
                    return n
    return None


def analyser(ligue, event_id):
    d = pe.get_json(pe.url_summary(ligue, event_id))
    comp = d["header"]["competitions"][0]
    cps = {c["homeAway"]: c for c in comp["competitors"]}
    dom, ext = cps["home"]["team"]["displayName"], cps["away"]["team"]["displayName"]
    noms = [dom, ext]
    score = (int(cps["home"].get("score") or 0), int(cps["away"].get("score") or 0))
    box = {t["team"]["displayName"]: t.get("statistics") or [] for t in (d.get("boxscore") or {}).get("teams") or []}
    # compos
    compos = {}
    for r in d.get("rosters") or []:
        nom = r["team"]["displayName"]
        xi = sorted([p for p in r.get("roster") or [] if p.get("starter")],
                    key=lambda p: int(p.get("formationPlace") or 99))
        joueurs = {}
        for p in r.get("roster") or []:
            st = {s["name"]: s.get("value") for s in p.get("stats") or []}
            joueurs[p["athlete"]["displayName"]] = {"poste": (p.get("position") or {}).get("abbreviation", ""),
                                                    "titulaire": p.get("starter"), "entre": p.get("subbedIn"),
                                                    "stats": st}
        compos[nom] = {"formation": r.get("formation"), "xi": [(p["athlete"]["displayName"],
                       (p.get("position") or {}).get("abbreviation", "")) for p in xi], "joueurs": joueurs}
    # commentaire
    tirs = {n: [] for n in noms}
    buts, cartons, changements = [], [], []
    tranches = {n: Counter() for n in noms}
    passeurs = {n: Counter() for n in noms}
    contextes = {n: Counter() for n in noms}
    mi_temps = None
    for c in sorted(d.get("commentary") or [], key=lambda c: c.get("sequence", 0)):
        txt = (c.get("text") or "").strip()
        mn = minute(c)
        if txt.startswith("First Half ends"):
            mi_temps = txt
        eq = equipe_de(txt, noms)
        if not eq:
            continue
        if txt.startswith("Attempt") or txt.startswith("Goal!") or ("hits the" in txt and ("post" in txt or "bar" in txt)):
            zone = next((fr for en, fr in ZONES if en in txt), "zone inconnue")
            pied = "de la tête" if "header" in txt else ("pied gauche" if "left footed" in txt else
                                                          "pied droit" if "right footed" in txt else "")
            joueur = re.search(r"(?:Goal!.*?\.\s*|Attempt \w+\.\s*|^)([^.()]+?)\s*\(", txt)
            issue = ("BUT" if txt.startswith("Goal!") else "cadré" if txt.startswith("Attempt saved") else
                     "contré" if txt.startswith("Attempt blocked") else "poteau" if "hits the" in txt else "non cadré")
            ctx = [fr for en, fr in CONTEXTES if en in txt]
            for x in ctx:
                contextes[eq][x] += 1
            a = re.search(r"Assisted by ([^.]+?)(?: with| following|\.|$)", txt)
            if a:
                passeurs[eq][a.group(1).strip()] += 1
            tirs[eq].append({"min": mn, "joueur": joueur.group(1).strip() if joueur else "?", "zone": zone,
                             "pied": pied, "issue": issue, "contexte": ctx,
                             "passeur": a.group(1).strip() if a else None})
            if mn is not None:
                tranches[eq][min(5, (mn - 1) // 15 if mn > 0 else 0)] += 1
            if issue == "BUT":
                buts.append((mn, eq, tirs[eq][-1], txt))
        if "yellow card" in txt or "red card" in txt or txt.startswith("Second yellow"):
            cartons.append((mn, eq, txt))
        if txt.startswith("Substitution,"):
            changements.append((mn, eq, txt))
    gi = d.get("gameInfo") or {}
    return {"dom": dom, "ext": ext, "score": score, "box": box, "compos": compos, "tirs": tirs, "buts": buts,
            "cartons": cartons, "changements": changements, "tranches": tranches, "passeurs": passeurs,
            "contextes": contextes, "mi_temps": mi_temps,
            "stade": ((gi.get("venue") or {}).get("fullName")), "affluence": gi.get("attendance"),
            "statut": comp["status"]["type"].get("description")}


def style(nom, a, adv):
    s, o = a["box"].get(nom) or [], a["box"].get(adv) or []
    poss = stat(s, "possessionPct", 50) or 50
    passes, passes_ok = stat(s, "totalPasses", 0) or 0, stat(s, "accuratePasses", 0) or 0
    longs = stat(s, "totalLongBalls", 0) or 0
    centres = stat(s, "totalCrosses", 0) or 0
    tacles = stat(s, "totalTackles", 0) or 0
    fautes = stat(s, "foulsCommitted", 0) or 0
    inter = stat(s, "interceptions", 0) or 0
    tirs = a["tirs"][nom]
    traits = []
    if poss >= 60 and passes and passes_ok / passes >= 0.85:
        traits.append(f"possession et construction patiente ({poss:.0f} % du ballon, {100 * passes_ok / passes:.0f} % de passes réussies)")
    elif poss <= 42:
        traits.append(f"bloc bas, laisse le ballon ({poss:.0f} % de possession)")
    if passes and longs / max(passes, 1) >= 0.12:
        traits.append(f"jeu direct ({longs:.0f} longs ballons sur {passes:.0f} passes)")
    if centres >= 20:
        ok = stat(s, "accurateCrosses", 0) or 0
        traits.append(f"beaucoup de centres ({centres:.0f}, dont {ok:.0f} réussis)")
    if tacles + inter >= 30 or fautes >= 15:
        traits.append(f"agressif à la récupération ({tacles:.0f} tacles, {inter:.0f} interceptions, {fautes:.0f} fautes)")
    ctx = a["contextes"][nom]
    if ctx.get("contre-attaque"):
        traits.append(f"dangereux en contre ({ctx['contre-attaque']} occasion(s) en contre-attaque)")
    cpa = ctx.get("sur corner", 0) + ctx.get("sur coup de pied arrêté", 0)
    if cpa >= 3:
        traits.append(f"s'appuie sur les coups de pied arrêtés ({cpa} tirs après corner ou coup franc)")
    dans = sum(1 for t in tirs if t["zone"] in ("dans les 6 mètres", "à bout portant", "plein axe dans la surface",
                                                    "côté gauche de la surface", "côté droit de la surface", "angle fermé", "penalty"))
    loin = sum(1 for t in tirs if t["zone"] in ("hors de la surface", "de très loin (35 m+)"))
    if tirs and loin >= dans and loin >= 5:
        traits.append(f"frappe beaucoup de loin ({loin} tirs hors de la surface sur {len(tirs)})")
    return traits or ["profil équilibré, sans trait dominant"]


def rapport(a, pari=None):
    dom, ext = a["dom"], a["ext"]
    L = [f"## {dom} {a['score'][0]}-{a['score'][1]} {ext}"]
    if pari:
        L.append(f"*Pari du ticket : {pari}*")
    infos = [x for x in (a["stade"], f"{a['affluence']:,} spectateurs".replace(",", " ") if a["affluence"] else None,
                         a["mi_temps"].replace("First Half ends, ", "Mi-temps : ") if a["mi_temps"] else None) if x]
    if infos:
        L.append(" · ".join(infos))
    L.append("")
    # compos
    for n in (dom, ext):
        c = a["compos"].get(n)
        if c:
            L.append(f"**{n}** ({c['formation'] or '?'}) : " + ", ".join(f"{j} ({p})" for j, p in c["xi"]))
    L.append("")
    # stats
    sd, se = a["box"].get(dom) or [], a["box"].get(ext) or []
    lignes = [("Possession (%)", "possessionPct"), ("Tirs", "totalShots"), ("Tirs cadrés", "shotsOnTarget"),
              ("Passes", "totalPasses"), ("Passes réussies", "accuratePasses"), ("Centres", "totalCrosses"),
              ("Longs ballons", "totalLongBalls"), ("Tacles", "totalTackles"), ("Interceptions", "interceptions"),
              ("Corners", "wonCorners"), ("Fautes", "foulsCommitted"), ("Hors-jeu", "offsides"),
              ("Arrêts du gardien", "saves"), ("Cartons jaunes", "yellowCards"), ("Cartons rouges", "redCards")]
    L.append(f"| | {dom} | {ext} |")
    L.append("|---|---|---|")
    for lib, k in lignes:
        v1, v2 = stat(sd, k), stat(se, k)
        if v1 is None and v2 is None:
            continue
        f = (lambda v: "—" if v is None else (f"{v:.0f}" if k != "possessionPct" else f"{v:.1f}"))
        L.append(f"| {lib} | {f(v1)} | {f(v2)} |")
    L.append("")
    # style
    L.append("**Style observé**")
    for n, adv in ((dom, ext), (ext, dom)):
        L.append(f"- {n} : " + " ; ".join(style(n, a, adv)))
    L.append("")
    # tirs par zone
    L.append("**Carte des tirs** (où et comment)")
    for n in (dom, ext):
        z = Counter(t["zone"] for t in a["tirs"][n])
        issues = Counter(t["issue"] for t in a["tirs"][n])
        tetes = sum(1 for t in a["tirs"][n] if t["pied"] == "de la tête")
        if a["tirs"][n]:
            L.append(f"- {n} : {len(a['tirs'][n])} tirs — " + ", ".join(f"{v} {k}" for k, v in z.most_common()) +
                     f" | issues : " + ", ".join(f"{v} {k}" for k, v in issues.most_common()) +
                     (f" | {tetes} de la tête" if tetes else ""))
    L.append("")
    # temps forts
    L.append("**Temps forts (tirs par quart d'heure)**")
    noms_t = ["0-15", "16-30", "31-45", "46-60", "61-75", "76-90+"]
    L.append("| | " + " | ".join(noms_t) + " |")
    L.append("|---|" + "---|" * 6)
    for n in (dom, ext):
        L.append(f"| {n} | " + " | ".join(str(a["tranches"][n].get(i, 0)) for i in range(6)) + " |")
    L.append("")
    # buts
    if a["buts"]:
        L.append("**Les buts**")
        for mn, eq, t, txt in sorted(a["buts"], key=lambda x: (x[0] or 0)):
            det = ", ".join(x for x in (t["pied"], t["zone"], *(t["contexte"] or [])) if x and x != "zone inconnue")
            L.append(f"- {mn}' **{t['joueur']}** ({eq}) — {det}" + (f", passe de {t['passeur']}" if t["passeur"] else ""))
        L.append("")
    # joueurs clés
    L.append("**Joueurs clés**")
    for n in (dom, ext):
        c = a["compos"].get(n) or {"joueurs": {}}
        cles = []
        for j, info in c["joueurs"].items():
            st = info["stats"]
            score_j = 3 * (st.get("totalGoals") or 0) + 2 * (st.get("goalAssists") or 0) + \
                (st.get("shotsOnTarget") or 0) + 0.5 * (st.get("totalShots") or 0) + 0.3 * (st.get("foulsSuffered") or 0) + \
                0.5 * (st.get("saves") or 0)
            if score_j > 0:
                cles.append((score_j, j, st, info))
        cles.sort(key=lambda x: -x[0])
        txt = []
        for _, j, st, info in cles[:4]:
            bouts = []
            for k, lib in (("totalGoals", "but"), ("goalAssists", "passe déc."), ("totalShots", "tir"),
                           ("shotsOnTarget", "cadré"), ("foulsSuffered", "faute subie"), ("saves", "arrêt")):
                v = st.get(k) or 0
                if v:
                    bouts.append(f"{v:.0f} {lib}{'s' if v > 1 and lib not in ('passe déc.',) else ''}")
            txt.append(f"{j} ({info['poste']}{', entré en jeu' if info['entre'] else ''}) : " + ", ".join(bouts))
        L.append(f"- {n} : " + " · ".join(txt) if txt else f"- {n} : —")
    L.append("")
    # changements et cartons
    if a["changements"]:
        chg = []
        for mn, eq, t in a["changements"]:
            m2 = re.search(r"Substitution, [^.]+\. (.+?) replaces (.+?)(?: because of an injury)?\.?$", t)
            chg.append(f"{mn}' {m2.group(1)} remplace {m2.group(2)}" + (" (blessure)" if "injury" in t else "")
                       if m2 else f"{mn}' {t}")
        L.append("**Changements** : " + " ; ".join(chg))
    if a["cartons"]:
        L.append("**Cartons** : " + " ; ".join(f"{mn}' {t.split(' is shown')[0].split('Second yellow card to ')[-1]}"
                                             f" ({'2e jaune' if 'Second yellow' in t else 'rouge' if 'red card' in t else 'jaune'})"
                                             for mn, eq, t in a["cartons"]))
    L.append("")
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("match", nargs="*", help="ligue date domicile exterieur")
    ap.add_argument("--ticket", default=None)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    cibles = []
    if args.ticket:
        t = json.load(open(args.ticket, encoding="utf-8"))
        for s in t["selections"]:
            cibles.append((s["ligue"], s["date"], s["domicile"], s["exterieur"], s.get("pari_affiche") or s["pari"]))
    if args.match:
        x = args.match
        cibles.append((x[0], x[1], x[2], x[3], None))
    sorties = []
    for lg, d, h, a_, pari in cibles:
        m, _ = pe.trouver_match(lg, date.fromisoformat(d), h, a_)
        if not m:
            sorties.append(f"## {h} - {a_} : match introuvable\n")
            continue
        sorties.append(rapport(analyser(lg, m["id"]), pari))
    txt = "\n".join(sorties)
    if args.out:
        os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(txt)
    print(txt)
    return 0


if __name__ == "__main__":
    sys.exit(main())
