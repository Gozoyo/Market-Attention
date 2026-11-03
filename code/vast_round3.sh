#!/usr/bin/env bash
# Round 3 on a fresh Vast.ai instance: fetch data, verify, run engine checks, run round3.py.
set -euo pipefail
cd "$(dirname "$0")/.."
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
python3 -m pip install --quiet numpy==2.3.5 pandas==2.3.3 duckdb requests scipy scikit-learn==1.7.2 2>&1 | tail -2
mkdir -p work/raw work/data work/ff logs
python3 -B code/build_snapshot.py --raw work/raw --out work/data 2>&1 | tee logs/build_snapshot.log
curl -sSL -o work/ff/ff3.zip https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/F-F_Research_Data_Factors_CSV.zip
python3 -c "import zipfile;zipfile.ZipFile('work/ff/ff3.zip').extractall('work/ff')"
python3 -B code/check_engine.py work/data work/ff/F-F_Research_Data_Factors.csv 2>&1 | tee logs/check_engine.log
python3 -B code/round3.py --data work/data --out results_round3 --workers ${WORKERS:-12} 2>&1 | tee logs/round3.log
python3 -c "import numpy,pandas,platform;print(platform.platform(),platform.python_version(),numpy.__version__,pandas.__version__)" | tee logs/env.txt
cp work/data/snapshot.json results_round3/
tar czf results_round3_bundle.tgz code results_round3 logs
sha256sum results_round3_bundle.tgz | tee logs/bundle_sha256.txt
