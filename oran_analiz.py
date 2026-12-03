from oddsportal_engine import (
    oddsportal_aday_maclari_getir,
    oddsportal_mac_oranlarini_cek,
)
import streamlit as st

st.set_page_config(
    page_title="Oran Olasılık & Güvenilir Bahis Motoru",
    page_icon="⚖️",
    layout="centered",
)

if "op_aday_maclar" not in st.session_state:
  st.session_state.op_aday_maclar = []
if "op_arama_mesaji" not in st.session_state:
  st.session_state.op_arama_mesaji = None
if "oran_cekme_durumu" not in st.session_state:
  st.session_state.oran_cekme_durumu = None
if "oran_form_degerleri" not in st.session_state:
  st.session_state.oran_form_degerleri = {
      "ms1": 0.0,
      "ms0": 0.0,
      "ms2": 0.0,
      "ev15": 0.0,
      "dep15": 0.0,
      "ust25": 0.0,
      "iy05": 0.0,
      "iy1": 0.0,
      "ust35": 0.0,
      "kg_var": 0.0,
      "kg_yok": 0.0,
      "h1": 0.0,
  }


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
  iy1 = oranlar.get("iy1")
  h1 = oranlar.get("h1")

  def direkt_yuzde(oran):
    if not oran or oran <= 1.0:
      return None
    return round(100.0 / oran, 1)

  etiket_map = [
      ("ms1", "MS 1 (Ev Kazanır)", ms1),
      ("ms0", "MS 0 (Beraberlik)", ms0),
      ("ms2", "MS 2 (Dep Kazanır)", ms2),
      ("iy05", "İY 0.5 Üst", iy05),
      ("iy1", "İY 1 (İlk Yarı Ev)", iy1),
      ("ev15", "Ev Sahibi 1.5 Üst", ev15),
      ("dep15", "Deplasman 1.5 Üst", dep15),
      ("ust25", "MS 2.5 Üst", ust25),
      ("ust35", "MS 3.5 Üst", ust35),
      ("kg_var", "Karşılıklı Gol Var", kg_var),
      ("kg_yok", "Karşılıklı Gol Yok", kg_yok),
      ("h1", "Handikap 1 (-1)", h1),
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
    return (
        "<div style='color:#64748b; font-size:13px;'>Analiz için en az bir oran"
        " girmelisiniz.</div>"
    )

  for item in aktif_secenekler:
    kod = item["kod"]
    oran = item["oran"]
    yuzde = item["yuzde"]
    puan = yuzde
    nedenler = [
        f"Kurum bu sonuca doğrudan <b>%{yuzde}</b> gerçekleşme ihtimali"
        " veriyor"
    ]

    if kod == "ev15":
      if ms1 and ms1 <= 1.45:
        puan += 5
        nedenler.append(f"MS 1 ({ms1}) ağır favori olduğu için baskı yüksek")
      if ust25 and ust25 <= 1.55:
        puan += 4
        nedenler.append(
            f"2.5 Üst ({ust25}) düşük açılarak gol beklentisi teyit edilmiş"
        )
      if h1 and h1 <= 2.05:
        puan += 4
        nedenler.append(f"Handikap 1 ({h1}) oranı en az 2 farkı destekliyor")
      if kg_var and kg_var <= 1.55 and ms1 and ms1 <= 1.50:
        puan += 3
        nedenler.append(
            "KG Var düşük olduğu için ev sahibinin kazanması için en az 2 gol"
            " atması şart"
        )

    elif kod == "ust25":
      if kg_var and kg_var <= 1.55:
        puan += 5
        nedenler.append(
            f"KG Var ({kg_var}) güçlü olduğu için tek golle 2.5 Üst kilidi"
            " açılabilir"
        )
      if ev15 and ev15 <= 1.50:
        puan += 4
        nedenler.append(
            f"Ev 1.5 Üst ({ev15}) tek başına 2 golü sırtlamaya aday"
        )
      if iy05 and iy05 <= 1.20:
        puan += 3
        nedenler.append(
            f"İY 0.5 Üst ({iy05}) erken gol ve yüksek tempo sinyali veriyor"
        )

    elif kod == "ms1":
      if h1 and h1 <= 1.95:
        puan += 4
        nedenler.append(
            f"Handikap 1 ({h1}) düşük açılmış, rahat galibiyet bekleniyor"
        )
      if kg_var and kg_var <= 1.50 and oran <= 1.45:
        puan -= 6
        nedenler.append(
            f"⚠️ Dikkat: KG Var ({kg_var}) çok düşük; gol yeme riski maçı"
            " zora sokabilir"
        )

    elif kod == "kg_var":
      if ust25 and ust25 <= 1.55:
        puan += 5
        nedenler.append(f"2.5 Üst ({ust25}) ile tam uyumlu açık oyun senaryosu")
      if ms1 and ms1 <= 1.45 and oran <= 1.55:
        puan += 4
        nedenler.append(
            "Favori ev sahibine rağmen deplasman golüne ciddi pay ayrılmış"
        )

    elif kod == "iy05":
      if ust25 and ust25 <= 1.55:
        puan += 4
        nedenler.append(
            f"Maç geneli 2.5 Üst ({ust25}) beklentisi ilk yarıyı hareketli"
            " kılar"
        )

    elif kod == "iy1":
      if ms1 and ms1 <= 1.40 and ev15 and ev15 <= 1.45:
        puan += 4
        nedenler.append(
            "Ev sahibinin baskılı başlangıcı ve erken gol potansiyeli yüksek"
        )

    elif kod == "h1":
      if ms1 and ms1 <= 1.35 and ev15 and ev15 <= 1.40:
        puan += 3
        nedenler.append("Ev sahibi hücum gücü 2 farklı galibiyeti destekliyor")

    item["guven_puani"] = puan
    item["gerekce"] = ". ".join(nedenler) + "."

  sirali_ihtimal = sorted(
      aktif_secenekler, key=lambda x: x["yuzde"], reverse=True
  )
  satirlar_html = ""
  for s in sirali_ihtimal:
    renk = (
        "#22c55e"
        if s["yuzde"] >= 70
        else ("#38bdf8" if s["yuzde"] >= 55 else "#f59e0b")
    )
    satirlar_html += (
        '<div style="display:flex; justify-content:space-between;'
        " align-items:center; padding:6px 8px; border-bottom:1px solid"
        ' #1e293b; font-size:13px;">'
        f'<span><b>{s["ad"]}</b> <span style="color:#94a3b8;">(Oran:'
        f' {s["oran"]})</span></span>'
        f'<span style="font-weight:800; color:{renk};">%{s["yuzde"]}'
        " İhtimal</span>"
        "</div>"
    )

  en_guvenilirler = sorted(
      aktif_secenekler, key=lambda x: x["guven_puani"], reverse=True
  )[:3]
  oneriler_html = ""
  for idx, oneri in enumerate(en_guvenilirler, 1):
    rozet = (
        "🥇 1. Tercih"
        if idx == 1
        else ("🥈 2. Tercih" if idx == 2 else "🥉 3. Alternatif")
    )
    oneriler_html += (
        '<div style="background:#1e293b; border-left:4px solid #22c55e;'
        ' border-radius:8px; padding:10px; margin-bottom:8px;">'
        '<div style="display:flex; justify-content:space-between;'
        ' align-items:center; margin-bottom:4px;">'
        f'<span style="font-size:13px; font-weight:800; color:#4ade80;">{rozet}:'
        f' {oneri["ad"]}</span>'
        '<span style="background:#0f172a; color:#ffffff; font-size:12px;'
        f' font-weight:700; padding:2px 8px; border-radius:6px;">Oran:'
        f' {oneri["oran"]} • %{oneri["yuzde"]}</span>'
        "</div>"
        f'<div style="font-size:12.5px; color:#cbd5e1; line-height:1.45;">{oneri["gerekce"]}</div>'
        "</div>"
    )

  ozet_not = (
      "Oranlar birbirini matematiksel olarak destekliyor; en yüksek olasılıklı"
      " seçenekler yukarıda sıralandı."
  )
  if (
      ms1
      and ms1 <= 1.45
      and kg_var
      and kg_var <= 1.55
      and ust25
      and ust25 <= 1.55
  ):
    ozet_not = (
        "🎯 <b>Maçın Gerçek Karakteri:</b> Ev sahibi ağır favori olsa da"
        " kurum karşılıklı golü (KG Var) çok ciddi fiyatlamış. Bu tablo"
        " klasik bir <b>2-1 / 3-1</b> senaryosudur; taraf bahsi yerine"
        " <b>gol odaklı tercihler</b> (Ev 1.5 Üst / 2.5 Üst) çok daha"
        " korunaklıdır."
    )
  elif (
      ms1
      and ms1 <= 1.50
      and kg_yok
      and kg_yok <= 1.65
      and ev15
      and ev15 <= 1.55
  ):
    ozet_not = (
        "🎯 <b>Maçın Gerçek Karakteri:</b> Kurum ev sahibinin kalesini gole"
        " kapatarak <b>2-0 veya 3-0</b> gibi net bir skorla kazanmasını"
        " bekliyor. Ev sahibi merkezli seçenekler uyumlu."
    )
  elif ust25 and ust25 >= 2.05 and iy05 and iy05 >= 1.40:
    ozet_not = (
        "🎯 <b>Maçın Gerçek Karakteri:</b> Oranlar kilitli, düşük tempolu ve"
        " tek golün maçı belirleyebileceği kısır bir mücadeleye işaret ediyor."
    )

  return (
      '<div style="background:#0f172a; color:#f8fafc; border-radius:12px;'
      ' padding:14px; margin-top:12px; border:1px solid #334155;">'
      '<div style="font-size:12px; color:#38bdf8; font-weight:800;'
      ' text-transform:uppercase; margin-bottom:6px;">📊 Kurumun Biçtiği'
      " İhtimaller (100 / Oran)</div>"
      '<div style="background:#0b1120; border-radius:8px; padding:4px;'
      f' margin-bottom:14px;">{satirlar_html}</div>'
      '<div style="font-size:12px; color:#4ade80; font-weight:800;'
      ' text-transform:uppercase; margin-bottom:8px;">🛡️ En Güvenilir'
      " Bahis Önerileri & Gerçek Yorum</div>"
      f"{oneriler_html}"
      '<div style="background:#172554; border:1px solid #1d4ed8;'
      " color:#dbeafe; border-radius:8px; padding:10px; margin-top:8px;"
      f' font-size:12.5px; line-height:1.45;">{ozet_not}</div>'
      "</div>"
  )


st.markdown(
    "<h3 style='text-align:center;'>⚖️ Oran Olasılık & Güvenilir Bahis"
    " Motoru</h3>",
    unsafe_allow_html=True,
)
st.caption(
    "Takımı ara, maçı seç ve oranları çek; sistem kurumun verdiği %"
    " ihtimalleri ve en güvenilir tercihleri gerekçeleriyle çıkarsın."
)

# 1. ADIM: Takım arama
with st.form("oran_takim_arama_formu"):
  takim_input = st.text_input(
      "Takım Adı Girin", placeholder="Örn: Chelsea, Arsenal, Galatasaray..."
  )
  ara_btn = st.form_submit_button(
      "🔍 Maçı Bul", use_container_width=True, type="primary"
  )

if ara_btn:
  st.session_state.op_aday_maclar = []
  st.session_state.op_arama_mesaji = None
  st.session_state.oran_cekme_durumu = None

  if not takim_input or len(takim_input.strip()) < 2:
    st.session_state.op_arama_mesaji = (
        "warning",
        "⚠️ Lütfen en az 2 harfli bir takım adı girin.",
    )
  else:
    with st.spinner("Maçlar aranıyor..."):
      durum, msg, adaylar = oddsportal_aday_maclari_getir(takim_input, limit=5)
      if durum != "ok":
        st.session_state.op_arama_mesaji = (durum, msg)
      else:
        st.session_state.op_aday_maclar = adaylar

if st.session_state.op_arama_mesaji:
  om_durum, om_icerik = st.session_state.op_arama_mesaji
  if om_durum == "error":
    st.error(om_icerik)
  elif om_durum == "warning":
    st.warning(om_icerik)
  else:
    st.info(om_icerik)

# 2. ADIM: Aday maç seçimi ve oran çekme
if st.session_state.op_aday_maclar:
  adaylar = st.session_state.op_aday_maclar
  st.markdown("#### 🎯 Oranlarını çekmek istediğiniz maçı seçin:")

  secenek_map = {f"{m['baslik']} ({m['lig']})": m["url"] for m in adaylar}
  secili_etiket = st.radio("Bulunan maçlar:", list(secenek_map.keys()), index=0)
  secilen_mac_id = secenek_map[secili_etiket]

  if st.button(
      "📥 Seçili Maçın Oranlarını Çek",
      use_container_width=True,
      type="primary",
  ):
    with st.spinner("Oranlar çekiliyor..."):
      ok_o, msg_o, cekilen = oddsportal_mac_oranlarini_cek(secilen_mac_id)
      st.session_state.oran_cekme_durumu = (ok_o, msg_o)
      if ok_o and isinstance(cekilen, dict):
        for k, v in cekilen.items():
          if k in st.session_state.oran_form_degerleri and v is not None:
            st.session_state.oran_form_degerleri[k] = float(v)

if st.session_state.oran_cekme_durumu:
  ok_o, msg_o = st.session_state.oran_cekme_durumu
  if ok_o:
    st.success(msg_o)
  else:
    st.info(msg_o)

# 3. ADIM: Oran Olasılık Hesaplayıcı ve Güvenilir Bahis Öneri Motoru
fv = st.session_state.oran_form_degerleri

with st.form("oran_yorum_formu"):
  c1, c2, c3 = st.columns(3)
  with c1:
    o_ms1 = st.number_input(
        "MS 1", value=fv["ms1"], min_value=0.0, step=0.01, format="%.2f"
    )
    o_ev15 = st.number_input(
        "Ev 1.5 Üst", value=fv["ev15"], min_value=0.0, step=0.01, format="%.2f"
    )
    o_iy05 = st.number_input(
        "İY 0.5 Üst", value=fv["iy05"], min_value=0.0, step=0.01, format="%.2f"
    )
    o_kg_var = st.number_input(
        "KG Var", value=fv["kg_var"], min_value=0.0, step=0.01, format="%.2f"
    )
  with c2:
    o_ms0 = st.number_input(
        "MS 0", value=fv["ms0"], min_value=0.0, step=0.01, format="%.2f"
    )
    o_dep15 = st.number_input(
        "Dep 1.5 Üst",
        value=fv["dep15"],
        min_value=0.0,
        step=0.01,
        format="%.2f",
    )
    o_iy1 = st.number_input(
        "İY 1", value=fv["iy1"], min_value=0.0, step=0.01, format="%.2f"
    )
    o_kg_yok = st.number_input(
        "KG Yok", value=fv["kg_yok"], min_value=0.0, step=0.01, format="%.2f"
    )
  with c3:
    o_ms2 = st.number_input(
        "MS 2", value=fv["ms2"], min_value=0.0, step=0.01, format="%.2f"
    )
    o_ust25 = st.number_input(
        "2.5 Üst", value=fv["ust25"], min_value=0.0, step=0.01, format="%.2f"
    )
    o_ust35 = st.number_input(
        "3.5 Üst", value=fv["ust35"], min_value=0.0, step=0.01, format="%.2f"
    )
    o_h1 = st.number_input(
        "Handikap 1", value=fv["h1"], min_value=0.0, step=0.01, format="%.2f"
    )

  yorumla_btn = st.form_submit_button(
      "🎯 İhtimalleri Hesapla ve En Güvenilirleri Sun",
      use_container_width=True,
      type="primary",
  )

if yorumla_btn:
  st.session_state.oran_form_degerleri = {
      "ms1": float(o_ms1),
      "ms0": float(o_ms0),
      "ms2": float(o_ms2),
      "ev15": float(o_ev15),
      "dep15": float(o_dep15),
      "ust25": float(o_ust25),
      "iy05": float(o_iy05),
      "iy1": float(o_iy1),
      "ust35": float(o_ust35),
      "kg_var": float(o_kg_var),
      "kg_yok": float(o_kg_yok),
      "h1": float(o_h1),
  }
  girilen_oranlar = {
      "ms1": o_ms1 if o_ms1 > 1.0 else None,
      "ms0": o_ms0 if o_ms0 > 1.0 else None,
      "ms2": o_ms2 if o_ms2 > 1.0 else None,
      "ust25": o_ust25 if o_ust25 > 1.0 else None,
      "ust35": o_ust35 if o_ust35 > 1.0 else None,
      "kg_var": o_kg_var if o_kg_var > 1.0 else None,
      "kg_yok": o_kg_yok if o_kg_yok > 1.0 else None,
      "ev15": o_ev15 if o_ev15 > 1.0 else None,
      "dep15": o_dep15 if o_dep15 > 1.0 else None,
      "iy05": o_iy05 if o_iy05 > 1.0 else None,
      "iy1": o_iy1 if o_iy1 > 1.0 else None,
      "h1": o_h1 if o_h1 > 1.0 else None,
  }
  sonuc_html = oranlari_analiz_et_ve_oner(girilen_oranlar)
  st.markdown(sonuc_html, unsafe_allow_html=True)
