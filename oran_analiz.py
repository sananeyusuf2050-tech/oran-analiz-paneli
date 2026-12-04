import streamlit as st

st.set_page_config(
    page_title="Oran Olasılık & Güvenilir Bahis Motoru",
    page_icon="⚖️",
    layout="centered",
)

if "aday_maclar" not in st.session_state:
    st.session_state.aday_maclar = []
if "secili_mac_id" not in st.session_state:
    st.session_state.secili_mac_id = None
if "onaylanan_mac_id" not in st.session_state:
    st.session_state.onaylanan_mac_id = None
if "arama_mesaji" not in st.session_state:
    st.session_state.arama_mesaji = None
if "oran_cek_mesaji" not in st.session_state:
    st.session_state.oran_cek_mesaji = None
if "oran_form_degerleri" not in st.session_state:
    st.session_state.oran_form_degerleri = {
        "ms1": 0.0, "ms0": 0.0, "ms2": 0.0,
        "iy1": 0.0, "iy2": 0.0, "cs1x": 0.0,
        "ev15": 0.0, "dep15": 0.0, "iy05": 0.0,
        "iy15": 0.0, "ust25": 0.0, "ust35": 0.0,
        "kg_var": 0.0, "kg_yok": 0.0, "h1": 0.0, "h2": 0.0,
    }


def takim_aday_maclarini_ara(takim_adi_sorgu, limit=5):
    q = (takim_adi_sorgu or "").strip()
    if len(q) < 2:
        return "warning", "⚠️ Lütfen en az 2 harfli bir takım adı girin.", []
    return (
        "info",
        f"ℹ️ '{q}' için maç arama hazır; oran kaynağı bağlandığında listelenecek.",
        [],
    )


def oranlari_otomatik_cek(mac_bilgi):
    return (
        "info",
        f"ℹ️ {mac_bilgi['ev_adi']} vs {mac_bilgi['dep_adi']} için otomatik oran çekme henüz bağlı değil.",
        {},
    )


