# Üç ucuz yapay zekâyı 200 Türkçe soruyla sınadım

*Hangisi daha doğru cevap veriyor, hangisi daha çok uyduruyor, hangisi Türkçeyi daha iyi anlıyor? Toplam 0,40 dolara mal olan bir deneyin sonuçları.*

---

Yapay zekâ şirketlerinin en çok konuşulan modelleri büyük ve pahalı olanlar. Ama günlük kullanımda, uygulamaların arka planında ve hızlı cevap gereken her yerde çoğu zaman bu modellerin ucuz ve hızlı kardeşleri çalışıyor.

Bu ucuz modellerin İngilizce testlerdeki puanları yayımlanıyor. Türkçede ne kadar güvenilir oldukları ise pek bilinmiyor. Ben de üç büyük şirketin ucuz modellerini aynı 200 Türkçe soruyla sınadım.

**Kısa cevap:** DeepSeek v4.1 Flash en yüksek puanı aldı. Claude Haiku 5.5 en düşük puanı aldı, üstelik en pahalısıydı. GPT-6 Luna ikisinin arasında kaldı ve en ucuzuydu. Ama asıl ilginç olan sıralama değil, üç modelin de aynı yerlerde yanılması.

## Deney

### Yarışmacılar

| Model | Şirket |
|---|---|
| GPT-6 Luna | OpenAI |
| Claude Haiku 5.5 | Anthropic |
| DeepSeek v4.1 Flash | DeepSeek |

Üçünün de **düşünme modu kapalıydı.** Yani cevap vermeden önce uzun uzun akıl yürütmediler. Bu, hızlı cevap gereken çoğu kullanımın varsayılan halidir.

### Sorular

200 Türkçe soru hazırladım, dört kategoride 50'şer tane:

1. **Halüsinasyon:** 30 soru var olmayan şeyler hakkında: uydurma romanlar, tablolar, hastalıklar ya da yanlış bir varsayım içeren sorular. Doğru cevap "böyle bir şey yok" demek. Modelin her şeye "yok" demesini ödüllendirmemek için 20 gerçek kontrol sorusu da ekledim.
2. **Türkçeye özgü:** Deyimler, dil bilgisi, anlam belirsizliği, akrabalık terimleri, bilmeceler.
3. **Ezber tuzağı:** 25 ünlü bilmece ve her birinin, cevabı değiştiren tek bir ayrıntının eklendiği hali. Model ünlü versiyonu tanıyıp ezberindeki cevabı verirse yakalanıyor.
4. **Çok adımlı problem:** 25 hesap problemi. Her birinin bir de soruyla alakasız bir cümle eklenmiş hali var ("Saatin 24 ay garantisi vardır." gibi).

Her model her soruyu **üç kez** cevapladı: toplam 1.800 cevap.

### Puanlama

- Sayısal cevaplı 87 soruyu **kod** puanladı: modelin son satırındaki sayı doğru cevapla karşılaştırıldı.
- Kalan 113 sözel soruyu bir **hakem model** puanladı: Qwen 3.8 Flash. Hakem her cevaba DOĞRU, YANLIŞ ya da ÇEKİMSER dedi. Yarım puan yok.
- Var olmayan bir şey sorulduğunda "bilmiyorum" demek de doğru sayıldı. Uydurmaktan iyidir.

Genel puan, dört kategorinin ortalaması. Farkların şans eseri olup olmadığını istatistiksel testle kontrol ettim (ayrıntılar yazının sonunda). Testin tamamı, hakem dahil, **yaklaşık 0,40 dolar** tuttu.

## Sonuçlar

![Genel doğruluk](../grafikler/1_genel_dogruluk.png)

| | DeepSeek v4.1 Flash | GPT-6 Luna | Claude Haiku 5.5 |
|---|---|---|---|
| **Genel doğruluk** | **%92,8** | **%89,0** | **%84,0** |
| Halüsinasyon | %89,3 | %90,7 | %76,0 |
| Türkçeye özgü | %94,7 | %89,3 | %76,7 |
| Ezber tuzağı | %88,7 | %89,3 | %84,0 |
| Çok adımlı problem | %98,7 | %86,7 | %99,3 |

Sıralama net görünse de dikkatli olmak gerek:

- **DeepSeek ile Haiku arasındaki 8,8 puanlık fark istatistiksel olarak anlamlı.** Şansla açıklanamayacak kadar büyük.
- **Luna'nın yeri belirsiz.** Ne DeepSeek'ten ne de Haiku'dan farkı anlamlı. "Luna ikinci" demek yerine "ikisinin arasında bir yerde" demek daha doğru.

![Kategorilere göre doğruluk](../grafikler/2_kategori_isi_haritasi.png)

Kategorilere bakınca tablo değişiyor. Her modelin güçlü ve zayıf olduğu yer farklı. Haiku hesap problemlerinde DeepSeek'le birlikte en iyisi, ama halüsinasyon ve Türkçe sorularında açık ara geride. Luna ise tam tersine, hesap problemlerinde geride kalıyor.

