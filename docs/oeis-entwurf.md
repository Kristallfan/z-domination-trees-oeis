# OEIS-Einreichung: Entwurf (NICHT eingereicht)

Stand 2026-12-20, v1.1.0-Staging. Nur Vorbereitung; keine
Einreichung, keine Nachricht an OEIS. Die Einreichung bleibt
Dieters menschliche Entscheidung und Verantwortung.

## Was eingereicht würde

Erweiterung der fünf bestehenden Einträge A339585–A339589
(Bujtás/Iršič/Klavžar, arXiv:1911.08889; OEIS-Stand Sloane
28.12.2020, n=4..16) um die Terme n=17, n=18 und n=19. Keine
neuen Folgen. Offset bleibt n=4.

| Eintrag | Vergleich | a(17) | a(18) | a(19) | Vollständige Folge n=4..19 |
|---|---|---:|---:|---:|---|
| A339585 | γ_Zg = γ_g | 32112 | 79193 | 197912 | 2, 3, 5, 10, 19, 40, 84, 186, 412, 974, 2277, 5456, 13095, **32112, 79193, 197912** |
| A339586 | γ_Zg = γ_tg | 1036 | 1990 | 3805 | 0, 1, 1, 3, 3, 7, 11, 21, 38, 75, 141, 277, 539, **1036, 1990, 3805** |
| A339587 | γ_Zg = γ | 1045 | 1699 | 2699 | 2, 2, 4, 6, 11, 16, 29, 47, 84, 137, 237, 387, 647, **1045, 1699, 2699** |
| A339588 | γ_Zg > γ_t | 12818 | 35688 | 99305 | 0, 0, 0, 0, 0, 1, 5, 20, 60, 189, 559, 1624, 4571, **12818, 35688, 99305** |
| A339589 | γ_Zg < γ_t | 8118 | 20381 | 50600 | 1, 1, 2, 3, 6, 8, 21, 41, 103, 224, 563, 1328, 3336, **8118, 20381, 50600** |

B-Files (Format „Index Wert", n=4..19) liegen in `data/` bereit:
`b339585.txt`, `b339586.txt`, `b339587.txt`, `b339588.txt`,
`b339589.txt`. Die n=19-Werte wurden direkt aus den
Pro-Baum-Ergebnisdateien unabhängig nachgezählt.

## Vorgeschlagener Kommentar-Text (englisch, OEIS-Stil)

Für jeden der fünf Einträge analog, mit angepasster Vergleichsgröße:

> a(17), a(18) and a(19) computed under the direction of Dieter on
> 2026-12-20 by exact enumeration of all unlabeled trees with 17
> (48629 trees), 18 (123867 trees) and 19 (317955 trees) vertices.
> Two independent implementations
> (centroid-based tree generation with recursive minimax, and
> growth-based generation with AHU deduplication and iterative
> mask DP) gave byte-identical per-tree values; both reproduce all
> terms n=4..16 of Bujtás, Iršič and Klavžar. A third, deliberately
> naive reference implementation of the game definitions agrees
> for n<=12, and the generated tree sets for n=17, 18 and 19 were
> verified against nauty certificates (all pairwise
> non-isomorphic, count equal to A000055, set equal to
> networkx.nonisomorphic_trees). The n=19 computation used 12
> index-modulo shards per implementation with unchanged solver and
> generator logic. No
> continuation beyond n=16 was found in OEIS, arXiv, GitHub, Zenodo
> or MathWorld as of 2026-12-20; this is a statement about the
> documented record, not a claim of worldwide first computation.

Ehrliche Neuheitsformulierung: „keine dokumentierte Fortsetzung
gefunden", keine Behauptung weltweiter Erstberechnung.

## Vorgeschlagene Programm-/Link-Angaben

- Programm: C++17-Quellcode beider Implementierungen
  (`zdom1.cpp`, `zdom2.cpp`) plus Python-Prüfskripte
  (`g1_reference.py`, `g2_nauty_check.py`); Startanleitung und
  Prüfsummen im Ergebnisbericht `ergebnis.md`.
- Dauerhaft erreichbares Repository: Das private GitHub-Repository
  `Kristallfan/z-domination-trees-oeis` existiert, ist aber noch
  nicht befüllt oder öffentlich; Zenodo ist nicht verbunden. Ein
  stabiler öffentlicher Link ist vor der Einreichung vorzuziehen.
- Referenz auf die Originalarbeit in den Einträgen bleibt
  erhalten; neue Berechnung klar als spätere Erweiterung
  kennzeichnen, mit Datum.

## Reihenfolge (Lumens Empfehlung)

Nicht alle fünf gleichzeitig einreichen. Zuerst **A339585**
vollständig vorbereiten und einreichen — die Hauptfolge
(γ_Zg = γ_g), an der auch die offene asymptotische Frage der
Originalarbeit hängt — und die Reaktion der OEIS-Redaktion
abwarten. Danach die übrigen vier mit Verweis auf die
akzeptierte Erweiterung.

## Checkliste für Dieters Einreichungsentscheidung

- [ ] OEIS-Konto und menschliche Einreichung durch Dieter.
- [ ] Autorenangabe „Dieter“ und transparente Angabe der
      KI-Unterstützung (Juno) in der von OEIS verlangten Form
      bestätigen; Dieter muss Methode und Grenzen selbst erklären
      und verantworten können.
- [ ] Entscheiden: A339585 zuerst (Empfehlung) oder alle fünf.
- [ ] Repository befüllen, Lizenz-Gate klären, öffentlich
      schalten und gegebenenfalls Zenodo verbinden.
- [ ] Kommentar-Text oben in eigenen Worten freigeben oder anpassen.
- [ ] B-File hochladen (data/b339585.txt usw. liegen bereit).
- [ ] Nach Einreichung: Editor-Rückfragen beantworten.
