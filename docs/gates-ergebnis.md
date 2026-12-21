# Abschluss-Gates G1/G2 (2026-12-20)

Umsetzung von Lumens Abschluss-Gates (siehe
`lumen-pruefung-2026-12-20.md`), von Dieter freigegeben.
G3 (Veröffentlichung) und G4 (OEIS) sind nur vorbereitet,
nicht ausgeführt: `oeis-entwurf.md`, B-Files `b339585.txt` bis
`b339589.txt`. Nichts eingereicht, nichts gesendet.

## G1: Referenzimplementierung Semantik — BESTANDEN

`g1_reference.py`: dritte, bewusst naive Python-Implementierung,
unabhängig von `zdom1.cpp`/`zdom2.cpp`. Zustand = Menge der
gewählten Knoten + Zugrecht; dominierte Menge wird bei jedem Zug
aus der Definition neu berechnet; Legalität wörtlich
(Z: N(v) ∖ ⋃N[v_j] ≠ ∅; Domination Game: N[v] neu; Total: N(v)
neu); Spielende = kein legaler Zug (geprüft, nicht „alle
dominiert" hartcodiert); Dominator beginnt und minimiert, Staller
maximiert; γ/γ_t durch vollständige Teilmengenprüfung in
wachsender Größe. Bäume aus `networkx.nonisomorphic_trees`
(unabhängige Quelle).

Ergebnis n=4..12: alle Zählungen exakt wie dokumentiert
(Table 1 / OEIS), Baumzahlen gegen A000055, und pro Baum
identisch mit den Hauptimplementierungen, wo Ergebnisdateien
vorliegen (n=4, 8, 10, 12 gegen results2, Zuordnung über
nauty-Zertifikat). Keine Abweichung. Laufzeit 43 s für n=4..12.

Damit ist Lumens Haupteinwand — beide Hauptprogramme könnten
dieselbe fehlerhafte Zustandsinterpretation teilen — durch eine
semantiknahe Drittimplementierung plus unabhängige Baumquelle
abgedeckt, soweit n≤12 reicht.

## G2: Generatoren/Kanonisierung gegen nauty — BESTANDEN

`g2_nauty_check.py` mit `pynauty` (echte nauty-Bibliothek,
lokal per pip installiert; kein System-nauty/geng vorhanden).
Für n=17, n=18 und n=19, für beide Implementierungen:

1. Jede Ergebniszeile aus der AHU-Kodierung als Graph
   rekonstruiert und als Baum verifiziert (n Knoten, n−1 Kanten,
   zusammenhängend).
2. nauty-Zertifikat pro Baum: alle paarweise verschieden
   (n=17: 48.629 von 48.629; n=18: 123.867 von 123.867;
   n=19: 317.955 von 317.955).
3. Anzahl exakt A000055. Zusammen mit der paarweisen
   Nicht-Isomorphie folgt zwingend: Die erzeugte Menge ist die
   Menge aller unbeschrifteten Bäume; Kompensation fehlender und
   doppelter Bäume ist ausgeschlossen.
4. Unabhängige Gegenprobe: `networkx.nonisomorphic_trees`
   erzeugt für n=17, n=18 und n=19 exakt dieselbe Menge von
   nauty-Zertifikaten wie results1. Für n=19 lief die Prüfung mit
   networkx 3.7 und pynauty 2.8.8.1.

Beweiskraft: volle nauty-Kraft für die Baummenge. Einschränkung:
Geprüft wird die in den Ergebnisdateien kodierte Baummenge; dass
die Solver auf genau diesen Bäumen die dokumentierten Werte
lieferten, stützen die byte-identischen Pro-Baum-Dateien beider
Implementierungen und G1 für kleine n.

## Dateien

- `g1_reference.py` — naive Referenzimplementierung (G1).
- `g2_nauty_check.py` — nauty-Prüfung der Baummenge (G2).
- `oeis-entwurf.md` — OEIS-Entwurf mit Kommentar-Text,
  Reihenfolge (A339585 zuerst) und Checkliste.
- `data/b339585.txt` … `data/b339589.txt` — B-Files n=4..19;
  die n=19-Werte wurden aus den Rohdaten unabhängig nachgezählt.
- Voraussetzungen: `pip install networkx pynauty`
  (hier lokal unter /tmp/pylibs installiert).

## Offen (Dieters Gates)

- G3: Code/Ergebnisse reproduzierbar veröffentlichen. Das private
  Repository existiert privat; dieses Staging ist dorthin
  gepusht, aber nicht öffentlich geschaltet.
- G4: OEIS-Einreichung durch Dieter als menschlichen Einreicher,
  A339585 zuerst.
- Zenodo-Lizenzfeld: entschieden (Software-Record MIT, Daten
  separat CC BY 4.0); Mischlizenz im Record vor Deposit prüfen.

## Nacharbeit nach Lumens OEIS-Prüfung (2026-12-20)

Lumen fand eine Dokumentationslücke: Der OEIS-Entwurf behauptete,
beide Hauptimplementierungen reproduzierten alle Terme n=4..16;
belegt war das vollständig nur für Implementierung 1.
Nachgeholt am 2026-12-20: Implementierung 2 für n=5,6,7,9,11,14,15,16
gelaufen; alle fünf Zählungen stimmen mit Table 1/OEIS überein, und
results2 ist bei n=14,15,16 byte-identisch zu results1
(SHA-256 n=14 d41274a8…, n=15 6c2e859a…, n=16 f4d75fef…).
Damit reproduzieren nun nachweislich beide Implementierungen
sämtliche dokumentierten Terme n=4..16.
