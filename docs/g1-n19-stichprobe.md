# G1-Stichprobe bei n=19

Stand: 2026-12-20. Lumens Nachforderung aus der n=19-Delta-Prüfung:
eine Stichprobe mit der naiven Referenzimplementierung bei n=19,
gegen die Fehlerklasse „beide Hauptimplementierungen teilen
dieselbe falsche Definitionsinterpretation“.

## Ergebnis in einem Satz

**240 von 240 Stichprobenbäumen stimmen in allen fünf Werten**
(γ_Zg, γ_g, γ_tg, γ, γ_t) exakt mit `results1-n19.txt` überein;
keine Abweichung.

## Verfahren

- Referenz: `tree_values()` aus `g1_reference.py`, unverändert.
  Die Spieldefinitionen sind dort wörtlich mit Mengen umgesetzt
  (keine Masken): Legalität exakt nach Definition
  (Z: N(v) ∖ ⋃_{u∈S} N[u] ≠ ∅; Domination: N[v] ∖ ⋃ N[u] ≠ ∅;
  Total: N(v) ∖ ⋃ N(u) ≠ ∅), Spielende = kein legaler Zug,
  Dominator beginnt und minimiert, Staller maximiert, γ/γ_t durch
  vollständiges Prüfen aller Teilmengen in wachsender Größe.
  Offenlegung: `g1_reference.py` enthält bereits eine
  `lru_cache`-Memoisation über (gewählte Menge, Zugrecht) — dieselbe
  Rekursion, nur gecacht; keine Alpha-Beta- oder sonstige
  Abkürzung, keine Änderung an der Definitionssemantik.
- Skript: `g1_n19_sample.py` (Auswahlverfahren im Kopf des Skripts
  dokumentiert und vor jeder Berechnung festgelegt).
  Rohdaten je Baum: `g1-n19-sample-results.jsonl`
  (Kodierung, Stratum, Merkmale, erwartete und berechnete Werte,
  Übereinstimmung, Laufzeit). Zusammenfassung:
  `g1-n19-sample-summary.json`, Laufprotokoll:
  `g1-n19-sample-lauf.log`.
- Reproduzieren:
  `PYTHONPATH=.pylibs python3 g1_n19_sample.py --select-only`
  (nur Auswahl), danach ohne Argument bzw. mit `--jobs 3`
  (Berechnung; vorhandene Checkpoint-Zeilen werden übersprungen,
  für einen frischen Lauf `g1-n19-sample-results.jsonl` entfernen).

## Auswahl (vor der Berechnung festgelegt)

Grundgesamtheit: alle 317.955 Zeilen von `results1-n19.txt`
(im Repository als `data/results1-n19.txt.gz`; das Skript liest
sie direkt, ein Entpacken ist nicht nötig).
Strukturelle Merkmale je Baum aus der Kodierung: Maximalgrad,
Durchmesser (zwei BFS), Blattzahl. Keine Auswahl nach
Ergebniswerten, außer dem ausdrücklich dokumentierten Stratum S5
(Abdeckung der γ_Zg-Werte). Innerhalb jedes Pools wird nach
H(enc) = SHA-256("g1-n19-sample-v1\0" + enc), Hex aufsteigend,
sortiert und von vorn genommen — deterministische
Pseudo-Zufallsauswahl mit festem Seed-String, vollständig aus der
Ergebnisdatei reproduzierbar. Auswahl in Reihenfolge S1..S6,
bereits gewählte Bäume werden übersprungen.

| Stratum | Definition | Pool | Quote | gewählt | übereinstimmend |
|---|---|---:|---:|---:|---:|
| S1 pfadnah | Durchmesser ≥ 16 | 80 | 32 | 32 | 32 |
| S2 sternartig | Maximalgrad ≥ 8 | 10.216 | 32 | 32 | 32 |
| S3 kompakt | Durchmesser ≤ 6 | 22.085 | 32 | 32 | 32 |
| S4 stark verzweigt | Blattzahl ≥ 9 | 201.842 | 32 | 32 | 32 |
| S5 γ_Zg-Abdeckung | je γ_Zg = 1..11 aus der Ergebnisdatei | s. u. | 4 je Wert | 41 | 41 |
| S6 Hash-Zufall | alle übrigen, kleinste Hashes | 317.955 | auffüllen auf 240 | 71 | 71 |
| **gesamt** | | | | **240** | **240** |

