#!/usr/bin/env python3
"""G1: Naive, unabhaengige Referenzimplementierung (Lumens Gate G1).

Setzt die Spieldefinitionen woertlich mit Mengen um, ohne Masken,
ohne Alpha-Beta, ohne Abkuerzungen:
- Zustand = (Menge der bereits gewaehlten Knoten als frozenset, Zugrecht).
  Die dominierte Menge wird bei jedem Zug aus der gewaehlten Menge
  neu berechnet, nicht inkrementell fortgeschrieben.
- Legalitaet exakt nach Definition:
    Z-Spiel:        N(v) \\ union_{u in S} N[u]  != leer
    Domination:     N[v] \\ union_{u in S} N[u]  != leer
    Total Dom.:     N(v) \\ union_{u in S} N(u)  != leer
- Spielende = es existiert kein legaler Zug (wird geprueft, nicht
  "alle dominiert" als Abbruchbedingung).
- Dominator beginnt (Zug 0) und minimiert die Gesamtzahl der Zuege,
  Staller maximiert. Explizite Rekursion ueber alle Zustaende.
- gamma / gamma_t: alle Teilmengen in wachsender Groesse pruefen.

Baeume: networkx.nonisomorphic_trees (unabhaengige Quelle).
Vergleich: Zaehlungen gegen dokumentierte Werte (Table 1 / OEIS)
und pro Baum gegen results1/results2, wo Dateien vorliegen
(Zuordnung ueber nauty-Zertifikat, falls pynauty verfuegbar).

Aufruf: PYTHONPATH=/tmp/pylibs python3 g1_reference.py [nmax]
"""
import itertools
import os
import sys
from functools import lru_cache

import networkx as nx

HERE = os.path.dirname(os.path.abspath(__file__))

# Dokumentierte Werte n=4..16 (Bujtas/Irsic/Klavzar Table 1 = OEIS
# A339585..A339589), Reihenfolge: Zg=g, Zg=tg, Zg=gamma, Zg>gamma_t, Zg<gamma_t
DOCUMENTED = {
    4: (2, 0, 2, 0, 1), 5: (3, 1, 2, 0, 1), 6: (5, 1, 4, 0, 2),
    7: (10, 3, 6, 0, 3), 8: (19, 3, 11, 0, 6), 9: (40, 7, 16, 1, 8),
    10: (84, 11, 29, 5, 21), 11: (186, 21, 47, 20, 41),
    12: (412, 38, 84, 60, 103), 13: (974, 75, 137, 189, 224),
    14: (2277, 141, 237, 559, 563), 15: (5456, 277, 387, 1624, 1328),
    16: (13095, 539, 647, 4571, 3336),
}
TREE_COUNTS = {4: 2, 5: 3, 6: 6, 7: 11, 8: 23, 9: 47, 10: 106, 11: 235,
               12: 551, 13: 1301, 14: 3159, 15: 7741, 16: 19320}


def game_value(adj, kind):
    """kind in {'Z', 'g', 'tg'}. Woertliche Definition, Mengen."""
    n = len(adj)
    open_nb = [set(adj[v]) for v in range(n)]
    closed_nb = [set(adj[v]) | {v} for v in range(n)]

    def dominated(chosen):
        # Z und Domination Game: geschlossene Nachbarschaften;
        # Total Domination Game: offene Nachbarschaften.
        src = open_nb if kind == 'tg' else closed_nb
        dom = set()
        for u in chosen:
            dom |= src[u]
        return dom

    def legal_moves(chosen):
        dom = dominated(chosen)
        moves = []
        for v in range(n):
            # Legalitaetsmenge exakt nach Definition:
            probe = closed_nb[v] if kind == 'g' else open_nb[v]
            if probe - dom:
                moves.append(v)
        return moves

    @lru_cache(maxsize=None)
    def solve(chosen_frozen, turn):
        # turn 0 = Dominator (minimiert), 1 = Staller (maximiert)
        chosen = set(chosen_frozen)
        moves = legal_moves(chosen)
        if not moves:
            return 0  # Spielende: kein legaler Zug
        values = [1 + solve(frozenset(chosen | {v}), 1 - turn)
                  for v in moves]
        return min(values) if turn == 0 else max(values)

    return solve(frozenset(), 0)


