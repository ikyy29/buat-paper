# 4. Hasil dan Pembahasan

## A. Lingkungan Pengujian

Pengujian fungsional dan negatif dilakukan menggunakan peramban Google Chrome dengan ekstensi MetaMask pada jaringan uji Ethereum Sepolia (*chainId* 11155111). *Smart contract* *VoxCampus.sol* dikompilasi dengan Solidity versi 0.8.26 dan di-deploy melalui Remix IDE (*Browser Extension - MetaMask*) ke alamat kontrak 0x1d305eFc3791cFe5BCd4fD2A222bC63bB67e3fDb. Pengujian memisahkan dua akun dompet publik: *Account 1* (0x8098A4843A328F6FD55975Ae2275FF6E54c692e2) sebagai *deployer* sekaligus admin, serta *Account 2* (0x237Bc301AC29D591077d96323aFBC6C4fAF2d0a2) sebagai mahasiswa pelapor. Antarmuka web berbasis *ethers.js* v6 (*^6.13.0*) dijalankan pada server pengembangan lokal Vite (*^7.0.0*) di *http://localhost:5173/*. Pada awal pengujian, papan laporan berada dalam kondisi kosong dengan jumlah entri nol.

## B. Hasil Pengujian Fungsional dan Negatif

Pengujian mencakup 12 skenario yang menggabungkan alur normal (pembacaan tanpa dompet, koneksi MetaMask, pengiriman dua laporan, peralihan akun, pembaruan status, serta verifikasi riwayat) dan alur negatif (pembatalan transaksi, masukan kosong dan melebihi 280 byte, peralihan ke Ethereum Mainnet, upaya memundurkan status, serta pemanggilan langsung fungsi admin oleh akun non-admin di Remix). Seluruh hasil eksekusi dari 12 skenario tersebut dirangkum pada **Table III** (dapat disusun melebar dua kolom saat tata letak dokumen akhir bila diperlukan).

**Table III.** Ringkasan Hasil Pengujian 12 Skenario Fungsional dan Negatif

| No | Skenario Pengujian | Hasil Diharapkan | Status |
| :--- | :--- | :--- | :--- |
| 1 | Buka halaman tanpa menghubungkan dompet | Papan terbaca bebas gas; peran tampil *Pengunjung (baca saja)* | Berhasil |
| 2 | Hubungkan MetaMask (*Account 2*) | Akun, jaringan *sepolia* (11155111), dan peran Mahasiswa tampil | Berhasil |
| 3 | Kirim laporan pertama (*Fasilitas*) | Konfirmasi MetaMask sukses; laporan #0 muncul berstatus *Pending* | Berhasil |
| 4 | Kirim laporan kedua (*Pungli*) | Total laporan menjadi 2; laporan #1 muncul berstatus *Pending* | Berhasil |
| 5 | Tolak transaksi di MetaMask | Pesan *"user rejected action"*; jumlah laporan tetap | Berhasil |
| 6 | Masukan kosong dan melebihi 280 byte | Form menolak isi kosong; pesan wajib 1 sampai 280 byte muncul | Berhasil |
| 7 | Pindah jaringan MetaMask ke Mainnet | Baris jaringan tampil *mainnet* (1); koneksi ditolak karena bukan Sepolia | Berhasil |
| 8 | Ganti akun ke *Account 1* (admin) | Pesan akun berubah muncul; hubungkan ulang menampilkan panel admin | Berhasil |
| 9 | Admin ubah status laporan #0 ke *Diproses* | Transaksi sukses; lencana *Diproses* dan catatan admin tampil | Berhasil |
| 10 | Admin mencoba mundurkan status ke *Pending* | Ditolak kontrak dengan pesan *"Status hanya boleh maju"* | Berhasil |
| 11 | Non-admin panggil *ubahStatus* di Remix | Eksekusi *revert* dengan pesan *"Bukan admin"* meski UI dilewati | Berhasil |
| 12 | Verifikasi riwayat MetaMask dan Etherscan | *Deploy* dan seluruh transaksi berhasil tercatat beserta *hash* | Berhasil |

Dari keseluruhan 12 kasus uji, setiap skenario berjalan sesuai rancangan. Empat operasi pengubah *state* yang berhasil masuk blok Sepolia tercatat secara permanen beserta *hash* transaksinya pada **Table IV** (penulisan *hash* disingkat empat karakter awal dan empat karakter akhir; *hash* lengkap diverifikasi di Sepolia Etherscan). Sebaliknya, seluruh skenario negatif—yakni skenario 5, 6, 7, 10, dan 11—berhasil ditolak di lapisan antarmuka, dompet, ataupun estimasi eksekusi kontrak sehingga tidak membentuk transaksi sukses dan tidak memiliki *hash* perubahan *state* *on-chain*.

