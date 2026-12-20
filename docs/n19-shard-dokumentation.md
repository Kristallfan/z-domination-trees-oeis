# n=19: Shard- und Merge-Dokumentation

Stand: 2026-12-20. Diese Datei dokumentiert vollständig, wie die
n=19-Ergebnisse (`results1-n19.txt`, `results2-n19.txt`) aus je
12 Shards entstanden sind, damit das Verfahren im Release
nachvollziehbar und reproduzierbar ist. Alle Angaben unten sind
am 2026-12-20 aus den vorliegenden Dateien nachgezählt bzw.
nachgeprüft worden (Befehle jeweils angegeben).

## Warum Shards?

Die ursprünglich geplanten ungeshardeten Einzelläufe schreiben ihre
Ergebnisdatei erst am Ende und haben keinen Checkpoint. Drei
VM-Neustarts (SIGTERM) beendeten Läufe nach ca. 50 min und ca. 98 min
(Implementierung 1, ungeshardet) sowie später während Shard 6 von
Implementierung 2; in den ersten beiden Fällen war die gesamte
Rechnung verloren. Daraufhin wurde auf 12 Shards je Implementierung
mit persistierten Teilergebnissen umgestellt. Der dritte Neustart
kostete nur noch das laufende Teilstück. Vollständiges Protokoll:
`n19-lauf.log`.

## Partitionierungsdefinition

- Quellen: `zdom1-shard.cpp` / `zdom2-shard.cpp`, Runner:
  `n19-shard-run.sh`. Diese drei Dateien gehören als Quelldateien
  ins Release.
- Aufruf je Shard: `./zdom{1,2}-n19-shard 19 <outfile> <shardIdx> 12`
  mit `shardIdx` = 0..11.
- Im Programm (`main`): Die vom Generator erzeugte Baumliste wird
  nach der kanonischen Kodierung (`enc`, AHU-Klammerkodierung)
  aufsteigend sortiert. Shard `s` bearbeitet genau die Bäume, deren
  Index `i` in dieser sortierten Liste `i mod 12 == s` erfüllt.
- Solver und Generator sind gegenüber den Originalen
  `zdom1.cpp` / `zdom2.cpp` unverändert. Geprüft per
  `diff -u zdom1.cpp zdom1-shard.cpp` und
  `diff -u zdom2.cpp zdom2-shard.cpp` (2026-12-20): Alle
  Diff-Hunks liegen innerhalb von `main` (ab Zeile 207 bzw. 172).
  Die Änderungen sind ausschließlich: zusätzliche Argumente
  `shardIdx shardCount` mit Prüfung, Sortierung der Baumliste,
  Indexauswahl `i mod shardCount == shardIdx`, entsprechend
  kleinere Ergebnisliste und angepasste Konsolenausgabe
  (`shard=… trees=… total_trees=…`). Kein Solver-, Generator-
  oder Ausgabeformat-Code ist verändert; die Ausgabezeilen
  (Kodierung, Tab, fünf Werte) und ihre Sortierung in der
  Shard-Datei sind dieselben wie im ungeshardeten Programm.
- Der Runner `n19-shard-run.sh` ist wiederaufnehmbar: Ein Shard mit
  exakter erwarteter Zeilenzahl wird übersprungen; geschrieben wird
  zunächst in `<shard>.tmp`, nach Exit-Code 0 und Zeilenzahlprüfung
  per `mv` an den endgültigen Namen. Reihenfolge sequenziell:
  Implementierung 1 (Shards 0..11, Merge), dann Implementierung 2.

## Zeilenzahlen und SHA-256 der Shards

Erwartung aus der Partitionierung: 317.955 = 12 · 26.496 + 3, also
Shards 0, 1, 2 mit 26.497 Zeilen und Shards 3..11 mit 26.496 Zeilen
je Implementierung. Nachgezählt mit `wc -l n19-shards/*.txt` und
`sha256sum n19-shards/*.txt` am 2026-12-20 — Erwartung exakt
erfüllt. Die Hashes beider Implementierungen sind paarweise
identisch, d. h. die Shard-Dateien sind paarweise byte-identisch
(zusätzlich per `cmp` je Paar geprüft, ohne Abweichung).

| Shard | Zeilen (je Impl.) | SHA-256 (Impl. 1 = Impl. 2) |
|---:|---:|---|
| 0 | 26497 | `1eba4afe20ca73557a573ae3d506cef22c87a5a38791610f75317af0799342a3` |
| 1 | 26497 | `70bc0186d0c688c013fd768a7bbdf8ff9594bf892942f24877dd32f3f3a86de7` |
| 2 | 26497 | `14c65aebbc261e9152b571644f3048484c21ecb07899320eb952f3287839d14b` |
| 3 | 26496 | `3b6dfa3867d5bdeecd801549b5e3374e268a17775d1fd6df19878858e26043cc` |
| 4 | 26496 | `ab254301e0e8b7dfdc2f48e42736320b9e42f7446e4ba4decffca22ff283db9d` |
| 5 | 26496 | `b0661c35d596b5f7e1c85427a1527a2ea51abe4571214e45829f5000881047cf` |
| 6 | 26496 | `123b674375581764068c77232def5be5f31d60317b1e0ff1301f0bad76159539` |
| 7 | 26496 | `5c9f3429cd3652fc18ae5f8e95f6eea39c43762791f87bad4cf6aac1ccc79832` |
| 8 | 26496 | `dab92db1d6ed8710e954c15af9e3f503a2c622c9e6b4ac50681540b018b25b6e` |
| 9 | 26496 | `95610ccae044f5ab37dd2418670a593d015c925e5c98b39f9bb4c94d944945f4` |
| 10 | 26496 | `a4b0e85ba4f1fe6f5aa74e35dd58c1913d490777f8a42f2eb61061d640f50eb9` |
| 11 | 26496 | `c9deae5596b4e6cb7030f1df6c99cca9b3a6d1b7f8f75b839a0311799254c99c` |

