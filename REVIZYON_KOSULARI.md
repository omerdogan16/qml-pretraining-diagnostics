# Revizyon koşuları — TRUBA adımları

Toplam 350 gürültüsüz koşu, 7 iş. Ön kayıt: https://doi.org/10.17605/OSF.IO/QB7NV (5 Aralık 2026). Tahmini süre: hamsi'de birkaç saat.

## 0. Paketi TRUBA'ya taşıyın

Bu zip'i MobaXterm ile `/arf/scratch/$USER/` altına yükleyin ve açın:

    cd /arf/scratch/$USER
    unzip qml_revizyon.zip -d qml-revision
    cd qml-revision

`mnist_raw.npz` dosyasını `data/` içine kopyalayın (bilgisayarınızdaki
`qml-diagnostics\data\mnist_raw.npz`; Drive'da da var):

    ls -lh data/mnist_raw.npz      # ~11 MB görünmeli

## 1. Ortam

Eski sanal ortam duruyorsa:

    source $HOME/qmlenv/bin/activate
    python -c "import pennylane, sklearn; print(pennylane.__version__)"

Hata verirse bir kez kurun:

    sbatch -p hamsi -N 1 -c 56 --time=01:00:00 -o logs/setup-%j.out --wrap "bash slurm/setup_env.sh"

## 2. Hesap kontrolü

Son seferde hesap ilişkilendirmesi düşmüştü. Önce bunu deneyin:

    bash slurm/submit_revision.sh --check

"Job would be submitted" benzeri bir satır görürseniz tamam. Hata alırsanız
çıktıyı bana gönderin.

## 3. Gönderim

    bash slurm/submit_revision.sh

Önce veri işi koşar, bittiğinde 7 iş kendiliğinden başlar.

## 4. Takip

    squeue -u $USER
    ls results/cards_revision | wc -l      # hedef 350
    python src/revision_summary.py         # ara özet

Bir iş yarıda kalırsa aynı komutu tekrar çalıştırın; biten hücreler atlanır.

## 5. Sonuçlar

    tar czf revizyon_sonuclar.tar.gz results/cards_revision logs

Bu dosyayı bana yükleyin.

## Paketin içeriği

- `src/make_data.py` — 3v5 ve 4v9, min-max ve merkezlenmiş, 4-784 özellik.
  Yayımlanmış manifestleri ve 12 kübit D5 değerlerini birebir üretiyor.
- `src/revision_runner.py` — yayımlanmış kartları birebir üreten eğitim
  döngüsü; ek olarak tüm-kübit okuması, tam eğitim kümesi kaybı, eğitim
  doğruluğu, canlı parametre analizi.
- `configs/rev_*.json` — R1 (90), R2 (80), R3 (180) koşu.
- `docs/PREREG_REVISION.md` — koşulardan önce OSF'e kaydedilecek metin.
