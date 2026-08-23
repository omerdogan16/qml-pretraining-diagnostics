# GitHub Deposu — Kurulum Adımları

Bu paketteki dosyalar deponun **iskeletidir**. Kendi kod ve sonuç
dosyalarınızı ekleyip yayımlayacaksınız.

## 1) Depoyu oluşturun
github.com → New repository
- Ad: `qml-pretraining-diagnostics`
- Public
- README/`.gitignore`/lisans **eklemeyin** (bu pakette hazır)

## 2) Yerelde birleştirin
Kendi proje klasörünüzde (TRUBA'dan indirdiğiniz `qml-diagnostics`):

```bash
cd qml-diagnostics
```

Bu paketteki dört dosyayı klasörün köküne kopyalayın:
`README.md`, `LICENSE`, `.gitignore`, `CITATION.cff`

`CITATION.cff` içindeki `USERNAME` yerine GitHub kullanıcı adınızı yazın.

## 3) Gereksiz dosyaları ayıklayın
```bash
rm -rf src/__pycache__ logs qmlenv
```
`.gitignore` bunları zaten dışlıyor; yine de temiz başlamak iyidir.

**`data/mnist_raw.npz` (11 MB) depoya girmeyecek** — `.gitignore`'da
dışlandı, MNIST zaten kamuya açık ve README indirme yolunu anlatıyor.
Diğer türetilmiş `.npz` dosyaları da büyükse dışlayabilirsiniz; benchmark
kartları asıl paylaşılması gereken şeydir ve onlar küçüktür.

## 4) Yükleyin
```bash
git init
git add .
git commit -m "Pre-training diagnostics for hybrid QML: code, configs, benchmark cards"
git branch -M main
git remote add origin https://github.com/KULLANICI_ADINIZ/qml-pretraining-diagnostics.git
git push -u origin main
```

## 5) Zenodo ile kalıcı DOI alın  ← önemli
GitHub linki silinebilir; dergiler kalıcı arşiv ister.

1. zenodo.org → GitHub hesabınızla giriş yapın
2. Settings → GitHub → deponuzu **ON** konumuna alın
3. GitHub'da bir **Release** yayımlayın (örn. `v1.0`)
4. Zenodo otomatik olarak arşivler ve bir DOI verir

Makaledeki veri erişilebilirliği beyanını şöyle güncelleyin:

> The complete code base, experiment configurations, all benchmark cards
> and analysis scripts are available at
> https://github.com/KULLANICI/qml-pretraining-diagnostics
> (archived at https://doi.org/10.5281/zenodo.XXXXXXX).

## 6) Son kontrol
- [ ] `QISKIT_IBM_TOKEN` veya herhangi bir anahtar **hiçbir dosyada yok**
      (`grep -ri "token\|api_key" src/ configs/` ile kontrol edin)
- [ ] `LICENSE` yerinde (lisanssız kod yeniden kullanılamaz)
- [ ] `results/cards/` ve `results/cards_phase2/` depoda
- [ ] README'deki OSF linkleri doğru
- [ ] `CITATION.cff` içinde `USERNAME` düzeltilmiş
