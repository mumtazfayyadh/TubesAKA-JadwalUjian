import gc
import math
import statistics
import sys
import time
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

N_MAKS = 10_000                        
sys.setrecursionlimit(N_MAKS + 1_000)  
WARNA = {"Iteratif": "#1F4A3A", "Rekursif": "#9A6F33"}
PATH_DATASET = Path(__file__).parent / "StudentsPerformance.csv"

def faktorial_iteratif(n: int) -> int:
    hasil = 1
    for i in range(2, n + 1):
        hasil *= i
    return hasil

def faktorial_rekursif(n: int) -> int:
    if n <= 1:
        return 1
    return n * faktorial_rekursif(n - 1)

ALGORITMA = {"Iteratif": faktorial_iteratif, "Rekursif": faktorial_rekursif}

def ukur_waktu(fungsi, n: int, ulang: int) -> tuple[int, float]:
    hasil = fungsi(n)
    gc_aktif = gc.isenabled()
    gc.disable()
    try:
        sampel = []
        for _ in range(ulang):
            mulai = time.perf_counter_ns()
            fungsi(n)
            sampel.append(time.perf_counter_ns() - mulai)
    finally:
        if gc_aktif:
            gc.enable()
    return hasil, statistics.median(sampel) / 1_000_000

def jumlah_digit_faktorial(n: int) -> int:
    return 1 if n <= 1 else int(math.lgamma(n + 1) / math.log(10)) + 1

def buat_daftar_n(awal: int, akhir: int, langkah: int) -> list[int]:
    daftar = list(range(awal, akhir + 1, langkah))
    if daftar[-1] != akhir:
        daftar.append(akhir)
    return daftar

def uji_satu_n(n: int, nama_algoritma: list[str], ulang: int) -> dict:
    baris = {"n": n, "Jumlah digit n!": jumlah_digit_faktorial(n)}
    hasil = {}
    for nama in nama_algoritma:
        try:
            hasil[nama], baris[f"{nama} (ms)"] = ukur_waktu(ALGORITMA[nama], n, ulang)
        except RecursionError:
            baris[f"{nama} (ms)"] = None
    if len(hasil) == 2:
        baris["Hasil sama"] = "Ya" if hasil["Iteratif"] == hasil["Rekursif"] else "Tidak"
    return baris

def susun_tabel(daftar_baris: list[dict]) -> pd.DataFrame:
    tabel = pd.DataFrame(daftar_baris)
    if {"Iteratif (ms)", "Rekursif (ms)"} <= set(tabel.columns):
        tabel["Rekursif / Iteratif"] = tabel["Rekursif (ms)"] / tabel["Iteratif (ms)"]
    return tabel

def ribuan(x: float, desimal: int = 0) -> str:
    return f"{x:,.{desimal}f}".replace(",", "_").replace(".", ",").replace("_", ".")

def html(kode: str) -> None:
    st.markdown(" ".join(b.strip() for b in kode.splitlines()), unsafe_allow_html=True)

@st.cache_data
def muat_dataset(sumber) -> pd.DataFrame:
    return pd.read_csv(sumber)

st.set_page_config(page_title="Uji Running Time · Faktorial", page_icon="📅",
                   layout="wide", initial_sidebar_state="collapsed")

