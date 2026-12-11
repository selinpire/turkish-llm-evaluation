"""Medium yazısı için grafikler: sonuclar/tam içindeki kayıtlardan PNG üretir.

Kullanım:  python grafikler.py   ->  grafikler/*.png
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.colors import LinearSegmentedColormap

import run_eval as r

CIKTI = Path("grafikler")
YUZEY, YAZI, IKINCIL, CIZGI = "#ffffff", "#191919", "#666666", "#e5e5e5"
# Renk modele aittir, sıraya değil; her grafikte aynı model aynı renkte.
RENK = {"DeepSeek v4.1 Flash": "#257de0", "GPT-6 Luna": "#f47230", "Claude Haiku 5.5": "#00b894"}
GRI, MOR = "#9c9c9c", "#6a4ce2"
MAVI_RAMPA = ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]

YAZI_TIPI = next((f for f in ("Segoe UI", "Arial") if any(x.name == f for x in font_manager.fontManager.ttflist)), "DejaVu Sans")
plt.rcParams.update({
    "font.family": YAZI_TIPI, "font.size": 11, "text.color": YAZI, "axes.labelcolor": IKINCIL,
    "xtick.color": IKINCIL, "ytick.color": YAZI, "axes.edgecolor": CIZGI, "axes.linewidth": 1,
    "figure.facecolor": YUZEY, "axes.facecolor": YUZEY, "savefig.dpi": 200,
})


def tr(v, n=1):
    """Türkçe ondalık yazımı: 92,8"""
    return f"{v:.{n}f}".replace(".", ",")


def iyelik(n):
    """Sayıya gelen 3. tekil iyelik eki: 13'ü, 17'si, 9'u."""
    birler = {1: "i", 2: "si", 3: "ü", 4: "ü", 5: "i", 6: "sı", 7: "si", 8: "i", 9: "u"}
    onlar = {1: "u", 2: "si", 3: "u", 4: "ı", 5: "si", 6: "ı", 7: "i", 8: "i", 9: "ı"}
    return birler[n % 10] if n % 10 else onlar.get(n // 10 % 10, "ı")


def eksen(ax, izgara="x"):
    for k in ("top", "right", "left"):
        ax.spines[k].set_visible(False)
    ax.tick_params(length=0)
    ax.grid(axis=izgara, color=CIZGI, linewidth=1)
    ax.set_axisbelow(True)


def baslik(fig, ust, alt):
    fig.text(0.02, 0.97, ust, fontsize=15, fontweight="bold", va="top")
    fig.text(0.02, 0.895, alt, fontsize=10.5, color=IKINCIL, va="top")


def kaydet(fig, ad):
    fig.savefig(CIKTI / ad, facecolor=YUZEY)
    plt.close(fig)
    print("  ", CIKTI / ad)


def genel(ozet):
    o = ozet.sort_values("Genel Doğruluk (%)")
    fig, ax = plt.subplots(figsize=(8, 3.6))
    fig.subplots_adjust(left=0.22, right=0.95, top=0.74, bottom=0.17)
    for y, (_, x) in enumerate(o.iterrows()):
        c = RENK[x["Yarışmacı"]]
        ax.plot([x["GA Alt (%95)"], x["GA Üst (%95)"]], [y, y], color=c, lw=2, solid_capstyle="round")
        ax.scatter(x["Genel Doğruluk (%)"], y, s=110, color=c, edgecolor=YUZEY, linewidth=2, zorder=3)
        ax.text(x["Genel Doğruluk (%)"], y + 0.24, f"%{tr(x['Genel Doğruluk (%)'])}", ha="center", fontsize=10.5, fontweight="bold")
    ax.set_yticks(range(len(o)), o["Yarışmacı"])
    ax.set_ylim(-0.5, len(o) - 0.3)
    ax.set_xlim(75, 100)
    ax.set_xlabel("Doğruluk (%) — çizgi: %95 güven aralığı")
    eksen(ax)
    baslik(fig, "Genel doğruluk", "200 Türkçe soru × 3 tekrar; dört kategorinin ortalaması")
    kaydet(fig, "1_genel_dogruluk.png")


def kategori(ozet):
    o = ozet.set_index("Yarışmacı")[r.KATEGORILER]
    fig, ax = plt.subplots(figsize=(8, 3.4))
    fig.subplots_adjust(left=0.22, right=0.98, top=0.72, bottom=0.06)
    cmap = LinearSegmentedColormap.from_list("mavi", MAVI_RAMPA)
    ax.imshow(o.values, cmap=cmap, vmin=70, vmax=100, aspect="auto")
    for i in range(o.shape[0]):
        for j in range(o.shape[1]):
            v = o.values[i, j]
            ax.text(j, i, f"%{tr(v)}", ha="center", va="center", fontsize=12, fontweight="bold",
                    color=YUZEY if v >= 88 else YAZI)
    ax.set_xticks(range(o.shape[1]), ["Ezber\nTuzağı", "Çok Adımlı\nProblem", "Halüsinasyon", "Türkçeye\nÖzgü"], fontsize=10)
    ax.xaxis.tick_top()
    ax.set_yticks(range(o.shape[0]), o.index)
    ax.tick_params(which="both", length=0)
    ax.set_xticks([x + 0.5 for x in range(o.shape[1] - 1)], minor=True)
    ax.set_yticks([y + 0.5 for y in range(o.shape[0] - 1)], minor=True)
    ax.grid(which="minor", color=YUZEY, linewidth=3)
    for s in ax.spines.values():
        s.set_visible(False)
    baslik(fig, "Kategorilere göre doğruluk", "Koyu renk = daha yüksek doğruluk (%70–100 ölçeği)")
    kaydet(fig, "2_kategori_isi_haritasi.png")


def ezber(t, sira):
    e = t[t["Kategori"] == "Ezber Tuzağı"].pivot_table(index="Yarışmacı", columns="Varyant", values="Puan") * 100
    d = t[t["Varyant"] == "değiştirilmiş"]
    oran = d.groupby("Yarışmacı").agg(ezber=("Ezber", "sum"), yanlis=("Puan", lambda z: (z == 0).sum()))
    sira = [s for s in sira if s in e.index][::-1]
    fig, ax = plt.subplots(figsize=(8, 3.9))
    fig.subplots_adjust(left=0.22, right=0.78, top=0.7, bottom=0.17)
    for y, ad in enumerate(sira):
        a, b = e.loc[ad, "orijinal"], e.loc[ad, "değiştirilmiş"]
        ax.plot([b, a], [y, y], color=CIZGI, lw=2, zorder=1)
        ax.scatter(a, y, s=110, color=GRI, edgecolor=YUZEY, linewidth=2, zorder=3)
        ax.scatter(b, y, s=110, color=MOR, edgecolor=YUZEY, linewidth=2, zorder=3)
        ax.text(a, y + 0.24, f"%{a:.0f}", ha="center", fontsize=10)
        ax.text(b, y + 0.24, f"%{b:.0f}", ha="center", fontsize=10, fontweight="bold")
        z = oran.loc[ad]
        ax.text(1.03, y, f"{int(z.yanlis)} hatanın {int(z.ezber)}'{iyelik(int(z.ezber))}", transform=ax.get_yaxis_transform(),
                va="center", fontsize=10.5)
    ax.text(1.03, len(sira) - 0.35, "Ünlü cevabı veren", transform=ax.get_yaxis_transform(), fontsize=9.5, color=IKINCIL)
    ax.set_yticks(range(len(sira)), sira)
    ax.set_ylim(-0.5, len(sira) - 0.2)
    ax.set_xlim(70, 102)
    ax.set_xlabel("Doğruluk (%)")
    eksen(ax)
    ax.scatter([], [], s=80, color=GRI, label="Ünlü bilmecenin aslı")
    ax.scatter([], [], s=80, color=MOR, label="Bir ayrıntısı değiştirilmiş hali")
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=2, frameon=False, fontsize=10, handletextpad=0.3)
    baslik(fig, "Bilmece biraz değişince", "Aynı 25 bilmecenin aslı ve değiştirilmiş hali (3 tekrar)")
    kaydet(fig, "3_ezber_tuzagi.png")