**Table IV.** Daftar Hash Transaksi Berhasil pada Jaringan Uji Sepolia

| Jenis Transaksi | Akun Pengirim | Hash Transaksi (Ringkas) |
| :--- | :--- | :--- |
| *Deploy* kontrak *VoxCampus* | *Account 1* (Admin) | 0x1cdb...800a |
| *kirimLaporan* (*Fasilitas*, #0) | *Account 2* (Pelapor) | 0xbe56...a08b |
| *kirimLaporan* (*Pungli*, #1) | *Account 2* (Pelapor) | 0xb9dd...cd1f |
| *ubahStatus* (#0 → *Diproses*) | *Account 1* (Admin) | 0xe7bd...27bc |

## C. Bukti Visual

Verifikasi terbuka atas transaksi tulis yang berhasil ditunjukkan pada **Fig. 2** melalui halaman detail transaksi Sepolia Etherscan untuk *hash* 0xe7bd...27bc (skenario 9 dan 12). Tangkapan layar memperlihatkan status *Success* pada blok 12158183, alamat pengirim *Account 1* (admin), alamat kontrak tujuan 0x1d305eFc3791cFe5BCd4fD2A222bC63bB67e3fDb, serta rincian biaya gas yang dibayarkan dalam SepoliaETH.

![Bukti transaksi berhasil di Sepolia Etherscan](../gambar/fig2_etherscan.png)

**Fig. 2.** Bukti transaksi *ubahStatus* berstatus *Success* pada Sepolia Etherscan (blok 12158183, *hash* 0xe7bd...27bc).

Selanjutnya, tampilan antarmuka web VoxCampus setelah pembaruan tata letak (penambahan bilah navigasi, bagian *hero*, kartu ringkasan, dan mode terang/gelap tanpa mengubah logika *main.js*) ditunjukkan pada **Fig. 3**.

[PERLU DIISI: simpan tangkapan layar tampilan antarmuka terbaru ke berkas paper/gambar/fig3_antarmuka.png]

**Fig. 3.** Tampilan antarmuka setelah pembaruan (data uji di jaringan Sepolia).

Adapun bukti penegakan pengendalian akses pada lapisan *smart contract* diperlihatkan pada **Fig. 4** (skenario 11). Ketika *Account 2* (non-admin) mencoba memanggil *ubahStatus* secara langsung melalui Remix IDE tanpa melewati antarmuka web, estimasi eksekusi langsung gagal (*Gas estimation failed*) dengan alasan *revert* *"Bukan admin"* sesuai *modifier hanyaAdmin*.

![Pesan penolakan Bukan admin di Remix IDE](../gambar/fig4_revert_bukan_admin.png)

**Fig. 4.** Penolakan eksekusi (*revert*) *"Bukan admin"* saat akun non-admin memanggil *ubahStatus* langsung melalui Remix IDE.

## D. Pembahasan

### 1) Perbandingan Jalur Baca dan Jalur Tulis

Hasil pengujian menegaskan perbedaan mendasar antara operasi baca (*view*) dan operasi tulis pada DApp Ethereum. Saat halaman dibuka tanpa dompet pada skenario 1, seluruh data papan langsung tampil tanpa memunculkan konfirmasi MetaMask dan tanpa biaya. Sebaliknya, pemanggilan *kirimLaporan* (skenario 3–4) dan *ubahStatus* (skenario 9) selalu memicu jendela persetujuan MetaMask, memerlukan biaya gas SepoliaETH, dan baru memperbarui tampilan papan setelah blok terkonfirmasi. Rincian perbandingan kedua jalur disajikan pada **Table V**.

**Table V.** Perbandingan Jalur Baca dan Jalur Tulis pada VoxCampus

| Aspek | Jalur Baca (*view*) | Jalur Tulis (Transaksi) |
| :--- | :--- | :--- |
| Mekanisme RPC | *eth_call* lokal pada node | Transaksi bertanda tangan (*eth_sendTransaction*) |
| Dampak *state* | *Read-only* (tidak mengubah *storage*) | Mengubah *storage* kontrak di blok |
| Biaya gas & dompet | Gratis; tanpa dompet lewat RPC publik | Butuh gas SepoliaETH dan konfirmasi MetaMask |
| Objek *ethers.js* | *Provider* (*JsonRpcProvider* / *BrowserProvider*) | *Signer* (tanda tangan digital ECDSA) |
| Waktu respons | Cepat (mengikuti latensi RPC) | Menunggu *tx.wait()* (~12 detik per blok Sepolia) |

### 2) Validasi Dua Lapis

Pengujian negatif memperlihatkan bahwa validasi antarmuka semata tidak cukup untuk menjamin integritas sistem dan harus dipasangkan dengan pemeriksaan *on-chain*. Pada skenario 6, validasi lapis pertama di sisi klien (atribut *required* HTML dan perhitungan *byteLen* berbasis *TextEncoder* di *main.js*) langsung mencegah pengiriman masukan kosong atau teks melampaui 280 byte sebelum transaksi menyentuh dompet, sehingga menghemat waktu serta biaya gas pengguna. Apabila pemeriksaan klien dilewati, pernyataan *require* di dalam *VoxCampus.sol* tetap menjadi pertahanan terakhir. Pada skenario 5, pembatalan pengguna pada jendela konfirmasi MetaMask ditangkap oleh *pesanError()* sebagai *user rejected action* tanpa mengubah *state* kontrak dan tanpa menghabiskan gas.

### 3) Keamanan Kontrol Akses dan Sisi Klien

Otonomi penegakan aturan pada *smart contract* [3] terbukti pada dua skenario negatif krusial. Pada skenario 11 (**Fig. 4**), penyembunyian panel admin di antarmuka tidak dapat diakali karena *modifier hanyaAdmin* menolak pemanggilan langsung *ubahStatus* dari akun non-admin di Remix. Pada skenario 10, percobaan admin memundurkan status laporan #0 dari *Diproses* kembali ke *Pending* ditolak oleh kontrak dengan pesan *"Status hanya boleh maju"*, mencegah upaya penyembunyian riwayat tindak lanjut. Di sisi klien, pemaparan seluruh isi laporan publik menggunakan properti *textContent* alih-alih *innerHTML* mencegah injeksi skrip (*Cross-Site Scripting* atau XSS) agar karakter HTML dari masukan publik selalu ditampilkan sebagai teks biasa.

### 4) Pseudonim Bukan Anonim dan Keterbukaan Data On-Chain

Meskipun *VoxCampus.sol* tidak menyimpan nama atau NIM, pengujian dan penelaahan literatur privasi *blockchain* [6][7] menegaskan bahwa sistem ini bersifat **pseudonim**, bukan anonim mutlak. Alamat dompet pelapor, waktu pencatatan, dan seluruh teks laporan tersimpan terbuka serta permanen pada buku besar publik. Apabila alamat pelapor pernah digunakan pada layanan lain atau menerima pendanaan dari sumber yang terikat identitas nyata (seperti bursa ber-KYC), keterkaitan alamat tetap berpotensi diungkap melalui analisis graf transaksi [7]. Selain itu, sifat permanen data menimbulkan risiko bila pelapor menuliskan informasi pribadi atau muatan fitnah, yang tidak dapat dihapus dan berpotensi berbenturan dengan hak penghapusan data pribadi [6][7]. Sebagai mitigasi awal, formulir menampilkan peringatan permanensi data dan anjuran memakai dompet terpisah, sedangkan pada penerapan produksi disarankan menyimpan teks sensitif secara *off-chain* dan hanya mencatat *hash* integritasnya di rantai.

### 5) Risiko Admin Tunggal

Pada desain saat ini, kendali tindak lanjut bergantung sepenuhnya pada satu alamat dompet *admin* yang ditetapkan saat *deployment*. Jika kunci privat alamat tersebut bocor, hilang, atau pengelola tidak responsif, pembaruan status pengaduan dapat disalahgunakan ataupun terhenti permanen. Pada implementasi nyata di lingkungan kampus, otoritas pembaruan status perlu dialihkan ke skema dompet multi-tanda tangan (*multisig*) sehingga perubahan status mensyaratkan persetujuan beberapa pejabat berwenang. Selain itu, biaya penyimpanan teks pada jaringan publik menjadi pembatas alami terhadap spam, dan penggunaan solusi *Layer-2 Rollup* dapat dipertimbangkan untuk menekan biaya gas pada skala produksi.

## E. Keterbatasan Penelitian

Hasil penelitian ini memiliki empat keterbatasan yang perlu diperhatikan sebelum diadopsi secara operasional. Pertama, seluruh *deployment* dan pengujian dijalankan pada jaringan uji Ethereum Sepolia (*testnet*), sehingga sifat kekekalan catatan hanya berlaku selama jaringan uji tersebut tetap hidup dan tidak setara dengan jaminan keamanan ekonomi jaringan utama (*mainnet*). Kedua, kontrak menerapkan model admin tunggal tanpa mekanisme pemindahan kepemilikan (*ownership transfer*) maupun *multisig*. Ketiga, evaluasi dilakukan secara manual pada 12 skenario fungsional dan negatif tanpa uji beban (*load testing*), pengukuran latensi skala besar, maupun audit keamanan formal terhadap *bytecode* kontrak [4]. Keempat, pembaruan tata letak antarmuka web dilakukan setelah rangkaian pengujian 12 skenario selesai, meskipun berkas logika *main.js* dan kontrak *VoxCampus.sol* tetap dipertahankan sama.
