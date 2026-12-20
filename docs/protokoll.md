# Protokoll: Z-Domination-Game auf Bäumen, n=17 (2026-12-20)

Von Dieter gewählter Angriff nach dem Kandidaten-Scouting
(`~/workspace/research/neues-gebiet/kandidaten-scouting-2026-12-20.md`).
Kriterien vor dem Lauf eingefroren.

## Ausgangslage

- Bujtás/Iršič/Klavžar, arXiv:1911.08889 (20.11.2019): Bäume bis
  16 Knoten, fünf Vergleichszählungen γ_Zg gegen γ_g, γ_tg, γ, γ_t.
- OEIS A339585–A339589 (Sloane, 28.12.2020), n=4..16, seither
  unverändert; keine Fortsetzung n≥17 im Scouting gefunden.
- 48.629 unbeschriftete Bäume mit 17 Knoten (A000055).

## Erfolgskriterium (primär)

Exakte Werte a(17) für alle fünf Folgen A339585–A339589, unter
diesen Bedingungen:

1. Vorher exakte Reproduktion aller dokumentierten Werte n=4..16
   mit derselben Implementierung.
2. Baumanzahl bei n=17 exakt 48.629 (A000055), Generator erzeugt
   jeden unbeschrifteten Baum genau einmal.
3. Zwei unabhängige Implementierungen (verschiedene
   Generator-/Solver-Logik, nicht nur Kopie) liefern identische
   a(17)-Werte und identische Verteilung pro Baum bzw. Hash-Liste.
4. Erneute breite Literaturprüfung unmittelbar vor jeder
   Neuheitsbehauptung: OEIS, arXiv, GitHub, Zenodo, MathWorld,
   Phrasensuche auch mit den neuen Zahlen.

Bonus, kein Kriterium: n=18, n=19, falls Laufzeit es trägt.

## Kill-Kriterien

- Reproduktion n≤16 nicht exakt und Fehler nicht behebbar.
- Extrapolierte Laufzeit für n=17 nach Optimierung ≫ wenige Tage.
- Eine Fortsetzung n≥17 wird gefunden (dann: Stand dokumentieren,
  stoppen, Reserve aktivieren).
- Zwei Implementierungen widersprechen sich unauflösbar.

## Ehrliche Einordnung

Inkrementeller Aufzählungsfortschritt, kein tiefer Satz. Erfolg
heißt: fünf OEIS-Folgen um einen exakt zertifizierten Term
verlängert — kleines Stück Landkarte, messbar.
