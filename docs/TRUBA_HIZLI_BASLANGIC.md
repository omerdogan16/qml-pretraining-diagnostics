# TRUBA Hızlı Başlangıç — Faz 2 Deneyleri

Ön kayıt: https://osf.io/ncrx6

## ÖNEMLİ UYARILAR (önce okuyun)

**1. VPN zorunlu.** TRUBA arayüz sunucularına doğrudan internetten
erişilemez. Önce OpenVPN kurup TRUBA kullanıcı adı/şifrenizle
bağlanmalısınız:
https://docs.truba.gov.tr/2-temel_bilgiler/openvpn_installation/openvpn_info.html
VPN aktifken SSH bağlantısı için:
https://docs.truba.gov.tr/1-kaynaklar/arf/arf_baglanti.html

**2. Giriş düğümünde hesaplama çalıştırmayın.** TRUBA'nın kendi
uyarısı: arayüz (login) sunucusunda iş çalıştırmak hesabın geçici
olarak askıya alınmasına yol açabilir. Bu nedenle:
- `python src/...` komutlarını ASLA doğrudan giriş düğümünde
  çalıştırmayın; hepsini `sbatch` ile kuyruğa gönderin.
- Veri hazırlama dahil: `submit_all.sh` bunu zaten kuyruğa gönderir.
- `sinfo`, `squeue`, `ls`, dosya düzenleme gibi hafif komutlar sorun
  değildir.

## 0) Dosyaları projeye ekleyin

Bu paketten şunları kendi `qml-diagnostics` klasörünüze kopyalayın
(mevcut dosyaların üzerine yazmaz, yenilerini ekler):

```
src/data_variants.py          yeni
src/phase2_runner.py          yeni
src/phase5_d4_convergence.py  yeni
src/phase1_preprocessing.py   yeni
configs/s1_preprocessing.json yeni
configs/s2_fullbudget.json    yeni
configs/s2b_reverse.json      yeni
configs/s3_lr.json            yeni
configs/s4_matched.json       yeni
slurm/                        yeni klasör
```

Mevcut `src/ansatze.py`, `src/data_encodings.py`, `src/diagnostics.py`,
`src/train.py`, `src/data_pipeline.py` dosyalarınız aynen kalır; yeni
kod onları içe aktarır.

## 1) Projeyi TRUBA'ya kopyalayın

Windows'ta MobaXterm veya WinSCP ile sürükle-bırak, ya da:

```bash
scp -r "D:\Doktora Makale\qml-diagnostics" kullanici@SUNUCU:~/
```

## 2) Ortamı kurun (bir kez, kuyruk üzerinden)

```bash
cd ~/qml-diagnostics
mkdir -p logs
sbatch -p hamsi --time=01:00:00 -N 1 -c 56 -o logs/setup-%j.out --wrap "bash slurm/setup_env.sh"
```

İş bitince kontrol edin:

```bash
cat logs/setup-*.out        # "kurulum tamam: 0.4x.x" görmelisiniz
```

`module load` satırı hata verirse `module avail` çıktısına bakıp
`slurm/setup_env.sh` içindeki satırı düzeltin.

## 3) Kuyruk seçimi (ayarlandı)

Betikler **hamsi** kuyruğuna göre ayarlanmıştır (56 çekirdek/düğüm,
192 GB, maks 3 gün) — bizim CPU-yoğun, GPU gerektirmeyen işlerimiz
için uygundur. Kuyruk doluysa `slurm/run_job.sh` içindeki
`#SBATCH -p hamsi` satırını `-p barbun` olarak değiştirebilirsiniz.
Kısa denemeler için `-p debug --time=04:00:00` kullanılabilir
(maks 4 saat).

Kuyruk doluluğunu görmek için: `squeue -p hamsi | wc -l`

## 4) Veriyi hazırlayın

Veri hazırlamayı da kuyruğa gönderin (giriş düğümünde çalıştırmayın):

```bash
cd ~/qml-diagnostics
sbatch slurm/run_job.sh src/data_pipeline.py data/mnist_raw.npz
sbatch slurm/run_job.sh src/data_variants.py data/mnist_raw.npz
```

İşler bitince `ls data/*.npz` ile kontrol edin.

Beklenen: `data/` içinde `3v5_f{4,8,16,256}.npz` ve
`3v5_f{...}_{minmax,centred}.npz` dosyaları.

## 5) Duman testi — GEREKMİYOR

Tüm alt çalışmalar (S1, S2, S2b, S3, S4, S5) küçültülmüş ayarlarla
önceden test edilmiş ve çalıştığı doğrulanmıştır. TRUBA'nın giriş
düğümünde hesaplama yasağı nedeniyle bu adımı atlayın ve doğrudan
kuyruğa gönderime geçin. Yine de test etmek isterseniz, testi de
`sbatch` ile kuyruğa gönderin.

## 6) Kampanyayı kuyruğa verin

```bash
bash slurm/submit_all.sh
```

Ya da tek tek:

```bash
sbatch slurm/run_job.sh src/phase2_runner.py configs/s1_preprocessing.json
sbatch slurm/run_job.sh src/phase2_runner.py configs/s2_fullbudget.json
sbatch slurm/run_job.sh src/phase2_runner.py configs/s2b_reverse.json
sbatch slurm/run_job.sh src/phase2_runner.py configs/s3_lr.json
sbatch slurm/run_job.sh src/phase2_runner.py configs/s4_matched.json
sbatch slurm/run_job.sh src/phase5_d4_convergence.py results/phase5_d4_convergence.json
```

## 7) İzleme

```bash
squeue -u $USER                 # kuyruk durumu
tail -f logs/qml-s1*.out        # canlı çıktı
ls results/cards_phase2 | wc -l # tamamlanan hücre sayısı
scancel <isid>                  # iptal
```

Koşucu idempotenttir: iş zaman aşımına uğrarsa aynı komutu yeniden
gönderin, tamamlanan hücreleri atlayıp devam eder.

## 8) Bittiğinde

```bash
tar czf phase2_results.tar.gz results/cards_phase2 \
        results/phase5_d4_convergence.json results/phase1_preprocessing.json
```

Bu dosyayı indirip paylaşın; ön kayıtlı analizler (H1–H6) buradan
yürütülecek.

## Hücre sayıları

| Çalışma | Hipotez | Hücre |
|---|---|---|
| S1 | H1 ön işleme | 180 |
| S2 | H2 tam bütçe | 90 |
| S2b | H2b ters kontrol | 180 |
| S3 | H3 öğrenme oranı | 75 |
| S4 | H4 eşitlenmiş kaynak | 60 |
| S5 | H5 D4 yakınsaması | eğitim yok |
| **Toplam** | | **585** |

## Notlar

- `-c 8` (hücre başına 8 çekirdek) makul bir başlangıçtır; kotanız
  160 çekirdek olduğu için aynı anda ~20 iş çalıştırabilirsiniz.
- S2 en pahalı çalışmadır (tam bütçe + 8 kübit + gürültülü koşullar);
  24 saatlik zaman limitine sığmazsa `--time` değerini artırın ya da
  config'i koşullara bölüp ayrı işler olarak gönderin.
- Yayınlarda TRUBA'ya teşekkür metnini eklemeyi unutmayın.