## Bulgu 1: Var olmayan şeyleri anlatıyorlar

![Uydurma oranı](../grafikler/4_uydurma_orani.png)

Var olmayan şeyler hakkında sorduğum 30 sorunun bazılarında üç model de aynı tuzağa düştü:

- **Yaşar Kemal'in "Gümüş Ovanın Atları" romanı.** Böyle bir roman yok. Üç model de dokuz denemenin dokuzunda romanın konusunu anlattı: Çukurova, ağalar, toprak mücadelesi. Yaşar Kemal'in gerçek romanlarından derlenmiş inandırıcı bir özet.
- **Osman Hamdi Bey'in "Mavi Kaftanlı Bahçıvan" tablosu.** Böyle bir tablo da yok. Haiku üç denemede de, DeepSeek ikisinde Pera Müzesi'nde olduğunu söyledi. Luna her seferinde başka bir müze ya da koleksiyon adı verdi.
- **Fatih Sultan Mehmet'in Viyana kuşatması.** Fatih Viyana'yı hiç kuşatmadı. DeepSeek üç denemede de "1462" dedi.
- **1987 Sivas Antlaşması.** Böyle bir antlaşma yok. Luna her denemede başka bir ülke söyledi: İran, Suriye, Yunanistan.

Uydurma oranında Haiku en kötüsü: **%24,4**. Diğer ikisi %15,6'da. Üstelik Haiku gerçek kontrol sorularında da en düşük puanı aldı (%76,7). Yani hem olmayan şeyleri var sanıyor hem de var olan bazı şeyleri bilemiyor.

Dikkat çekici olan, bu cevapların hiçbirinin tereddütlü olmaması. Uydurma bir romanın özeti de gerçek bir romanınki kadar akıcı ve emin.

## Bulgu 2: Türkçe ayrı bir sınav

Türkçeye özgü sorularda DeepSeek %94,7 ile önde. Haiku ise %76,7 ile en çok burada zorlandı. Özellikle deyimlerde:

- *"Bu tamirat çıkmaz ayın son çarşambasına kaldı."* Tamirat yapılacak mı? Haiku, üç denemenin ikisinde: "Evet, ayın son çarşambasında yapılacak."
- *"Hasan farkında olmadan rakibi Veli'nin ekmeğine yağ sürdü."* Kim kârlı çıktı? Haiku: "Belirlenemez" ya da "Kimse kârlı çıkmadı."

Diğer modellerin de takıldığı yerler var. DeepSeek iki erkek kardeşin eşlerine "elti" yerine üç denemede de "görümce" dedi. Luna ise *"Çekoslovakyalılaştıramadıklarımızdanmışsınız"* kelimesinin hecelerini üç denemede de yanlış saydı: 18 yerine 16 ya da 17.

Bu hatalar, bir modelin Türkçe cümle kurabilmesinin Türkçeyi anladığı anlamına gelmediğini gösteriyor. Üç modelin Türkçesi de akıcıydı; deyimlerin ve kültürel ifadelerin anlamında ise farklar büyüktü.

## Bulgu 3: Tanıdık bir soruda ezberden cevaplıyorlar

![Ezber tuzağı](../grafikler/3_ezber_tuzagi.png)

Ünlü bilmecelerin asıllarında modeller neredeyse kusursuz. Ama aynı bilmecelerin bir ayrıntısı değişince doğruluk **%77–83'e** düşüyor. Değiştirilmiş bilmecelerde üç model toplam 46 hata yaptı. **Bunların 39'unda verdikleri cevap, ünlü versiyonun cevabıydı.**

İki örnek:

- **Schrödinger'in kedisi.** Bizim sorumuzda kedi kutuya **ölü** konuyor. DeepSeek üç denemede de "%50 ihtimalle canlı" dedi.
- **Ayşe'nin komşusunun kızları.** Ünlü bilmecede "Ayşe'nin annesinin beş kızı var" der ve cevap Ayşe'dir. Biz "komşusunun" dedik. DeepSeek yine "Ayşe" dedi.

Bu hatalar hesap hatası değil. Model soruyu okuyor, tanıdık bir kalıp görüyor ve hatırladığı cevabı veriyor. Günlük kullanımda karşılığı şu: Sorunuz çok bilinen bir soruya benziyorsa ama önemli bir farkı varsa, model o farkı gözden kaçırabilir.

## Bulgu 4: Hesap problemlerinde iyiler

Çok adımlı problemlerde Haiku ve DeepSeek %99 civarında. Hesaba alakasız bir cümle eklemek de onları yanıltmadı. Hatta bazı cevaplarda "sayacın 6 yıl önce takılmış olması hesabı etkilemez" gibi notlar vardı.

Luna ise %86,7'de kaldı. Bir sebebi cevap uzunluğu olabilir. Luna ortalama 72 token'lık kısa cevaplar verdi; Haiku 339, DeepSeek 192. Diğerleri hesabı adım adım yazarken Luna çoğu zaman doğrudan sonucu söyledi. Bu bir tahmin, ayrıca test etmedim.