S5 im Detail: Poolgrößen je γ_Zg-Wert 1..11 sind
1, 8, 72, 414, 2.601, 12.583, 43.735, 101.802, 120.427, 35.947,
365 (die γ_Zg-Verteilung aller 317.955 Bäume). Gewählt wurden
4 Bäume je Wert, bei γ_Zg = 1 der einzige existierende Baum
(der Stern), zusammen 41. In der Gesamtstichprobe kommen alle
γ_Zg-Werte 1..11 vor (Häufigkeiten in der Stichprobe:
1, 4, 4, 7, 10, 25, 37, 40, 78, 30, 4).
Merkmalsbereiche der Stichprobe: Durchmesser 2..17,
Maximalgrad 3..18, Blattzahl 3..18. Alle 240 Kodierungen sind
verschieden. Auswahlzeit (Merkmale für alle 317.955 Bäume):
ca. 10 s.

## Laufzeit (gemessen)

Pilot (erste 3 Bäume je Stratum, 18 Bäume, sequenziell,
alle übereinstimmend): Mittel 13,64 s/Baum, Maximum 24,12 s.
Je Stratum (Mittel der 3 Pilotbäume): S1 pfadnah 23,9 s,
S2 sternartig 8,8 s, S3 kompakt 11,4 s, S4 verzweigt 13,9 s,
S5 8,4 s, S6 Hash-Zufall 15,6 s. Hochrechnung sequenziell für
240 Bäume: grob 55 min, also über dem Ziel von ca. 45 min.
Deshalb wurde der Rest (222 Bäume) mit `--jobs 3` gerechnet:
drei Prozesse, jeder Baum unabhängig mit derselben Funktion;
Auswahl und Semantik unverändert, nur die
Fertigstellungsreihenfolge im Checkpoint weicht ab. Wandzeit des
Gesamtlaufs für die restlichen 222 Bäume inkl. Auswahl:
37 min 37 s (User-Zeit 52 min 42 s; die drei Prozesse teilen
sich die verfügbare CPU, daher sind die im Checkpoint
protokollierten Pro-Baum-Wandzeiten des Parallellaufs gegenüber
sequenziell aufgebläht — Mittel 30,3 s — und nicht mit den
Pilotwerten vergleichbar). Pilot plus Gesamtlauf zusammen:
ca. 42 min Wandzeit. Keine Reduktion der Stichprobengröße nötig;
die Zielgröße 240 wurde erreicht.

## Ehrliche Grenze

- Stichprobe, kein Beweis: 240 von 317.955 Bäumen (ca. 0,08 %),
  bewusst nicht proportional, sondern strukturell geschichtet
  (z. B. 32 der nur 80 pfadnahen Bäume mit Durchmesser ≥ 16,
  dagegen 32 aus dem 201.842 großen Blattzahl-Pool). Sie prüft
  die Semantik an strukturellen Extremen und an einer
  hashbasierten Zufallsauswahl, nicht jeden Baum.
- Die gemeinsame Interpretations-Fehlerklasse wird reduziert,
  nicht eliminiert: Die Referenzimplementierung setzt die
  Definitionen in einer anderen Form um (Mengen statt Masken,
  Spielende über „kein legaler Zug“ statt Dominationszustand,
  Teilmengenaufzählung statt Branch-and-Bound/OR-DP) und
  reproduzierte zuvor n=4..12 vollständig (G1) — aber sie stammt
  von derselben Autorin und derselben Lektüre der Definitionen
  wie die Hauptimplementierungen. Ein gemeinsames Missverständnis
  der Definition selbst würde auch diese Stichprobe nicht
  aufdecken; dafür bleibt die Definitionskontrolle gegen die
  Originalarbeit bzw. einen unabhängigen Prüfer zuständig.
- Die Stichprobenbäume werden aus den Kodierungen der
  Ergebnisdatei rekonstruiert (`parse_encoding`). Dass Kodierung
  und Baummenge stimmen, ist getrennt durch G2 abgesichert
  (nauty-Zertifikate paarweise verschieden, Anzahl A000055,
  networkx-Zertifikatmenge identisch; siehe
  `n19-shard-dokumentation.md`).
