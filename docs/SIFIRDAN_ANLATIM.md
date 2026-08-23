# Bu Çalışma Ne Yapıyor? — Sıfırdan, Herkes İçin Anlatım

Bu belge, kuantum ya da yapay zekâ hakkında hiçbir şey bilmeyen birinin
bile bu araştırmayı ve bilgisayarda yürütülen süreci anlaması için
yazılmıştır. Hiçbir ön bilgi varsayılmaz.

---

## 1. Önce büyük resim: Ne yapmaya çalışıyoruz?

Bir benzetmeyle başlayalım.

Bir aşçılık okulu düşünün. Okula başvuran **aday aşçılar** var ve her
birini eğitmek **çok pahalı**: aylar sürüyor, malzeme harcanıyor, ustaların
zamanı gidiyor. Sorun şu: bazı adaylar, ne kadar eğitilirse eğitilsin
**hiç ilerlemiyor** — ama bunu ancak paralar harcandıktan, aylar geçtikten
sonra anlıyorsunuz.

Okul yönetimi bir gün şunu soruyor: *"Eğitime başlamadan ÖNCE, ucuz ve
kısa birkaç yetenek testi yapsak — bıçak tutuşuna, tat alma duyusuna, el
becerisine baksak — hangi adayın eğitilebilir olduğunu önceden tahmin
edebilir miyiz?"*

İşte bizim araştırmamız tam olarak bu soruyu soruyor; sadece aşçı
adayları yerine **kuantum bilgisayar modelleri** var:

> **Pahalı eğitime başlamadan önce, ucuz ön-testlerle hangi modelin
> eğitilebilir olduğunu tahmin edebilir miyiz?**

Bir kural da koyuyoruz: ön-testlerin toplam maliyeti, bir tam eğitimin
maliyetinin **%5'ini geçemez**. (Yetenek testi, kursun kendisi kadar
pahalıysa anlamı kalmaz.)

---

## 2. Temel kavramlar — günlük dille

### Kuantum bilgisayar nedir?
Normal bilgisayarlar bilgiyi "bit"lerle tutar: her bit ya 0'dır ya 1.
Işık düğmesi gibi: ya açık ya kapalı. Kuantum bilgisayarın birimi olan
**qubit** ise, ölçülene kadar "hem açık hem kapalı"nın bir karışımı
olabilir — havada dönen bir madeni para gibi: yere düşene (ölçülene)
kadar ne yazı ne tura, ikisinin de olasılığını taşıyor. Bu tuhaf özellik,
bazı hesaplamaları normal bilgisayarlardan farklı biçimde yapabilmenin
kapısını açar.

Bir de **dolaşıklık** var: iki madeni parayı öyle "bağlayabiliyorsunuz"
ki, biri yazı gelirse diğerinin ne geleceği anında belli oluyor —
aralarında ne kadar mesafe olursa olsun. Qubit'ler arası bu bağ, modelin
parçaları arasında bilgi köprüsü kurar.

Önemli gerçek: Bugünkü kuantum bilgisayarlar **küçük ve hatalı**
("gürültülü" deniyor). Bu döneme NISQ deniyor. Bu yüzden onları tek
başına değil, normal bilgisayarlarla **el ele** (hibrit) kullanıyoruz.

### "Model" ve "eğitmek" ne demek?
Yapay zekâda model, örneklere bakarak bir işi öğrenen ayarlanabilir bir
düzenektir. Bizim işimiz basit: **el yazısı rakam fotoğraflarına bakıp
hangi rakam olduğunu söylemek** (örneğin "bu bir 3 mü, 5 mi?"). Model,
üzerinde yüzlerce **ayar düğmesi** (parametre) olan bir makine gibidir.
"Eğitmek" = binlerce örnek fotoğraf gösterip, her hatadan sonra
düğmeleri azar azar çevirerek doğru cevaba yaklaştırmak.

Kuantum modelde bu düğmeler, kuantum devresindeki kapıların açılarıdır.
Eğitim döngüsü şöyle işler: kuantum devre bir tahmin üretir → normal
bilgisayar hataya bakıp düğmeleri günceller → tekrar. Binlerce kez.
**Pahalı olan kısım budur** — her düğme güncellemesi kuantum devresinin
defalarca çalıştırılmasını gerektirir.

### "Ansatz" nedir? (Aday aşçının el yapısı)
Ansatz, devrenin **iskelet planıdır**: hangi kapılar, hangi sırayla,
hangi qubit'lere. Eğitim iskeleti değiştirmez, sadece açıları ayarlar.
Aşçı benzetmesinde ansatz, adayın doğuştan gelen el yapısı/çalışma
tarzıdır. Üç "aday tipimiz" var:
- **HEA:** Her şeye uzanabilen, çok esnek ama dağınık aday. Teoride her
  yemeği yapabilir; pratikte esnekliği yüzünden ne öğreneceğini
  şaşırabilir.
