# Çalışma Terimleri Sözlüğü (Türkçe)

Bu sözlük, "Predicting Trainability Before Training" makalesinde ve kod
tabanında geçen tüm teknik terimleri, kuantum bilgisi varsaymadan açıklar.

## Temel kuantum kavramları

**Qubit (kübit):** Klasik bit 0 veya 1'dir; qubit ise 0 ve 1 durumlarının
aynı anda ağırlıklı bir bileşimi olabilir. Bu bileşime *süperpozisyon* denir.
n qubit'lik bir sistem, 2^n boyutlu bir durum uzayında yaşar — 4 qubit 16
sayıyla, 12 qubit 4096 sayıyla tanımlanır.

**Süperpozisyon:** Bir qubit'in ölçülene kadar birden fazla durumu aynı anda
"taşıması". Ölçüm yapıldığında tek bir sonuca (0 veya 1) çöker; hangi sonucun
geleceği olasılıksaldır ve durumun genlik (amplitude) katsayılarıyla belirlenir.

**Dolaşıklık (entanglement):** İki veya daha fazla qubit'in, tek tek
tanımlanamayacak şekilde ortak bir duruma girmesi. Dolaşık qubit'lerden birini
ölçmek diğerinin istatistiğini anında belirler. Makine öğrenmesinde
dolaşıklık, modelin qubit'ler arası korelasyon kurma kapasitesidir — ama
fazlası eğitimi zorlaştırabilir (bkz. çorak plato).

**Kuantum durumu / durum vektörü (statevector):** n qubit'lik sistemin tam
matematiksel tanımı: 2^n karmaşık sayıdan oluşan, uzunluğu 1'e normalize
edilmiş bir vektör (|ψ⟩ ile gösterilir).

**Fidelity (sadakat/örtüşme):** İki kuantum durumunun ne kadar benzediğinin
ölçüsü: F = |⟨ψ₁|ψ₂⟩|². 1 ise durumlar özdeş, 0 ise tamamen ayırt edilebilir.
Kuantum kernel'lerin temelidir.

**Gözlemlenebilir (observable) ve beklenen değer (expectation value):**
Ölçülebilen fiziksel nicelik (ör. Pauli-Z operatörü) ve o ölçümün
istatistiksel ortalaması. Modelimizin çıktısı ⟨Z₀⟩'dır: ilk qubit'in Z
ekseninde ölçümünün ortalaması, -1 ile +1 arasında bir sayı — sınıflandırma
skoru olarak kullanılır.

**Shot:** Bir kuantum devresinin tek bir çalıştırılıp ölçülmesi. Beklenen
değer, çok sayıda shot'ın ortalamasıyla *tahmin edilir*; S shot ile
istatistiksel hata ~1/√S ölçeğindedir. "Shot bütçesi" bu tekrar sayısıdır.

**Ölçüm (measurement):** Kuantum durumunu klasik bilgiye çeviren, geri
döndürülemez işlem. Süperpozisyonu tek sonuca indirger.

**Üniter (unitary) dönüşüm:** Kuantum kapılarının matematiksel biçimi;
durum vektörünün uzunluğunu koruyan (olasılıkları toplamda 1 tutan)
döndürme benzeri işlemler.

**NISQ:** "Noisy Intermediate-Scale Quantum" — günümüzün gürültülü, orta
ölçekli (onlarca-yüzlerce qubit, hata düzeltmesiz) kuantum donanım dönemi.

## Model mimarisi terimleri

**PQC (parametrized quantum circuit / parametreli kuantum devre):**
İçindeki kapıların açıları (θ parametreleri) ayarlanabilen kuantum devresi.
Klasik sinir ağındaki "ağırlıkların" kuantum karşılığı.

**Ansatz:** Devrenin sabit iskelet yapısı — hangi kapıların hangi sırayla,
hangi qubit'lere uygulanacağı şablonu. Eğitim, iskeleti değil sadece açıları
değiştirir. Çalışmadaki üç aile:
- **HEA (hardware-efficient ansatz):** Her katmanda her qubit'e döndürme +
  komşular arası CNOT merdiveni. Donanımda kolay ama yapısız; derinleşince
  çorak platoya en yatkın aile.
- **MPS-inspired ansatz:** Tensor-ağı (matrix product state) fikrinden
  esinlenen "merdiven" devre; dolaşıklığı kasıtlı olarak sınırlar, bu da
  daha kontrollü bir hipotez uzayı verir.
- **QCNN ansatz:** Klasik evrişimli ağların kuantum karşılığı:
  konvolüsyon (komşu çiftlere blok) + havuzlama (qubit sayısını yarıya
  indirme) hiyerarşisi. Parametre sayısı logaritmik büyür ve çorak plato
  geliştirmediği kanıtlanmıştır (Pesah et al., 2021).

