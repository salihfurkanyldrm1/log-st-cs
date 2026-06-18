import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

# 1. Sayfa Ayarları
st.set_page_config(page_title="Lima Lojistik - Ticari Gelişim Dashboard", layout="wide")

st.title("📊 Lima Lojistik - Ticari Gelişim & Karar Destek Paneli")
st.caption("Salih Furkan Yıldırım-Demo Veri Analiz Robotu")
st.markdown("---")

# 2. image_9dbaad.png Görselindeki Hizmet Kolları
hizmetler = [
    "HAVAYOLU", "KARAYOLU", "DENİZYOLU", "DEMİRYOLU", 
    "INTERMODAL VE MULTİMODAL", "EKSPRES KURYE", 
    "BOZULABİLİR KARGO TAŞIMACILIĞI", "PROJE TAŞIMACILIĞI"
]

# 3. Sidebar (Filtreleme Alanı)
st.sidebar.header("🕹️ Operasyonel Filtreler")
secilen_hizmet = st.sidebar.selectbox("Lojistik Hizmet Hattı", hizmetler)
yil_araligi = st.sidebar.slider("Analiz Yıl Aralığı", 2020, 2026, (2022, 2026))

# 4. Gerçekçi Lojistik Veri Simülasyonu (Sektör Metrikleri)
@st.cache_data
def lojistik_veri_uret():
    np.random.seed(42)
    tarihler = pd.date_range(start="2020-01-01", end="2026-06-01", freq="ME")
    
    data = []
    for hz in hizmetler:
        # Her hizmet türü için farklı baz navlun ve emisyon değerleri
        base_navlun = 2500 if "HAVA" in hz or "EKSPRES" in hz else (1200 if "DENİZ" in hz else 1500)
        base_emisyon = 0.6 if "HAVA" in hz else (0.1 if "DENİZ" in hz else 0.05)
        
        for t in tarihler:
            navlun_endeksi = base_navlun + np.random.normal(0, base_navlun * 0.15) + (np.sin(t.month) * 200)
            gumruk_suresi = np.random.uniform(1.2, 5.5) if "KARG" in hz or "DENİZ" in hz else np.random.uniform(0.5, 2.0)
            # Sürdürülebilirlik Metriği: Ton başına karbon ayak izi (CO2)
            co2_salinimi = base_emisyon + np.random.normal(0, base_emisyon * 0.05)
            
            data.append({
                "Tarih": t,
                "Hizmet_Hatti": hz,
                "Navlun_Maliyeti_USD": round(abs(navlun_endeksi), 2),
                "Ort_Gumruk_Sure_Gun": round(gumruk_suresi, 1),
                "Karbon_Ayak_Izi_Ton_Co2": round(abs(co2_salinimi), 3)
            })
    return pd.DataFrame(data)

df_all = lojistik_veri_uret()

# Filtreleme İşlemi
df_filtered = df_all[
    (df_all["Hizmet_Hatti"] == secilen_hizmet) & 
    (df_all["Tarih"].dt.year >= yil_araligi[0]) & 
    (df_all["Tarih"].dt.year <= yil_araligi[1])
]

# 5. Üst KPI Metrikleri
st.subheader(f"📌 {secilen_hizmet} Hattı Güncel Operasyonel Özet")
col1, col2, col3 = st.columns(3)

guncel_navlun = df_filtered["Navlun_Maliyeti_USD"].iloc[-1]
guncel_gumruk = df_filtered["Ort_Gumruk_Sure_Gun"].iloc[-1]
guncel_co2 = df_filtered["Karbon_Ayak_Izi_Ton_Co2"].iloc[-1]

col1.metric("Ortalama Navlun Maliyeti (USD)", f"${guncel_navlun:,.2f}", delta=f"{round(np.random.uniform(-5, 5), 1)}%")
col2.metric("Ort. Gümrük İşlem Süresi", f"{guncel_gumruk} Gün", delta=f"{round(np.random.uniform(-0.5, 0.5), 1)} Gün", delta_color="inverse")
col3.metric("Sürdürülebilirlik Endeksi (Ton CO2 / Sefer)", f"{guncel_co2} tCO2", delta="-2.4% (Yeşil Rota)")

st.markdown("---")

# 6. Grafik Alanları (Plotly ile İnteraktif)
st.subheader("📈 Lojistik Metrikleri Zaman Serisi Analizi")

tab1, tab2, tab3 = st.tabs(["💰 Fiyatlandırma & Navlun", "⏱️ Operasyonel Hız (Gümrük)", "🌱 Sürdürülebilirlik (ESG)"])

with tab1:
    fig_navlun = px.line(df_filtered, x="Tarih", y="Navlun_Maliyeti_USD", 
                         title=f"{secilen_hizmet} - Dönemsel Navlun Trendi ($)",
                         labels={"Navlun_Maliyeti_USD": "Maliyet (USD)"}, template="plotly_dark")
    st.plotly_chart(fig_navlun, use_container_width=True)

with tab2:
    fig_gumruk = px.bar(df_filtered, x="Tarih", y="Ort_Gumruk_Sure_Gun", 
                        title=f"{secilen_hizmet} - Havalimanı / Liman Gümrük Gecikme Süreleri",
                        labels={"Ort_Gumruk_Sure_Gun": "Süre (Gün)"}, template="plotly_dark", color_discrete_sequence=['#FFB266'])
    st.plotly_chart(fig_gumruk, use_container_width=True)

with tab3:
    fig_co2 = px.area(df_filtered, x="Tarih", y="Karbon_Ayak_Izi_Ton_Co2", 
                      title=f"{secilen_hizmet} - Sefer Başına Karbon Emisyon Takibi",
                      labels={"Karbon_Ayak_Izi_Ton_Co2": "CO2 Salınımı (Ton)"}, template="plotly_dark", color_discrete_sequence=['#2ECC71'])
    st.plotly_chart(fig_co2, use_container_width=True)

# 7. Ticari Gelişim Analist Notu
st.markdown("---")
st.subheader("🚩 Stratejik Analist Notu ve Karar Destek Çıkarımı")

max_navlun_donemi = df_filtered.loc[df_filtered["Navlun_Maliyeti_USD"].idxmax()]
st.info(f"""
**Ticari Gelişim Öngörüsü:** {max_navlun_donemi['Tarih'].strftime('%B %Y')} döneminde {secilen_hizmet} hattında yaşanan navlun dalgalanması, maliyet optimizasyonu ihtiyacını doğurmuştur. 
Bu panel sayesinde, operasyon ekipleri anlık veri akışını (SQL/API entegrasyonu ile) izleyerek, gümrük sürelerinin uzadığı veya maliyetlerin tırmandığı durumlarda müşterileri otomatik olarak **Demiryolu** veya **Intermodal** gibi alternatif yeşil rotalara yönlendirebilir.
""")