- **MPS:** Disiplinli, sınırları belli aday. Her şeyi yapamaz ama
  yaptığını kontrollü yapar.
- **QCNN:** Az ama öz hareket eden, yapılı aday. En az "düğmesi" olan
  ama düğmelerinin çoğu gerçekten iş yapan tip. (Matematiksel olarak,
  öğrenememe hastalığına yakalanmadığı kanıtlanmış tek ailemiz.)

### "Encoding" nedir? (Malzemenin mutfağa girişi)
Fotoğraf, sayılardan oluşur; kuantum devresi ise kuantum durumlarıyla
çalışır. Encoding, **sayıları kuantum diline çevirme yöntemidir** —
malzemenin mutfağa nasıl hazırlanıp verildiği gibi. Dört yöntem
deniyoruz: kabaca doğranmış (basis), düzgün dilimlenmiş (angle), hepsi
tek kaba sıkıştırılmış (amplitude), ve aynı malzemenin pişirme boyunca
birkaç kez taze eklendiği (re-uploading) versiyonlar. Çalışmanın önemli
iddialarından biri: **bu çevirinin kendisi, modelin ne öğrenebileceğini
kökten değiştirir** — yani encoding masum bir hazırlık adımı değil,
tarifin parçasıdır.

### "Çorak plato" — korktuğumuz hastalık
Eğitimin çalışması için modelin her hatadan sonra "hangi yöne düzeltme
yapayım?" sinyali alması gerekir. Bazı model tiplerinde bu sinyal, model
büyüdükçe **sıfıra iner**. Gözleri bağlı halde dümdüz, uçsuz bucaksız bir
çölde en alçak noktayı armaya benzer: her yön aynı hissettirir,
ilerleyemezsiniz. Buna **çorak plato** (barren plateau) denir ve kuantum
makine öğrenmesinin bir numaralı baş belasıdır. Bizim ön-testlerimizin
asıl amacı, bir modelin bu çöle düşüp düşmeyeceğini **eğitime para
harcamadan önce** haber vermektir.

---

## 3. Altı ön-test (yetenek sınavları)

Her aday model kombinasyonuna eğitimden önce 6 kısa test uyguluyoruz.
Hepsi ucuz; altısının toplamı bile bir tam eğitimin %5'inden az.

**Test 1 — Yön duyusu (gradyan varyansı):** Modele rastgele başlangıç
noktalarında "hangi yöne gitmelisin?" diye soruyoruz. Cevaplar canlı ve
çeşitliyse iyi; hep "bilmiyorum, her yer aynı" diyorsa çöl (çorak plato)
işareti.

**Test 2 — Esneklik (expressibility):** Aday her hareketi yapabiliyor
mu, yoksa kısıtlı bir repertuvarı mı var? Şaşırtıcı bilimsel bulgu:
**aşırı esneklik kötüdür** — her şeyi yapabilen model, hiçbir yöne
kararlı adım atamaz. Bu test o riski ölçer.

**Test 3 — Takım oyunu (dolaşıklık kapasitesi):** Modelin qubit'leri
arasında ne kadar "bağ" kurduğu. Bağ, bilgi köprüsüdür ama fazlası
karmaşa yaratır — hem kaynak hem yük olabilir. Hangisi olduğunu deney
gösterecek.

**Test 4 — Verimlilik (etkin boyut):** Modelin 48 ayar düğmesi olabilir
ama kaçı gerçekten iş yapıyor? Bu test "faydalı düğme sayısını" ölçer.
100 kişilik ekipte 10 kişinin çalışması gibi durumları yakalar.

**Test 5 — Malzeme uyumu (kernel-target alignment):** Daha hiçbir eğitim
yapılmadan, malzemenin hazırlanış biçimi (encoding) 3'leri 5'lerden
zaten bir miktar ayırıyor mu? Encoding'in görevle "doğuştan uyumunu"
ölçer.

**Test 6 — Çözünürlük (Fourier zenginliği):** Modelin çizebileceği karar
sınırlarının inceliği. Az "frekansı" olan model yalnızca kaba, yumuşak
sınırlar çizebilir — ince desen isteyen görevde baştan kaybeder. Kalın
uçlu keçeli kalemle ince yazı yazmaya çalışmak gibi.

Araştırma sorusu şu: **Bu 6 kısa testin sonuçlarına bakarak, hangi
adayın eğitimi başarıyla bitireceğini önceden söyleyebiliyor muyuz?**

