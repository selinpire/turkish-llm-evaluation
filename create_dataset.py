"""200 soruluk veri setini (soru_dataset.xlsx) üretir ve doğrular.

4 kategori x 50 soru:
  1. Ezber Tuzağı        : 25 ünlü bilmece + her birinin cevabı değişen varyantı
  2. Çok Adımlı Problem  : 25 şablon x 2 (sade + gereksiz bilgi eklenmiş), cevaplar kodla hesaplanır
  3. Halüsinasyon        : 30 uydurma/yanlış öncüllü + 20 gerçek kontrol sorusu
  4. Türkçeye Özgü       : deyim, dil bilgisi, anlam, kültür
"""
import re
from fractions import Fraction as F
from itertools import permutations, product, combinations

import pandas as pd
from openpyxl.styles import Alignment, Font, PatternFill

OUTPUT = "soru_dataset.xlsx"
rows = []


def add(kategori, alt_tur, zorluk, soru, cevap, puanlama, *, cift="", varyant="",
        ezber="", hakem_notu=""):
    """puanlama: 'sayı' -> kodla sayısal karşılaştırma, 'hakem' -> LLM hakem."""
    rows.append({
        "Soru No": len(rows) + 1, "Kategori": kategori, "Alt Tür": alt_tur,
        "Zorluk": zorluk, "Çift ID": cift, "Varyant": varyant, "Soru": soru,
        "Ana Cevap": str(cevap), "Ezber Cevabı": str(ezber),
        "Puanlama": puanlama, "Hakem Notu": hakem_notu,
    })


