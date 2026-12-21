#!/usr/bin/env python3
"""G1-Stichprobe bei n=19 (Lumens Nachforderung, 2026-12-20).

Zweck: Die naive, woertliche Referenzimplementierung (g1_reference.py,
Mengen statt Masken, Legalitaet und Spielende exakt nach Definition)
auf einer vorab festgelegten Stichprobe von n=19-Baeumen gegen die
Ergebnisdatei results1-n19.txt pruefen. Das adressiert die Fehlerklasse
"beide Hauptimplementierungen teilen dieselbe falsche
Definitionsinterpretation" bei n=19. Eine Stichprobe ist kein Beweis;
sie reduziert diese Fehlerklasse nur.

AUSWAHLVERFAHREN (vor jeder Berechnung festgelegt, keine Auswahl nach
Ergebniswerten ausser dem ausdruecklich dokumentierten Stratum S5):

Grundgesamtheit: alle 317.955 Zeilen von results1-n19.txt
(Kodierung + fuenf Werte gamma_Zg, gamma_g, gamma_tg, gamma, gamma_t).
Strukturelle Merkmale je Baum aus der Kodierung: Maximalgrad,
Durchmesser (zwei BFS, Baum), Blattzahl (Knoten vom Grad 1).

Strata (Pools duerfen ueberlappen; Auswahl in Reihenfolge S1..S6,
bereits gewaehlte Baeume werden uebersprungen):
  S1 pfadnah:            Durchmesser >= 16,            Quote 32
  S2 sternartig:         Maximalgrad >= 8,             Quote 32
  S3 kompakt:            Durchmesser <= 6,             Quote 32
  S4 stark verzweigt:    Blattzahl >= 9,               Quote 32
  S5 gamma_Zg-Abdeckung: je Wert gamma_Zg = 1..11
                         (Wert aus der Ergebnisdatei), Quote 4 je Wert
  S6 Hash-Zufall:        alle uebrigen Baeume,
                         Quote: Auffuellen auf 240 gesamt

Innerhalb jedes Stratum-Pools wird nach dem Hash-Schluessel
  H(enc) = SHA-256("g1-n19-sample-v1\\0" + enc)  (Hex, aufsteigend)
sortiert und von vorn genommen. Das ist eine deterministische
Pseudo-Zufallsauswahl mit festem Seed-String; kein RNG-Zustand,
vollstaendig reproduzierbar aus der Ergebnisdatei.

Berechnung: tree_values() aus g1_reference.py unveraendert
(inkl. der dort bereits vorhandenen lru_cache-Memoisation ueber
(Zustand, Zugrecht) -- dieselbe Rekursion, nur gecacht).
Verglichen werden alle fuenf Werte je Baum. Jede Abweichung wird
einzeln protokolliert und fuehrt zu Exit-Code 1.
--jobs K verteilt die Baeume nur auf K Prozesse (jeder Baum
unabhaengig, dieselbe Funktion); Auswahl und Semantik unveraendert,
nur die Fertigstellungsreihenfolge im Checkpoint kann abweichen.
Pilotmessung 2026-12-20 (erste Baeume je Stratum, sequenziell):
pfadnah ca. 24 s/Baum, sternartig ca. 9 s, kompakt ca. 11 s;
240 Baeume sequenziell waeren damit grob eine Stunde, daher
--jobs fuer den Gesamtlauf.

Wiederaufnahme: Ergebnisse werden zeilenweise in
g1-n19-sample-results.jsonl angehaengt (ein JSON-Objekt je Baum,
inkl. Laufzeit); ein Neustart ueberspringt bereits berechnete
Kodierungen. So kostet ein VM-Neustart hoechstens einen Baum.

Aufruf:
  PYTHONPATH=.pylibs python3 g1_n19_sample.py --select-only
  PYTHONPATH=.pylibs python3 g1_n19_sample.py [--pilot K]
  PYTHONPATH=.pylibs python3 g1_n19_sample.py [--max-trees M]

--pilot K berechnet nur die ersten K Baeume je Stratum (S5: erste K
gesamt) zur Laufzeitmessung; die Ergebnisse zaehlen fuer den
Gesamtlauf mit (Checkpoint). --max-trees M begrenzt die Gesamtzahl
in Auswahlreihenfolge (S6 faellt zuerst weg); nur mit dokumentierter
Begruendung im Bericht verwenden.
"""
import argparse
import hashlib
import json
import gzip
import os
import sys
import time
from collections import deque

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
# networkx wird von g1_reference importiert; .pylibs als Fallback.
_pylibs = os.path.join(HERE, ".pylibs")
if os.path.isdir(_pylibs) and _pylibs not in sys.path:
    sys.path.insert(0, _pylibs)