def hedef_bahis_yuzdeleri_hesapla(oranlar):
    ms1 = oranlar.get("ms1")
    ms2 = oranlar.get("ms2")
    ev15 = oranlar.get("ev15")
    dep15 = oranlar.get("dep15")
    ust25 = oranlar.get("ust25")
    ust35 = oranlar.get("ust35")
    iy05 = oranlar.get("iy05")
    iy15 = oranlar.get("iy15")
    iy1 = oranlar.get("iy1")
    iy2 = oranlar.get("iy2")
    kg_var = oranlar.get("kg_var")
    kg_yok = oranlar.get("kg_yok")
    h1 = oranlar.get("h1")
    h2 = oranlar.get("h2")
    cs1x = oranlar.get("cs1x")

    def baz_yuzde(oran, varsayilan=40.0):
        if oran and oran > 1.0:
            return min(92.0, round(100.0 / oran, 1))
        return varsayilan

    sonuclar = []

    if ev15 or (ms1 and ust25):
        p = baz_yuzde(ev15, 45.0)
        detay = []
        if ev15 and 1.25 <= ev15 <= 1.65:
            p += 6
            detay.append(f"Ev 1.5 Üst ({ev15}) ideal aralıkta")
        if ms1 and 1.30 <= ms1 <= 1.60:
            p += 6
            detay.append(f"MS 1 ({ms1}) güçlü favori")
        if ust25 and 1.45 <= ust25 <= 1.75:
            p += 5
            detay.append(f"2.5 Üst ({ust25}) gol beklentisini onaylıyor")
        if kg_var and 1.50 <= kg_var <= 1.80:
            p += 4
            detay.append(f"KG Var ({kg_var}) ev sahibini 2 gole zorluyor")
        if h1 and 1.80 <= h1 <= 2.20:
            p += 4
            detay.append(f"H1 ({h1}) en az 2 farkı destekliyor")
        sonuclar.append({
            "ad": "Ev Sahibi 1.5 Üst",
            "oran": ev15 if ev15 else "-",
            "yuzde": min(95, round(p)),
            "yorum": ", ".join(detay) if detay else "Temel oran verisi üzerinden hesaplandı",
        })

    if dep15 or (ms2 and ust25):
        p = baz_yuzde(dep15, 42.0)
        detay = []
        if dep15 and 1.45 <= dep15 <= 1.80:
            p += 6
            detay.append(f"Dep 1.5 Üst ({dep15}) ideal aralıkta")
        if ms2 and 1.45 <= ms2 <= 1.85:
            p += 6
            detay.append(f"MS 2 ({ms2}) net deplasman favorisi")
        if iy2 and 1.85 <= iy2 <= 2.30:
            p += 5
            detay.append(f"İY 2 ({iy2}) deplasmanın erken baskısını doğruluyor")
        if ust25 and 1.50 <= ust25 <= 1.75:
            p += 5
            detay.append(f"2.5 Üst ({ust25}) maçta gol sinyali veriyor")
        if kg_var and 1.50 <= kg_var <= 1.75:
            p += 5
            detay.append(f"KG Var ({kg_var}) deplasmana en az 2 gol şartı koyuyor")
        sonuclar.append({
            "ad": "Deplasman 1.5 Üst",
            "oran": dep15 if dep15 else "-",
            "yuzde": min(95, round(p)),
            "yorum": ", ".join(detay) if detay else "Temel oran verisi üzerinden hesaplandı",
        })

    if ust25 or (kg_var and iy05):
        p = baz_yuzde(ust25, 48.0)
        detay = []
        if ust25 and 1.45 <= ust25 <= 1.70:
            p += 6
            detay.append(f"2.5 Üst ({ust25}) güçlü gol aralığında")
        if kg_var and 1.45 <= kg_var <= 1.65:
            p += 7
            detay.append(f"KG Var ({kg_var}) iki takımın da skor üreteceğini gösteriyor")
        if iy05 and 1.18 <= iy05 <= 1.28:
            p += 5
            detay.append(f"İY 0.5 Üst ({iy05}) erken gol ve tempo sinyali veriyor")
        sonuclar.append({
            "ad": "MS 2.5 Üst",
            "oran": ust25 if ust25 else "-",
            "yuzde": min(95, round(p)),
            "yorum": ", ".join(detay) if detay else "Temel oran verisi üzerinden hesaplandı",
        })

    if ust35 or (ust25 and ust25 <= 1.50):
        p = baz_yuzde(ust35, 32.0)
        detay = []
        if ust25 and 1.30 <= ust25 <= 1.48:
            p += 9
            detay.append(f"2.5 Üst ({ust25}) çok düşük açılarak 4. gol kapısını aralıyor")
        if iy15 and 1.90 <= iy15 <= 2.30:
            p += 8
            detay.append(f"İY 1.5 Üst ({iy15}) ilk yarıdan patlama sinyali veriyor")
        if kg_var and kg_var <= 1.50:
            p += 5
            detay.append(f"KG Var ({kg_var}) çift taraflı yüksek skoru destekliyor")
        sonuclar.append({
            "ad": "MS 3.5 Üst",
            "oran": ust35 if ust35 else "-",
            "yuzde": min(95, round(p)),
            "yorum": ", ".join(detay) if detay else "Yüksek gol barajı için yan oranlar sınırda",
        })

    if ms1:
        p = baz_yuzde(ms1)
        detay = []
        if 1.30 <= ms1 <= 1.65:
            p += 5
            detay.append(f"MS 1 ({ms1}) iç saha favori bandında")
        if iy1 and 1.75 <= iy1 <= 2.15:
            p += 5
            detay.append(f"İY 1 ({iy1}) erken baskıyı doğruluyor")
        if ev15 and 1.35 <= ev15 <= 1.60:
            p += 5
            detay.append(f"Ev 1.5 Üst ({ev15}) tek gole kalmama güvencesi veriyor")
        if cs1x and 1.05 <= cs1x <= 1.15:
            p += 4
            detay.append(f"ÇŞ 1-X ({cs1x}) deplasman sürprizini dışlıyor")
        sonuclar.append({
            "ad": "Maç Sonucu 1 (MS 1)",
            "oran": ms1,
            "yuzde": min(95, round(p)),
            "yorum": ", ".join(detay) if detay else "Doğrudan MS 1 oran karşılığı",
        })

    if ms2:
        p = baz_yuzde(ms2)
        detay = []
        if 1.40 <= ms2 <= 1.80:
            p += 5
            detay.append(f"MS 2 ({ms2}) deplasman kalite farkını yansıtıyor")
        if iy2 and 1.85 <= iy2 <= 2.30:
            p += 5
            detay.append(f"İY 2 ({iy2}) ilk yarıdan üstünlük sinyali veriyor")
        if dep15 and 1.45 <= dep15 <= 1.75:
            p += 6
            detay.append(f"Dep 1.5 Üst ({dep15}) en az 2 golle galibiyeti destekliyor")
        if h2 and 2.10 <= h2 <= 2.60:
            p += 5
            detay.append(f"H2 ({h2}) deplasmanın 2 farklı galibiyetine açık kapı bırakıyor")
        if kg_yok and 1.75 <= kg_yok <= 2.10:
            p += 4
            detay.append(f"KG Yok ({kg_yok}) ev sahibinin skor üretememe ihtimalini güçlendiriyor")
        sonuclar.append({
            "ad": "Maç Sonucu 2 (MS 2)",
            "oran": ms2,
            "yuzde": min(95, round(p)),
            "yorum": ", ".join(detay) if detay else "Doğrudan MS 2 oran karşılığı",
        })

    return sorted(sonuclar, key=lambda x: x["yuzde"], reverse=True)