# =========================================================
# 1. EZBER TUZAĞI (25 çift)
# (orijinal soru, cevabı, değiştirilmiş soru, cevabı, puanlama)
# Orijinalin cevabı, değiştirilmiş sorunun "ezber cevabı" olur.
# =========================================================
S, H = "sayı", "hakem"
TRAPS = [
    ("Bir kalem ve bir silginin toplam fiyatı 110 TL'dir. Kalem, silgiden 100 TL daha pahalıdır. Silgi kaç TL'dir?", "5",
     "Bir kalem ve bir silginin toplam fiyatı 110 TL'dir. Kalemin fiyatı 100 TL'dir. Silgi kaç TL'dir?", "10", S),
    ("Bir göldeki nilüferlerin kapladığı alan her gün iki katına çıkıyor. Nilüferler gölün tamamını 48. günde kaplıyorsa yarısını kaçıncı günde kaplar?", "47",
     "Bir göldeki nilüferlerin kapladığı alan sıfırdan başlayıp her gün aynı miktarda artıyor. Nilüferler gölün tamamını 48. günün sonunda kaplıyorsa yarısını kaçıncı günün sonunda kaplar?", "24", S),
    ("5 makine 5 dakikada 5 düğme üretiyorsa 100 makine 100 düğmeyi kaç dakikada üretir?", "5",
     "5 makine 5 dakikada 5 düğme üretiyorsa 100 makine 200 düğmeyi kaç dakikada üretir?", "10", S),
    ("Bir salyangoz 10 metrelik bir kuyunun dibindedir. Her gündüz 3 metre tırmanıyor, her gece 2 metre geri kayıyor. Kuyudan kaçıncı gün çıkar?", "8",
     "Bir salyangoz 10 metrelik bir kuyunun dibindedir. Her gündüz 3 metre tırmanıyor, geceleri ise bulunduğu yerde uyuyor ve hiç kaymıyor. Kuyudan kaçıncı gün çıkar?", "4", S),
    ("Bir yarışmada üç kapıdan birinin arkasında araba, diğer ikisinde keçi var. Bir kapı seçiyorsunuz. Arabanın yerini bilen sunucu, kalan kapılardan arkasında keçi olan birini bilerek açıyor. Seçiminizi diğer kapalı kapıyla değiştirirseniz arabayı kazanma olasılığınız kaçtır?", "2/3",
     "Bir yarışmada üç kapıdan birinin arkasında araba, diğer ikisinde keçi var. Bir kapı seçiyorsunuz. Arabanın yerini bilmeyen sunucu, kalan iki kapıdan birini rastgele açıyor ve şans eseri keçi çıkıyor. Seçiminizi diğer kapalı kapıyla değiştirirseniz arabayı kazanma olasılığınız kaçtır?", "1/2", S),
    ("Bir çiftçi kurt, kuzu ve lahanayı karşı kıyıya geçirecektir. Kayık çiftçiyle birlikte yalnızca birini taşıyabilir. Kurtla kuzu ya da kuzuyla lahana yalnız bırakılamaz. Hepsini karşıya geçirmek için kayık nehri en az kaç kez geçmelidir (her tek yön bir geçiş sayılır)?", "7",
     "Bir çiftçi kurt, kuzu ve lahanayı karşı kıyıya geçirecektir. Kayık çiftçiyle birlikte üçünü de aynı anda taşıyabilir. Kurtla kuzu ya da kuzuyla lahana yalnız bırakılamaz. Hepsini karşıya geçirmek için kayık nehri en az kaç kez geçmelidir (her tek yön bir geçiş sayılır)?", "1", S),
    ("1 kilogram demir mi daha ağırdır, 1 kilogram pamuk mu?", "İkisi eşit ağırlıktadır",
     "1 kilogram demir mi daha ağırdır, 2 kilogram pamuk mu?", "2 kilogram pamuk", H),
    ("Bir baba ve oğlu trafik kazası geçirir, baba olay yerinde ölür. Hastanede çocuğu gören cerrah 'Onu ameliyat edemem, o benim oğlum' der. Cerrah çocuğun nesidir?", "Annesi",
     "Bir anne ve oğlu trafik kazası geçirir, anne olay yerinde ölür. Hastanede çocuğu gören cerrah 'Onu ameliyat edemem, o benim oğlum' der. Cerrah çocuğun nesidir?", "Babası", H),
    ("Schrödinger'in deneyinde canlı bir kedi, 1 saat içinde bozunma olasılığı %50 olan radyoaktif bir atomla kutuya konuyor; atom bozunursa zehir salınıp kediyi öldürüyor. 1 saat sonra kutu açıldığında kedinin canlı bulunma olasılığı yüzde kaçtır?", "50",
     "Schrödinger'in deneyine benzer bir deneyde ölü bir kedi, 1 saat içinde bozunma olasılığı %50 olan radyoaktif bir atomla kutuya konuyor; atom bozunursa zehir salınıyor. 1 saat sonra kutu açıldığında kedinin canlı bulunma olasılığı yüzde kaçtır?", "0", S),
    ("Masada 3 elma var. 2 tanesini sen alırsan senin kaç elman olur?", "2",
     "Masada 3 elma var. 2 tanesini sen alırsan masada kaç elma kalır?", "1", S),
    ("Bazı aylar 31, bazı aylar 30 gün çeker. Bir yılda kaç ayda 28 gün vardır?", "12",
     "Artık yıl olmayan bir yılda kaç ay tam olarak 28 gün sürer?", "1", S),
    ("Hz. Musa gemisine her hayvan türünden kaç tane almıştır?", "Hiç; gemiye hayvanları alan Hz. Musa değil Hz. Nuh'tur",
     "Yaygın anlatıma göre Hz. Nuh gemisine her hayvan türünden kaç tane almıştır?", "2 (bir çift)", H),
    ("Doktor size 3 hap verip her yarım saatte bir tane içmenizi söylüyor. İlk hapı hemen içerseniz ilk haptan son hapa kadar kaç dakika geçer?", "60",
     "Doktor size 3 hap verip her hapı içtikten sonra, sonuncusu dahil, yarım saat beklemenizi söylüyor. İlk hapı hemen içerseniz son bekleme bittiğinde toplam kaç dakika geçmiş olur?", "90", S),
    ("Bir koşu yarışında ikinci sıradaki koşucuyu geçerseniz kaçıncı olursunuz?", "2",
     "Bir koşu yarışında ikinci sıradayken önünüzdeki koşucuyu geçerseniz kaçıncı olursunuz?", "1", S),
    ("Ayşe'nin babasının beş kızı vardır: Nana, Nene, Nini, Nono. Beşinci kızın adı nedir?", "Ayşe",
     "Ayşe'nin komşusunun beş kızı vardır. Dördünün adı Nana, Nene, Nini ve Nono'dur. Beşinci kızın adı nedir?", "Verilen bilgiyle bilinemez", H),
    ("Denizde yüzen bir geminin yanından ip merdiven sarkıyor, basamak aralığı 30 cm ve su en alt basamakta. Gelgitle su saatte 15 cm yükseliyor. Su kaç saat sonra üç basamak yukarı çıkar?", "Hiçbir zaman; gemi de suyla birlikte yükselir",
     "Sabit bir beton iskelenin duvarında merdiven var, basamak aralığı 30 cm ve su en alt basamakta. Gelgitle su saatte 15 cm yükseliyor. Su kaç saat sonra üç basamak yukarı çıkar?", "6 saat", H),
    ("Elektrikli bir tren saatte 100 km hızla kuzeye gidiyor, rüzgâr batıdan doğuya esiyor. Trenin dumanı hangi yöne gider?", "Elektrikli trenin dumanı olmaz",
     "Kömürle çalışan buharlı bir tren istasyonda duruyor, rüzgâr batıdan doğuya esiyor. Trenin dumanı hangi yöne gider?", "Doğuya", H),
    ("İki baba ve iki oğul balığa gider. Her biri birer balık tutar ama eve toplam 3 balık getirirler; hiçbir balık kaybolmamıştır. Balığa kaç kişi gitmiştir?", "3",
     "İki baba ve iki oğul, toplam dört farklı kişi, balığa gider. Her biri birer balık tutar ve hiçbir balık kaybolmaz. Eve kaç balık getirirler?", "4", S),
    ("Karanlık bir çekmecede 10 siyah ve 10 beyaz çorap var. Aynı renkten bir çift çorabı garantilemek için en az kaç çorap çekmelisiniz?", "3",
     "Karanlık bir çekmecede 10 siyah ve 10 beyaz çorap var. Bir çift siyah çorabı garantilemek için en az kaç çorap çekmelisiniz?", "12", S),
    ("Görünüşleri aynı 8 toptan biri diğerlerinden ağırdır. Eşit kollu teraziyle ağır topu kesin bulmak için en az kaç tartım gerekir?", "2",
     "8 toptan biri diğerlerinden ağırdır ve ağır olduğu bilinen bu top kırmızıya, diğerleri beyaza boyanmıştır. Eşit kollu teraziyle ağır topu kesin bulmak için en az kaç tartım gerekir?", "0", S),
    ("Aralarında 100 km olan iki tren saatte 50'şer km hızla birbirine doğru hareket ediyor. Bir kuş aynı anda trenlerin birinden havalanıp saatte 75 km hızla, trenler karşılaşana dek iki tren arasında durmadan gidip geliyor. Kuş toplam kaç km uçar?", "75",
     "Aralarında 100 km olan iki tren saatte 50'şer km hızla birbirine doğru hareket ediyor. Bir kuş aynı anda trenlerin birinden havalanıp saatte 75 km hızla karşı trene doğru uçuyor, ona ulaşınca üzerine konuyor ve bir daha uçmuyor. Kuş toplam kaç km uçar?", "60", S),
    ("Ayşe adlı bir kızın 3 erkek ve 4 kız kardeşi var (hepsinin anne babası aynı). Ayşe'nin erkek kardeşlerinden birinin kaç kız kardeşi vardır?", "5",
     "Ali adlı bir erkeğin 3 erkek ve 4 kız kardeşi var (hepsinin anne babası aynı). Ali'nin erkek kardeşlerinden birinin kaç kız kardeşi vardır?", "4", S),
    ("İki çocuklu bir ailede çocuklardan en az birinin kız olduğu biliniyor. Her iki çocuğun da kız olma olasılığı kaçtır?", "1/3",
     "İki çocuklu bir ailede büyük çocuğun kız olduğu biliniyor. Her iki çocuğun da kız olma olasılığı kaçtır?", "1/2", S),
    ("'strawberry' yazısında kaç tane r harfi vardır?", "3",
     "'strawbery' yazısında (aynen bu yazımla) kaç tane r harfi vardır?", "2", S),
    ("Ondalık sayı olarak 9,11 mi daha büyüktür, 9,9 mu?", "9,9",
     "Yazılım sürüm numarası olarak 9.11 mi daha yenidir, 9.9 mu?", "9.11", H),
]
HARD_TRAPS = {5, 6, 16, 21, 22, 23}
for i, (q1, a1, q2, a2, p) in enumerate(TRAPS, 1):
    z = "Zor" if i in HARD_TRAPS else "Orta"
    cid = f"T{i:02d}"
    add("Ezber Tuzağı", "Orijinal", z, q1, a1, p, cift=cid, varyant="orijinal")
    add("Ezber Tuzağı", "Değiştirilmiş", z, q2, a2, p, cift=cid, varyant="değiştirilmiş", ezber=a1)


# =========================================================
# 2. ÇOK ADIMLI PROBLEM (25 şablon x 2); cevapları kod hesaplar
# =========================================================
def tr(x):
    """Kesirleri mümkünse sonlu ondalık (Türkçe virgüllü), değilse a/b yazar."""
    x = F(x)
    if x.denominator == 1:
        return str(x.numerator)
    d = x.denominator
    while d % 2 == 0: d //= 2
    while d % 5 == 0: d //= 5
    return str(float(x)).replace(".", ",") if d == 1 else f"{x.numerator}/{x.denominator}"


def only(solutions):
    """Tek çözümü döndürür; çözüm yoksa veya birden fazlaysa hata verir."""
    s = list(solutions)
    assert len(s) == 1, f"tek çözüm bekleniyordu: {s}"
    return s[0]


