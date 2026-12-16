import gc
import math
import statistics
import sys
import time
from pathlib import Path

import pandas as pd
import streamlit as st

N_MAKS = 10_000                      
sys.setrecursionlimit(N_MAKS + 1_000)  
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

@st.cache_data
def muat_dataset(sumber) -> pd.DataFrame:
    return pd.read_csv(sumber)


st.set_page_config(page_title="Uji Running Time · Faktorial", page_icon="📅", layout="wide")

if PATH_DATASET.exists():
    df = muat_dataset(PATH_DATASET)
else:
    unggah = st.file_uploader("Dataset tidak ditemukan. Unggah StudentsPerformance.csv", type="csv")
    if unggah is None:
        st.stop()
    df = muat_dataset(unggah)

jumlah_baris = len(df)
n_dataset = sum(k.lower().endswith(" score") for k in df.columns) 

st.title("Uji running time faktorial iteratif vs rekursif")
st.write("Aplikasi ini menghitung banyaknya kemungkinan susunan jadwal ujian untuk n mata kuliah dalam "
         "satu hari (n!), lalu membandingkan running time algoritma faktorial iteratif dan rekursif "
         "seiring bertambahnya n.")

with st.container(border=True):
    st.subheader("Pengaturan uji")
    st.caption(f"n = jumlah mata kuliah yang dijadwalkan. Setiap n diukur beberapa kali dan diambil "
               f"mediannya. Batas atas default mengikuti jumlah baris dataset "
               f"Students Performance in Exams ({ribuan(jumlah_baris)}).")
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
    kolom_waktu = [k for k in hasil_df.columns if k.endswith("(ms)")]

    st.subheader("Tabel perbandingan")
    konfigurasi = {k: st.column_config.NumberColumn(k, format="%.6f") for k in kolom_waktu}
    konfigurasi["Rekursif / Iteratif"] = st.column_config.NumberColumn("Rekursif / Iteratif", format="%.2f×")
    st.dataframe(hasil_df, hide_index=True, column_config=konfigurasi)
    st.download_button("Unduh hasil (CSV)", hasil_df.to_csv(index=False).encode("utf-8"),
                       file_name="hasil_running_time.csv", mime="text/csv")
