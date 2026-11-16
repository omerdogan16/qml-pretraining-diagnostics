#!/bin/bash
# Revision campaign (MLST-105986) - TRUBA / hamsi.
#
# Usage, from the project folder:
#   bash slurm/submit_revision.sh            # data job + 7 campaign jobs
#   bash slurm/submit_revision.sh --check    # only verify the account works
#
# Requires data/mnist_raw.npz and the venv at $HOME/qmlenv
# (see slurm/setup_env.sh). Every cell is resumable: re-submitting a
# config skips cards that already exist in results/cards_revision/.
set -e
cd "$(dirname "$0")/.."
mkdir -p logs results/cards_revision

PART=${PART:-hamsi}
ACCT_OPT=""
[ -n "$ACCOUNT" ] && ACCT_OPT="-A $ACCOUNT"

echo ">> Account check on partition $PART"
sbatch --test-only $ACCT_OPT -p $PART -N 1 -n 1 -c 56 --time=00:10:00 \
       --wrap '/bin/true' || {
  echo "!! sbatch refused the job. Check: sacctmgr show assoc user=\$USER"
  echo "!! and write to grid-teknik@ulakbim.gov.tr if no association exists."
  exit 1; }
[ "$1" = "--check" ] && exit 0

[ -f data/mnist_raw.npz ] || { echo "!! data/mnist_raw.npz missing"; exit 1; }

ENV='module purge; module load miniconda3 2>/dev/null || true;
     source $HOME/qmlenv/bin/activate; cd $SLURM_SUBMIT_DIR;
     export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1;
     export QML_WORKERS=$SLURM_CPUS_PER_TASK'

d=$(sbatch --parsable $ACCT_OPT -p $PART -N 1 -n 1 -c 56 --time=01:00:00 \
     -J rev-data -o logs/rev-data-%j.out \
     --wrap "$ENV; python src/make_data.py data/mnist_raw.npz")
echo "data job: $d"

for cfg in rev_r1_q12_minmax rev_r1_q8_centred rev_r2_q8_meanz rev_r2_q12_meanz \
           rev_r3_4v9_q4 rev_r3_4v9_q8 rev_r3_4v9_q12; do
  j=$(sbatch --parsable $ACCT_OPT -p $PART -N 1 -n 1 -c 56 --time=1-00:00:00 \
       --dependency=afterok:$d -J $cfg -o logs/$cfg-%j.out \
       --wrap "$ENV; python src/revision_runner.py configs/$cfg.json")
  echo "$cfg: $j"
done
echo ">> Progress:  ls results/cards_revision | wc -l   (target 350)"
echo ">> Summary:   python src/revision_summary.py"