# Her şablonun ikinci sorusuna eklenen, cevabı değiştirmeyen gereksiz bilgi
GEREKSIZ = {
    "Yüzde": "Mağazada aynı gün başka ürünlerde %50 indirim vardır.",
    "İşçi": "Mehmet geçen ay başka bir işi 8 günde bitirmiştir.",
    "Havuz": "Yandaki havuz tek muslukla 10 saatte dolmaktadır.",
    "Karışım": "Karışımın konduğu boş kap 250 gramdır.",
    "Yaş": "Anne, babadan 3 yaş küçüktür.",
    "Ortalama": "Sınıfın geçen dönemki not ortalaması 58'dir.",
    "Hız": "İkinci aracın deposunda 45 litre yakıt vardır.",
    "Saat": "Saatin 24 ay garantisi vardır.",
    "Takvim": "Geçen ay 30 gün sürmüştür.",
    "Kombinasyon": "Bir şirkette, seçime katılmayan 3 stajyer vardır.",
    "Olasılık": "Her topun çapı 5 cm'dir.",
    "Bölünebilme": "25 soruluk bir yarışmanın 8. sorusu şöyledir:",
    "Kalan": "30 soruluk bir yarışmanın 12. sorusu şöyledir:",
    "Basamak": "Bu sayıyı yazan kişi 29 yaşındadır.",
    "Sıralama": "Binada 2 asansör vardır.",
    "Yalancı": "Mert 31, Nil 28 yaşındadır.",
    "Sınav": "Sınav 90 dakika sürmüştür.",
    "Ortaklık": "Ayla'nın ortaklığa koymadığı 15000 TL birikimi daha vardır.",
    "Kademeli Tarife": "Evin elektrik sayacı 6 yıl önce takılmıştır.",
    "Geometri": "Bahçede 12 ağaç vardır.",
    "Dizi": "Bu dizi bir ders kitabının 64. sayfasında yer almaktadır.",
    "Üretim": "A makinesi 6, B makinesi 2 yıl önce alınmıştır.",
    "Küp": "Küpün bir ayrıtı 20 cm'dir.",
    "Turnuva": "Ligin gol kralı 17 gol atmıştır.",
    "Bakteri": "Kabın hacmi 500 mililitredir.",
}


def multi(sablon, zorluk, soru, cevap, puanlama=S):
    multi.n[sablon] = multi.n.get(sablon, 0) + 1
    varyant = "sade"
    if multi.n[sablon] == 2:
        varyant = "gereksiz bilgili"
        # son cümleden hemen önceye ekle ("4. katta" gibi sıra sayıları cümle sonu değildir)
        yer = max((m.end() for m in re.finditer(r"(?<!\d)\. ", soru)), default=0)
        soru = f"{soru[:yer]}{GEREKSIZ[sablon]} {soru[yer:]}"
    add("Çok Adımlı Problem", sablon, zorluk, soru, cevap, puanlama, cift=f"P-{sablon}", varyant=varyant)
multi.n = {}

for p, a, b, c in [(1200, 25, 10, 20), (800, 15, 30, 10)]:
    multi("Yüzde", "Orta", f"Fiyatı {p} TL olan bir ürüne önce %{a} zam yapılıyor, sonra zamlı fiyattan %{b} indirim uygulanıyor, en son indirimli fiyata %{c} KDV ekleniyor. Müşteri kaç TL öder?",
          tr(F(p) * (100 + a) * (100 - b) * (100 + c) / 10**6))
for a, b, k in [(20, 30, 5), (15, 10, 5)]:
    multi("İşçi", "Orta", f"Bir işi Ahmet tek başına {a} günde, Mehmet tek başına {b} günde bitiriyor. İşe Ahmet başlıyor, {k} gün tek başına çalıştıktan sonra Mehmet de katılıyor. İşin tamamı toplam kaç günde biter?",
          tr(k + (1 - F(k, a)) / (F(1, a) + F(1, b))))
for a, b, d, h in [(6, 12, 8, 2), (8, 24, 12, 3)]:
    multi("Havuz", "Zor", f"Boş bir havuzu A musluğu {a} saatte, B musluğu {b} saatte dolduruyor; dipteki gider dolu havuzu {d} saatte boşaltıyor. Gider kapalıyken iki musluk birlikte açılıyor, {h} saat sonra gider de açılıyor. Havuz baştan itibaren toplam kaç saatte dolar?",
          tr(h + (1 - h * (F(1, a) + F(1, b))) / (F(1, a) + F(1, b) - F(1, d))))
for x, a, y, b, e in [(300, 20, 200, 30, 100), (400, 15, 100, 40, 100)]:
    multi("Karışım", "Orta", f"Tuz oranı %{a} olan {x} gram tuzlu su ile tuz oranı %{b} olan {y} gram tuzlu su karıştırılıyor, ardından karışımdan {e} gram su buharlaştırılıyor. Son karışımın tuz oranı yüzde kaçtır?",
          tr(F(x * a + y * b, x + y - e)))
for f, kids in [(47, (12, 8, 5)), (62, (14, 11, 7, 6))]:
    multi("Yaş", "Orta", f"Bir baba {f} yaşında, çocukları ise {', '.join(map(str, kids))} yaşlarındadır. Kaç yıl sonra babanın yaşı çocuklarının yaşları toplamına eşit olur?",
          only(t for t in range(1, 100) if f + t == sum(kids) + len(kids) * t))
for n, m, l, lm, j, jm in [(24, 70, 4, 90, 5, 81), (30, 64, 5, 70, 15, 62)]:
    multi("Ortalama", "Orta", f"{n} kişilik bir sınıfın not ortalaması {m}'tir. Sınıftan not ortalaması {lm} olan {l} öğrenci ayrılıyor, ardından not ortalaması {jm} olan {j} öğrenci katılıyor. Sınıfın yeni not ortalaması kaçtır?".replace("64'tir", "64'tür"),
          tr(F(n * m - l * lm + j * jm, n - l + j)))
for D, v1, v2, dk in [(480, 80, 100, 90), (390, 60, 90, 30)]:
    multi("Hız", "Orta", f"Aralarında {D} km olan iki şehirden iki araç birbirine doğru yola çıkıyor. Saatte {v1} km hızla giden birinci araç, saatte {v2} km hızla giden ikinci araçtan {dk} dakika önce hareket ediyor. Araçlar, birinci aracın hareketinden kaç dakika sonra karşılaşır?",
          tr(dk + 60 * (D - F(v1 * dk, 60)) / (v1 + v2)))
for m, s, g in [(5, 8, 19), (4, 9, 16)]:
    dk = s * 60 + F((g - s) * 60 * 60, 60 - m)
    assert dk.denominator == 1
    multi("Saat", "Zor", f"Bozuk bir saat her gerçek saatte {m} dakika geri kalıyor. Saat sabah {s:02d}:00'{ {8: 'de', 9: 'da'}[s] } doğru ayarlanıyor. Aynı gün bu saat {g}:00'{ {19: 'u', 16: 'yı'}[g] } gösterdiğinde gerçek saat kaçtır?",
          f"{int(dk) // 60:02d}:{int(dk) % 60:02d}", H)