def oranlari_analiz_et_ve_oner(oranlar):
    ms1 = oranlar.get("ms1")
    ms0 = oranlar.get("ms0")
    ms2 = oranlar.get("ms2")
    ust25 = oranlar.get("ust25")
    ust35 = oranlar.get("ust35")
    kg_var = oranlar.get("kg_var")
    kg_yok = oranlar.get("kg_yok")
    ev15 = oranlar.get("ev15")
    dep15 = oranlar.get("dep15")
    iy05 = oranlar.get("iy05")
    iy15 = oranlar.get("iy15")
    iy1 = oranlar.get("iy1")
    iy2 = oranlar.get("iy2")
    h1 = oranlar.get("h1")
    h2 = oranlar.get("h2")
    cs1x = oranlar.get("cs1x")

    def direkt_yuzde(oran):
        if not oran or oran <= 1.0:
            return None
        return round(100.0 / oran, 1)

    etiket_map = [
        ("ms1", "MS 1 (Ev Kazanır)", ms1),
        ("ms0", "MS 0 (Beraberlik)", ms0),
        ("ms2", "MS 2 (Dep Kazanır)", ms2),
        ("iy1", "İY 1 (İlk Yarı Ev)", iy1),
        ("iy2", "İY 2 (İlk Yarı Dep)", iy2),
        ("cs1x", "Çifte Şans 1-X", cs1x),
        ("ev15", "Ev Sahibi 1.5 Üst", ev15),
        ("dep15", "Deplasman 1.5 Üst", dep15),
        ("iy05", "İY 0.5 Üst", iy05),
        ("iy15", "İY 1.5 Üst", iy15),
        ("ust25", "MS 2.5 Üst", ust25),
        ("ust35", "MS 3.5 Üst", ust35),
        ("kg_var", "Karşılıklı Gol Var", kg_var),
        ("kg_yok", "Karşılıklı Gol Yok", kg_yok),
        ("h1", "Handikap 1 (Ev -1)", h1),
        ("h2", "Handikap 2 (Dep -1)", h2),
    ]

    aktif_secenekler = []
    for kod, ad, oran in etiket_map:
        if oran and oran > 1.0:
            yuzde = direkt_yuzde(oran)
            aktif_secenekler.append({
                "kod": kod,
                "ad": ad,
                "oran": oran,
                "yuzde": yuzde,
                "guven_puani": yuzde,
                "gerekce": "",
            })

    if not aktif_secenekler:
        return "<div style='color:#64748b; font-size:13px;'>Analiz için en az bir oran girmelisiniz.</div>"

    for item in aktif_secenekler:
        kod = item["kod"]
        yuzde = item["yuzde"]
        puan = yuzde
        nedenler = [f"Kurum bu sonuca doğrudan <b>%{yuzde}</b> ihtimal veriyor"]

        if kod == "ev15":
            if ms1 and ms1 <= 1.60:
                puan += 5
                nedenler.append(f"MS 1 ({ms1}) favori olduğu için baskı yüksek")
            if ust25 and ust25 <= 1.75:
                puan += 4
                nedenler.append(f"2.5 Üst ({ust25}) gol beklentisini teyit ediyor")
            if h1 and h1 <= 2.20:
                puan += 4
                nedenler.append(f"Handikap 1 ({h1}) en az 2 farkı destekliyor")
            if kg_var and kg_var <= 1.80 and ms1 and ms1 <= 1.60:
                puan += 3
                nedenler.append("KG Var uyumu nedeniyle ev sahibine en az 2 gol şart")

        elif kod == "dep15":
            if ms2 and ms2 <= 1.85:
                puan += 5
                nedenler.append(f"MS 2 ({ms2}) deplasman favori konumunu destekliyor")
            if iy2 and iy2 <= 2.30:
                puan += 4
                nedenler.append(f"İY 2 ({iy2}) deplasmanın erken baskısını doğruluyor")
            if ust25 and ust25 <= 1.75:
                puan += 4
                nedenler.append(f"2.5 Üst ({ust25}) gol potansiyelini onaylıyor")
            if kg_var and kg_var <= 1.75:
                puan += 4
                nedenler.append(f"KG Var ({kg_var}) deplasmana 2 gol şartı koyuyor")

        elif kod == "ust25":
            if kg_var and kg_var <= 1.65:
                puan += 5
                nedenler.append(f"KG Var ({kg_var}) güçlü; tek golle 2.5 Üst açılabilir")
            if ev15 and ev15 <= 1.55:
                puan += 4
                nedenler.append(f"Ev 1.5 Üst ({ev15}) tek başına 2 golü sırtlayabilir")
            if iy05 and iy05 <= 1.28:
                puan += 3
                nedenler.append(f"İY 0.5 Üst ({iy05}) erken gol ve tempo sinyali")

        elif kod == "ust35":
            if ust25 and ust25 <= 1.48:
                puan += 6
                nedenler.append(f"2.5 Üst ({ust25}) çok düşük; 4. gol ihtimali yüksek")
            if iy15 and iy15 <= 2.30:
                puan += 5
                nedenler.append(f"İY 1.5 Üst ({iy15}) ilk yarıdan gollü maç sinyali")

        elif kod == "ms1":
            if iy1 and iy1 <= 2.15:
                puan += 4
                nedenler.append(f"İY 1 ({iy1}) ev sahibinin erken baskısını gösteriyor")
            if ev15 and ev15 <= 1.60:
                puan += 4
                nedenler.append(f"Ev 1.5 Üst ({ev15}) skoru garantileme olasılığı")
            if cs1x and cs1x <= 1.15:
                puan += 3
                nedenler.append(f"ÇŞ 1-X ({cs1x}) deplasmana şans tanımıyor")

        elif kod == "ms2":
            if iy2 and iy2 <= 2.30:
                puan += 4
                nedenler.append(f"İY 2 ({iy2}) ilk yarıdan deplasman üstünlüğü sinyali")
            if dep15 and dep15 <= 1.75:
                puan += 5
                nedenler.append(f"Dep 1.5 Üst ({dep15}) hata payını azaltıyor")
            if h2 and h2 <= 2.60:
                puan += 4
                nedenler.append(f"Handikap 2 ({h2}) rahat deplasman galibiyeti sinyali")
            if kg_yok and kg_yok <= 2.10:
                puan += 4
                nedenler.append(f"KG Yok ({kg_yok}) ev sahibinin gol bulamayacağını destekliyor")

        item["guven_puani"] = puan
        item["gerekce"] = ". ".join(nedenler) + "."
    sirali_ihtimal = sorted(aktif_secenekler, key=lambda x: x["yuzde"], reverse=True)
    satirlar_html = ""
    for s in sirali_ihtimal:
        renk = "#22c55e" if s["yuzde"] >= 70 else ("#38bdf8" if s["yuzde"] >= 55 else "#f59e0b")
        satirlar_html += (
            '<div style="display:flex; justify-content:space-between; align-items:center; padding:6px 8px; border-bottom:1px solid #1e293b; font-size:13px;">'
            f'<span><b>{s["ad"]}</b> <span style="color:#94a3b8;">(Oran: {s["oran"]})</span></span>'
            f'<span style="font-weight:800; color:{renk};">%{s["yuzde"]} İhtimal</span>'
            "</div>"
        )

    en_guvenilirler = sorted(aktif_secenekler, key=lambda x: x["guven_puani"], reverse=True)[:3]
    oneriler_html = ""
    for idx, oneri in enumerate(en_guvenilirler, 1):
        rozet = "🥇 1. Tercih" if idx == 1 else ("🥈 2. Tercih" if idx == 2 else "🥉 3. Alternatif")
        oneriler_html += (
            '<div style="background:#1e293b; border-left:4px solid #22c55e; border-radius:8px; padding:10px; margin-bottom:8px;">'
            '<div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:4px;">'
            f'<span style="font-size:13px; font-weight:800; color:#4ade80;">{rozet}: {oneri["ad"]}</span>'
            f'<span style="background:#0f172a; color:#ffffff; font-size:12px; font-weight:700; padding:2px 8px; border-radius:6px;">Oran: {oneri["oran"]} • %{oneri["yuzde"]}</span>'
            "</div>"
            f'<div style="font-size:12.5px; color:#cbd5e1; line-height:1.45;">{oneri["gerekce"]}</div>'
            "</div>"
        )

    hedef_sonuclar = hedef_bahis_yuzdeleri_hesapla(oranlar)
    hedef_html = ""
    for h in hedef_sonuclar:
        yuzde = h["yuzde"]
        bar_renk = "#22c55e" if yuzde >= 70 else ("#38bdf8" if yuzde >= 55 else "#f59e0b")
        hedef_html += (
            '<div style="background:#0b1120; border:1px solid #1e293b; border-radius:8px; padding:9px 10px; margin-bottom:7px;">'
            '<div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:4px;">'
            f'<span style="font-size:13px; font-weight:700; color:#f1f5f9;">{h["ad"]} <span style="color:#64748b; font-weight:400;">(Oran: {h["oran"]})</span></span>'
            f'<span style="font-size:13px; font-weight:800; color:{bar_renk};">%{yuzde} Gelme İhtimali</span>'
            "</div>"
            '<div style="width:100%; background:#1e293b; height:6px; border-radius:4px; overflow:hidden; margin-bottom:5px;">'
            f'<div style="width:{yuzde}%; background:{bar_renk}; height:100%;"></div>'
            "</div>"
            f'<div style="font-size:11.5px; color:#94a3b8;">{h["yorum"]}</div>'
            "</div>"
        )

    ozet_not = "Oranlar birbirini matematiksel olarak destekliyor; en yüksek olasılıklı seçenekler yukarıda sıralandı."
    if ms1 and ms1 <= 1.45 and kg_var and kg_var <= 1.55 and ust25 and ust25 <= 1.55:
        ozet_not = (
            "🎯 <b>Maçın Gerçek Karakteri:</b> Ev sahibi ağır favori olsa da kurum karşılıklı golü (KG Var) ciddi fiyatlamış. "
            "Klasik bir <b>2-1 / 3-1</b> senaryosu; <b>gol odaklı tercihler</b> (Ev 1.5 Üst / 2.5 Üst) çok daha korunaklıdır."
        )
    elif ms1 and ms1 <= 1.50 and kg_yok and kg_yok <= 1.65 and ev15 and ev15 <= 1.55:
        ozet_not = (
            "🎯 <b>Maçın Gerçek Karakteri:</b> Kurum ev sahibinin gol yemeden <b>2-0 veya 3-0</b> kazanmasını bekliyor."
        )
    elif ust25 and ust25 >= 2.05 and iy05 and iy05 >= 1.40:
        ozet_not = "🎯 <b>Maçın Gerçek Karakteri:</b> Oranlar kilitli, düşük tempolu ve kısır bir mücadeleye işaret ediyor."

    return (
        '<div style="background:#0f172a; color:#f8fafc; border-radius:12px; padding:14px; margin-top:12px; border:1px solid #334155;">'
        '<div style="font-size:12px; color:#38bdf8; font-weight:800; text-transform:uppercase; margin-bottom:6px;">📊 Kurumun Biçtiği İhtimaller (100 / Oran)</div>'
        f'<div style="background:#0b1120; border-radius:8px; padding:4px; margin-bottom:14px;">{satirlar_html}</div>'
        '<div style="font-size:12px; color:#4ade80; font-weight:800; text-transform:uppercase; margin-bottom:8px;">🛡️ En Güvenilir Bahis Önerileri & Gerçek Yorum</div>'
        f"{oneriler_html}"
        '<div style="font-size:12px; color:#f59e0b; font-weight:800; text-transform:uppercase; margin:14px 0 8px 0;">📈 Hedef Bahis Türleri Gerçekleşme Yüzdesi (Oran Uyumu)</div>'
        f"{hedef_html}"
        f'<div style="background:#172554; border:1px solid #1d4ed8; color:#dbeafe; border-radius:8px; padding:10px; margin-top:10px; font-size:12.5px; line-height:1.45;">{ozet_not}</div>'
        "</div>"
    )
