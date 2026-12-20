#!/usr/bin/env python3
"""G2: Generatoren/Kanonisierung gegen nauty (Lumens Gate G2).

Prueft fuer n=17, n=18 und n=19:
1. Jede Zeile von results1-n{n}.txt (und results2, falls vorhanden)
   wird aus der AHU-Klammerkodierung als Graph rekonstruiert und als
   Baum verifiziert (n Knoten, n-1 Kanten, zusammenhaengend).
2. Fuer jeden Baum wird das nauty-Zertifikat (pynauty, echte
   nauty-Bibliothek) berechnet. Zwei Graphen sind genau dann
   isomorph, wenn ihre nauty-Zertifikate gleich sind.
3. Alle Zertifikate muessen paarweise verschieden sein und ihre
   Anzahl muss A000055(n) betragen. Dann ist die erzeugte Menge
   zwingend die Menge ALLER unbeschrifteten Baeume mit n Knoten:
   keine Kompensation fehlender/doppelter Baeume moeglich.
4. Zusaetzlich unabhaengige Gegenprobe: networkx.nonisomorphic_trees
   erzeugt alle Baeume; die Menge ihrer nauty-Zertifikate muss exakt
   mit der Menge aus den results-Dateien uebereinstimmen
   (fuer n=17, n=18 und n=19).

Aufruf: PYTHONPATH=/tmp/pylibs python3 g2_nauty_check.py [n ...]
Voraussetzung: pip install networkx pynauty
"""
import gzip
import os
import sys
import time

import networkx as nx
import pynauty

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from g1_reference import parse_encoding  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
A000055 = {13: 1301, 16: 19320, 17: 48629, 18: 123867, 19: 317955}


def cert(adj):
    g = pynauty.Graph(len(adj))
    for v, nbs in enumerate(adj):
        g.connect_vertex(v, sorted(nbs))
    return pynauty.certificate(g)


def is_tree(adj, n):
    if len(adj) != n:
        return False
    if sum(len(a) for a in adj) != 2 * (n - 1):
        return False
    seen, stack = {0}, [0]
    while stack:
        u = stack.pop()
        for w in adj[u]:
            if w not in seen:
                seen.add(w)
                stack.append(w)
    return len(seen) == n


def certs_from_results(n, impl):
    plain_path = os.path.join(HERE, f'results{impl}-n{n}.txt')
    gzip_path = os.path.join(
        HERE, '..', 'data', f'results{impl}-n{n}.txt.gz')
    if os.path.exists(plain_path):
        fh = open(plain_path)
    elif os.path.exists(gzip_path):
        fh = gzip.open(gzip_path, 'rt')
    else:
        return None
    certs = []
    with fh:
        for line in fh:
            enc = line.split('\t')[0]
            adj = parse_encoding(enc)
            assert is_tree(adj, n), f'kein Baum: {enc}'
            certs.append(cert(adj))
    return certs


def certs_from_networkx(n):
    certs = []
    for t in nx.nonisomorphic_trees(n):
        adj = [sorted(t.neighbors(v)) for v in range(n)]
        certs.append(cert(adj))
    return certs


def main():
    ns = [int(x) for x in sys.argv[1:]] or [17, 18, 19]
    failures = 0
    for n in ns:
        for impl in (1, 2):
            t0 = time.time()
            certs = certs_from_results(n, impl)
            if certs is None:
                print(f'n={n} Impl.{impl}: keine Datei, uebersprungen')
                continue
            distinct = len(set(certs))
            ok = distinct == len(certs) == A000055[n]
            failures += not ok
            print(f'n={n} Impl.{impl}: {len(certs)} Baeume, '
                  f'{distinct} verschiedene nauty-Zertifikate, '
                  f'A000055={A000055[n]} -> {"OK" if ok else "FEHLER"} '
                  f'({time.time()-t0:.1f}s)')
            if impl == 1:
                base = set(certs)
        t0 = time.time()
        nx_certs = certs_from_networkx(n)
        ok = set(nx_certs) == base and len(nx_certs) == A000055[n]
        failures += not ok
        print(f'n={n} networkx: {len(nx_certs)} Baeume, Zertifikatmenge '
              f'== results1: {set(nx_certs) == base} -> '
              f'{"OK" if ok else "FEHLER"} ({time.time()-t0:.1f}s)')
    print('G2 GESAMT:', 'BESTANDEN' if failures == 0 else f'{failures} FEHLER')
    return 1 if failures else 0


if __name__ == '__main__':
    sys.exit(main())
