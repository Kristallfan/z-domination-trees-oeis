# Ergebnis: Z-Domination-Game auf Bäumen, n=19 (2026-12-20)

Von Dieter am 2026-12-20 freigegeben: n=19 im Hintergrund rechnen,
die OEIS-Einreichung für n=17/18 wartet nicht darauf. Schnittregel:
Ist n=19 verifiziert, bevor tatsächlich eingereicht wird, wird es
mit eingereicht (n=17/18/19) und das Archiv vorher auf v1.1
gehoben; sonst folgt n=19 später als eigene Erweiterung.

**Status: n=19 ist berechnet, validiert und in dieses
unveröffentlichte v1.1.0-Staging integriert** (Rohdaten in `data/`,
Counts-CSV und B-Files bis n=19, OEIS-Entwurf und README
aktualisiert). Nichts wurde an Lumen oder OEIS gesendet, nichts
gepusht, keine Zenodo-Verbindung hergestellt und nichts
veröffentlicht.

## Ergebnis

Für alle 317.955 unbeschrifteten Bäume mit 19 Knoten (A000055)
wurden γ_Zg, γ_g, γ_tg, γ und γ_t exakt berechnet; die fünf
Vergleichszählungen sind

| Folge | Vergleich | a(19) |
|---|---|---:|
| A339585 | γ_Zg = γ_g | **197912** |
| A339586 | γ_Zg = γ_tg | **3805** |
| A339587 | γ_Zg = γ | **2699** |
| A339588 | γ_Zg > γ_t | **99305** |
| A339589 | γ_Zg < γ_t | **50600** |

Kontrolle: γ_Zg = γ_t bei 317955 − 99305 − 50600 = 168050 Bäumen.
Anteil γ_Zg = γ_g: 197912/317955 ≈ 0,622 (n=16: ≈ 0,678;
n=17: ≈ 0,660; n=18: ≈ 0,639) — ein weiterer Datenpunkt zur
asymptotischen Frage (Problem 7.1 der Arbeit), keine Antwort.

## Verfahren und Abweichung vom ursprünglichen Plan

Ursprünglich geplant: beide Implementierungen (`zdom1.cpp`,
`zdom2.cpp`, unverändert) je als ein Lauf. Zwei ungeshardete
Impl.-1-Läufe wurden durch VM-Neustarts (SIGTERM) nach ca. 50 bzw.
98 Minuten ohne Ergebnisdatei beendet — die Programme schreiben
erst am Ende, es gibt keinen Checkpoint. Ein dritter Neustart
traf später Impl. 2.

Deshalb angepasst, ohne Solver oder Generator zu ändern:
`zdom1-shard.cpp` / `zdom2-shard.cpp` sind Kopien der Originale,
deren Diff ausschließlich `main` betrifft: Die generierte
Baumliste wird nach kanonischer Kodierung sortiert und per
Index mod 12 in 12 Shards partitioniert; jeder Shard-Lauf
berechnet nur seine Teilmenge und schreibt eine eigene
Teilergebnisdatei (`n19-shards/`). `n19-shard-run.sh` führt die
Shards sequenziell aus (erst Impl. 1, dann Impl. 2), überspringt
fertige Shards anhand der exakten Zeilenzahl und merged per
`LC_ALL=C sort` zu `results1-n19.txt` bzw. `results2-n19.txt`.
Ein Neustart verliert so höchstens einen Shard (ca. 5–6 min).

Verifikation des Shard-Verfahrens vor dem n=19-Lauf:

- Beide Shard-Binaries (frisch gebaut, `g++ -O3 -fopenmp`,
  g++ 13.3.0) reproduzieren n=13 byte-identisch zu
  `results1-n13.txt` (`cmp` ohne Abweichung). Ebenso die zuvor
  frisch gebauten ungeshardeten Binaries `zdom1-n19`/`zdom2-n19`.
- Die komplette Shard-Pipeline (8 Shards, Merge) reproduziert
  n=16 byte-identisch zu `results1-n16.txt` (Impl. 1) bzw.
  `results2-n16.txt` (Impl. 2).

