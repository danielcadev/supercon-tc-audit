#!/bin/bash
set -euo pipefail
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
export MKL_NUM_THREADS=2 BLIS_NUM_THREADS=2 NUMEXPR_NUM_THREADS=2
cd "$(dirname "$0")"
export HOME="$PWD" TMPDIR="$PWD/.tmp" XDG_CACHE_HOME="$PWD/.cache" PYTHONDONTWRITEBYTECODE=1 PYTHONNOUSERSITE=1 PYTHONHASHSEED=0
mkdir -p input logs results .tmp .cache
export PYTHONPATH="$PWD/.deps"
exec python3 guard.py "${1:-all}"
