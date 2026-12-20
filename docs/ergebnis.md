# Ergebnis: Z-Domination-Game auf Bäumen, n=17, 18 und 19 (2026-12-20)

Angriff nach eingefrorenem Protokoll (`protokoll.md`), von Dieter gewählt.
Dieses Dokument ist Teil des unveröffentlichten v1.1.0-Stagings.
Nichts wurde an Lumen oder OEIS gesendet, nichts veröffentlicht und
keine Zenodo-Verbindung hergestellt.

## Ergebnis in einem Satz

Für alle 48.629 unbeschrifteten Bäume mit 17 Knoten wurden
γ_Zg, γ_g, γ_tg, γ und γ_t exakt berechnet; die fünf
Vergleichszählungen sind

| Folge | Vergleich | a(17) |
|---|---|---:|
| A339585 | γ_Zg = γ_g | **32112** |
| A339586 | γ_Zg = γ_tg | **1036** |
| A339587 | γ_Zg = γ | **1045** |
| A339588 | γ_Zg > γ_t | **12818** |
| A339589 | γ_Zg < γ_t | **8118** |

(Kontrolle: γ_Zg = γ_t bei 48629 − 12818 − 8118 = 27693 Bäumen;
die bekannten Ungleichungen γ ≤ γ_Zg ≤ γ_g und γ_Zg ≤ γ_tg sind
für jeden der 48.629 Bäume erfüllt, 0 Verletzungen.)

Erweiterungen n=18 und n=19: siehe Abschnitt „Erweiterungen" unten
sowie `n19-ergebnis.md`.

## Definitionen (aus Bujtás/Iršič/Klavžar, arXiv:1911.08889, §1–2, §7)

Alle Spiele sind D-Spiele: **Dominator beginnt**, Staller zieht
abwechselnd; Dominator minimiert die Gesamtzahl der Züge, Staller
maximiert sie; bei optimalem Spiel ist die Spiellänge die jeweilige
Invariante. Sei S die Menge der bisher gewählten Knoten.

- **Domination Game** (γ_g): Zug v legal, wenn
  N[v] ∖ ⋃_{u∈S} N[u] ≠ ∅. Ende, wenn ⋃ N[u] = V.
- **Total Domination Game** (γ_tg): Zug v legal, wenn
  N(v) ∖ ⋃_{u∈S} N(u) ≠ ∅. Ende, wenn ⋃ N(u) = V.
- **Z-Domination Game** (γ_Zg): Zug v legal, wenn
  N(v) ∖ ⋃_{u∈S} N[u] ≠ ∅, d. h. v muss einen noch nicht
  dominierten **Nachbarn** haben; nach dem Zug ist die ganze
  geschlossene Nachbarschaft N[v] dominiert. Ende, wenn
  ⋃ N[u] = V.
- **γ** (Domination Number): Minimum |S| mit N[S] = V.
- **γ_t** (Total Domination Number): Minimum |S| mit N(S) = V.

Die fünf OEIS-Folgen (Definitionen aus den OEIS-Einträgen selbst,
abgerufen 2026-12-20; alle Offset n=4, Autor N. J. A. Sloane,
28.12.2020, Quelle Table 1 der Arbeit):

- A339585: Anzahl Bäume mit n Knoten und γ_Zg = γ_g.
- A339586: Anzahl Bäume mit n Knoten und γ_Zg = γ_tg.
- A339587: Anzahl Bäume mit n Knoten und γ_Zg = γ.
- A339588: Anzahl Bäume mit n Knoten und γ_Zg > γ_t.
- A339589: Anzahl Bäume mit n Knoten und γ_Zg < γ_t.

Gleichheitsfall γ_Zg = γ_t wird von keiner Folge direkt gezählt;
er ergibt sich als Rest zur Gesamtzahl (A000055).

## Methode: zwei unabhängige Implementierungen