def domination_number(adj, total):
    n = len(adj)
    for k in range(n + 1):
        for subset in itertools.combinations(range(n), k):
            covered = set()
            for u in subset:
                covered |= set(adj[u]) if total else set(adj[u]) | {u}
            if len(covered) == n:
                return k
    raise AssertionError("unreachable")


def tree_values(adj):
    return (game_value(adj, 'Z'), game_value(adj, 'g'),
            game_value(adj, 'tg'), domination_number(adj, False),
            domination_number(adj, True))


def parse_encoding(enc):
    """AHU-Klammerkodierung (results-Dateien) -> Adjazenzliste."""
    adj = []

    def new_node():
        adj.append([])
        return len(adj) - 1

    def parse_rooted(s, i):
        assert s[i] == '('
        node = new_node()
        i += 1
        while s[i] != ')':
            child, i = parse_rooted(s, i)
            adj[node].append(child)
            adj[child].append(node)
        return node, i + 1

    if enc.startswith('{'):
        a, i = parse_rooted(enc, 1)
        b, i = parse_rooted(enc, i)
        assert enc[i] == '}' and i == len(enc) - 1
        adj[a].append(b)
        adj[b].append(a)
    else:
        _, i = parse_rooted(enc, 0)
        assert i == len(enc)
    return adj


def nauty_cert(adj):
    import pynauty
    g = pynauty.Graph(len(adj))
    for v, nbs in enumerate(adj):
        g.connect_vertex(v, sorted(nbs))
    return pynauty.certificate(g)


def load_results(n):
    """Pro-Baum-Werte aus results1/results2, Schluessel nauty-Zertifikat."""
    for impl in (1, 2):
        path = os.path.join(HERE, f'results{impl}-n{n}.txt')
        if os.path.exists(path):
            table = {}
            with open(path) as fh:
                for line in fh:
                    enc, vals = line.rstrip('\n').split('\t')
                    adj = parse_encoding(enc)
                    assert len(adj) == n
                    table[nauty_cert(adj)] = tuple(map(int, vals.split()))
            return path, table
    return None, None


def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 12
    failures = 0
    for n in range(4, nmax + 1):
        trees = list(nx.nonisomorphic_trees(n))
        counts = [0] * 5
        per_tree = {}
        for t in trees:
            adj = [sorted(t.neighbors(v)) for v in range(n)]
            zg, g, tg, gam, gamt = tree_values(adj)
            counts[0] += zg == g
            counts[1] += zg == tg
            counts[2] += zg == gam
            counts[3] += zg > gamt
            counts[4] += zg < gamt
            per_tree[nauty_cert(adj)] = (zg, g, tg, gam, gamt)
        ok_count = len(trees) == TREE_COUNTS[n]
        ok_doc = tuple(counts) == DOCUMENTED[n]
        path, table = load_results(n)
        if table is not None:
            ok_tree = table == per_tree
            tree_msg = (f'pro Baum vs {os.path.basename(path)}: '
                        f'{"OK" if ok_tree else "ABWEICHUNG"}')
        else:
            ok_tree = True
            tree_msg = 'keine results-Datei'
        status = 'OK' if (ok_count and ok_doc and ok_tree) else 'FEHLER'
        if status != 'OK':
            failures += 1
        print(f'n={n}: Baeume={len(trees)} (A000055 {"OK" if ok_count else "FEHLER"}) '
              f'Zaehlung={tuple(counts)} dokumentiert={DOCUMENTED[n]} '
              f'{"OK" if ok_doc else "ABWEICHUNG"}; {tree_msg} -> {status}')
        if table is not None and table != per_tree:
            diff = [k for k in table if table.get(k) != per_tree.get(k)]
            print(f'  abweichende Baeume: {len(diff)} von {len(table)}')
    print('G1 GESAMT:', 'BESTANDEN' if failures == 0 else f'{failures} FEHLER')
    return 1 if failures else 0


if __name__ == '__main__':
    sys.exit(main())
