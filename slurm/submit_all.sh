#!/bin/bash
# Faz 2 — TRUBA / hamsi kuyruğu (düğüm başına 56 çekirdek kuralı)
# Kullanım: bash slurm/submit_all.sh
set -e
mkdir -p logs

echo ">> Veri hazırlığı"
d1=$(sbatch --parsable -p debug -N 1 -c 56 --time=04:00:00 \
     -o logs/data1-%j.out --job-name=qml-data1 --wrap \
     "source \$HOME/qmlenv/bin/activate; cd \$SLURM_SUBMIT_DIR; \
      python src/data_pipeline.py data/mnist_raw.npz")
d2=$(sbatch --parsable -p debug -N 1 -c 56 --time=04:00:00 \
     -o logs/data2-%j.out --job-name=qml-data2 --dependency=afterok:$d1 --wrap \
     "source \$HOME/qmlenv/bin/activate; cd \$SLURM_SUBMIT_DIR; \
      python src/data_variants.py data/mnist_raw.npz")
echo "   veri işleri: $d1 -> $d2"

echo ">> Alt çalışmalar"
for cfg in s1_preprocessing s2_fullbudget s2b_reverse s3_lr s4_matched; do
  jid=$(sbatch --parsable --job-name=qml-$cfg --dependency=afterok:$d2 \
        slurm/run_job.sh src/phase2_runner.py configs/$cfg.json)
  echo "   $cfg -> $jid"
done
jid=$(sbatch --parsable --job-name=qml-s5 --dependency=afterok:$d2 \
      slurm/run_job.sh src/phase5_d4_convergence.py results/phase5_d4_convergence.json)
echo "   s5 -> $jid"

echo
echo "Durum : squeue -u \$USER"
echo "İlerleme: ls results/cards_phase2/*.json | wc -l   (hedef 585)"