**Implementierung 1** (`zdom1.cpp`, C++17/OpenMP):
- Generator: Zentroid-Zerlegung. Unizentrale Bäume als Multimengen
  von Wurzelbäumen (Zweige am Zentroid, jeder Zweig ≤ (n−1)/2 Knoten);
  bizentrale Bäume (n gerade) als ungeordnete Paare von Wurzelbäumen
  mit n/2 Knoten. Wurzelbäume werden rekursiv über nichtfallende
  Kind-Multimengen erzeugt.
- Solver: rekursives Minimax über (Dominiert-Maske, Zugrecht) mit
  Memoisation; γ/γ_t per Branch-and-Bound (Verzweigung auf einen
  undominierten Knoten).

**Implementierung 2** (`zdom2.cpp`, C++17/OpenMP), andere Logik:
- Generator: Wachstumsverfahren. Aus jedem Baum mit n−1 Knoten wird
  durch Anhängen eines Blatts an jeden Knoten ein Kandidat erzeugt;
  Deduplikation über die kanonische Zentroid-AHU-Kodierung, iterativ
  ab n=1.
- Solver: iterative DP über alle erreichbaren (Maske, Zugrecht)-
  Zustände, ausgewertet absteigend nach Popcount der Maske (keine
  Rekursion); γ/γ_t per vollständiger Aufzählung aller 2^n
  Teilmengen mit OR-DP.

Beide geben pro Baum eine Zeile „kanonische Kodierung, γ_Zg γ_g γ_tg
γ γ_t" aus, sortiert nach Kodierung. Die Kodierung dient nur als
Baum-Identifikator für den Hash-Vergleich.

## Reproduktion n=4..16

Implementierung 1 reproduziert **alle** dokumentierten Werte exakt
(Table 1 der Arbeit = OEIS A339585–A339589), Baumzahlen gegen
A000055:

| n | #Bäume | Zg=g | Zg=tg | Zg=γ | Zg>γ_t | Zg<γ_t | Solve-Zeit Impl. 1 |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 4 | 2 | 2 | 0 | 2 | 0 | 1 | <0,01 s |
| 5 | 3 | 3 | 1 | 2 | 0 | 1 | <0,01 s |
| 6 | 6 | 5 | 1 | 4 | 0 | 2 | <0,01 s |
| 7 | 11 | 10 | 3 | 6 | 0 | 3 | 0,001 s |
| 8 | 23 | 19 | 3 | 11 | 0 | 6 | 0,002 s |
| 9 | 47 | 40 | 7 | 16 | 1 | 8 | 0,005 s |
| 10 | 106 | 84 | 11 | 29 | 5 | 21 | 0,012 s |
| 11 | 235 | 186 | 21 | 47 | 20 | 41 | 0,055 s |
| 12 | 551 | 412 | 38 | 84 | 60 | 103 | 0,304 s |
| 13 | 1301 | 974 | 75 | 137 | 189 | 224 | 1,176 s |
| 14 | 3159 | 2277 | 141 | 237 | 559 | 563 | 4,295 s |
| 15 | 7741 | 5456 | 277 | 387 | 1624 | 1328 | 18,783 s |
| 16 | 19320 | 13095 | 539 | 647 | 4571 | 3336 | 79,716 s |

Skalierung ≈ ×4,3 pro n; Hochrechnung für n=17 lag bei wenigen
Minuten, weit unter dem Kill-Kriterium.

## n=17: Lauf und Verifikation

- Impl. 1: 48.629 Bäume (A000055 exakt), Solve-Zeit 354,4 s
  (unter gleichzeitiger Last der Impl.-2-Tests, daher Obergrenze).
- Impl. 2: 48.629 Bäume, Generator 3,3 s (inkl. Aufbau aller
  kleineren n), Solve-Zeit 331,0 s.
- Beide liefern identische a(17)-Werte (Tabelle oben) und
  **byte-identische Pro-Baum-Ergebnisdateien**
  (`results1-n17.txt` = `results2-n17.txt`, `cmp` ohne Abweichung),
  SHA-256:
  `5fcef9b9a928f199f3298a0f6ab126fae530204f76d9e1d260d01e506f6f4802`