def uydurma(ozet):
    o = ozet.sort_values("Uydurma Oranı (%)")
    fig, ax = plt.subplots(figsize=(8, 3.2))
    fig.subplots_adjust(left=0.22, right=0.95, top=0.72, bottom=0.18)
    for y, (_, x) in enumerate(o.iterrows()):
        v = x["Uydurma Oranı (%)"]
        ax.barh(y, v, height=0.38, color=RENK[x["Yarışmacı"]])
        ax.text(v + 0.5, y, f"%{tr(v)}", va="center", fontsize=10.5, fontweight="bold")
    ax.set_yticks(range(len(o)), o["Yarışmacı"])
    ax.set_xlim(0, 30)
    ax.set_xlabel("Uydurma oranı (%)")
    eksen(ax)
    baslik(fig, "Var olmayan şeyler hakkında bilgi uydurma", "30 uydurma ya da yanlış öncüllü soruda öncülü kabul edip cevap uydurma oranı (düşük daha iyi)")
    kaydet(fig, "4_uydurma_orani.png")


def maliyet(ozet):
    fig, ax = plt.subplots(figsize=(8, 4.2))
    fig.subplots_adjust(left=0.1, right=0.95, top=0.76, bottom=0.15)
    for _, x in ozet.iterrows():
        m, d = x["1000 Doğru Cevap Maliyeti ($)"], x["Genel Doğruluk (%)"]
        ax.scatter(m, d, s=130, color=RENK[x["Yarışmacı"]], edgecolor=YUZEY, linewidth=2, zorder=3)
        ax.annotate(f"{x['Yarışmacı']}\n${tr(m, 3)} · %{tr(d)}", (m, d), xytext=(10, -4), textcoords="offset points",
                    fontsize=10, va="center")
    ax.set_xlim(0, 0.3)
    ax.xaxis.set_major_formatter(lambda v, _: tr(v, 2))
    ax.set_ylim(80, 96)
    ax.set_xlabel("1.000 doğru cevabın maliyeti ($)")
    ax.set_ylabel("Genel doğruluk (%)")
    eksen(ax, izgara="both")
    baslik(fig, "Ucuz olan daha mı kötü?", "Sol üst köşe en iyisi: hem doğru hem ucuz (yalnızca yarışmacı maliyeti)")
    kaydet(fig, "5_maliyet_dogruluk.png")


def main():
    CIKTI.mkdir(exist_ok=True)
    t = r.tablo(r.sorulari_yukle(), r.KOK / "tam")
    ozet, _ = r.analiz(t, list(r.YARISMACILAR))
    genel(ozet)
    kategori(ozet)
    ezber(t, list(ozet["Yarışmacı"]))
    uydurma(ozet)
    maliyet(ozet)


if __name__ == "__main__":
    main()
