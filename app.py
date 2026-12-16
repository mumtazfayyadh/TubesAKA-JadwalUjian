import gc
import math
import statistics
import sys
import time

import pandas as pd

N_MAKS = 10_000                        
sys.setrecursionlimit(N_MAKS + 1_000)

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