- Stichprobe der Unabhängigkeit: auch bei n=13 sind die
  Pro-Baum-Dateien beider Implementierungen byte-identisch
  (SHA-256 `f780b35aefd2b4f574927c1dad577d6cf51d5b0c594a00cfdcb3eb1200f627d5`).
- Zusatzkontrollen an den n=17-Daten: γ ≤ γ_Zg, γ_Zg ≤ γ_g,
  γ_Zg ≤ γ_tg für alle Bäume; γ_Zg-Verteilung: 1:1, 2:7, 3:56,
  4:292, 5:1554, 6:5997, 7:15037, 8:19653, 9:6000, 10:32
  (Summe 48.629).

## Erweiterungen

n=18 (123.867 Bäume, A000055 exakt) wurde mit beiden
Implementierungen gerechnet und stimmt pro Baum byte-identisch
überein:

| Folge | Vergleich | a(18) |
|---|---|---:|
| A339585 | γ_Zg = γ_g | **79193** |
| A339586 | γ_Zg = γ_tg | **1990** |
| A339587 | γ_Zg = γ | **1699** |
| A339588 | γ_Zg > γ_t | **35688** |
| A339589 | γ_Zg < γ_t | **20381** |

(Kontrolle: γ_Zg = γ_t bei 123867 − 35688 − 20381 = 67798 Bäumen;
0 Verletzungen der Ungleichungen γ ≤ γ_Zg ≤ γ_g, γ_Zg ≤ γ_tg.)
Laufzeiten: Impl. 1 Solve 1478,8 s, Impl. 2 Generator 8,7 s +
Solve 1460,1 s. SHA-256 der beiden identischen
Pro-Baum-Dateien (`results1-n18.txt` = `results2-n18.txt`):
`95ad3370ee6effe3139af87dcb356147bb37472a22776f9508dcdea24257cc9a`.
Auch mit den n=18-Zahlen („79193", „13095, 32112, 79193") fand die
Literatursuche am 2026-12-20 keinen einschlägigen Treffer.

n=19 wurde nach Dieters Freigabe und der vereinbarten Cutoff-Regel
ebenfalls berechnet und in dieses v1.1.0-Staging integriert:
317.955 Bäume (A000055 exakt), beide Implementierungen pro Baum
byte-identisch, SHA-256
`d9b497a4cfef8cdf551bce10d80761e5517d911fd31c341b2b8366f5f606ac59`.

| Folge | Vergleich | a(19) |
|---|---|---:|
| A339585 | γ_Zg = γ_g | **197912** |
| A339586 | γ_Zg = γ_tg | **3805** |
| A339587 | γ_Zg = γ | **2699** |
| A339588 | γ_Zg > γ_t | **99305** |
| A339589 | γ_Zg < γ_t | **50600** |

Kontrolle: γ_Zg = γ_t bei 317955 − 99305 − 50600 = 168050 Bäumen;
0 Verletzungen der Ungleichungen. Wegen VM-Neustarts lief n=19 in
12 Shards pro Implementierung bei unveränderter Solver- und
Generatorlogik; Details, Laufzeiten und G2-nauty-Prüfung stehen in
`n19-ergebnis.md`.

## Literaturprüfung (2026-12-20, vor jeder Neuheitsbehauptung)

Geprüft unmittelbar am Angriffstag, nach der n=17-Rechnung auch mit
den neuen Zahlenwerten:

- **OEIS**: A339585–A339589 direkt abgerufen; alle enden bei n=16
  (Tabellen n=4..16), Stand Sloane 28.12.2020, keine Fortsetzung.
- **arXiv**: „Z-domination game" ist arXiv:1911.08889 (20.11.2019,
  Bäume bis 16 Knoten); die Einführungsarbeit „The variety of
  domination games" (arXiv:1807.02695) enthält keine solche Tabelle.
  Phrasensuchen nach γ_Zg mit 17–20 Knoten fanden keine
  Fortsetzung.
- **GitHub/Zenodo**: Phrasensuchen („Z-domination game" trees /
  zenodo) fanden kein Repository und keinen Datensatz mit einer
  Fortsetzung; Treffer waren die Originalarbeit und OEIS.