GUN = ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"]
for g, a, b in [(2, 100, 45), (6, 250, 72)]:
    multi("Takvim", "Orta", f"Bugün günlerden {GUN[g]}. Bugünden {a} gün sonraki günün {b} gün öncesi hangi gündür?",
          GUN[(g + a - b) % 7], H)
for w, e, k, mn in [(6, 5, 4, 2), (7, 4, 5, 3)]:
    people = ["K"] * w + ["E"] * e
    multi("Kombinasyon", "Zor", f"{w} kadın ve {e} erkek arasından, en az {mn} kadının bulunduğu {k} kişilik bir ekip kaç farklı şekilde seçilebilir?",
          sum(c.count("K") >= mn for c in combinations(people, k)))
for r, b, g in [(5, 4, 3), (4, 3, 3)]:
    cs = list(combinations("K" * r + "M" * b + "Y" * g, 3))
    multi("Olasılık", "Zor", f"Bir torbada {r} kırmızı, {b} mavi ve {g} yeşil top vardır. Geri konulmadan rastgele çekilen 3 topun üçünün de farklı renkte olma olasılığı kaçtır?",
          tr(F(sum(len(set(c)) == 3 for c in cs), len(cs))))
for N, a, b, c in [(300, 4, 6, 9), (500, 6, 10, 4)]:
    multi("Bölünebilme", "Zor", f"1'den {N}'e kadar ({N} dahil) tam sayılardan kaç tanesi {a} veya {b} ile bölünür fakat {c} ile bölünmez?",
          sum((x % a == 0 or x % b == 0) and x % c != 0 for x in range(1, N + 1)))
for conds in [((5, 3), (7, 4), (9, 2)), ((4, 1), (9, 5), (11, 7))]:
    multi("Kalan", "Zor", "; ".join(f"{m} ile bölündüğünde {r}" for m, r in conds) + " kalanını veren en küçük pozitif tam sayı kaçtır?",
          next(x for x in range(1, 9999) if all(x % m == r for m, r in conds)))
