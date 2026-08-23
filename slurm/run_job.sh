#!/bin/bash
#SBATCH -J qml
#SBATCH -p debug
#SBATCH -N 1
#SBATCH -n 1
#SBATCH -c 56
#SBATCH --time=04:00:00
#SBATCH -o logs/%x-%j.out
#SBATCH -e logs/%x-%j.err

# TRUBA kuralı: hamsi kuyruğunda düğüm başına 56 ve katları çekirdek
# talep edilmelidir. Bu nedenle -c 56 kullanılır ve tahsis edilen
# çekirdekler QML_WORKERS ile paralel hücrelere dağıtılır.
#
# Kullanım:
#   sbatch slurm/run_job.sh src/phase2_runner.py configs/s1_preprocessing.json

module purge
module load miniconda3 2>/dev/null || module load python/3.11 2>/dev/null || true
source $HOME/qmlenv/bin/activate
cd $SLURM_SUBMIT_DIR
mkdir -p logs

# Her hücre tek çekirdekte koşar; 56 hücre aynı anda işlenir.
export QML_WORKERS=${QML_WORKERS:-$SLURM_CPUS_PER_TASK}
export OMP_NUM_THREADS=1
export MKL_NUM_THREADS=1
export OPENBLAS_NUM_THREADS=1

echo "Başlangıç : $(date)"
echo "Düğüm     : $(hostname)"
echo "İş no     : $SLURM_JOB_ID"
echo "İşçi      : $QML_WORKERS"
echo "Komut     : python $1 $2"
python "$1" "$2"
echo "Bitiş     : $(date)"
