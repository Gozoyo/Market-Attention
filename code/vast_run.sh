#!/usr/bin/env bash
# Run on the Vast.ai instance from the directory that holds code/. Fetches the public data
# afresh, verifies hashes, runs the engine checks and every configuration at 0/10/25 bp.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 -m pip install --quiet numpy==2.3.5 pandas==2.3.3 duckdb requests scipy scikit-learn==1.7.2 2>&1 | tail -2
mkdir -p work/raw work/data work/ff results logs
python3 -B code/build_snapshot.py --raw work/raw --out work/data 2>&1 | tee logs/build_snapshot.log
curl -sSL -o work/ff/ff3.zip https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/F-F_Research_Data_Factors_CSV.zip
python3 -c "import zipfile;zipfile.ZipFile('work/ff/ff3.zip').extractall('work/ff')"
sha256sum work/ff/ff3.zip work/ff/F-F_Research_Data_Factors.csv | tee logs/ff_sha256.txt
python3 -B code/check_engine.py work/data work/ff/F-F_Research_Data_Factors.csv 2>&1 | tee logs/check_engine.log
python3 -B code/run_all.py --data work/data --ff work/ff/F-F_Research_Data_Factors.csv --out results --costs 0 10 25 --workers ${WORKERS:-12} 2>&1 | tee logs/run_all.log
python3 -B code/analyze.py results 2>&1 | tee logs/analyze.log
python3 -c "import numpy,pandas,sklearn,platform;print(platform.platform(),platform.python_version(),numpy.__version__,pandas.__version__,sklearn.__version__)" | tee logs/env.txt
cp work/data/snapshot.json work/data/exit_gaps.csv results/
tar czf results_bundle.tgz code results logs
sha256sum results_bundle.tgz | tee logs/bundle_sha256.txt
