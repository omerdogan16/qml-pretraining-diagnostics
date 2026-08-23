#!/bin/bash
# TRUBA ortam kurulumu (bir kez).
# Kuyruğa göndererek çalıştırın:
#   sbatch -p hamsi --time=01:00:00 -N 1 -c 56 -o logs/setup-%j.out --wrap "bash slurm/setup_env.sh"
set -e
module purge
module load miniconda3 2>/dev/null || module load python/3.11 2>/dev/null || true
python3 -m venv $HOME/qmlenv
source $HOME/qmlenv/bin/activate
pip install --upgrade pip
pip install pennylane scikit-learn scipy numpy
python -c "import pennylane, sklearn, scipy, numpy; print('kurulum tamam:', pennylane.__version__)"