**CNOT / CRZ / CRX / RY / RZ:** Temel kuantum kapıları. RY ve RZ tek
qubit'i belirli eksende θ açısıyla döndürür; CNOT bir qubit'in durumuna
bağlı olarak diğerini çevirir (dolaşıklık üretir); CRZ/CRX kontrollü
döndürmelerdir.

**Devre derinliği (depth):** Ardışık kapı katmanı sayısı. Derin devre daha
fazla ifade gücü ama daha fazla gürültü birikimi ve plato riski demektir.

## Veri kodlama (encoding) terimleri

**Encoding (veri kodlama):** Klasik veriyi (sayı vektörü) kuantum durumuna
çevirme yöntemi. Makalenin ana tezlerinden biri: encoding ön-işleme değil,
modelin hipotez sınıfının parçasıdır.
- **Basis encoding:** Özellikleri 0/1'e eşikleyip doğrudan qubit
  durumlarına yazar. Kaba ama ucuz.
- **Angle encoding:** Her özelliği bir qubit'in döndürme açısı yapar
  (RY(πx)). Bir qubit = bir özellik.
- **Amplitude encoding:** Özellik vektörünü normalize edip durum
  vektörünün genlikleri yapar; n qubit'e 2^n özellik sığar ama
  hazırlama devresi derindir.
- **Data re-uploading:** Veriyi devreye bir kez değil, eğitilebilir
  bloklarla dönüşümlü olarak R kez yazar. Bu tekrar, modelin
  erişebildiği Fourier frekanslarını zenginleştirir (Pérez-Salinas
  et al., 2020).

**Özellik haritası (feature map):** Encoding'in matematiksel adı: veriyi
Hilbert uzayına gömen fonksiyon x → |φ(x)⟩.

**Hilbert uzayı:** Kuantum durumlarının yaşadığı yüksek boyutlu vektör
uzayı. "Hilbert-uzayı geometrisi", verilerin bu uzayda nasıl
konumlandığı — hangi örneklerin yakın/uzak düştüğü — anlamına gelir.

## Eğitim ve optimizasyon terimleri

**Varyasyonel algoritma / hibrit döngü:** Kuantum devre çıktısı → klasik
optimizasyon algoritması parametreleri günceller → devre tekrar çalışır
döngüsü. "Hibrit" adı kuantum+klasik işbirliğinden gelir.

**Gradyan (gradient):** Kayıp fonksiyonunun her parametreye göre türevi;
optimizasyonun "hangi yöne gideyim" pusulası.

**Parameter-shift kuralı:** Kuantum devrelerde gradyanı *tam* olarak
hesaplamanın donanım-uyumlu yolu: parametreyi +π/2 ve -π/2 kaydırıp iki
devre çalıştırmak. Parametre başına 2 devre değerlendirmesi maliyeti vardır.

**Backprop (geri yayılım):** Simülatörde gradyanın klasik otomatik
türevlemeyle ucuza hesaplanması. Gerçek donanımda mümkün değildir; bu
yüzden ledger'da her ikisinin maliyeti ayrı raporlanır.

**Adam:** Yaygın bir klasik optimizasyon algoritması (uyarlanabilir adım
boyutlu gradyan inişi).

**Çorak plato (barren plateau):** Rastgele başlatılan geniş/derin PQC'lerde
gradyanların qubit sayısıyla *üstel* küçülmesi (McClean et al., 2018).
Kayıp yüzeyi dev bir düzlüğe döner; optimizasyon hangi yöne gideceğini
istatistiksel olarak ayırt edemez. Bu çalışmanın merkezi motivasyonu:
bu duruma düşülüp düşülmeyeceğini eğitim *öncesi* öngörmek.

**Optimizasyon tuzağı (trap / local minimum):** Plato olmasa bile
yüzeydeki kötü yerel çukurlar; gradyan var ama yanlış yere götürüyor
(Anschuetz & Kiani, 2022). D1'in tek başına yeterli olmamasının nedeni.

## Tanı metrikleri (D1–D6)

**D1 — Gradyan varyansı:** Rastgele başlangıç noktalarında gradyanların
ne kadar "canlı" olduğu. Varyans sıfıra yakınsa → plato işareti.
Klasik çorak plato göstergesi.