Dateinamen: `n19-shards/impl{1,2}-shard{00..11}-of-12.txt`.
Summe je Implementierung: 3 · 26.497 + 9 · 26.496 = 317.955 Zeilen.

## Merge-Verfahren

Aus `n19-shard-run.sh` (Funktion `run_impl`), je Implementierung
`num` ∈ {1, 2}:

```bash
LC_ALL=C sort n19-shards/impl${num}-shard*-of-12.txt > results${num}-n19.txt.tmp
# Zeilenzahlprüfung: muss 317955 sein, sonst kein mv
mv results${num}-n19.txt.tmp results${num}-n19.txt
```

Die Sortierung ist die Sortierung nach Kodierung, weil die Kodierung
am Zeilenanfang steht und `LC_ALL=C` Byte-Sortierung erzwingt.

## Merge-Verifikation (2026-12-20 erneut ausgeführt)

Für beide Implementierungen wurde die sortierte Vereinigung der
12 Shards neu erzeugt und mit der vorliegenden Ergebnisdatei
verglichen:

```bash
LC_ALL=C sort n19-shards/impl1-shard*-of-12.txt > /tmp/merged-impl1.txt
cmp /tmp/merged-impl1.txt results1-n19.txt   # ohne Abweichung
LC_ALL=C sort n19-shards/impl2-shard*-of-12.txt > /tmp/merged-impl2.txt
cmp /tmp/merged-impl2.txt results2-n19.txt   # ohne Abweichung
cmp results1-n19.txt results2-n19.txt        # ohne Abweichung
```

Ergebnis: Die 12 Shards je Implementierung ergeben zusammen exakt
die gemergte Datei; beide Ergebnisdateien sind byte-identisch.

- Zeilenzahl `results1-n19.txt`: 317.955
- Zeilenzahl `results2-n19.txt`: 317.955
- SHA-256 beider Dateien:
  `d9b497a4cfef8cdf551bce10d80761e5517d911fd31c341b2b8366f5f606ac59`

## Verifikation des Shard-Verfahrens an n=13 und n=16

Vor dem n=19-Shard-Lauf wurde das Verfahren gegen bekannte
Ergebnisse geprüft (Protokoll in `n19-lauf.log`, Eintrag
2026-12-20T19:41:49+0100):

- n=13: Beide Shard-Binaries liefern byte-identische Ergebnisse zu
  `results1-n13.txt`.
- n=16: Komplette Shard-Pipeline mit 8 Shards je Implementierung
  inkl. Merge byte-identisch zu `results1-n16.txt` bzw.
  `results2-n16.txt`.

Damit ist gezeigt, dass Partitionierung und Merge das Ergebnis
gegenüber dem ungeshardeten Verfahren nicht verändern (an den
geprüften n), und die Diff-Prüfung oben zeigt, dass Solver und
Generator unverändert sind.

## G2-Ausgabe für n=19

Aus `g2-n19.log` (Lauf: `PYTHONPATH=.pylibs python3
g2_nauty_check.py 19`, 2026-12-20):

```
n=19 Impl.1: 317955 Baeume, 317955 verschiedene nauty-Zertifikate, A000055=317955 -> OK (15.8s)
n=19 Impl.2: 317955 Baeume, 317955 verschiedene nauty-Zertifikate, A000055=317955 -> OK (15.7s)
n=19 networkx: 317955 Baeume, Zertifikatmenge == results1: True -> OK (21.7s)
G2 GESAMT: BESTANDEN
```

Das heißt: In jeder Ergebnisdatei stehen 317.955 paarweise
nicht-isomorphe Bäume (verschiedene nauty-Zertifikate), die Anzahl
stimmt mit A000055(19) überein, und die unabhängig per networkx
erzeugte Baummenge hat exakt dieselbe Zertifikatmenge. Die
erzeugte Menge ist damit zwingend die Menge aller unbeschrifteten
Bäume mit 19 Knoten; fehlende oder doppelte Bäume können sich
nicht kompensieren.

## Ins Release zu übernehmende Dateien

- `zdom1-shard.cpp`, `zdom2-shard.cpp`, `n19-shard-run.sh`
  (Quelldateien des Shard-Verfahrens),
- diese Dokumentation (`n19-shard-dokumentation.md`),
- `n19-lauf.log` und `g2-n19.log` (Lauf- und G2-Protokoll),
- die Shard-Dateien in `n19-shards/` oder mindestens ihre oben
  tabellierten Zeilenzahlen und SHA-256-Hashes, damit der Merge
  gegen die Ergebnisdateien prüfbar bleibt.

## Grenze

Shard-Dokumentation und Merge-Verifikation zeigen, dass die
Ergebnisdateien exakt die Vereinigung der Shard-Rechnungen sind und
dass das Shard-Verfahren Solver/Generator nicht verändert. Sie
sagen nichts über die Korrektheit der Spieldefinition selbst;
dafür ist die G1-Stichprobe bei n=19 zuständig
(`g1-n19-stichprobe.md`).