from g1_reference import parse_encoding, tree_values  # noqa: E402

RESULTS = os.path.join(HERE, "results1-n19.txt")
RESULTS_GZ = os.path.join(HERE, "..", "data", "results1-n19.txt.gz")
CHECKPOINT = os.path.join(HERE, "g1-n19-sample-results.jsonl")
SUMMARY = os.path.join(HERE, "g1-n19-sample-summary.json")
SEED = "g1-n19-sample-v1"
TOTAL_TARGET = 240
QUOTAS = {"S1": 32, "S2": 32, "S3": 32, "S4": 32}
S5_PER_VALUE = 4


def hash_key(enc):
    return hashlib.sha256((SEED + "\0" + enc).encode()).hexdigest()


def bfs_farthest(adj, src):
    dist = [-1] * len(adj)
    dist[src] = 0
    q = deque([src])
    far = src
    while q:
        u = q.popleft()
        far = u
        for w in adj[u]:
            if dist[w] < 0:
                dist[w] = dist[u] + 1
                q.append(w)
    return far, dist


def features(adj):
    degs = [len(a) for a in adj]
    a, _ = bfs_farthest(adj, 0)
    _, dist = bfs_farthest(adj, a)
    return {
        "maxdeg": max(degs),
        "diameter": max(dist),
        "leaves": sum(1 for d in degs if d == 1),
    }


def load_population():
    rows = []
    opener = open if os.path.exists(RESULTS) else lambda f: gzip.open(RESULTS_GZ, "rt")
    with opener(RESULTS) as fh:
        for line in fh:
            enc, vals = line.rstrip("\n").split("\t")
            rows.append((enc, tuple(map(int, vals.split()))))
    return rows


def select(rows):
    """Gibt (auswahl, pool_groessen) zurueck.

    auswahl: Liste von dicts mit enc, expected, stratum, features.
    """
    enriched = []
    for enc, vals in rows:
        adj = parse_encoding(enc)
        assert len(adj) == 19, enc
        enriched.append({
            "enc": enc, "expected": vals,
            "features": features(adj), "hash": hash_key(enc),
        })
    pools = {
        "S1": [r for r in enriched if r["features"]["diameter"] >= 16],
        "S2": [r for r in enriched if r["features"]["maxdeg"] >= 8],
        "S3": [r for r in enriched if r["features"]["diameter"] <= 6],
        "S4": [r for r in enriched if r["features"]["leaves"] >= 9],
    }
    pool_sizes = {k: len(v) for k, v in pools.items()}
    for zg in range(1, 12):
        pools[f"S5-zg{zg}"] = [r for r in enriched if r["expected"][0] == zg]
        pool_sizes[f"S5-zg{zg}"] = len(pools[f"S5-zg{zg}"])
    pool_sizes["S6"] = len(enriched)

    selected, seen = [], set()

    def take(pool, quota, stratum):
        got = 0
        for r in sorted(pool, key=lambda r: r["hash"]):
            if got >= quota:
                break
            if r["enc"] in seen:
                continue
            seen.add(r["enc"])
            selected.append({**r, "stratum": stratum})
            got += 1
        return got

    for s in ("S1", "S2", "S3", "S4"):
        take(pools[s], QUOTAS[s], s)
    for zg in range(1, 12):
        take(pools[f"S5-zg{zg}"], S5_PER_VALUE, f"S5-zg{zg}")
    take(enriched, TOTAL_TARGET - len(selected), "S6")
    return selected, pool_sizes


def load_checkpoint():
    done = {}
    if os.path.exists(CHECKPOINT):
        with open(CHECKPOINT) as fh:
            for line in fh:
                line = line.strip()
                if line:
                    rec = json.loads(line)
                    done[rec["enc"]] = rec
    return done