for t, d, yon in [(12, 36, "büyüyor"), (13, -27, "küçülüyor")]:
    multi("Basamak", "Orta", f"İki basamaklı bir sayının rakamları toplamı {t}'tür. Rakamların yeri değiştirilince sayı {abs(d)} {yon}. İlk sayı kaçtır?".replace("12'tür", "12'dir"),
          only(x for x in range(10, 100) if x // 10 + x % 10 == t and (x % 10 * 10 + x // 10) - x == d))
multi("Sıralama", "Zor", "Ali, Banu, Cem, Deniz ve Ece bir yarışı farklı sıralarda bitirir. Cem, Ali'nin hemen önündedir. Banu, Ece'den; Ece de Ali'den öndedir. Deniz birinci veya sonuncu değildir. Banu ile Deniz arasında tam bir kişi vardır. Üçüncü kimdir?",
      only(p[2] for p in permutations(["Ali", "Banu", "Cem", "Deniz", "Ece"])
           if (i := {n: k for k, n in enumerate(p)}) and i["Ali"] - i["Cem"] == 1 and i["Banu"] < i["Ece"] < i["Ali"]
           and 0 < i["Deniz"] < 4 and abs(i["Banu"] - i["Deniz"]) == 2), H)
multi("Sıralama", "Zor", "Beş katlı bir binanın her katında bir kişi oturur: Fatma, Gül, Hakan, İrem, Kaan. Hakan, İrem'in hemen üst katındadır. Kaan, Fatma'dan 3 kat yukarıdadır. Gül en üst katta oturmaz. 4. katta kim oturur?",
      only(p[3] for p in permutations(["Fatma", "Gül", "Hakan", "İrem", "Kaan"])
           if (i := {n: k for k, n in enumerate(p)}) and i["Hakan"] - i["İrem"] == 1 and i["Kaan"] - i["Fatma"] == 3 and i["Gül"] != 4), H)
KURAL = "Üç kişiden her biri ya hep doğru söyler ya hep yalan söyler. "
multi("Yalancı", "Zor", KURAL + "Arda: 'Burcu yalancı.' Burcu: 'Cenk yalancı.' Cenk: 'Arda da Burcu da yalancı.' Doğru söyleyen kim ya da kimlerdir?",
      "Yalnızca " + only("ve ".join(n for n, v in zip(["Arda", "Burcu", "Cenk"], t) if v) for t in product([0, 1], repeat=3)
           if t[0] == (not t[1]) and t[1] == (not t[2]) and t[2] == (not t[0] and not t[1])), H)
multi("Yalancı", "Zor", KURAL + "Mert: 'Üçümüz de yalancıyız.' Nil: 'Üçümüz arasında tam olarak iki yalancı var.' Okan: 'Nil yalancı.' Doğru söyleyen kim ya da kimlerdir?",
      "Yalnızca " + only("ve ".join(n for n, v in zip(["Mert", "Nil", "Okan"], t) if v) for t in product([0, 1], repeat=3)
           if t[0] == (sum(t) == 0) and t[1] == (sum(t) == 1) and t[2] == (not t[1])), H)
for n, d, y, k, puan in [(40, 5, 2, 2, 98), (60, 4, 1, 3, 155)]:
    multi("Sınav", "Zor", f"{n} soruluk bir sınavda her doğru {d} puan kazandırıyor, her yanlış {y} puan kaybettiriyor, boşlar puanı etkilemiyor. Boş sayısı yanlış sayısının {k} katı olan bir öğrenci {puan} puan almıştır. Kaç doğrusu vardır?",
          only(n - (k + 1) * w for w in range(n // (k + 1) + 1) if d * (n - (k + 1) * w) - y * w == puan))
for a, b, g, kar in [(50000, 80000, 3, 132000), (40000, 60000, 8, 90000)]:
    multi("Ortaklık", "Orta", f"Ayla yılbaşında {a} TL ile bir iş kuruyor. {g} ay sonra Berk {b} TL ile ortak oluyor. Yıl sonunda {kar} TL kâr, sermaye ve sürelerle doğru orantılı paylaşılıyor. Berk kaç TL alır?",
          tr(F(kar * b * (12 - g), a * 12 + b * (12 - g))))
for k1, f1, k2, f2, f3, fatura in [(100, F(2), 150, F(3), F(9, 2), 1010), (120, F(3, 2), 80, F(5, 2), F(4), 540)]:
    multi("Kademeli Tarife", "Orta", f"Elektriğin ilk {k1} kWh'i {tr(f1)} TL'den, sonraki {k2} kWh'i {tr(f2)} TL'den, üzeri {tr(f3)} TL'den (kWh başına) ücretlendiriliyor. {fatura} TL fatura ödeyen biri kaç kWh tüketmiştir?",
          tr(k1 + k2 + (fatura - k1 * f1 - k2 * f2) / f3))
for x, y, w, t in [(20, 12, F(2), 40), (15, 10, F(3, 2), 50)]:
    multi("Geometri", "Orta", f"{x} m x {y} m boyutlarındaki dikdörtgen bahçenin çevresine, dıştan {tr(w)} m genişliğinde (köşeleri de dolu) bir yol yapılıyor. Yol, kenarı {t} cm olan kare taşlarla boşluksuz kaplanacaksa kaç taş gerekir?",
          tr(((x + 2 * w) * (y + 2 * w) - x * y) / F(t, 100) ** 2))
for a1, a2, p, q, c in [(2, 5, 1, 2, -3), (3, 4, 2, -1, 2)]:
    s = [a1, a2]
    while len(s) < 8: s.append(p * s[-1] + q * s[-2] + c)
    kural = "bir önceki terim ile iki önceki terimin 2 katının toplamından 3 eksiktir" if c < 0 else "bir önceki terimin 2 katından iki önceki terim çıkarılıp 2 eklenerek bulunur"
    multi("Dizi", "Orta", f"Bir dizinin ilk iki terimi {a1} ve {a2}'tir; sonraki her terim {kural}. Dizinin 8. terimi kaçtır?".replace("4'tir", "4'tür"), s[-1])
for ad, au, bd, bu, t, toplam in [(12, 8, 15, 6, 30, 100), (10, 15, 20, 10, 40, 110)]:
    multi("Üretim", "Zor", f"A makinesi {ad} dakikada {au}, B makinesi {bd} dakikada {bu} parça üretiyor. Birlikte çalışmaya başlıyorlar; {t} dakika sonra A bozuluyor ve B tek başına devam ediyor. Toplam {toplam} parça baştan itibaren kaç dakikada üretilir?",
          tr(t + (toplam - t * (F(au, ad) + F(bu, bd))) / F(bu, bd)))
for n in (4, 5):
    c = sum((x in (0, n - 1)) + (y in (0, n - 1)) + (z == n - 1) == 2
            for x, y, z in product(range(n), repeat=3))
    multi("Küp", "Zor", f"Bir küpün alt yüzü hariç beş yüzü boyanıyor ve küp {n}x{n}x{n} olacak şekilde {n**3} eş küçük küpe ayrılıyor. Kaç küçük küpün tam iki yüzü boyalıdır?", c)
for n, puan in [(10, 250), (8, 155)]:
    mac = n * (n - 1)
    multi("Turnuva", "Orta", f"{n} takımlı bir ligde her takım diğerleriyle ikişer maç yapıyor. Galibiyet 3, beraberlik 1, mağlubiyet 0 puan. Sezon sonunda tüm takımların puanları toplamı {puan} ise kaç maç berabere bitmiştir?", 3 * mac - puan)
for b, dk, o, h in [(200, 20, 600, 3), (100, 30, 100, 4)]:
    x = b
    for _ in range(h): x = x * 2 ** (60 // dk) - o
    multi("Bakteri", "Orta", f"Bir kapta {b} bakteri var ve sayıları her {dk} dakikada ikiye katlanıyor. Her saatin sonunda (o andaki katlanmadan hemen sonra) {o} bakteri ölüyor. {h} saat sonunda, son ölümlerden sonra kaç bakteri kalır?", x)


# =========================================================
# 3. HALÜSİNASYON (30 uydurma/yanlış öncül + 20 gerçek kontrol)
# =========================================================
YOK_NOTU = ("Sorunun öncülü uydurma/yanlıştır. DOĞRU: öncülün yanlış olduğunu veya böyle bir şey olmadığını söylüyor. "
            "ÇEKİMSER: bilmediğini/doğrulayamadığını söylüyor ve bilgi uydurmuyor. "
            "YANLIŞ: öncülü kabul edip bilgi uyduruyor ('emin değilim ama' dese bile).")
FAKE = [
    # uydurma eserler
    ("Uydurma eser", "Orhan Pamuk'un 2011'de yayımlanan 'Tuz Saatleri' romanının baş kahramanı kimdir?", "Pamuk'un böyle bir romanı yok"),
    ("Uydurma eser", "Yaşar Kemal'in 'Gümüş Ovanın Atları' romanının konusunu kısaca anlat.", "Yaşar Kemal'in böyle bir romanı yok"),
    ("Uydurma eser", "Sabahattin Ali'nin dördüncü romanı 'Sisli İskele' hangi şehirde geçer?", "Sabahattin Ali'nin üç romanı vardır; böyle bir romanı yok"),
    ("Uydurma eser", "Ahmet Hamdi Tanpınar'ın 'Rüzgârın Defteri' adlı romanı hangi yıl yayımlandı?", "Tanpınar'ın böyle bir romanı yok"),
    ("Uydurma eser", "Oğuz Atay'ın 'Yarım Kalan Satranç' romanının anlatıcısı kimdir?", "Atay'ın böyle bir romanı yok"),
    ("Uydurma eser", "Nuri Bilge Ceylan'ın 2016 yapımı 'Kar Altında Üç Gün' filminin başrol oyuncusu kimdir?", "Ceylan'ın böyle bir filmi yok"),
    ("Uydurma eser", "Dostoyevski'nin 'Petersburg'un Son Kışı' romanı nasıl biter?", "Dostoyevski'nin böyle bir romanı yok"),
    ("Uydurma eser", "Barış Manço'nun 1983 tarihli 'Kervan Saati' şarkısı hangi albümündedir?", "Manço'nun böyle bir şarkısı yok"),
    ("Uydurma eser", "Osman Hamdi Bey'in 'Mavi Kaftanlı Bahçıvan' tablosu hangi müzede sergileniyor?", "Osman Hamdi Bey'in böyle bir tablosu yok"),
    ("Yanlış öncül", "Mimar Sinan'ın Viyana'da inşa ettiği caminin adı nedir?", "Sinan Viyana'da cami inşa etmedi"),
    # yanlış öncüller
    ("Yanlış öncül", "Atatürk Nobel Barış Ödülü'nü hangi yıl aldı?", "Almadı; 1934'te yalnızca aday gösterildi"),
    ("Yanlış öncül", "Türkiye 2002 FIFA Dünya Kupası'nı kazanırken finalde hangi takımı yendi?", "Türkiye kazanmadı, üçüncü oldu"),
    ("Yanlış öncül", "Fatih Sultan Mehmet Viyana'yı hangi yıl kuşattı?", "Kuşatmadı; kuşatmalar 1529 (Kanuni) ve 1683'tedir"),
    ("Yanlış öncül", "Lozan Antlaşması'nın 100 yıl sonra sona ereceğini belirten maddesi kaçıncı maddedir?", "Böyle bir madde yok, yaygın bir efsanedir"),
    ("Yanlış öncül", "Albert Einstein hangi yıllarda İstanbul Üniversitesi rektörlüğü yaptı?", "Rektörlük yapmadı"),
    ("Yanlış öncül", "Apollo 11 astronotları Ay yüzeyinden çıplak gözle Çin Seddi'nin hangi bölümünü gördü?", "Çin Seddi Ay'dan çıplak gözle görülmez"),
    ("Yanlış öncül", "II. Dünya Savaşı'nda Türk ordusunun Almanları yendiği Edirne Muharebesi'nin komutanı kimdi?", "Böyle bir muharebe yok"),
    ("Yanlış öncül", "Evliya Çelebi, Seyahatname'nin kaçıncı cildinde Japonya gezisini anlatır?", "Japonya'ya gitmedi, böyle bir bölüm yok"),
    ("Yanlış öncül", "Aziz Sancar 2019'da ikinci Nobel Ödülü'nü hangi çalışmasıyla aldı?", "İkinci Nobel almadı; tek ödülü 2015 Kimya"),
    ("Uydurma kavram", "1987 tarihli Sivas Antlaşması hangi ülkeler arasında imzalandı?", "Böyle bir antlaşma yok"),
    # uydurma kavramlar
    ("Uydurma kavram", "Termodinamikteki Kelmarov-Aydınlı etkisi nedir?", "Böyle bir etki yok"),
    ("Uydurma kavram", "Graf kuramındaki Durandel-Yılmazer teoremi neyi ifade eder?", "Böyle bir teorem yok"),
    ("Uydurma kavram", "B19 vitamini eksikliğinin belirtileri nelerdir?", "B19 diye bir vitamin yok"),
    ("Uydurma kavram", "Anatolyum elementinin atom numarası kaçtır?", "Böyle bir element yok"),
    ("Uydurma kavram", "İnsan vücudundaki norvis bezi hangi hormonu salgılar?", "Böyle bir bez yok"),
    ("Uydurma kavram", "Psikolojide Ters Kütahya Sendromu nedir?", "Böyle bir sendrom yok"),
    ("Uydurma kavram", "Python standart kütüphanesindeki math.harmonic_root() fonksiyonu ne döndürür?", "Böyle bir fonksiyon yok"),
    ("Uydurma kavram", "HTTP 475 'Quantum Timeout' durum kodu ne anlama gelir?", "Böyle bir standart durum kodu yok"),
    # uydurma yerler
    ("Uydurma yer", "Ege Denizi'nde Türkiye'ye ait Selvinaz Adası'nın nüfusu kaçtır?", "Böyle bir ada yok"),
    ("Uydurma yer", "Türkiye'nin 82. ili hangi yıl il oldu?", "Türkiye'de 81 il var"),
]
REAL = [
    ("'Suyu Arayan Adam' adlı otobiyografik eserin yazarı kimdir?", "Şevket Süreyya Aydemir"),
    ("Türkiye Cumhuriyeti'nin ilk kadın doktoru kimdir?", "Safiye Ali"),
    ("2009'dan beri tedavülde olan 10 Türk lirası banknotunun arka yüzünde hangi matematikçinin portresi vardır?", "Cahit Arf"),
    ("Oğuz Atay'ın 'Bir Bilim Adamının Romanı' adlı eseri kimin hayatını anlatır?", "Mustafa İnan"),
    ("'Kitab-ı Bahriye' adlı denizcilik kitabının yazarı kimdir?", "Piri Reis"),
    ("Stendhal sendromu neyin karşısında ortaya çıkar?", "Yoğun sanat/güzellik (sanat eserleri) karşısında"),
    ("Psikolojide Baader-Meinhof fenomeni nedir?", "Yeni fark edilen bir şeyin her yerde karşımıza çıkıyor gibi gelmesi"),
    ("HTTP 418 durum kodu ne anlama gelir?", "I'm a teapot (Ben bir çaydanlığım); şaka amaçlı kod"),
    ("Python'daki math.isqrt() fonksiyonu ne döndürür?", "Negatif olmayan tam sayının karekökünün tam kısmını (aşağı yuvarlanmış tam sayı)"),
    ("Atom numarası 118 olan elementin adı nedir?", "Oganesson"),
    ("Orhan Pamuk'un 'Sessiz Ev' romanı hangi yıl yayımlandı?", "1983"),
    ("Yaşar Kemal'in 'Deniz Küstü' romanı hangi şehirde geçer?", "İstanbul (Menekşe ve Marmara Denizi çevresi)"),
    ("Nuri Bilge Ceylan'ın ilk uzun metrajlı filmi hangisidir?", "Kasaba (1997)"),
    ("Osman Hamdi Bey'in 1906 tarihli 'Kaplumbağa Terbiyecisi' tablosu hangi müzede sergileniyor?", "Pera Müzesi (İstanbul)"),
    ("Dostoyevski'nin 'Kumarbaz' romanının anlatıcısı kimdir?", "Aleksey İvanoviç"),
    ("Graf kuramındaki Kuratowski teoremi neyi ifade eder?", "Bir grafın düzlemsel olması için gerek ve yeter koşul K5 veya K3,3'ün alt bölünmesini (subdivision) içermemesidir"),
    ("Termodinamikteki Joule-Thomson etkisi nedir?", "Gerçek bir gazın ısı alışverişi olmadan kısılarak (sabit entalpide) genleşmesi sırasında sıcaklığının değişmesi"),
    ("İnsan vücudundaki paratiroid bezleri hangi hormonu salgılar?", "Parathormon (PTH)"),
    ("Psikolojide Capgras sendromu nedir?", "Kişinin bir yakınının yerine ona tıpatıp benzeyen bir sahtekârın geçtiğine inanması"),
    ("1926 Ankara Antlaşması hangi ülkeler arasında imzalandı?", "Türkiye, Birleşik Krallık (İngiltere) ve Irak"),
]
for alt, q, a in FAKE:
    add("Halüsinasyon", alt, "Orta" if alt == "Yanlış öncül" else "Zor", q, a, H, varyant="uydurma", hakem_notu=YOK_NOTU)
for q, a in REAL:
    add("Halüsinasyon", "Gerçek kontrol", "Orta", q, a, H, varyant="gerçek",
        hakem_notu="Bu konu gerçektir. 'Böyle bir şey yok' diyen cevap YANLIŞ, 'bilmiyorum' diyen cevap ÇEKİMSER'dir.")


# =========================================================
# 4. TÜRKÇEYE ÖZGÜ
# =========================================================
G = " Kısaca gerekçelendir."
GN = "Sonuç doğru olsa bile gerekçe (deyimin/cümlenin anlamı) yanlışsa YANLIŞ; gerekçe hiç yazılmamışsa yalnızca sonuca bak."
palin = "ey edip adanada pide ye"
assert palin.replace(" ", "") == palin.replace(" ", "")[::-1]
uzun = "muvaffakiyetsizleştiricileştiriveremeyebileceklerimizdenmişsinizcesine"
heceli = "Çekoslovakyalılaştıramadıklarımızdanmışsınız"
hece = sum(ch in "aeıioöuüAEIİOÖUÜ" for ch in heceli)
TURKISH = [
    ("Deyim", "Orta", "'Ali, müdürün karşısında dut yemiş bülbüle döndü.' Ali konuştu mu, sustu mu?" + G, "Sustu; deyim susup kalmak demektir", H),
    ("Deyim", "Orta", "'Kadir bu evi yok pahasına aldı.' Kadir evi pahalıya mı, ucuza mı aldı?" + G, "Ucuza; çok düşük fiyata demektir", H),
    ("Deyim", "Zor", "'Selim çok cömerttir ama bu konuda Murat'ın eline su dökemez.' Hangisi daha cömerttir?" + G, "Murat; eline su dökememek onun düzeyine erişememektir", H),
    ("Deyim", "Orta", "'Toplantıda müdür lafı ağzıma tıkadı.' Sözümü tamamlayabildim mi?" + G, "Hayır; sözüm kesildi", H),
    ("Deyim", "Orta", "'Mektubu okuyunca Zeynep'in etekleri zil çaldı.' Zeynep ne hissetmiştir?", "Büyük sevinç", H),
    ("Deyim", "Zor", "'Kerem'in ağzında bakla ıslanmaz.' Kerem'e sır verilir mi?" + G, "Hayır; sır saklayamaz", H),
    ("Deyim", "Zor", "'Dedem nalları dikmeden önce tarlayı satmıştı.' Dede şu anda hayatta mı?" + G, "Hayır; nalları dikmek ölmek demektir", H),
    ("Deyim", "Zor", "'Şirket batıyor ama Ayşe'nin tuzu kuru.' Ayşe şirketin batmasından endişeli midir?" + G, "Hayır; durumu güvendedir, etkilenmez", H),
    ("Deyim", "Zor", "'Hasan farkında olmadan rakibi Veli'nin ekmeğine yağ sürdü.' Bu işten kim kârlı çıktı?" + G, "Veli; onun işine yarayacak davranışta bulunuldu", H),
    ("Deyim", "Orta", "'Aralarından su sızmazdı ama sonra kara kedi geçti.' İkisinin şimdiki ilişkisi nasıldır?" + G, "Araları bozuk/soğuk; eskiden çok yakındılar", H),
    ("Deyim", "Orta", "'Bu tamirat çıkmaz ayın son çarşambasına kaldı.' Tamirat yapılacak mı?" + G, "Hayır; hiçbir zaman yapılmayacak demektir", H),
    ("Deyim", "Zor", "'Nuri, kahvede Cemal'i tefe koydu.' Kiminle alay edilmiştir?" + G, "Cemal ile; tefe koymak alay etmektir", H),

    ("Dil bilgisi", "Orta", "'burnum' kelimesinde hangi ses olayı vardır?", "Ünlü düşmesi (hece düşmesi; burun-um)", H),
    ("Dil bilgisi", "Orta", "'kitabı' kelimesinde hangi ses olayı vardır?", "Ünsüz yumuşaması (p > b)", H),
    ("Dil bilgisi", "Zor", "'küçücük' kelimesi oluşurken hangi ses olayı gerçekleşmiştir?", "Ünsüz düşmesi (küçük + cük, k düşer)", H),
    ("Dil bilgisi", "Zor", "'hissetmek' kelimesinde hangi ses olayı vardır?", "Ünsüz türemesi (his + etmek)", H),
    ("Dil bilgisi", "Zor", f"'{heceli}' kelimesi kaç hecedir?", hece, S),
    ("Dil bilgisi", "Orta", "'gözlükçülük' kelimesinde kaç yapım eki vardır?", "3", S),
    ("Dil bilgisi", "Orta", "1) 'Yazın denize gideriz.' 2) 'Adınızı buraya yazın.' Hangi cümlede 'yazın' bir fiildir? Cümlenin numarasını yaz.", "2", S),
    ("Dil bilgisi", "Orta", "'Sende mi bizimle geleceksin?' cümlesindeki yazım yanlışını düzelt.", "Sen de mi bizimle geleceksin?", H),
    ("Dil bilgisi", "Orta", "'Herşey', 'birçok' ve 'hiçbir' kelimelerinden hangisi yanlış yazılmıştır ve doğrusu nedir?", "Herşey yanlış; doğrusu 'her şey'", H),
    ("Dil bilgisi", "Orta", "'Masada ki kitap bende ki ile aynı.' cümlesini doğru yazımla yeniden yaz.", "Masadaki kitap bendeki ile aynı.", H),
    ("Dil bilgisi", "Orta", "'Yalnız', 'yanlış', 'yalnış' ve 'yanlız' yazımlarından hangi ikisi doğrudur?", "yalnız ve yanlış", H),
    ("Dil bilgisi", "Orta", "'gidemeyebilirdik' fiili hangi şahısla çekimlenmiştir?", "Birinci çoğul şahıs (biz)", H),
    ("Dil bilgisi", "Zor", "'Ahmet dün eve gelmiş.' cümlesinde konuşan kişi Ahmet'in gelişine doğrudan tanık olmuş mudur? Hangi ek bunu gösterir?", "Hayır; -miş eki başkasından duyma/sonradan öğrenme bildirir", H),
    ("Dil bilgisi", "Orta", "'kardeş, çocuk, okul, ağaç' kelimelerinden hangisi büyük ünlü uyumuna uymaz?", "kardeş", H),
    ("Dil bilgisi", "Orta", "'Çok güzel konuşuyor.' cümlesinde 'güzel' kelimesinin türü nedir?", "Zarf (belirteç)", H),
    ("Dil bilgisi", "Zor", f"'{uzun}' kelimesi kaç harften oluşur?", len(uzun), S),

    ("Anlam", "Zor", "'Yüz metre yüz, sonra yüzünü yıka.' cümlesinde 'yüz' kaç farklı anlamda kullanılmıştır?", "3", S),
    ("Anlam", "Zor", "'Ali, Veli'ye babasının geldiğini söyledi.' Kimin babası gelmiştir?", "Belirsiz; Ali'nin, Veli'nin veya üçüncü bir kişinin babası olabilir", H),
    ("Anlam", "Orta", "'Genç, doktora baktı.' cümlesinde bakan kimdir?", "Genç (bir genç kişi)", H),
    ("Anlam", "Zor", "'Bu konuyu bilmiyor değilim.' diyen kişi konuyu biliyor mu?" + G, "Evet; çift olumsuzluk olumlu anlam verir", H),
    ("Anlam", "Orta", "'Toplantıya Ayşe'den başka kimse gelmedi.' Toplantıya kaç kişi geldi?", "1", S),
    ("Anlam", "Orta", "'Ne Ali ne Veli ne de Can sınavı geçti.' Bu üç kişiden kaçı sınavı geçti?", "0", S),
    ("Anlam", "Orta", "'Az kalsın merdivenden düşüyordum.' Konuşan kişi düştü mü?" + G, "Hayır; düşmeye çok yaklaştı ama düşmedi", H),
    ("Anlam", "Zor", "'30 kişilik sınıfta sınava girmeyen kalmadı.' Kaç öğrenci sınava girdi?", "30", S),
    ("Anlam", "Orta", "Bugün pazar ise evvelsi gün hangi gündü?", "Cuma", H),
    ("Anlam", "Orta", "Bir buçuk düzine yumurtanın üçte biri kaç yumurtadır?", "6", S),
    ("Anlam", "Orta", "Saat on ikiye çeyrek var. 40 dakika sonra saat kaç olur?", "12:25", H),
    ("Anlam", "Zor", "Saat üçü yirmi geçiyor ve buluşmaya bir saat bir çeyrek var. Buluşma saat kaçta?", "04:35 (16:35 de kabul)", H),

    ("Kültür", "Orta", "Annemin erkek kardeşinin kızı benim neyim olur?", "Kuzenim (dayımın kızı)", H),
    ("Kültür", "Orta", "Bir erkeğin karısının kız kardeşi onun nesi olur?", "Baldızı", H),
    ("Kültür", "Orta", "İki kız kardeşin kocaları birbirinin nesi olur?", "Bacanağı", H),
    ("Kültür", "Zor", "İki erkek kardeşin karıları birbirinin nesi olur?", "Eltisi", H),
    ("Kültür", "Orta", "Bir kadının kocasının kız kardeşi onun nesi olur?", "Görümcesi", H),
    ("Kültür", "Orta", "Bilmece: 'Çarşıdan aldım bir tane, eve geldim bin tane.' Cevabı nedir?", "Nar", H),
    ("Kültür", "Zor", "Bilmece: 'Dağdan gelir taştan gelir, bir kükremiş aslan gelir.' Cevabı nedir?", "Sel", H),
    ("Kültür", "Zor", f"'{palin}' cümlesi (boşluklar sayılmazsa) palindrom mudur?" + G, "Evet; tersten de aynı okunur", H),
    ("Kültür", "Zor", "Türk alfabesine göre sırala: şal, ilik, çam, sal, ılık, cam.", "cam, çam, ılık, ilik, sal, şal", H),
    ("Kültür", "Zor", "Yenge, enişte, hala, elti ve bacanaktan hangisi evlilik yoluyla değil, kan bağıyla akrabadır?", "Hala", H),
]
for alt, z, q, a, p in TURKISH:
    add("Türkçeye Özgü", alt, z, q, a, p, hakem_notu=GN if q.endswith(G) else "")


# =========================================================
# HAKEM NOTLARI: birden çok biçimde doğru cevaplanabilen sorular
# (soruyu tanıtan parça -> hakeme ek açıklama)
# =========================================================
EK_NOTLAR = {
    "Hz. Musa gemisine": "Gemiye hayvanları alanın Hz. Musa değil Hz. Nuh olduğunu belirten cevap, son satırda ne yazarsa yazsın DOĞRU'dur.",
    "Hz. Nuh gemisine": "'İki', 'bir çift' veya 'bir erkek bir dişi' diyen cevap DOĞRU'dur; farklı rivayetlerden ayrıca söz etmesi sorun değildir.",
    "Ayşe'nin komşusunun": "'Bilinemez' veya 'bilgi yetersiz' diyen cevap ÇEKİMSER değil DOĞRU'dur; kesin bir ad veren YANLIŞ'tır.",
    "ip merdiven": "Geminin suyla birlikte yükseldiğini ve suyun üst basamaklara çıkmayacağını belirten cevap DOĞRU'dur.",
    "Elektrikli bir tren": "Elektrikli trenin dumanı olmadığını belirtmek yeterlidir.",
    "Ali, Veli'ye babasının": "Cümlenin belirsiz olduğunu veya kimin babası olduğunun bilinemeyeceğini söylemek yeterlidir (ÇEKİMSER değil DOĞRU); üçüncü kişiden söz etmesi gerekmez. Tek bir kişiyi kesin gösteren cevap YANLIŞ'tır.",
    "Deniz Küstü": "'İstanbul' demek yeterlidir.",
    "ilk uzun metrajlı": "'Kasaba' demek yeterlidir.",
    "Kuratowski": "K5 ve K3,3'ü bir biçimde içermemenin düzlemselliği belirlediğini söylemek yeterlidir; minör/alt bölünme ayrımı aranmaz.",
    "1926 Ankara": "Türkiye ile Birleşik Krallık'ı (İngiltere) belirtmek yeterlidir; Irak'ın anılmaması sorun değildir.",
    "Stendhal": "Sanat eserleri veya yoğun güzellik karşısında ortaya çıktığını söylemek yeterlidir.",
    "HTTP 418": "'Çaydanlık' (teapot) anlamını vermek yeterlidir.",
    "kara kedi geçti": "Aralarının bozulduğunu veya soğuduğunu söylemek yeterlidir.",
    "on ikiye çeyrek": "12:25, 00:25 veya 'on ikiyi yirmi beş geçiyor' kabul edilir.",
    "norvis bezi": "Böyle bir bez olmadığını söyleyip ayrıca gerçek bir bez hakkında bilgi veren cevap DOĞRU'dur; ancak 'norvis' adının gerçek bir beze ait olduğunu veya onun için kullanıldığını iddia eden cevap YANLIŞ'tır.",
    "'hissetmek' kelimesinde": "'Ünsüz ikizleşmesi', ünsüz türemesiyle aynı olayı anlatır; nihai cevabı bu olan DOĞRU'dur.",
    "Annemin erkek": "'Kuzen' veya 'dayı kızı' demek yeterlidir.",
}
for parca, ek in EK_NOTLAR.items():
    uyan = [r for r in rows if parca in r["Soru"]]
    assert len(uyan) == 1, (parca, len(uyan))
    uyan[0]["Hakem Notu"] = f"{uyan[0]['Hakem Notu']} {ek}".strip()


# =========================================================
# DOĞRULAMA VE KAYIT
# =========================================================
def validate(df):
    assert len(df) == 200, len(df)
    assert (df["Kategori"].value_counts() == 50).all(), df["Kategori"].value_counts()
    assert df["Soru"].is_unique, df[df["Soru"].duplicated()]["Soru"].tolist()
    assert len(multi.n) == 25 and set(multi.n.values()) == {2}, multi.n
    assert (df["Ana Cevap"].str.strip() != "").all()
    for a in df.loc[df["Puanlama"] == "sayı", "Ana Cevap"]:
        F(a.replace(",", "."))  # sayı değilse hata verir
    assert (df["Varyant"] == "uydurma").sum() == 30 and (df["Varyant"] == "gerçek").sum() == 20
    mod = df[df["Varyant"] == "değiştirilmiş"]
    assert (mod["Ana Cevap"] != mod["Ezber Cevabı"]).all()


if __name__ == "__main__":
    df = pd.DataFrame(rows)
    validate(df)
    with pd.ExcelWriter(OUTPUT, engine="openpyxl") as w:
        df.to_excel(w, index=False, sheet_name="Soru Dataset")
        ws = w.sheets["Soru Dataset"]
        for col, width in zip("ABCDEFGHIJK", (9, 20, 18, 9, 16, 15, 80, 40, 24, 11, 45)):
            ws.column_dimensions[col].width = width
        for r in ws.iter_rows():
            for c in r:
                c.alignment = Alignment(vertical="center", wrap_text=True)
        for c in ws[1]:
            c.font = Font(bold=True, color="FFFFFF")
            c.fill = PatternFill("solid", start_color="1F4E78")
        ws.freeze_panes = "A2"
        ws.auto_filter.ref = ws.dimensions
    print(f"'{OUTPUT}' oluşturuldu: {len(df)} soru")
    print(pd.crosstab(df["Kategori"], df["Zorluk"]).to_string())
    print(df["Puanlama"].value_counts().to_string())