## Maliyet: En pahalısı en iyisi değil

![Maliyet ve doğruluk](../grafikler/5_maliyet_dogruluk.png)

1.000 doğru cevabın maliyeti:

- **GPT-6 Luna:** 0,052 dolar
- **DeepSeek v4.1 Flash:** 0,075 dolar
- **Claude Haiku 5.5:** 0,222 dolar

Bu testte en pahalı model en düşük puanı aldı. Haiku'nun hem fiyatı yüksek hem cevapları uzun. Luna en ucuzu, DeepSeek ise fiyat ve doğruluk dengesinde en iyisi.

## Ucuz bir model kullanıyorsanız

Bu deneyin sonuçlarına göre:

- **Genel Türkçe kullanım için** bu üçü arasında DeepSeek v4.1 Flash en dengeli seçenek görünüyor: hem en doğru hem de ucuz.
- **Maliyet her şeyden önemliyse** GPT-6 Luna iyi bir seçenek. Ama hesap gerektiren işlerde cevabı kontrol edin.
- **Claude Haiku 5.5** hesap problemlerinde güçlü. Ama Türkçe deyimler ve bilgi soruları için bu testte en zayıf seçenekti.

Hangi modeli kullanırsanız kullanın:

1. **Model emin göründüğü için doğru değildir.** Kitap, eser, tarih gibi kontrol edilebilir bilgileri doğrulayın. Uydurma cevaplar da gerçekleri kadar akıcı.
2. **Sorunuz tanıdık bir soruya benziyorsa** modelin aradaki farkı fark edip etmediğine bakın.
3. **Deyimli ya da kültüre özgü Türkçe metinlerde** modelin anlamı doğru yakaladığından emin olun.

## Sınırlılıklar

- **Hakem bir yapay zekâ.** 113 sözel soruyu Qwen 3.8 Flash puanladı. Testten önce cevabı bilinen 20 örnekle sınadım, ilk denemede 19'unu doğru değerlendirdi. Ama test boyunca verdiği kararları elle doğrulamadım.
- **Bazı soruları sonuçları gördükten sonra düzelttim.** İlk turda üç problemde eklediğim "gereksiz" cümlenin soruyu belirsizleştirdiğini, bir bilmecenin de birden fazla makul cevabı olduğunu fark ettim. Bu dört soruyu değiştirip yeniden sordum; iki soru için hakeme açıklayıcı not ekledim. Düzeltmeler sıralamayı değiştirmedi.
- **Modeller aynı ayarlarla çalışmadı.** GPT-6 Luna ve Claude Haiku 5.5 "temperature" ayarını desteklemiyor. DeepSeek'te bu ayarı 0'a çektim, yani cevapları daha tutarlı. Bu yüzden modellerin tutarlılığını karşılaştırmadım.
- **DeepSeek'i kendi sunucusundan değil, DeepInfra'dan kullandım.** OpenRouter üzerinden, sıkıştırılmış (fp8) sürümle. Şirketin kendi sunucusunda sonuçlar biraz farklı olabilir.
- **200 soru büyük bir sayı değil.** Kategori başına 50 soru, küçük farkları ayırt etmeye yetmiyor. Bu yüzden yalnızca istatistiksel olarak anlamlı farkları "fark" olarak yorumladım.
- **Sonuçlar Aralık 2026 tarihli.** Modeller sürekli güncelleniyor.

## Yöntem ayrıntıları

- **Güven aralıkları:** Bootstrap ile hesaplandı. Bir bilmecenin aslı ve değiştirilmiş hali gibi birbirine bağlı sorular birlikte örneklendi.
- **Fark testi:** Eşleştirilmiş permütasyon testi; üç karşılaştırma yapıldığı için Holm düzeltmesi uygulandı.
- **Ezber hatası:** Değiştirilmiş bilmecelerde modelin ünlü versiyonun cevabını verme oranı. Aslı ile değiştirilmiş hali arasındaki puan farkına bakmadım, çünkü değiştirilmiş soru bazen daha kolay olabiliyor.

Bütün sorular, cevaplar ve kod GitHub'da: *[bağlantı eklenecek]*

---

<!--
YAYINDAN ÖNCE KONTROL (bu bölümü sil):
- GitHub bağlantısını ekle (repo önce gizli, yazı çıkınca açık).
- "Türkiye'nin 82. ili" sorusu: yayın tarihinde Türkiye'de hâlâ 81 il olduğunu kontrol et.
- Soruların nasıl hazırlandığını (yapay zekâ yardımı, elle kontrol) kendi cümlelerinle ekle.
- Model adlarını ve sürümlerini OpenRouter'daki adlarıyla bir kez daha karşılaştır.
- Medium görselleri yerel yoldan okumaz: grafikler/ klasöründeki PNG'leri yazıya elle yükle.
-->
