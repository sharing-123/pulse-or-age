# PROTOKOL Topik 5 (dibekukan; lihat BEKU.txt)
Judul kerja: Heart rate versus AI-derived ECG age for all-cause mortality from the same 12-lead ECG.
Bukan praregistrasi: tidak didaftarkan di OSF sebelum data dibuka. Sebut "protokol dikunci dengan hash".

## Pengetahuan sebelum pembekuan
Pilot memakai 3.966 dewasa (162 kematian) dari bagian 2 CODE-15%. Seluruh bagian 2 dikeluarkan dari analisis ini. Tabel exams.csv CODE-15% (usia, usia EKG AI, kematian) sudah pernah dibuka: jumlah kematian per bagian sudah dilihat. Denyut dari bagian selain 2 belum dihubungkan dengan kematian. Tabel SaMi-Trop sudah diunduh dan nama kolomnya dilihat; jumlah pasien dan kematian diketahui dari publikasi. EKG SaMi-Trop belum diunduh.

## Data
- Pengembangan (melatih koefisien): CODE-15% bagian 0 (531 kematian dewasa menurut tabel).
- Uji internal: CODE-15% bagian 1, 3, 4 (sekitar 1.557 kematian). Analisis utama dijalankan sekali, setelah ketiganya selesai.
- Bagian 17 hanya untuk menguji pipeline.
- Eksternal: SaMi-Trop, satu kali, setelah model beku. Duplikat dengan CODE-15% dibuang (dicari lewat usia EKG AI, usia, seks yang identik; lalu bentuk gelombang bila bagiannya terunduh). Harapan 4 duplikat menurut Ganie 2026.
- Inklusi: usia >=18, waktu tindak lanjut >0, status kematian ada (EKG pertama pasien), denyut terukur.
- Denyut terukur: rekaman >=5 detik, >=3 QRS, 25-220/menit, koefisien variasi RR <=1. Yang tak terukur dikeluarkan dan dilaporkan jumlah serta mortalitasnya.

## Prediktor
- Denyut: 60/median RR, detektor `ekg.py` (dikembangkan hanya pada bagian 2).
- Usia EKG AI: kolom nn_predicted_age resmi (Lima 2021); dipakai sebagai selisih (usia AI - usia).
- Spline kubik terbatas 4 simpul pada persentil 5, 35, 65, 95 data pengembangan, untuk usia, denyut, dan selisih usia (derajat bebas denyut dan AI sama: 3).

## Model Cox (Efron), dilatih di pengembangan, tidak dilatih ulang
M0 usia+seks; M_HR = M0+denyut; M_AI = M0+selisih usia AI; M_both = semuanya.

## Ukuran utama
Delta C = C(M_HR) - C(M_AI), Harrell, di uji internal. IK95 persentil bootstrap pasien berpasangan 2.000 kali, seed 20261225. Hipotesis: >0.
- Berhasil bila batas bawah IK95 >0. Bila batas atas <0, AI lebih baik. Selain itu tidak pasti.
- Delta C minimal yang dianggap bermakna: 0,010. Bila IK95 di atas 0 tetapi titik <0,010, sebut "berbeda tetapi kecil".
- Ukuran eksternal yang sama di SaMi-Trop, diuji sesudah internal (hierarkis). Aturan simpul: batas bawah >0 = terkonfirmasi; batas atas <0 = terbalik; lainnya = "tidak pasti", tidak boleh ditulis sebagai setara. Ketidakunggulan AI atas denyut hanya disebut bila batas bawah > -0,020.

## Daya (dari pilot, hasil/00_daya.txt)
SE Delta C 0,0085 pada 162 kematian. Untuk daya 90% pada delta 0,010 perlu sekitar 1.218 kematian; bagian 1, 3, 4 memuat sekitar 1.557 (daya 90% pada delta 0,0089). SaMi-Trop (104 kematian): daya 62% pada delta 0,024 dan 16% pada 0,010. Jadi hasil eksternal kemungkinan tidak pasti, dan itu bukan kegagalan replikasi maupun bukti kesetaraan.

## Sekunder
1. C tiap model dan nilai tambah timbal balik (M_both-M_HR, M_both-M_AI, M_HR-M0, M_AI-M0).
2. AUC IPCW 1, 2, 5 tahun (SaMi: 1, 2); Brier.
3. Kalibrasi 2 dan 5 tahun: teramati/diharapkan (KM), kemiringan, kurva desil.
4. Kurva keputusan 2 dan 5 tahun; ambang 1-20%.
5. HR per SD linear dan kurva spline denyut; uji nonlinear (Wald). Di SaMi-Trop kurva dilatih ulang hanya untuk menggambarkan bentuk (kemungkinan U).
6. Subkelompok ditetapkan: EKG normal; tanpa AF/RBBB/LBBB/blok AV1; denyut 50-100; tanpa kematian/sensor tahun pertama (landmark 1 tahun); seks; usia <60 dan >=60. Koefisien model beku yang sama; IK95 bootstrap 500 kali.
7. Pembanding deep learning terbitan: C 0,842 internal, 0,797 eksternal (Ganie 2026). Bukan head-to-head di internal karena pembagian pasiennya berbeda; laporkan apa adanya bila model sederhana kalah.

## Sensitivitas
Denyut rata-rata RR; hanya rekaman yang kedua metode denyutnya cocok dalam 10%; model linear; usia AI mentah alih-alih selisih; kategori selisih +-8 tahun (Lima 2021); per bagian data; C Uno terpotong 5 tahun diwakili AUC IPCW; usia AI saja vs denyut saja tanpa usia kronologis; plasebo: denyut dan selisih diacak antar pasien (50 kali).

## Validasi denyut
Sensitivitas/spesifisitas terhadap label ST (>100) dan SB (<50 atau <60, dilihat dari sebaran) CODE-15%; kesepakatan dengan metode autokorelasi; periksa visual 100 EKG acak (seed 5) bagian 0.

## Larangan
Tidak menala ulang setelah melihat hasil uji. Tidak menghidupkan sudut QRS-T. Perubahan dicatat di AMANDEMEN.md.
