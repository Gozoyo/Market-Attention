#!/usr/bin/env bash
# Round 2 on the Vast.ai instance (after vast_run.sh): buffer experiment + sell diagnostics.
set -euo pipefail
cd "$(dirname "$0")/.."
FF=work/ff/F-F_Research_Data_Factors.csv
python3 -B code/run_all.py --registry build_innovation --data work/data --ff $FF --out results_innovation --costs 0 10 25 --workers ${WORKERS:-12} 2>&1 | tee logs/run_innovation.log
python3 -B code/analyze.py results_innovation 2>&1 | tee logs/analyze_innovation.log
for c in 0 10 25; do python3 -B code/diagnostics.py work/data $FF results_innovation $c 2>&1 | tee logs/diagnostics_${c}bp.log; cp results_innovation/tables/sell_diagnostics.csv results_innovation/tables/sell_diagnostics_${c}bp.csv; done
tar czf results_innovation_bundle.tgz code results_innovation logs
sha256sum results_innovation_bundle.tgz | tee logs/innovation_bundle_sha256.txt
