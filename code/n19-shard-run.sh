#!/bin/bash
# n=19 in 12 Shards pro Implementierung, wiederaufnehmbar:
# fertige Shards (exakte Zeilenzahl) werden uebersprungen.
# Grund: zwei VM-Neustarts (SIGTERM) beendeten ungeshardete Laeufe
# nach ca. 50 bzw. 98 min ohne Ergebnisdatei (kein Checkpoint).
# Solver/Generator unveraendert; zdom{1,2}-shard.cpp partitioniert
# nur die nach Kodierung sortierte Baumliste per Index mod 12.
# Shard-Pipeline an n=16 gegen results{1,2}-n16.txt byte-identisch
# verifiziert (2026-12-20).
set -u
cd "$(dirname "$0")" || exit 1
LOG="n19-lauf.log"
SHARDS=12
TOTAL=317955
mkdir -p n19-shards
ts() { TZ=Europe/Berlin date '+%Y-%m-%dT%H:%M:%S%z'; }
log() { echo "[$(ts)] $*" | tee -a "$LOG"; }
expected_lines() {
  local s="$1" base=$((TOTAL / SHARDS)) rem=$((TOTAL % SHARDS))
  if [ "$s" -lt "$rem" ]; then echo $((base + 1)); else echo "$base"; fi
}
run_impl() {
  local num="$1" bin="$2" final="$3"
  if [ -f "$final" ] && [ "$(wc -l < "$final")" -eq "$TOTAL" ]; then
    log "Impl $num: $final existiert vollstaendig, uebersprungen."
    return 0
  fi
  local s exp shard tmp start end rc lines
  for ((s = 0; s < SHARDS; s++)); do
    exp=$(expected_lines "$s")
    shard=$(printf 'n19-shards/impl%d-shard%02d-of-%d.txt' "$num" "$s" "$SHARDS")
    if [ -f "$shard" ] && [ "$(wc -l < "$shard")" -eq "$exp" ]; then
      log "Impl $num Shard $s/$SHARDS: existiert vollstaendig ($exp Zeilen), uebersprungen."
      continue
    fi
    tmp="$shard.tmp"
    rm -f "$tmp"
    start=$(date +%s)
    log "Impl $num Shard $s/$SHARDS: Start $bin 19 $tmp $s $SHARDS (erwartet $exp Zeilen)"
    "$bin" 19 "$tmp" "$s" "$SHARDS" >> "$LOG" 2>&1
    rc=$?
    end=$(date +%s)
    log "Impl $num Shard $s/$SHARDS: Exit-Code $rc, Wandzeit $((end - start)) s"
    if [ "$rc" -ne 0 ]; then log "Impl $num Shard $s: FEHLER, Abbruch."; return "$rc"; fi
    lines=$(wc -l < "$tmp")
    if [ "$lines" -ne "$exp" ]; then
      log "Impl $num Shard $s: FEHLER Zeilenzahl $lines != $exp, Abbruch."
      return 2
    fi
    mv "$tmp" "$shard"
    log "Impl $num Shard $s/$SHARDS: fertig, $shard ($lines Zeilen)."
  done
  # Merge: LC_ALL=C sort der Shard-Zeilen = Sortierung nach Kodierung
  local merged="$final.tmp"
  LC_ALL=C sort n19-shards/impl${num}-shard*-of-${SHARDS}.txt > "$merged"
  lines=$(wc -l < "$merged")
  log "Impl $num: Merge-Zeilenzahl $lines (erwartet $TOTAL)"
  if [ "$lines" -ne "$TOTAL" ]; then
    log "Impl $num: FEHLER Merge-Zeilenzahl, $merged nicht umbenannt."
    return 2
  fi
  mv "$merged" "$final"
  log "Impl $num: $final fertig."
  return 0
}
log "n=19 Shard-Gesamtlauf gestartet/wiederaufgenommen (12 Shards, sequenziell Impl 1 dann Impl 2)."
run_impl 1 ./zdom1-n19-shard results1-n19.txt
rc=$?
if [ "$rc" -ne 0 ]; then log "Shard-Gesamtlauf abgebrochen nach Impl 1, Code $rc."; exit "$rc"; fi
run_impl 2 ./zdom2-n19-shard results2-n19.txt
rc=$?
if [ "$rc" -ne 0 ]; then log "Shard-Gesamtlauf abgebrochen nach Impl 2, Code $rc."; exit "$rc"; fi
log "n=19 Shard-Gesamtlauf DONE: beide Implementierungen fertig."