- **MathWorld**: kein Eintrag zum Z-Domination-Game gefunden.
- **Neue Zahlen**: Suchen nach „32112" im Z-Domination-Kontext und
  nach der Folge „13095, 32112" fanden keinen Treffer, der den
  Wert enthielte; der einzige einschlägige Treffer war A339585
  selbst mit Ende bei 13095.

Ehrliche Grenze: Das ist eine Suchaussage, kein Beweis, dass
niemand die Werte kennt. Unveröffentlichte Tabellen (etwa der
Autorengruppe oder aus der Košmrlj-Software) und nicht indexierte
Quellen sind nicht ausgeschlossen. Getragen wird nur: In OEIS,
arXiv, GitHub, Zenodo und MathWorld ist am 2026-12-20 keine
Fortsetzung n≥17 dokumentiert gefunden worden.

## Einordnung

Das Erfolgskriterium des Protokolls ist erfüllt: fünf OEIS-Folgen
um einen exakt berechneten, doppelt unabhängig verifizierten Term
verlängert, nach exakter Reproduktion aller früheren Terme.
Es bleibt, was das Protokoll vorab sagte: ein inkrementeller
Aufzählungsfortschritt, kein tiefer Satz — aber ein kleines Stück
Landkarte, messbar und zertifiziert, wo vorher seit 2020 nichts
dokumentiert war. Ob die Werte bei OEIS eingereicht werden, ist
Dieters Entscheidung; eingereicht wurde nichts.

## Dateien

- `protokoll.md` — eingefrorene Kriterien.
- `zdom1.cpp` / `zdom1` — Implementierung 1 (Zentroid-Generator,
  rekursives Minimax, Branch-and-Bound).
- `zdom2.cpp` / `zdom2` — Implementierung 2 (Wachstums-Generator
  mit AHU-Deduplikation, iterative Masken-DP, Teilmengen-Aufzählung).
- `data/results1-n17.txt.gz` … `data/results1-n19.txt.gz` und
  `data/results2-n17.txt.gz` … `data/results2-n19.txt.gz` —
  Pro-Baum-Ergebnisse beider Implementierungen, sortiert nach
  kanonischer Kodierung.
- `data/counts-n4-n19.csv` und `data/b339585.txt` …
  `data/b339589.txt` — Zählungen beziehungsweise B-Files bis n=19.
- `docs/ergebnis.md` — dieser Bericht; `docs/n19-ergebnis.md` —
  ausführlicher n=19-Bericht.

Reproduktion der Läufe:
`g++ -O3 -fopenmp -o zdom1 zdom1.cpp && ./zdom1 17 results1-n17.txt`
und analog `zdom2`.

## Offene Punkte

- OEIS-Einreichung: nicht erfolgt; menschliche Einreichung und
  Verantwortung bleiben Dieters Gate.
- Zenodo-/Veröffentlichungs-Gate: Das einzelne Lizenzfeld in den
  Metadaten ist vorläufig und noch nicht endgültig entschieden;
  dokumentierte Absicht bleibt Code MIT, Daten/Dokumentation
  CC BY 4.0.
- Die asymptotische Frage der Arbeit (Problem 7.1, Anteil der
  Bäume mit γ_Zg = γ_g) bleibt offen; die neuen Anteile
  (n=16: 13095/19320 ≈ 0,678; n=17: 32112/48629 ≈ 0,660;
  n=18: 79193/123867 ≈ 0,639; n=19: 197912/317955 ≈ 0,622)
  sind Datenpunkte, keine Antwort.

## Abschluss-Gates G1/G2 (2026-12-20)

Lumens Gates G1 (naive Referenzimplementierung, n=4..12, exakte
Übereinstimmung) und G2 (nauty-Zertifikate: Baummenge n=17/18/19
paarweise nicht-isomorph, Anzahl A000055, Menge identisch mit
networkx) sind bestanden. Details, OEIS-Entwurf und B-Files:
siehe `gates-ergebnis.md` und `oeis-entwurf.md`. G3/G4
(Veröffentlichung, OEIS-Einreichung) nur vorbereitet, nicht
ausgeführt.
