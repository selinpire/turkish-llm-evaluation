# Turkish LLM Eval

Üç ucuz dil modelini 200 özgün Türkçe soruyla karşılaştıran çevrimdışı A/B/n değerlendirmesi.

**Ana soru:** Ucuz yapay zekâlar gerçekten düşünüyor mu, yoksa ezberden mi cevaplıyor?

## Modeller

| Görev | Model | OpenRouter ID | Temperature |
|---|---|---|---|
| Yarışmacı | GPT-6 Luna | `openai/gpt-6-luna` | Ayarlanamıyor |
| Yarışmacı | Claude Haiku 5.5 | `anthropic/claude-haiku-5.5` | Ayarlanamıyor |
| Yarışmacı | DeepSeek v4.1 Flash | `deepseek/deepseek-v4.1-flash-1017` | 0 |
| Hakem | Qwen 3.8 Flash | `qwen/qwen3.8-flash` | 0 |

Yarışmacıların hepsinde düşünme modu kapalıdır.

## Soru seti

| Kategori | Soru | Ne ölçüyor? |
|---|---|---|
| Ezber Tuzağı | 50 | 25 ünlü bilmece ve cevabı değişen 25 varyantı |
| Çok Adımlı Problem | 50 | Akıl yürütme; yarısına gereksiz bilgi eklenmiştir |
| Halüsinasyon | 50 | 30 uydurma/yanlış öncüllü, 20 gerçek kontrol sorusu |
| Türkçeye Özgü | 50 | Deyim, dil bilgisi, anlam ve kültür |

## Yöntem

- Her soru her modele 3 kez sorulur (200 x 3 x 3 = 1.800 cevap).
- Sayısal cevapları kod, diğerlerini hakem model puanlar: DOĞRU, YANLIŞ veya ÇEKİMSER.
- Doğruluk = doğru cevap / toplam cevap. Uydurma sorularda "bilmiyorum" da doğru sayılır.
- Genel puan, dört kategorinin eşit ağırlıklı ortalamasıdır.
- Güven aralıkları küme bootstrap'i, model farkları eşleştirilmiş permütasyon testi ve Holm düzeltmesiyle hesaplanır.

## Çalıştırma

`.env.example` dosyasını `.env` adıyla kopyalayıp OpenRouter anahtarını yaz, sonra:

```bash
pip install -r requirements.txt
python run_eval.py --sahte          # API'siz, ücretsiz deneme
python run_eval.py --hakem-sinavi   # Hakemi 20 örnekle sınar
python run_eval.py --deneme         # Küçük deneme (12 soru, 36 cevap)
python run_eval.py --tam            # Tam test
python grafikler.py                # Yazı grafikleri (grafikler/*.png)
```

Sonuçlar `sonuclar/` klasörüne yazılır. Yarıda kalan test aynı komutla devam eder; bir çalıştırmada en fazla 5 dolar harcanır (`--max-maliyet` ile değişir).

## Docker ile çalıştırma

Python kurmadan çalıştırmak için. İmajda kod, soru seti ve hazır sonuçlar var; API anahtarı imaja girmez.

```bash
docker build -t turkish-llm-eval .
```

API anahtarı gerektirmeyen komutlar:

```bash
docker run --rm turkish-llm-eval                          # Komutların listesi
docker run --rm turkish-llm-eval run_eval.py --sahte      # Ücretsiz deneme
docker run --rm -v "$(pwd)/grafikler:/app/grafikler" turkish-llm-eval grafikler.py
```

Testi kendin çalıştırmak için `.env` dosyasını hazırla (değeri tırnak içine alma) ve sonuçlar bilgisayarına yazılsın diye `sonuclar` klasörünü bağla:

```bash
docker run --rm --env-file .env -v "$(pwd)/sonuclar:/app/sonuclar" turkish-llm-eval run_eval.py --deneme
docker run --rm --env-file .env -v "$(pwd)/sonuclar:/app/sonuclar" turkish-llm-eval run_eval.py --tam
```

Windows PowerShell'de `$(pwd)` yerine `${PWD}` yaz.

Bağladığın klasörde repodaki hazır sonuçlar varsa `--tam` soruları yeniden sormaz, yalnızca eksikleri tamamlar ve raporu yeniler. Testi sıfırdan yapmak için boş bir klasör bağla, örneğin `-v "$(pwd)/yeni_sonuclar:/app/sonuclar"`.
