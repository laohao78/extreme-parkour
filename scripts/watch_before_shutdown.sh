#!/usr/bin/env bash
# Preserve training state before the scheduled shutdown (2026-12-05 02:36:57).
# - normal completion: copy final weights (written to model_0.pt by this fork)
#   to model_7000.pt and refresh the curve
# - still running at the deadline: stop gracefully, keep the newest loadable
#   checkpoint as model_shutdown_backup.pt
set -uo pipefail

BASE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
LOG="$BASE/setup-logs/train-101-04-base-delay.log"
DIR="$BASE/repo/legged_gym/logs/parkour_new/101-04-base-delay"
OUT="$BASE/setup-logs/shutdown-watch.log"
PY=/opt/conda/envs/parkour/bin/python
DEADLINE="2026-12-05 02:30:00"

exec >>"$OUT" 2>&1
echo "===== $(date '+%F %T') shutdown watch start (deadline $DEADLINE) ====="

PID=$(pgrep -f "train[.]py --exptid 101-04-base-delay" | head -1)
echo "training pid=$PID"
DEADLINE_TS=$(date -d "$DEADLINE" +%s)

while [ -n "$PID" ] && kill -0 "$PID" 2>/dev/null; do
  if [ "$(date +%s)" -ge "$DEADLINE_TS" ]; then
    echo "$(date '+%F %T') deadline reached, stopping training"
    kill -TERM "$PID" 2>/dev/null || true
    for _ in $(seq 1 60); do
      kill -0 "$PID" 2>/dev/null || break
      sleep 1
    done
    if kill -0 "$PID" 2>/dev/null; then
      echo "$(date '+%F %T') sending KILL"
      kill -KILL "$PID" 2>/dev/null || true
    fi
    break
  fi
  sleep 15
done

if grep -aq "Learning iteration 6999/7000" "$LOG" 2>/dev/null; then
  echo "$(date '+%F %T') normal completion detected"
  cp -f "$DIR/model_0.pt" "$DIR/model_7000.pt"
  echo "saved final weights -> $DIR/model_7000.pt"
else
  echo "$(date '+%F %T') training did not complete; preserving latest checkpoint"
  FOUND=""
  for f in $(ls "$DIR"/model_*.pt 2>/dev/null | sort -V -r); do
    if "$PY" -c 'import sys, torch; d = torch.load(sys.argv[1], map_location="cpu"); assert "model_state_dict" in d' "$f" >/dev/null 2>&1; then
      FOUND="$f"
      break
    fi
  done
  if [ -n "$FOUND" ]; then
    cp -f "$FOUND" "$DIR/model_shutdown_backup.pt"
    echo "backed up $FOUND -> $DIR/model_shutdown_backup.pt"
  else
    echo "ERROR: no loadable checkpoint found"
  fi
fi

echo "--- checkpoints ---"
ls -lh "$DIR" | tail -6

echo "$(date '+%F %T') refreshing curve"
"$PY" "$BASE/scripts/plot_curves.py" \
  --log "$BASE/setup-logs/train-101-01-base.log" \
  --log "$BASE/setup-logs/train-101-03-base-cont.log:6000" \
  --log "$LOG:8000" \
  --label "101-01 → 101-03 → 101-04 (total)" \
  --out "$BASE/plots/train-resume-to-15000.png"

sync
echo "===== $(date '+%F %T') shutdown watch done ====="
