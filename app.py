import os
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="CabaiSumut | Informasi Harga & Pasar",
    page_icon="🌶️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------- Visual identity ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Manrope:wght@500;600;700;800&display=swap');
html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
.stApp { background: #f5f7fb; }
.block-container { padding-top: 1.5rem; padding-bottom: 3rem; max-width: 1500px; }
[data-testid="stSidebar"] { background: linear-gradient(180deg,#142b4a 0%,#1d4265 100%); }
[data-testid="stSidebar"] * { color: #f4f8ff !important; }
.hero {
  background: linear-gradient(115deg,#122b4a 0%,#1b5471 58%,#1c8b78 100%);
  padding: 30px 34px; border-radius: 22px; color: white; margin-bottom: 22px;
  box-shadow: 0 14px 34px rgba(18,43,74,.15);
}
.hero h1 { font-family: Manrope,sans-serif; font-size: 2.15rem; margin: 0 0 8px 0; color: white; }
.hero p { margin: 0; color: #e0f1f4; font-size: 1rem; }
.eyebrow { text-transform: uppercase; letter-spacing: .14em; font-weight: 800; font-size: .72rem; color: #bdebdc; margin-bottom: 10px; }
.metric-card {
 background: white; border: 1px solid #e7edf4; border-radius: 17px; padding: 18px 20px;
 box-shadow: 0 5px 18px rgba(27,53,87,.045); min-height: 116px;
}
.metric-label { color:#718096; font-size:.82rem; font-weight:700; margin-bottom:8px; }
.metric-value { color:#152d4b; font-family:Manrope,sans-serif; font-size:1.65rem; font-weight:800; line-height:1.15; }
.metric-note { color:#8794a6; font-size:.76rem; margin-top:7px; }
.section-title { color:#183653; font-family:Manrope,sans-serif; font-weight:800; font-size:1.18rem; margin: 12px 0 3px 0; }
.section-sub { color:#77869a; font-size:.85rem; margin-bottom:14px; }
.insight {
 background:#eaf6f2; border-left:4px solid #219879; border-radius:10px; padding:13px 16px;
 color:#244d48; margin:8px 0 14px 0;
}
.warning {
 background:#fff6e8; border-left:4px solid #e6a23c; border-radius:10px; padding:13px 16px;
 color:#73501c; margin:8px 0 14px 0;
}
.small-muted { color:#8290a2; font-size:.78rem; }
div[data-testid="stDataFrame"] { border-radius: 12px; overflow: hidden; }
.stButton>button { border-radius:10px; font-weight:700; }
</style>
""", unsafe_allow_html=True)

# ---------- Data ----------
DATA_PATH = Path(__file__).parent / "data_harga_cabai.csv"

@st.cache_data(show_spinner=False)
def load_csv(path):
    data = pd.read_csv(path)
    data["tanggal"] = pd.to_datetime(data["tanggal"], errors="coerce")
    data["harga"] = pd.to_numeric(data["harga"], errors="coerce")
    data = data.dropna(subset=["tanggal", "harga", "kabupaten_kota"])
    data["harga"] = data["harga"].astype(int)
    return data.sort_values(["tanggal", "kabupaten_kota"])

@st.cache_data(ttl=300, show_spinner=False)
def load_database(database_url):
    import psycopg2
    from psycopg2.extras import RealDictCursor
    conn = psycopg2.connect(database_url, connect_timeout=8)
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("""
                SELECT tanggal, kabupaten_kota, komoditas, harga,
                       'Rp/kg' AS satuan, COALESCE(wilayah_sumber, 'Database pusat') AS sumber_data
                FROM harga_cabai_pusat
                ORDER BY tanggal, kabupaten_kota
            """)
            records = cur.fetchall()
        return pd.DataFrame(records)
    finally:
        conn.close()

def rupiah(value, decimals=0):
    if pd.isna(value):
        return "—"
    return "Rp" + f"{value:,.{decimals}f}".replace(",", ".")

def metric_card(label, value, note=""):
    st.markdown(f"""<div class="metric-card">
      <div class="metric-label">{label}</div>
      <div class="metric-value">{value}</div>
      <div class="metric-note">{note}</div>
    </div>""", unsafe_allow_html=True)

def section(title, subtitle=None):
    st.markdown(f'<div class="section-title">{title}</div>', unsafe_allow_html=True)
    if subtitle:
        st.markdown(f'<div class="section-sub">{subtitle}</div>', unsafe_allow_html=True)

def style_chart(fig, height=360):
    fig.update_layout(
        height=height, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="white",
        margin=dict(l=12,r=15,t=28,b=12),
        font=dict(family="DM Sans", color="#52647a"),
        legend_title_text="", hoverlabel=dict(bgcolor="#142b4a", font_color="white"),
    )
    fig.update_xaxes(showgrid=False, linecolor="#e8edf3")
    fig.update_yaxes(gridcolor="#edf1f5", zeroline=False, tickprefix="Rp", separatethousands=True)
    return fig

# Sidebar
with st.sidebar:
    st.markdown("## 🌶️ CabaiSumut")
    st.caption("Pusat informasi harga & peluang pasar")
    st.markdown("---")
    st.markdown("### Sumber data")
    source_mode = st.radio("Pilih sumber", ["Data contoh (dokumen)", "Database Neon (opsional)"], label_visibility="collapsed")
    uploaded = st.file_uploader("Atau unggah CSV harga", type=["csv"], help="Kolom minimal: tanggal, kabupaten_kota, harga. Kolom lain opsional.")
    st.markdown("---")
    st.markdown("### Tentang dashboard")
    st.caption("Membantu petani dan pedagang membandingkan harga cabai merah besar pada lima kota di Sumatera Utara.")
    st.caption("Satuan harga: Rupiah per kilogram.")

try:
    if uploaded is not None:
        data = pd.read_csv(uploaded)
        required = {"tanggal", "kabupaten_kota", "harga"}
        if not required.issubset(data.columns):
            st.error("CSV harus memiliki kolom tanggal, kabupaten_kota, dan harga.")
            st.stop()
        data["tanggal"] = pd.to_datetime(data["tanggal"], errors="coerce")
        data["harga"] = pd.to_numeric(data["harga"], errors="coerce")
        if "komoditas" not in data: data["komoditas"] = "Cabai merah besar"
        if "satuan" not in data: data["satuan"] = "Rp/kg"
        if "sumber_data" not in data: data["sumber_data"] = "Unggahan pengguna"
        data = data.dropna(subset=["tanggal","kabupaten_kota","harga"])
        data["harga"] = data["harga"].astype(int)
        data_source_label = "CSV unggahan"
    elif source_mode == "Database Neon (opsional)":
        db_url = st.secrets.get("DATABASE_URL", os.getenv("DATABASE_URL", ""))
        if not db_url:
            st.warning("DATABASE_URL belum diatur. Dashboard sementara memakai data contoh dari dokumen.")
            data = load_csv(DATA_PATH)
            data_source_label = "Data contoh dari dokumen"
        else:
            data = load_database(db_url)
            data["tanggal"] = pd.to_datetime(data["tanggal"], errors="coerce")
            data["harga"] = pd.to_numeric(data["harga"], errors="coerce")
            data_source_label = "Database Neon"
    else:
        data = load_csv(DATA_PATH)
        data_source_label = "Data contoh dari dokumen"
except Exception as exc:
    st.error(f"Gagal memuat sumber data: {exc}")
    st.info("Periksa koneksi database atau gunakan data contoh/unggah CSV.")
    st.stop()

if data.empty:
    st.warning("Belum ada data yang dapat ditampilkan.")
    st.stop()

# Normalize common spelling variants
data["kabupaten_kota"] = data["kabupaten_kota"].astype(str).str.strip()
data["harga"] = pd.to_numeric(data["harga"], errors="coerce")
data = data.dropna(subset=["tanggal","harga"])
data["harga"] = data["harga"].astype(int)
data = data.sort_values("tanggal")
cities = sorted(data["kabupaten_kota"].unique().tolist())
min_date, max_date = data["tanggal"].min().date(), data["tanggal"].max().date()

# Header
st.markdown(f"""
<div class="hero">
 <div class="eyebrow">Dashboard pasar • Sumatera Utara</div>
 <h1>Informasi Harga & Peluang Pasar Cabai Merah</h1>
 <p>Pantau pergerakan harga, bandingkan wilayah, dan temukan pasar potensial untuk keputusan jual maupun beli.</p>
</div>
""", unsafe_allow_html=True)

# Filters
with st.container():
    f1, f2, f3 = st.columns([1.3,1.3,1])
    with f1:
        selected_cities = st.multiselect("Pilih kabupaten/kota", cities, default=cities)
    with f2:
        date_range = st.date_input("Periode pengamatan", value=(min_date,max_date), min_value=min_date, max_value=max_date)
    with f3:
        st.markdown("<div style='height:27px'></div>", unsafe_allow_html=True)
        st.caption(f"**Sumber:** {data_source_label}")
if not selected_cities:
    st.info("Pilih minimal satu wilayah untuk menampilkan analisis.")
    st.stop()
if isinstance(date_range, tuple) and len(date_range) == 2:
    start_date, end_date = date_range
elif isinstance(date_range, list) and len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date, end_date = min_date, max_date
filtered = data[
    data["kabupaten_kota"].isin(selected_cities)
    & data["tanggal"].dt.date.between(start_date,end_date)
].copy()
if filtered.empty:
    st.warning("Tidak ada data pada kombinasi wilayah dan periode tersebut.")
    st.stop()

latest_date = filtered["tanggal"].max()
latest = filtered[filtered["tanggal"] == latest_date]
avg_price = filtered["harga"].mean()
latest_avg = latest["harga"].mean()
high_row = latest.loc[latest["harga"].idxmax()]
low_row = latest.loc[latest["harga"].idxmin()]
if len(filtered) > 1:
    first_day = filtered.groupby("tanggal")["harga"].mean().sort_index()
    change = (first_day.iloc[-1] - first_day.iloc[0]) / first_day.iloc[0] * 100 if first_day.iloc[0] else 0
else:
    change = 0

# KPI cards
k1,k2,k3,k4 = st.columns(4)
with k1: metric_card("Rata-rata harga periode", rupiah(avg_price), f"{len(filtered):,} catatan harga")
with k2: metric_card("Rata-rata harga terbaru", rupiah(latest_avg), f"Per {latest_date:%d %B %Y}")
with k3: metric_card("Harga tertinggi terbaru", rupiah(high_row["harga"]), str(high_row["kabupaten_kota"]))
with k4: metric_card("Harga terendah terbaru", rupiah(low_row["harga"]), str(low_row["kabupaten_kota"]))

st.markdown("")
if change > 0.5:
    st.markdown(f'<div class="warning">↗ Rata-rata harga pada wilayah terpilih meningkat <b>{change:.1f}%</b> dari awal ke akhir periode pengamatan.</div>', unsafe_allow_html=True)
elif change < -0.5:
    st.markdown(f'<div class="insight">↘ Rata-rata harga pada wilayah terpilih menurun <b>{abs(change):.1f}%</b> dari awal ke akhir periode pengamatan.</div>', unsafe_allow_html=True)
else:
    st.markdown('<div class="insight">→ Rata-rata harga relatif stabil dari awal ke akhir periode pengamatan.</div>', unsafe_allow_html=True)

# Tabs
tab1, tab2, tab3, tab4 = st.tabs(["📊 Ringkasan pasar", "📈 Tren harga", "🧭 Peluang antarwilayah", "📋 Data & unduh"])

with tab1:
    left,right = st.columns([1.55,1])
    with left:
        section("Perbandingan harga terbaru", "Harga terakhir yang tersedia pada masing-masing wilayah dalam periode terpilih.")
        latest_by_city = (filtered.sort_values("tanggal").groupby("kabupaten_kota").tail(1)
                          .sort_values("harga", ascending=False))
        fig = px.bar(latest_by_city, x="kabupaten_kota", y="harga", color="harga",
                     color_continuous_scale=["#a8e6cf","#36a98b","#174c70"],
                     text=latest_by_city["harga"].map(lambda x: rupiah(x)),
                     labels={"kabupaten_kota":"Kabupaten/kota","harga":"Harga (Rp/kg)"})
        fig.update_traces(textposition="outside", cliponaxis=False)
        fig.update_layout(coloraxis_showscale=False)
        st.plotly_chart(style_chart(fig,370), use_container_width=True)
    with right:
        section("Komposisi data", "Jumlah catatan harga yang masuk per wilayah.")
        counts = filtered.groupby("kabupaten_kota").size().reset_index(name="jumlah")
        fig2 = px.pie(counts, names="kabupaten_kota", values="jumlah", hole=.62,
                      color_discrete_sequence=["#174c70","#219879","#f3ad4e","#e4775c","#8b7bc8"])
        fig2.update_traces(textposition="outside", textinfo="percent+label")
        fig2.update_layout(showlegend=False)
        st.plotly_chart(style_chart(fig2,370), use_container_width=True)
    section("Tabel ringkasan wilayah", "Statistik dihitung dari seluruh catatan pada filter yang sedang aktif.")
    summary = filtered.groupby("kabupaten_kota").agg(
        Jumlah_data=("harga","count"),
        Harga_rata_rata=("harga","mean"),
        Harga_terendah=("harga","min"),
        Harga_tertinggi=("harga","max"),
        Harga_terbaru=("harga","last"),
        Tanggal_terbaru=("tanggal","max"),
    ).reset_index()
    summary = summary.rename(columns={"kabupaten_kota":"Kabupaten/Kota"})
    for c in ["Harga_rata_rata","Harga_terendah","Harga_tertinggi","Harga_terbaru"]:
        summary[c] = summary[c].round(0).astype("Int64")
    st.dataframe(summary, use_container_width=True, hide_index=True,
        column_config={
            "Harga_rata_rata": st.column_config.NumberColumn("Rata-rata (Rp/kg)",format="Rp %d"),
            "Harga_terendah": st.column_config.NumberColumn("Terendah (Rp/kg)",format="Rp %d"),
            "Harga_tertinggi": st.column_config.NumberColumn("Tertinggi (Rp/kg)",format="Rp %d"),
            "Harga_terbaru": st.column_config.NumberColumn("Terbaru (Rp/kg)",format="Rp %d"),
            "Tanggal_terbaru": st.column_config.DateColumn("Tanggal terbaru",format="DD MMM YYYY"),
        })

with tab2:
    section("Pergerakan harga dari waktu ke waktu", "Gunakan grafik ini untuk melihat pola kenaikan dan penurunan harga tiap wilayah.")
    trend = filtered.groupby(["tanggal","kabupaten_kota"],as_index=False)["harga"].mean()
    fig = px.line(trend, x="tanggal", y="harga", color="kabupaten_kota", markers=True,
                  color_discrete_sequence=["#174c70","#219879","#f3ad4e","#e4775c","#8b7bc8"],
                  labels={"tanggal":"Tanggal","harga":"Harga (Rp/kg)","kabupaten_kota":"Wilayah"})
    fig.update_traces(line=dict(width=2.7), marker=dict(size=5))
    st.plotly_chart(style_chart(fig,440), use_container_width=True)
    c1,c2 = st.columns(2)
    with c1:
        section("Rata-rata harga per bulan")
        monthly = filtered.assign(bulan=filtered["tanggal"].dt.to_period("M").dt.to_timestamp()).groupby(["bulan","kabupaten_kota"],as_index=False)["harga"].mean()
        figm = px.bar(monthly,x="bulan",y="harga",color="kabupaten_kota",barmode="group",
                      labels={"bulan":"Bulan","harga":"Rata-rata harga (Rp/kg)","kabupaten_kota":"Wilayah"},
                      color_discrete_sequence=["#174c70","#219879","#f3ad4e","#e4775c","#8b7bc8"])
        st.plotly_chart(style_chart(figm,350),use_container_width=True)
    with c2:
        section("Sebaran harga")
        figb = px.box(filtered,x="kabupaten_kota",y="harga",color="kabupaten_kota",
                      labels={"kabupaten_kota":"Wilayah","harga":"Harga (Rp/kg)"},
                      color_discrete_sequence=["#174c70","#219879","#f3ad4e","#e4775c","#8b7bc8"])
        figb.update_layout(showlegend=False)
        st.plotly_chart(style_chart(figb,350),use_container_width=True)

with tab3:
    section("Peluang pasar berdasarkan selisih harga", "Wilayah dengan harga tercatat lebih tinggi dapat menjadi alternatif tujuan penjualan; pertimbangkan biaya angkut, susut, dan kualitas.")
    latest_all = (filtered.sort_values("tanggal").groupby("kabupaten_kota").tail(1)
                  .sort_values("harga",ascending=False).reset_index(drop=True))
    if len(latest_all) >= 2:
        best = latest_all.iloc[0]
        lowest = latest_all.iloc[-1]
        spread = int(best["harga"] - lowest["harga"])
        spread_pct = spread / lowest["harga"] * 100 if lowest["harga"] else 0
        p1,p2,p3 = st.columns(3)
        with p1: metric_card("Wilayah harga tertinggi", rupiah(best["harga"]), best["kabupaten_kota"])
        with p2: metric_card("Wilayah harga terendah", rupiah(lowest["harga"]), lowest["kabupaten_kota"])
        with p3: metric_card("Selisih harga tertinggi–terendah", rupiah(spread), f"Setara {spread_pct:.1f}% dari harga terendah")
        st.markdown(f'<div class="insight"><b>Indikasi peluang:</b> berdasarkan catatan terakhir masing-masing wilayah, harga tertinggi tercatat di <b>{best["kabupaten_kota"]}</b>, sedangkan harga terendah di <b>{lowest["kabupaten_kota"]}</b>. Selisih nominalnya {rupiah(spread)} per kg.</div>',unsafe_allow_html=True)
        st.markdown('<div class="warning"><b>Catatan keputusan:</b> selisih harga belum sama dengan keuntungan. Sebelum memilih pasar tujuan, hitung biaya transportasi, bongkar muat, retribusi, risiko kerusakan/susut, volume permintaan, dan kecepatan pembayaran.</div>',unsafe_allow_html=True)
    else:
        st.info("Pilih minimal dua wilayah untuk menghitung selisih harga.")
    section("Peringkat harga terbaru", "Peringkat berdasarkan tanggal data terakhir yang tersedia untuk tiap wilayah.")
    rank = latest_all.copy()
    rank.insert(0,"Peringkat",range(1,len(rank)+1))
    rank = rank.rename(columns={"kabupaten_kota":"Kabupaten/Kota","harga":"Harga terbaru (Rp/kg)","tanggal":"Tanggal data"})
    st.dataframe(rank[["Peringkat","Kabupaten/Kota","Harga terbaru (Rp/kg)","Tanggal data"]],use_container_width=True,hide_index=True,
                 column_config={"Harga terbaru (Rp/kg)":st.column_config.NumberColumn(format="Rp %d"),
                                "Tanggal data":st.column_config.DateColumn(format="DD MMM YYYY")})
    section("Simulasi sederhana biaya dan penerimaan", "Masukkan perkiraan biaya tambahan untuk melihat apakah selisih harga masih menarik.")
    s1,s2,s3 = st.columns(3)
    with s1: qty = st.number_input("Volume dijual (kg)",min_value=1,value=100,step=10)
    with s2: transport = st.number_input("Biaya angkut total (Rp)",min_value=0,value=150000,step=10000)
    with s3: other_cost = st.number_input("Biaya lain total (Rp)",min_value=0,value=50000,step=10000)
    if len(latest_all)>=2:
        gross = spread * qty
        net = gross - transport - other_cost
        a,b = st.columns(2)
        with a: metric_card("Potensi selisih kotor",rupiah(gross),f"{rupiah(spread)} × {qty} kg")
        with b: metric_card("Sisa setelah biaya tambahan",rupiah(net),"Simulasi, bukan jaminan keuntungan")
        if net > 0:
            st.success("Dalam simulasi ini, selisih harga masih lebih besar daripada biaya tambahan yang dimasukkan.")
        else:
            st.warning("Dalam simulasi ini, biaya tambahan sama dengan atau lebih besar daripada selisih harga.")

with tab4:
    section("Data harga cabai merah", "Tabel dapat diurutkan dan difilter. Data yang ditampilkan mengikuti filter wilayah dan periode.")
    display = filtered.sort_values(["tanggal","kabupaten_kota"],ascending=[False,True]).copy()
    display["tanggal"] = display["tanggal"].dt.date
    st.dataframe(display, use_container_width=True, hide_index=True,
        column_config={
            "tanggal": st.column_config.DateColumn("Tanggal",format="DD MMM YYYY"),
            "harga": st.column_config.NumberColumn("Harga (Rp/kg)",format="Rp %d"),
            "kabupaten_kota":"Kabupaten/Kota",
            "komoditas":"Komoditas",
            "satuan":"Satuan",
            "sumber_data":"Sumber data",
        })
    csv = display.to_csv(index=False).encode("utf-8-sig")
    st.download_button("⬇️ Unduh data hasil filter (CSV)",data=csv,
                       file_name="data_harga_cabai_sumut.csv",mime="text/csv")
    st.markdown('<div class="small-muted">Data contoh di dalam aplikasi diambil dari tabel SQL pada dokumen panduan yang diberikan. Periode data yang tersedia pada dokumen: 1 Desember 2025–27 Juli 2026, lima kota di Sumatera Utara.</div>',unsafe_allow_html=True)

# Footer
st.markdown("---")
st.markdown(
    '<div class="small-muted">🌶️ <b>CabaiSumut</b> · Sistem Informasi Harga dan Peluang Pasar Cabai Merah di Provinsi Sumatera Utara · '
    'Dashboard bersifat informatif; keputusan transaksi tetap perlu mempertimbangkan kondisi pasar aktual.</div>',
    unsafe_allow_html=True
)
