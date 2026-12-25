# AMANDEMEN (perubahan setelah pembekuan 25 Des 2026 13:41)
1. **Aturan duplikat SaMi-Trop.** Waktu: 25 Des 2026, sesudah hasil internal terlihat, SEBELUM hasil (kematian, C) SaMi-Trop dihitung.
   Protokol menulis usia EKG AI, usia, dan seks yang "identik". Kode beku memakai toleransi (selisih usia EKG AI <0,0001; usia +-1 tahun) dan membuang 64 pasien.
   Dari 18 pasangan dalam toleransi yang gelombangnya tersedia (bagian 0, 1, 3, 4), tidak satu pun duplikat (korelasi silang maks 0,64), jadi hampir semuanya kebetulan.
   Dengan kecocokan identik tersisa tepat 4 pasien, sama dengan jumlah pada Ganie 2026. Analisis eksternal utama membuang 4; versi kode beku (64 dibuang) dilaporkan sebagai sensitivitas.
   Keempatnya tidak dapat dipastikan lewat gelombang karena bagian CODE-15% terkait (7, 8, 12, 14) tidak diunduh.
2. **Analisis post hoc** (skrip/09_posthoc.py). Waktu: SESUDAH hasil internal dan eksternal dilihat. Alasan: Delta C antar bagian CODE-15% tampak berbeda (bagian 4 jauh lebih besar) dan batas bawah IK utama 0,0001.
   Isi: uji heterogenitas antar bagian, buang satu bagian, 10 benih bootstrap lain, tahun pertama saja. Ukuran utama tidak diubah. Di naskah ditandai post hoc.
   Ditambah: 29 rekaman uji yang gelombangnya identik dengan pasien lain dibuang (skrip/x_dobel.py, hasil/rekaman_dobel.txt); ΔC 0,0063, kematian tetap 1.548.
