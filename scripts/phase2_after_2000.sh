#!/usr/bin/env bash
# Two-phase continuation:
#   phase 1: 101-03-base-cont runs until new-iteration 2000 (total 8000) without delay
#   phase 2: resume from model_2000 with --delay for 7000 iterations (total 15000)
set -uo pipefail

BASE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
LOG1="$BASE/setup-logs/train-101-03-base-cont.log"
LOG2="$BASE/setup-logs/train-101-04-base-delay.log"
CKPT="$BASE/repo/legged_gym/logs/parkour_new/101-03-base-cont/model_2000.pt"
OUT="$BASE/setup-logs/phase2-scheduler.log"

exec >>"$OUT" 2>&1
echo "===== $(date '+%F %T') scheduler start ====="

PID=$(pgrep -f "train[.]py --exptid 101-03-base-cont" | head -1)
if [ -z "$PID" ]; then
  echo "ERROR: phase1 process not found"
  exit 1
fi
echo "phase1 pid=$PID"

while true; do
  if grep -aq "Learning iteration 2001/" "$LOG1"; then
    echo "$(date '+%F %T') iteration 2001 logged (model_2000 should be saved)"
    break
  fi
  if ! kill -0 "$PID" 2>/dev/null; then
    echo "ERROR: phase1 exited before iteration 2001"
    exit 1
  fi
  sleep 10
done

echo "$(date '+%F %T') stopping phase1"
kill -TERM "$PID" 2>/dev/null || true
for _ in $(seq 1 60); do
  kill -0 "$PID" 2>/dev/null || break
  sleep 1
done
if kill -0 "$PID" 2>/dev/null; then
  echo "phase1 did not exit, sending KILL"
  kill -KILL "$PID" 2>/dev/null || true
  sleep 3
fi

if [ ! -s "$CKPT" ]; then
  echo "ERROR: checkpoint missing: $CKPT"
  exit 1
fi
ls -lh "$CKPT"
sleep 5   # let the GPU settle

echo "$(date '+%F %T') starting phase2 (--delay, 7000 iters)"
cd "$BASE"
nohup bash scripts/run_parkour.sh train.py \
  --exptid 101-04-base-delay --device cuda:0 --no_wandb \
  --resume --resumeid 101-03 --delay --max_iterations 7000 \
  > "$LOG2" 2>&1 &
NEWPID=$!
echo "phase2 pid=$NEWPID"

for _ in $(seq 1 120); do
  if grep -aq "Learning iteration 2/" "$LOG2" 2>/dev/null; then
    echo "$(date '+%F %T') phase2 running"
    break
  fi
  if grep -aqE "Traceback|RuntimeError|CUDA error" "$LOG2" 2>/dev/null; then
    echo "$(date '+%F %T') phase2 ERROR"
    break
  fi
  if ! kill -0 "$NEWPID" 2>/dev/null; then
    echo "$(date '+%F %T') phase2 exited"
    break
  fi
  sleep 5
done
tail -25 "$LOG2"
echo "===== $(date '+%F %T') scheduler done ====="