## Laufzeiten (Shard-Summen, sequenziell)

| | Generator-Summe | Solve-Summe | Wandzeit-Summe |
|---|---:|---:|---:|
| Impl. 1 (12 Shards) | 6,128 s | 3551,940 s | 3559 s (≈ 59,3 min) |
| Impl. 2 (12 Shards) | 134,094 s | 3942,406 s | 4076 s (≈ 67,9 min) |

Generator-Summen enthalten die 12-fache Wiederholung (bei
Impl. 2 ca. 11,2 s Generator pro Shard, inkl. Sortierung).
Einzelne Shard-Wandzeiten: Impl. 1 je 292–301 s, Impl. 2 je
334–344 s. Vollständiges Protokoll mit Zeitstempeln und allen
drei Unterbrechungen: `n19-lauf.log`.

## Validierung

- Zeilenzahlen: `results1-n19.txt` und `results2-n19.txt` je
  **317.955** Zeilen (= A000055(19)).
- **Byte-identisch**: `cmp` ohne Abweichung; auch alle 12
  Shard-Paare Impl. 1 vs. Impl. 2 einzeln byte-identisch.
  SHA-256 beider Ergebnisdateien:
  `d9b497a4cfef8cdf551bce10d80761e5517d911fd31c341b2b8366f5f606ac59`
- Unabhängiges Nachzählen per awk aus beiden Ergebnisdateien
  ergibt exakt die Programmausgaben (Summe der Shard-Zählungen
  beider Implementierungen): A339585=197912, A339586=3805,
  A339587=2699, A339588=99305, A339589=50600, Gleichheitsrest
  γ_Zg = γ_t: 168050.
- Ungleichungen γ ≤ γ_Zg, γ_Zg ≤ γ_g, γ_Zg ≤ γ_tg für jede der
  317.955 Zeilen geprüft: **0 Verletzungen** (beide Dateien).
- γ_Zg-Verteilung: 1:1, 2:8, 3:72, 4:414, 5:2601, 6:12583,
  7:43735, 8:101802, 9:120427, 10:35947, 11:365
  (Summe 317.955).
- G2-nauty-Prüfung für n=19: siehe Abschnitt unten.

## G2-nauty-Prüfung

`g2_nauty_check.py` wurde um `19: 317955` im A000055-Dict
ergänzt; networkx 3.7 und pynauty 2.8.8.1 wurden per
`pip install --target .pylibs` installiert (`.pylibs/` ist kein
Teil eines Release). Aufruf:
`PYTHONPATH=$PWD/.pylibs python3 g2_nauty_check.py 19`,
Protokoll in `g2-n19.log`.

Ergebnis: **G2 BESTANDEN** (Exit-Code 0, Gesamtlauf ca. 54 s):

- Impl. 1: 317.955 Bäume, 317.955 verschiedene
  nauty-Zertifikate, A000055 = 317955 → OK (15,8 s).
- Impl. 2: 317.955 Bäume, 317.955 verschiedene
  nauty-Zertifikate, A000055 = 317955 → OK (15,7 s).
- networkx: 317.955 Bäume, Zertifikatmenge identisch mit
  `results1-n19.txt` → OK (21,7 s).

Damit ist die erzeugte Baummenge zwingend die Menge aller
unbeschrifteten Bäume mit 19 Knoten: keine Kompensation
fehlender/doppelter Bäume möglich.

## Dateien

- `data/results1-n19.txt.gz`, `data/results2-n19.txt.gz` —
  Pro-Baum-Ergebnisse beider Implementierungen, sortiert nach
  kanonischer Kodierung; entpackt byte-identisch (Hash oben).
- `data/counts-n4-n19.csv`, `data/b339585.txt` …
  `data/b339589.txt` — um n=19 ergänzt.
- `docs/n19-ergebnis.md` — dieser Bericht.
- Shard-Quellvarianten und Laufprotokolle sind im Release
  enthalten (code/*-shard.cpp, docs/*.log); Shard-Teilergebnisse
  und Binaries bleiben externe Arbeitsartefakte
  und nicht Teil des Release-Inhalts.