def compute_one(r):
    """Ein Baum, unveraendertes tree_values; fuer --jobs-Prozesse."""
    ts = time.time()
    got = tree_values(parse_encoding(r["enc"]))
    return {
        "enc": r["enc"], "stratum": r["stratum"],
        "features": r["features"],
        "expected": list(r["expected"]), "got": list(got),
        "match": list(got) == list(r["expected"]),
        "seconds": round(time.time() - ts, 3),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--select-only", action="store_true")
    ap.add_argument("--pilot", type=int, default=0,
                    help="nur erste K Baeume je Stratum berechnen")
    ap.add_argument("--max-trees", type=int, default=0,
                    help="Gesamtzahl in Auswahlreihenfolge begrenzen")
    ap.add_argument("--jobs", type=int, default=1,
                    help="parallele Prozesse (Semantik unveraendert)")
    args = ap.parse_args()

    t0 = time.time()
    rows = load_population()
    assert len(rows) == 317955, len(rows)
    selected, pool_sizes = select(rows)
    sel_s = time.time() - t0
    per_stratum = {}
    for r in selected:
        key = "S5" if r["stratum"].startswith("S5") else r["stratum"]
        per_stratum[key] = per_stratum.get(key, 0) + 1
    print(f"Grundgesamtheit: {len(rows)} Baeume; Auswahlzeit {sel_s:.1f}s")
    print(f"Poolgroessen: {json.dumps(pool_sizes, sort_keys=True)}")
    print(f"Auswahl gesamt: {len(selected)}; je Stratum: "
          f"{json.dumps(per_stratum, sort_keys=True)}")
    zg_cov = sorted({r['expected'][0] for r in selected})
    print(f"gamma_Zg-Werte in Auswahl: {zg_cov}")
    if args.select_only:
        return 0

    todo = selected
    if args.max_trees:
        todo = todo[:args.max_trees]
    if args.pilot:
        counts, pilot = {}, []
        for r in todo:
            key = "S5" if r["stratum"].startswith("S5") else r["stratum"]
            if counts.get(key, 0) < args.pilot:
                pilot.append(r)
                counts[key] = counts.get(key, 0) + 1
        todo = pilot

    done = load_checkpoint()
    print(f"Checkpoint: {len(done)} Baeume bereits berechnet; "
          f"dieser Lauf: {len(todo)} Baeume in Auswahl, "
          f"{sum(1 for r in todo if r['enc'] not in done)} zu rechnen.")
    mismatches = [done[r["enc"]] for r in todo
                  if r["enc"] in done and not done[r["enc"]]["match"]]
    pending = [r for r in todo if r["enc"] not in done]
    wall0 = time.time()
    with open(CHECKPOINT, "a") as ck:
        def record(rec, i):
            ck.write(json.dumps(rec) + "\n")
            ck.flush()
            os.fsync(ck.fileno())
            done[rec["enc"]] = rec
            print(f"[{i}/{len(pending)} neu] {rec['stratum']} "
                  f"diam={rec['features']['diameter']} "
                  f"maxdeg={rec['features']['maxdeg']} "
                  f"leaves={rec['features']['leaves']} "
                  f"expected={tuple(rec['expected'])} "
                  f"got={tuple(rec['got'])} "
                  f"{'OK' if rec['match'] else 'ABWEICHUNG'} "
                  f"({rec['seconds']:.2f}s)", flush=True)
            if not rec["match"]:
                mismatches.append(rec)

        if args.jobs > 1 and pending:
            import multiprocessing as mp
            with mp.Pool(args.jobs) as pool:
                for i, rec in enumerate(
                        pool.imap_unordered(compute_one, pending), 1):
                    record(rec, i)
        else:
            for i, r in enumerate(pending, 1):
                record(compute_one(r), i)
    wall_s = time.time() - wall0

    # Zusammenfassung ueber die volle Auswahl (soweit berechnet)
    computed = [done[r["enc"]] for r in selected if r["enc"] in done]
    comp_per_stratum = {}
    for r in computed:
        key = "S5" if r["stratum"].startswith("S5") else r["stratum"]
        c = comp_per_stratum.setdefault(
            key, {"computed": 0, "matches": 0, "seconds": 0.0})
        c["computed"] += 1
        c["matches"] += bool(r["match"])
        c["seconds"] = round(c["seconds"] + r["seconds"], 3)
    summary = {
        "last_run_jobs": args.jobs,
        "last_run_wall_seconds": round(wall_s, 3),
        "computed_per_stratum": comp_per_stratum,
        "population": len(rows),
        "pool_sizes": pool_sizes,
        "selected_total": len(selected),
        "selected_per_stratum": per_stratum,
        "gamma_zg_values_in_selection": zg_cov,
        "computed_total": len(computed),
        "matches": sum(1 for r in computed if r["match"]),
        "mismatches": [r for r in computed if not r["match"]],
        "compute_seconds_total": round(sum(r["seconds"] for r in computed), 3),
        "compute_seconds_per_tree_mean": (
            round(sum(r["seconds"] for r in computed) / len(computed), 3)
            if computed else None),
        "compute_seconds_per_tree_max": (
            max(r["seconds"] for r in computed) if computed else None),
        "seed": SEED,
    }
    with open(SUMMARY, "w") as fh:
        json.dump(summary, fh, indent=2, ensure_ascii=False)
        fh.write("\n")
    print(json.dumps({k: v for k, v in summary.items()
                      if k != "mismatches"}, indent=2, ensure_ascii=False))
    if mismatches:
        print(f"ABWEICHUNGEN in diesem Lauf: {len(mismatches)}")
        for r in mismatches:
            print(r)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
