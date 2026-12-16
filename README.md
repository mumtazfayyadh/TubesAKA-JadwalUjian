# Jadwal Ujian n! — Faktorial Iteratif vs Rekursif

Tugas Besar mata kuliah **Analisis Kompleksitas Algoritma** (Semester Ganjil 2026/2027).

Aplikasi web untuk menghitung banyaknya kemungkinan susunan jadwal ujian n mata kuliah dalam satu hari (**n!**) dan membandingkan *running time* algoritma faktorial **iteratif** dan **rekursif** seiring bertambahnya n.

## Anggota

|           Nama           |     NIM      |
|--------------------------|--------------|
| Abdullah Mumtaz Fayyadh  | 103012680040 |
| Muh Zayyan Al Thaaf Nur  | 103012680050 |

## Studi kasus dan dataset

Dataset: [Students Performance in Exams](https://www.kaggle.com/datasets/spscientist/students-performance-in-exams) (Kaggle), 1.000 baris siswa dengan nilai 3 mata ujian (Math, Reading, Writing).

- **Kasus:** 3 mata ujian dalam satu hari → 3! = 6 susunan jadwal (nilai n default pada mode "Satu nilai n").
- **Skala pengujian:** n diperbesar bertahap; batas atas default mengikuti jumlah baris dataset (1.000).

## Algoritma

| | Iteratif | Rekursif |
|---|---|---|
| Ide | n! = 1 × 2 × … × n | n! = n × (n − 1)!, basis 1! = 1 |
| Kompleksitas waktu | Θ(n) | T(n) = T(n − 1) + c = Θ(n) |
| Ruang tambahan | O(1) | Θ(n) (*call stack*) |

Keduanya melakukan n − 1 perkalian. Implementasi ada di bagian `ALGORITMA` pada `app.py`.

## Fitur

1. Antarmuka web (Streamlit).
2. Pilihan algoritma: Iteratif, Rekursif, atau Bandingkan keduanya.
3. Ukuran masukan: satu nilai n, atau rentang (n awal, n akhir, langkah), plus jumlah pengulangan.
4. Tabel *running time* dengan verifikasi bahwa hasil kedua algoritma identik; dapat diunduh sebagai CSV.
5. Grafik *running time* terhadap ukuran masukan n.

## Cara menjalankan

Butuh Python 3.10 atau lebih baru.

```bash
py -m pip install -r requirements.txt
py -m streamlit run app.py
```

Aplikasi terbuka di `http://localhost:8501`.

## Metode pengukuran

`time.perf_counter_ns()`, 1 kali pemanasan, median dari beberapa pengulangan per n (default 10), *garbage collector* dinonaktifkan selama pengukuran. Batas rekursi Python dinaikkan menjadi 11.000 agar rekursi sampai n = 10.000 dapat diuji. Angka *running time* bergantung pada perangkat dan akan sedikit berbeda di setiap eksekusi.