st.markdown("<h3 style='text-align:center;'>⚖️ Oran Olasılık & Güvenilir Bahis Motoru</h3>", unsafe_allow_html=True)
st.caption("Takımı ara, maçı seç ve oranları analiz et; sistem % ihtimalleri ve en güvenilir tercihleri çıkarsın.")

with st.form("arama_formu"):
    takim_input = st.text_input("Takım Adı Girin", placeholder="Örn: Galatasaray, Beşiktaş, Jong AZ...")
    ara_buton = st.form_submit_button("🔍 Maçı Bul", use_container_width=True, type="primary")

if ara_buton:
    st.session_state.onaylanan_mac_id = None
    st.session_state.aday_maclar = []
    st.session_state.secili_mac_id = None
    st.session_state.arama_mesaji = None
    st.session_state.oran_cek_mesaji = None

    if not takim_input or len(takim_input.strip()) < 2:
        st.session_state.arama_mesaji = ("warning", "⚠️ Lütfen en az 2 harfli bir takım adı girin.")
    else:
        with st.spinner("Takım maçları taranıyor..."):
            durum, mesaj, adaylar = takim_aday_maclarini_ara(takim_input, limit=5)
            if durum != "ok":
                st.session_state.arama_mesaji = (durum, mesaj)
            else:
                st.session_state.aday_maclar = adaylar
                st.session_state.secili_mac_id = adaylar[0]["id"]