html("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
:root{--ink:#17201C; --muted:#5E6A64; --line:#E2E6E1; --green:#1F4A3A; --green-2:#2B5E4A;
  --tint-2:#F3F7F4; --tan:#9A6F33;}
.stApp{background:#FFFFFF;}
.stApp, .stApp p, .stApp label, .stApp input, .stApp button, .stApp h1{
  font-family:'Plus Jakarta Sans',-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;}
header[data-testid="stHeader"], #MainMenu, footer, [data-testid="stToolbar"],
[data-testid="stDecoration"], [data-testid="stSidebarCollapsedControl"],
[data-testid="stHeaderActionElements"]{display:none!important;}
.block-container{max-width:1120px; padding-top:6rem!important; padding-bottom:4rem;}

.nav{position:fixed; top:0; left:0; right:0; z-index:999; height:64px; background:var(--green);
  display:flex; align-items:center; justify-content:center;}
.brand{width:100%; max-width:1120px; padding:0 1.5rem; display:flex; align-items:center; gap:.55rem;
  font-weight:700; font-size:17px; color:#fff;}
.brand svg{width:20px; height:20px;}
.brand .pill{font-size:12px; font-weight:600; background:rgba(255,255,255,.14); padding:.2rem .6rem; border-radius:999px;}

@keyframes naik{from{opacity:0; transform:translateY(14px);} to{opacity:1; transform:none;}}
.judul{margin:1rem 0 1.6rem; animation:naik .7s cubic-bezier(.2,.7,.2,1) both;}
.judul h1{font-size:clamp(1.9rem,3.6vw,2.7rem)!important; font-weight:800!important; letter-spacing:-.03em;
  line-height:1.15!important; color:var(--ink); margin:0 0 .5rem; padding:0!important;}
.judul p{font-size:1.05rem; color:var(--muted); margin:0!important; line-height:1.6;}

.stats{display:grid; grid-template-columns:repeat(auto-fit,minmax(200px,1fr)); gap:16px; margin:1.4rem 0;}
.stat{background:#fff; border:1px solid var(--line); border-radius:24px; padding:1.5rem 1.6rem;
  animation:naik .7s cubic-bezier(.2,.7,.2,1) both;}
.stat .l{font-size:14px; color:var(--muted); font-weight:500;}
.stat .v{font-size:2rem; font-weight:800; letter-spacing:-.03em; color:var(--ink); line-height:1.2; margin-top:.35rem;}
.stat .s{font-size:13px; color:var(--muted); margin-top:.25rem;}
.stat.green .v{color:var(--green);} .stat.tan .v{color:var(--tan);}

.st-key-panel_kontrol, .st-key-panel_grafik, .st-key-panel_tabel{
  background:#fff; border:1px solid var(--line); border-radius:24px; padding:1.6rem 1.7rem;
  animation:naik .7s cubic-bezier(.2,.7,.2,1) both;}
.st-key-panel_grafik, .st-key-panel_tabel{margin-top:1rem;}
.st-key-panel_kontrol label p{font-size:13px!important; font-weight:600!important; color:var(--muted)!important;}
.panel-t{font-size:1.2rem; font-weight:700; color:var(--ink); margin-bottom:.2rem;}
.panel-s{font-size:.93rem; color:var(--muted); margin-bottom:.4rem;}

.stButton button[kind="primary"], .stDownloadButton button{border-radius:999px!important;
  padding:.62rem 1.6rem!important; font-weight:600!important; transition:background .2s, transform .2s;}
.stButton button[kind="primary"]{background:var(--green)!important; border:none!important; color:#fff!important;}
.stButton button[kind="primary"]:hover{background:var(--green-2)!important; transform:translateY(-1px);}
.stDownloadButton button{background:#fff!important; color:var(--green)!important; border:1.5px solid var(--green)!important;}
.stDownloadButton button:hover{background:var(--tint-2)!important;}
[data-testid="stNumberInput"] input{border-radius:12px!important;}
.stDataFrame{border-radius:16px; overflow:hidden;}
</style>
""")

if PATH_DATASET.exists():
    df = muat_dataset(PATH_DATASET)
else:
    unggah = st.file_uploader("Dataset tidak ditemukan. Unggah StudentsPerformance.csv", type="csv")
    if unggah is None:
        st.stop()
    df = muat_dataset(unggah)

jumlah_baris = len(df)
n_dataset = sum(k.lower().endswith(" score") for k in df.columns)  

html("""
<div class="nav"><div class="brand">
  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
  <rect x="3" y="4" width="18" height="18" rx="3"/><path d="M16 2v4M8 2v4M3 10h18"/></svg>
  Jadwal Ujian<span class="pill">AKA</span>
</div></div>
""")

html("""
<div class="judul"><h1>Uji running time faktorial iteratif vs rekursif</h1>
<p>Aplikasi ini menghitung banyaknya kemungkinan susunan jadwal ujian untuk n mata kuliah dalam
satu hari (n!), lalu membandingkan running time algoritma faktorial iteratif dan rekursif
seiring bertambahnya n.</p></div>
""")

with st.container(key="panel_kontrol"):
    html(f'<div class="panel-t">Pengaturan uji</div>'
         f'<div class="panel-s">n = jumlah mata kuliah yang dijadwalkan. Setiap n diukur beberapa kali '
         f'dan diambil mediannya. Batas atas default mengikuti jumlah baris dataset '
         f'Students Performance in Exams ({ribuan(jumlah_baris)}).</div>')
    a, b = st.columns(2)
    pilihan = a.segmented_control("Algoritma", ["Bandingkan", "Iteratif", "Rekursif"],
                                  default="Bandingkan", key="algo") or "Bandingkan"
    mode = b.segmented_control("Mode ukuran masukan", ["Rentang", "Satu nilai n"],
                               default="Rentang", key="mode") or "Rentang"

    if mode == "Satu nilai n":
        c1, c2 = st.columns(2)
        daftar_n = [int(c1.number_input("n", 1, N_MAKS, n_dataset, 1))]
        ulang = int(c2.number_input("Pengulangan per n", 1, 1000, 10, 1))
        st.caption(f"n = {daftar_n[0]} akan diuji dengan {ulang}× pengulangan.")
    else:
        c1, c2, c3, c4 = st.columns(4)
        n_awal = int(c1.number_input("n awal", 1, N_MAKS, 1, 1))
        n_akhir = int(c2.number_input("n akhir", 1, N_MAKS, min(jumlah_baris, N_MAKS), 1))
        langkah = int(c3.number_input("Langkah", 1, N_MAKS, 50, 1))
        ulang = int(c4.number_input("Pengulangan per n", 1, 1000, 10, 1))
        if n_akhir < n_awal:
            st.error("n akhir harus lebih besar atau sama dengan n awal.")
            st.stop()
        daftar_n = buat_daftar_n(n_awal, n_akhir, langkah)
        st.caption(f"{len(daftar_n)} ukuran masukan akan diuji: {daftar_n[0]} sampai {daftar_n[-1]}, "
                   f"masing-masing {ulang}× pengulangan.")

    jalan = st.button("Jalankan pengujian", type="primary")

if jalan:
    algo_dipakai = list(ALGORITMA) if pilihan == "Bandingkan" else [pilihan]
    baris = []
    progres = st.progress(0.0, text="Menjalankan pengujian…")
    for idx, n in enumerate(daftar_n):
        baris.append(uji_satu_n(n, algo_dipakai, ulang))
        progres.progress((idx + 1) / len(daftar_n), text=f"n = {ribuan(n)}")
    progres.empty()
    st.session_state["hasil_df"] = susun_tabel(baris)
    st.session_state["ulang"] = ulang

if "hasil_df" in st.session_state:
    hasil_df = st.session_state["hasil_df"]
    ulang_hasil = st.session_state["ulang"]
    kolom_waktu = [k for k in hasil_df.columns if k.endswith("(ms)")]
    terakhir = hasil_df.iloc[-1]

    kartu = [f'<div class="stat"><div class="l">n terbesar diuji</div>'
             f'<div class="v">{ribuan(terakhir["n"])}</div>'
             f'<div class="s">n! memiliki {ribuan(terakhir["Jumlah digit n!"])} digit</div></div>']
    for k in kolom_waktu:
        nama = k.replace(" (ms)", "")
        teks = "melebihi batas rekursi" if pd.isna(terakhir[k]) else f"{ribuan(terakhir[k], 3)} ms"
        kelas = "green" if nama == "Iteratif" else "tan"
        kartu.append(f'<div class="stat {kelas}"><div class="l">{nama} pada n terbesar</div>'
                     f'<div class="v">{teks}</div>'
                     f'<div class="s">median dari {ulang_hasil}× pengulangan</div></div>')
    if "Rekursif / Iteratif" in hasil_df:
        kartu.append(f'<div class="stat"><div class="l">Median rasio waktu</div>'
                     f'<div class="v">{ribuan(hasil_df["Rekursif / Iteratif"].median(), 2)}×</div>'
                     f'<div class="s">rekursif dibanding iteratif</div></div>')
    html(f'<div class="stats">{"".join(kartu)}</div>')

    with st.container(key="panel_grafik"):
        html('<div class="panel-t">Grafik running time</div>'
             '<div class="panel-s">Sumbu X: ukuran masukan n · Sumbu Y: median waktu eksekusi (ms).</div>')
        panjang = (hasil_df.melt(id_vars="n", value_vars=kolom_waktu, var_name="Algoritma", value_name="ms")
                   .dropna())
        panjang["Algoritma"] = panjang["Algoritma"].str.replace(" (ms)", "", regex=False)
        dipakai = [a for a in WARNA if a in set(panjang["Algoritma"])]
        grafik = (
            alt.Chart(panjang)
            .mark_line(strokeWidth=3, point=alt.OverlayMarkDef(size=45, filled=True))
            .encode(
                x=alt.X("n:Q", title="Ukuran masukan n"),
                y=alt.Y("ms:Q", title="Running time (ms)"),
                color=alt.Color("Algoritma:N",
                                scale=alt.Scale(domain=dipakai, range=[WARNA[a] for a in dipakai]),
                                legend=alt.Legend(orient="top", title=None, symbolType="circle")),
                tooltip=[alt.Tooltip("Algoritma:N"), alt.Tooltip("n:Q", title="n"),
                         alt.Tooltip("ms:Q", title="Waktu (ms)", format=".6f")],
            )
            .properties(height=400)
            .configure(font="Plus Jakarta Sans", background="#FFFFFF")
            .configure_axis(gridColor="#EEF1ED", domain=False, tickColor="#E2E6E1",
                            labelColor="#5E6A64", titleColor="#5E6A64", titleFontWeight=500,
                            labelFontSize=12, titleFontSize=12)
            .configure_legend(labelColor="#17201C", labelFontSize=13)
            .configure_view(strokeWidth=0)
        )
        st.altair_chart(grafik, theme=None)

    with st.container(key="panel_tabel"):
        html('<div class="panel-t">Tabel perbandingan</div>'
             '<div class="panel-s">Hasil pengukuran nyata di perangkat ini; angka akan sedikit '
             'berbeda di setiap eksekusi.</div>')
        konfigurasi = {k: st.column_config.NumberColumn(k, format="%.6f") for k in kolom_waktu}
        konfigurasi["Rekursif / Iteratif"] = st.column_config.NumberColumn("Rekursif / Iteratif", format="%.2f×")
        st.dataframe(hasil_df, hide_index=True, column_config=konfigurasi)
        st.download_button("Unduh hasil (CSV)", hasil_df.to_csv(index=False).encode("utf-8"),
                           file_name="hasil_running_time.csv", mime="text/csv")