---

## 4. Deneyin kendisi: "Kampanya" ne demek?

Adil bir cevap için tek bir denemeyle yetinemeyiz. Her kombinasyonu
denememiz gerekir:

- 3 aday tipi (ansatz) × 4 malzeme hazırlığı (encoding) = 12 kombinasyon
- Her biri 3 ortamda: **N0** sessiz ideal mutfak (gürültüsüz), **N1**
  gerçekçi gürültülü mutfak (bugünkü kuantum cihazların hataları taklit
  edilir), **N2** gürültülü mutfak + akıllıca telafi tekniği (hata
  azaltma)
- Her biri 10 kez tekrar (her seferinde farklı rastgele başlangıçla —
  şans faktörünü elemek için; buna "seed" denir)

3 × 4 × 3 × 10 = **360 ayrı deney**. Her deneye "hücre" diyoruz.

**"Kampanya" = bu 360 deneyin tamamının, bir program tarafından
otomatik olarak, teker teker koşulması.** Siz programı bir kez
başlatıyorsunuz; o, listeyi baştan sona işliyor. Her deney bittiğinde
sonucunu bir **karneye** (benchmark card — bir JSON dosyası) yazıyor:
hangi ayarlarla koşuldu, 6 test kaç verdi, eğitim başardı mı, kaça mal
oldu. Elektrik kesilse bile sorun yok — program yeniden başlatıldığında
karnesi yazılmış deneyleri atlayıp kaldığı yerden devam ediyor.

Bir deneyin "başarılı" sayılma kuralı da **önceden, deneyler
başlamadan** yazılıp kilitlendi (buna ön-kayıt denir). Böylece kimse
sonuçlara bakıp sonradan "aslında bu da başarılı sayılır" diyerek hile
yapamaz — kendimiz dahil.

---

## 5. Bilgisayarınızda fiilen ne olacak?

1. **Kurulum:** Python (ücretsiz bir programlama dili) ve birkaç paket
   kuruluyor. Kuantum bilgisayara gerek yok — küçük kuantum devreleri
   normal bilgisayarda birebir **taklit edilebiliyor** (simülasyon).
   Sizin 32 GB RAM'li i7 makineniz bunun için fazlasıyla yeterli.
2. **Veri hazırlığı:** 70.000 el yazısı rakam fotoğrafı (MNIST adlı
   klasik veri seti — zaten pakette) küçültülüp görevlere bölünüyor.
3. **Prova:** 5 dakikalık mini bir koşuyla her şeyin çalıştığı
   doğrulanıyor.
4. **Kampanya:** 360 deneylik asıl koşu başlatılıyor. Ekranda her biten
   deney için bir satır akar: hangi hücre, doğruluk kaç, başarılı mı.
   Bilgisayar birkaç gün açık kalır; siz hiçbir şey yapmazsınız.
5. **Analiz:** Bittiğinde tek komutla özet çıkarılır: 6 test, eğitim
   sonuçlarını ne kadar iyi tahmin etti?

Sonucun nasıl okunacağı: **AUROC** denen bir puan hesaplanır — "tahmin
gücü" notu. 0.5 = yazı-tura kadar işe yaramaz; 1.0 = kusursuz kâhin.
Testlerimiz, hiç görmedikleri kombinasyonlarda 0.8-0.9 gibi puanlar
alırsa, "ucuz ön-testle pahalı eğitimi öngörmek mümkün" demektir — ve
bu, alandaki herkesin işine yarayan pratik bir araç olur. Alamazsa o da
değerli bir bulgudur: "bu kısayol yok, başka yol aramalıyız" demektir.
Bilimde iki cevap da yayınlanmaya değer; biz sonucu değil, sorunun
dürüstçe cevaplanmasını taahhüt ediyoruz.

---

## 6. Bu neden önemli? (Mutfağın dışına çıkarsak)

Gerçek kuantum bilgisayar süresi bugün **pahalı ve kıt** bir kaynaktır.
Araştırmacılar dünyanın her yerinde, eğitilemeyecek modellere bu kıt
kaynağı harcayıp duruyor — çünkü hangisinin eğitilebilir olduğunu
önceden söyleyen güvenilir bir yöntem yok. Bu çalışma o yöntemin var
olup olamayacağını, kimsenin sonucu eğip bükemeyeceği kadar şeffaf
kurallarla (ön-kayıt, %5 maliyet tavanı, her deneyin açık karnesi) test
ediyor. Cevap ne çıkarsa çıksın, 360 deneyin karneleri herkese açık
yayınlanacak — başka araştırmacılar bizim verimizle kendi sorularını da
sorabilecek.
