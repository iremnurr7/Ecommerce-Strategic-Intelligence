import streamlit as st
import pandas as pd
import plotly.express as px

# Sayfa Ayarları - Profesyonel Görünüm
st.set_page_config(page_title="Stratejik Karar Destek Paneli", layout="wide")

# Başlık ve Açıklama
st.title("📊 E-Ticaret Rekabet ve Fiyat Analiz Paneli")
st.markdown("""
Bu sistem, Python botu ile toplanan ham verileri **stratejik iş zekasına** dönüştürür. 
Amacı, satıcılara rakipler karşısında hangi ürünlerde aksiyon alması gerektiğini söylemektir.
""")

# Dosya Yükleme Bölümü
uploaded_file = st.file_uploader("Lütfen Python botu ile oluşturulan Excel (.xlsx) raporunu yükleyin", type=["xlsx"])

if uploaded_file:
    # Veriyi Oku
    df = pd.read_excel(uploaded_file)
    
    # Sütun İsimlerini Kontrol Et (Hata Önleyici)
    required_columns = ["Ürün Adı", "Fiyat (TL)"]
    if all(col in df.columns for col in required_columns):
        
        # Yan Menü - Filtreleme Alanı
        st.sidebar.header("🔍 Veri Filtreleme")
        min_p = float(df["Fiyat (TL)"].min())
        max_p = float(df["Fiyat (TL)"].max())
        
        price_range = st.sidebar.slider("Fiyat Aralığı Seçin", min_p, max_p, (min_p, max_p))
        
        filtered_df = df[(df["Fiyat (TL)"] >= price_range[0]) & (df["Fiyat (TL)"] <= price_range[1])]

        # Üst Panel - KPI Metrikleri (Yönetici Özeti)
        st.divider()
        m1, m2, m3 = st.columns(3)
        m1.metric("Analiz Edilen Ürün", len(filtered_df))
        m2.metric("Pazar Ortalama Fiyatı", f"{round(filtered_df['Fiyat (TL)'].mean(), 2)} TL")
        m3.metric("Maksimum Fiyat", f"{filtered_df['Fiyat (TL)'].max()} TL")
        
        # Görsel Analiz Bölümü
        st.divider()
        col_left, col_right = st.columns(2)

        with col_left:
            st.subheader("📦 Fiyat Dağılım Grafiği")
            fig = px.histogram(filtered_df, x="Fiyat (TL)", nbins=10, title="Fiyat Aralıkları Yoğunluğu", color_discrete_sequence=['#636EFA'])
            st.plotly_chart(fig, use_container_width=True)

        with col_right:
            st.subheader("📈 Ürün Bazlı Karşılaştırma")
            fig_bar = px.bar(filtered_df.sort_values("Fiyat (TL)"), x="Fiyat (TL)", y="Ürün Adı", orientation='h', color="Fiyat (TL)")
            st.plotly_chart(fig_bar, use_container_width=True)

        # STRATEJİK ÖNERİ ALANI (MIS / YBS Bakış Açısı)
        st.divider()
        st.subheader("💡 Akıllı Fiyatlandırma Stratejisi")
        
        avg_val = filtered_df["Fiyat (TL)"].mean()
        overpriced = filtered_df[filtered_df["Fiyat (TL)"] > avg_val]
        
        if not overpriced.empty:
            st.warning(f"Dikkat: Seçili aralıkta piyasa ortalamasının üzerinde **{len(overpriced)}** ürününüz bulunuyor. Bu ürünlerde rekabet gücünüzü artırmak için indirim yapmayı düşünebilirsiniz.")
            st.dataframe(overpriced[["Ürün Adı", "Fiyat (TL)"]].sort_values("Fiyat (TL)", ascending=False), use_container_width=True)
        else:
            st.success("Tüm ürünleriniz piyasa ortalamasına göre rekabetçi fiyatlandırılmış!")

    else:
        st.error(f"Hata: Excel dosyasında şu sütunlar bulunmalıdır: {required_columns}")

else:
    st.info("Sistemi başlatmak için sol taraftaki veya üstteki alandan Excel dosyasını seçin.")