**D2 — Expressibility (ifade edebilirlik):** Ansatz'ın rastgele
parametrelerle ürettiği durumların, uzaydaki *tüm* olası durumlara
(Haar dağılımına) ne kadar yayıldığı. KL sapması küçük = çok expressive.
Paradoks: çok expressive devreler daha kötü eğitilir (Holmes et al., 2022) —
her yere uzanabilen model, hiçbir yöne güçlü gradyan üretemez.

**Haar dağılımı:** Kuantum durum uzayında "tamamen rastgele/uniform"
dağılımın matematiksel tanımı. Expressibility'nin referans noktası.

**KL sapması (Kullback-Leibler divergence):** İki olasılık dağılımının
farklılığını ölçen, simetrik olmayan bilgi-kuramsal mesafe. 0 = özdeş
dağılımlar.

**D3 — Entangling capability (dolaşıklık kapasitesi):** Ansatz'ın rastgele
parametrelerle ortalama ne kadar dolaşıklık ürettiği; Meyer-Wallach
ölçüsüyle hesaplanır (0 = hiç, 1 = maksimum). Dolaşıklık hem kaynak hem
yük olabilir — hangisi olduğunu eğitim sonuçlarıyla korelasyon belirleyecek.

**Meyer-Wallach ölçüsü:** Çok-qubit'li dolaşıklığın tek sayıya indirgenmiş
hali: her qubit'in "kendi başına ne kadar saf kaldığının" ortalamasından
türetilir. Q = 2(1 − ortalama saflık).

**İndirgenmiş yoğunluk matrisi (reduced density matrix) ve saflık
(purity):** Bir qubit'e tek başına bakıldığında görülen istatistiksel
durum (ρ_k) ve onun Tr[ρ²] ile ölçülen "karışmamışlığı". Saflık 1 ise o
qubit diğerleriyle dolaşık değil; 0.5'e düştüyse maksimum dolaşık.

**D4 — Effective dimension (etkin boyut):** Modelin P parametresinden
kaçının, eldeki veri ölçeğinde *istatistiksel olarak ayırt edilebilir*
iş yaptığı (Abbas et al., 2021). Fisher bilgi matrisinin spektrumundan
hesaplanır. d_eff/P oranı düşükse parametrelerin çoğu gereksiz
(redundant) demektir.

**Fisher bilgi matrisi:** Model çıktısının parametrelere duyarlılığını
özetleyen P×P matris: F = E[∇f ∇fᵀ]. Büyük özdeğerler "bu yönde model
gerçekten değişiyor", sıfıra yakın özdeğerler "bu parametre boşta"
demektir.

**D5 — Kernel-target alignment (çekirdek-hedef hizalanması):**
Encoding'in kurduğu benzerlik geometrisinin (kernel matrisi) görevin
etiket yapısıyla ne kadar örtüştüğü (Cristianini et al., 2001). Yüksek
KTA = "encoding, sınıfları eğitimden önce zaten ayırıyor". Eğitilebilir
devreden bağımsız, yalnızca encoding'i test eder.