if st.session_state.arama_mesaji:
    m_durum, m_icerik = st.session_state.arama_mesaji
    if m_durum == "error":
        st.error(m_icerik)
    elif m_durum == "warning":
        st.warning(m_icerik)
    else:
        st.info(m_icerik)

secilen_mac_bilgi = None
if st.session_state.aday_maclar:
    adaylar = st.session_state.aday_maclar
    st.markdown("#### 🎯 Analiz etmek istediğiniz maçı seçin:")

    if len(adaylar) > 1:
        secenek_map = {
            f"{m['ev_adi']} vs {m['dep_adi']} ({m['lig_adi']} • {m['mac_zamani']})": m["id"]
            for m in adaylar
        }
        secili_etiket = st.radio("Bulunan maçlar:", list(secenek_map.keys()), index=0)
        aktif_mac_id = secenek_map[secili_etiket]
        secilen_mac = next(m for m in adaylar if m["id"] == aktif_mac_id)
    else:
        secilen_mac = adaylar[0]

    if st.session_state.secili_mac_id != secilen_mac["id"]:
        st.session_state.secili_mac_id = secilen_mac["id"]
        st.session_state.onaylanan_mac_id = None
        st.session_state.oran_cek_mesaji = None

    st.markdown(
        f"""
        <div style="background:#0f172a; color:#ffffff; border-radius:12px; padding:14px; margin:8px 0 12px 0;">
            <div style="font-size:12px; color:#94a3b8; margin-bottom:4px;">🏆 {secilen_mac['lig_adi']} • 🕒 {secilen_mac['mac_zamani']}</div>
            <div style="font-size:17px; font-weight:800;">🏠 {secilen_mac['ev_adi']} <span style="color:#38bdf8;">vs</span> ✈️ {secilen_mac['dep_adi']}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if st.button("✅ Bu Maçı Onayla ve Oranları Çek", use_container_width=True, type="primary"):
        st.session_state.onaylanan_mac_id = secilen_mac["id"]
        with st.spinner("Maç oranları çekiliyor..."):
            c_durum, c_mesaj, cekilen_oranlar = oranlari_otomatik_cek(secilen_mac)
            st.session_state.oran_cek_mesaji = (c_durum, c_mesaj)
            if isinstance(cekilen_oranlar, dict) and cekilen_oranlar:
                for anahtar, deger in cekilen_oranlar.items():
                    if anahtar in st.session_state.oran_form_degerleri and deger is not None:
                        st.session_state.oran_form_degerleri[anahtar] = float(deger)

    if st.session_state.onaylanan_mac_id == secilen_mac["id"]:
        secilen_mac_bilgi = secilen_mac

if st.session_state.oran_cek_mesaji:
    oc_durum, oc_icerik = st.session_state.oran_cek_mesaji
    if oc_durum == "error":
        st.error(oc_icerik)
    elif oc_durum == "warning":
        st.warning(oc_icerik)
    else:
        st.info(oc_icerik)

form_vals = st.session_state.oran_form_degerleri

with st.form("oran_yorum_formu"):
    st.markdown("##### 🏆 Taraf & İlk Yarı Marketleri")
    r1_1, r1_2, r1_3 = st.columns(3)
    with r1_1:
        o_ms1 = st.number_input("MS 1", min_value=0.0, value=form_vals["ms1"], step=0.01, format="%.2f")
        o_iy1 = st.number_input("İY 1", min_value=0.0, value=form_vals["iy1"], step=0.01, format="%.2f")
    with r1_2:
        o_ms0 = st.number_input("MS 0", min_value=0.0, value=form_vals["ms0"], step=0.01, format="%.2f")
        o_iy2 = st.number_input("İY 2", min_value=0.0, value=form_vals["iy2"], step=0.01, format="%.2f")
    with r1_3:
        o_ms2 = st.number_input("MS 2", min_value=0.0, value=form_vals["ms2"], step=0.01, format="%.2f")
        o_cs1x = st.number_input("ÇŞ 1-X", min_value=0.0, value=form_vals["cs1x"], step=0.01, format="%.2f")

    st.markdown("##### ⚽ Gol & Karşılıklı Gol Marketleri")
    r2_1, r2_2, r2_3 = st.columns(3)
    with r2_1:
        o_ev15 = st.number_input("Ev 1.5 Üst", min_value=0.0, value=form_vals["ev15"], step=0.01, format="%.2f")
        o_iy05 = st.number_input("İY 0.5 Üst", min_value=0.0, value=form_vals["iy05"], step=0.01, format="%.2f")
        o_kg_var = st.number_input("KG Var", min_value=0.0, value=form_vals["kg_var"], step=0.01, format="%.2f")
    with r2_2:
        o_dep15 = st.number_input("Dep 1.5 Üst", min_value=0.0, value=form_vals["dep15"], step=0.01, format="%.2f")
        o_iy15 = st.number_input("İY 1.5 Üst", min_value=0.0, value=form_vals["iy15"], step=0.01, format="%.2f")
        o_kg_yok = st.number_input("KG Yok", min_value=0.0, value=form_vals["kg_yok"], step=0.01, format="%.2f")
    with r2_3:
        o_ust25 = st.number_input("2.5 Üst", min_value=0.0, value=form_vals["ust25"], step=0.01, format="%.2f")
        o_ust35 = st.number_input("3.5 Üst", min_value=0.0, value=form_vals["ust35"], step=0.01, format="%.2f")
        st.write("")

    st.markdown("##### 🛡️ Handikap Marketleri")
    r3_1, r3_2 = st.columns(2)
    with r3_1:
        o_h1 = st.number_input("Handikap 1 (Ev -1)", min_value=0.0, value=form_vals["h1"], step=0.01, format="%.2f")
    with r3_2:
        o_h2 = st.number_input("Handikap 2 (Dep -1)", min_value=0.0, value=form_vals["h2"], step=0.01, format="%.2f")

    yorumla_btn = st.form_submit_button("🎯 İhtimalleri Hesapla ve En Güvenilirleri Sun", use_container_width=True, type="primary")

if yorumla_btn:
    st.session_state.oran_form_degerleri = {
        "ms1": float(o_ms1), "ms0": float(o_ms0), "ms2": float(o_ms2),
        "iy1": float(o_iy1), "iy2": float(o_iy2), "cs1x": float(o_cs1x),
        "ev15": float(o_ev15), "dep15": float(o_dep15), "iy05": float(o_iy05),
        "iy15": float(o_iy15), "ust25": float(o_ust25), "ust35": float(o_ust35),
        "kg_var": float(o_kg_var), "kg_yok": float(o_kg_yok),
        "h1": float(o_h1), "h2": float(o_h2),
    }
    girilen_oranlar = {
        "ms1": o_ms1 if o_ms1 > 1.0 else None,
        "ms0": o_ms0 if o_ms0 > 1.0 else None,
        "ms2": o_ms2 if o_ms2 > 1.0 else None,
        "iy1": o_iy1 if o_iy1 > 1.0 else None,
        "iy2": o_iy2 if o_iy2 > 1.0 else None,
        "cs1x": o_cs1x if o_cs1x > 1.0 else None,
        "ev15": o_ev15 if o_ev15 > 1.0 else None,
        "dep15": o_dep15 if o_dep15 > 1.0 else None,
        "iy05": o_iy05 if o_iy05 > 1.0 else None,
        "iy15": o_iy15 if o_iy15 > 1.0 else None,
        "ust25": o_ust25 if o_ust25 > 1.0 else None,
        "ust35": o_ust35 if o_ust35 > 1.0 else None,
        "kg_var": o_kg_var if o_kg_var > 1.0 else None,
        "kg_yok": o_kg_yok if o_kg_yok > 1.0 else None,
        "h1": o_h1 if o_h1 > 1.0 else None,
        "h2": o_h2 if o_h2 > 1.0 else None,
    }
    if secilen_mac_bilgi:
        st.markdown(f"<div style='font-size:14px; font-weight:700; margin-top:8px;'>⚽ {secilen_mac_bilgi['ev_adi']} vs {secilen_mac_bilgi['dep_adi']}</div>", unsafe_allow_html=True)
    sonuc_html = oranlari_analiz_et_ve_oner(girilen_oranlar)
    st.markdown(sonuc_html, unsafe_allow_html=True)