**Kernel (çekirdek):** İki örneğin benzerliğini veren fonksiyon; kuantum
versiyonda K(x,x′) = |⟨φ(x)|φ(x′)⟩|² (kodlanmış durumların fidelity'si).

**Gram matrisi:** Tüm örnek çiftlerinin kernel değerlerinden oluşan n×n
matris. "Hedef Gram" ise etiketlerden kurulan ideal benzerlik matrisi
(aynı sınıf = benzer).

**Merkezleme (centering):** Kernel matrisinden ortalama etkisini çıkaran
standart düzeltme; KTA'nın yapay şişmesini önler.

**Representation collapse (temsil çökmesi):** Encoding'in tüm örnekleri
birbirine çok benzer durumlara gömmesi (kernel ortalaması ≈ 1, std ≈ 0);
model hiçbir şeyi ayırt edemez. Amplitude encoding'de gözlediğimiz risk.

**D6 — Fourier spektrum zenginliği:** Re-uploading tipi modellerin
matematiksel olarak birer kısmi Fourier serisi olduğu gösterilmiştir
(Schuld et al., 2021). D6, modelin erişebildiği frekans kümesinin görev
için yeterince zengin olup olmadığını ölçer. Az frekans = model ancak
"yavaş değişen" karar sınırları çizebilir.

## Gürültü ve donanım terimleri

**Depolarizing noise (depolarizasyon gürültüsü):** Kapı hatalarının
standart modeli: her kapıdan sonra durum, p olasılıkla "tamamen rastgele"
duruma karışır.

**Readout error (okuma hatası):** Ölçüm anında 0'ın 1, 1'in 0 okunması
olasılığı.

**Error mitigation (hata azaltma):** Gürültünün etkisini, ek ölçümler ve
klasik son-işlemeyle *kısmen* geri alma teknikleri (ör. zero-noise
extrapolation: gürültüyü kasıtlı artırıp sıfıra ekstrapolasyon). Hata
düzeltme (error correction) değildir; ekstra ölçüm maliyeti getirir ve bu
maliyet ledger'a yazılmalıdır.

**Kalibrasyon:** Gerçek cihazın kapı/okuma hata oranlarının o günkü
ölçülmüş değerleri; zamanla kayar (drift).

## Deney tasarımı ve istatistik terimleri

**Faktöriyel tasarım:** Tüm faktör kombinasyonlarının (3 ansatz × 4
encoding × derinlikler × gürültü koşulları) eksiksiz çaprazlanması;
etkilerin birbirinden ayrıştırılabilmesini sağlar.

**PCA (temel bileşen analizi):** 784 piksellik MNIST görüntüsünü, varyansı
en çok taşıyan 4-16 bileşene indirger. "Açıklanan varyans" bu sıkıştırmada
korunan bilgi oranıdır.

**Stratified split (tabakalı bölme):** Train/val/test bölmelerinde sınıf
oranlarının korunması.

**Veri sızıntısı (leakage) kontrolü:** PCA ve ölçeklemenin yalnızca train
üzerinde öğrenilmesi; aksi halde test performansı yapay şişer.

**Seed:** Rastgeleliğin tekrarlanabilirlik için sabitlenen tohum değeri;
10 seed = aynı deneyin 10 bağımsız tekrarı.

**Pre-registration (ön kayıt):** Başarı/başarısızlık tanımlarının ve analiz
planının deneyden ÖNCE sabitlenmesi; sonuca göre kural değiştirmeyi önler.

**Spearman korelasyonu:** İki değişkenin *sıralamaları* arasındaki ilişki
(-1..+1); tanı skoru ile final doğruluk ilişkisini ölçmekte kullanılır.

**AUROC:** Bir öngörücünün ikili ayrımı (başarılı/başarısız eğitim) ne
kadar iyi yaptığının eşikten bağımsız ölçüsü; 0.5 = yazı-tura, 1.0 =
mükemmel.

**Leave-one-configuration-out:** Öngörücünün her seferinde hiç görmediği
bir ansatz-encoding hücresinde test edilmesi; ezber değil genelleme ölçülür.

**Bootstrap güven aralığı:** Veriyi tekrar örnekleyerek istatistiğin
belirsizlik aralığını çıkarma yöntemi.

**Ablation (ayıklama analizi):** Bir bileşeni çıkarıp etkisini ölçme; hangi
tanıların vazgeçilmez olduğunu belirler.

**Baseline parity (taban çizgisi eşitliği):** Kuantum ve klasik modellerin
eşit ayar/arama bütçesiyle karşılaştırılması; adil kıyasın önkoşulu.

**Ledger (kaynak defteri):** Her sonucun yanında raporlanan tam maliyet
dökümü: devre değerlendirme sayısı, shot, mitigasyon ek yükü, klasik işlem.

**Benchmark card:** Bir deney hücresinin tüm ayar+maliyet+sonuç bilgisini
içeren makine-okur JSON kaydı; tekrarlanabilirliğin birimi.

**C_diag ≤ 0.05 × C_train kuralı:** Tüm tanı bataryasının maliyetinin, tek
bir tam eğitimin %5'ini aşamaması kısıtı — "ucuz tanı" iddiasının
denetlenebilir hali.

## Sonradan eklenen terimler

**Kampanya (deney kampanyası):** Önceden planlanmış tüm deney
kombinasyonlarının (bizde 3 ansatz × 4 encoding × 3 koşul × 10 seed =
360 hücre) bir program tarafından otomatik, sıralı ve kesintiye
dayanıklı biçimde koşulması. Tek deney değil, deney *listesinin* toplu
icrası.

**Hücre (cell):** Kampanyadaki tek bir deney birimi: belirli bir ansatz
+ encoding + gürültü koşulu + seed kombinasyonuyla 6 tanının
hesaplanması ve modelin eğitilmesi.

**İdempotent koşucu:** Yeniden başlatıldığında tamamlanmış işleri atlayıp
kaldığı yerden devam eden program; elektrik kesintisi veya kapatma veri
kaybettirmez.

**Simülasyon:** Küçük kuantum devrelerinin davranışının normal
bilgisayarda matematiksel olarak birebir taklit edilmesi. ~30 qubit'e
kadar mümkündür; bu çalışmadaki tüm deneyler simülasyonla yapılır,
gerçek kuantum cihaz yalnızca küçük bir doğrulama alt kümesi için
kullanılır.
