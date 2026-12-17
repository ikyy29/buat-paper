# 3. Desain dan Implementasi Sistem

## A. Arsitektur Sistem dan Pemisahan Peran

**VoxCampus** memakai satu kontrak tunggal sebagaimana mayoritas DApp pada [5], dengan klien berinteraksi langsung ke kontrak tanpa server basis data. Kontrak di-deploy ke jaringan uji publik Ethereum Sepolia (*chainId* 11155111) karena instansi kontrak pada simulasi lokal seperti Remix VM hanya hidup sementara di memori peramban dan tidak dapat diakses antarmuka web eksternal. Melalui *deployment* ke Sepolia, kontrak memperoleh alamat *on-chain* tetap yang dapat dihubungi melalui protokol JSON-RPC.

Sistem membagi pengguna ke dalam tiga peran berdasarkan kepemilikan dompet dan otorisasi *on-chain*. **Pengunjung** membaca papan transparansi, menyaring laporan, dan melihat catatan tindak lanjut tanpa dompet melalui jalur baca bebas gas pada RPC publik (*ethereum-sepolia-rpc.publicnode.com*). **Mahasiswa (Pelapor)** menghubungkan MetaMask pada jaringan Sepolia untuk mengirim pengaduan baru serta memantau daftar *Laporan Saya* memakai alamat dompet sebagai pengenal **pseudonim** tanpa nama maupun NIM [6][7]. **Admin** merupakan alamat pengirim transaksi *deployment* kontrak yang berwenang memajukan status tindak lanjut dan menuliskan catatan resmi.

![Arsitektur sistem VoxCampus](../gambar/fig1_arsitektur.png)

**Fig. 1.** Arsitektur sistem VoxCampus yang memisahkan jalur baca publik bebas gas dan jalur tulis bertanda tangan MetaMask pada Ethereum Sepolia.

Alur komunikasi antara lapisan pengguna, antarmuka web, jalur baca dan tulis, *smart contract*, serta penjelajah blok ditunjukkan pada **Fig. 1**. Kunci privat (*private key*) dan *seed phrase* tetap dikelola oleh MetaMask dan tidak pernah disimpan pada kode sumber frontend.

## B. Perancangan dan Implementasi Smart Contract

Logika *on-chain* ditulis pada berkas *VoxCampus.sol* menggunakan Solidity 0.8.26 berlisensi MIT dan di-deploy lewat Remix IDE (*Browser Extension - MetaMask*). Pada pengujian Bagian 4, *Account 1* (0x8098A4843A328F6FD55975Ae2275FF6E54c692e2) bertindak sebagai admin sekaligus *deployer* yang menghasilkan alamat kontrak 0x1d305eFc3791cFe5BCd4fD2A222bC63bB67e3fDb di Sepolia, sedangkan *Account 2* (0x237Bc301AC29D591077d96323aFBC6C4fAF2d0a2) berperan sebagai mahasiswa pelapor.

Variabel negara *admin* bertipe *address public* ditetapkan melalui *constructor* dari *msg.sender*. Status dan kategori didefinisikan lewat enumerasi *Status* (*Pending*, *Diproses*, *Selesai*) dan *Kategori* (*Fasilitas*, *Pungli*, *Akademik*, *Lainnya*). Setiap pengaduan disimpan sebagai *struct Laporan* berisi *pelapor*, *kategori*, *isi*, *waktu* (*block.timestamp*), *status*, serta *catatanAdmin* di dalam larik dinamis *Laporan[] public laporan*, dilengkapi *mapping(address => uint256[]) private idLaporanPelapor* untuk mengindeks ID milik tiap pelapor. Penanda *private* hanya membatasi pemanggilan lintas kontrak dan tidak menyembunyikan data dari publik, sebab muatan transaksi tetap terbaca di jaringan Ethereum [4].

Sesuai prinsip eksekusi aturan otomatis pada *smart contract* [3], kontrak menerapkan empat aturan inti: (1) tidak menyediakan fungsi ubah atau hapus sehingga isi laporan yang sudah masuk blok tidak dapat dimodifikasi oleh siapa pun, termasuk admin; (2) membatasi ukuran teks lewat konstanta *MAKS_ISI* (280 byte) dan *MAKS_CATATAN* (200 byte) dengan parameter *string calldata* untuk mengendalikan gas penyimpanan; (3) melindungi pembaruan status memakai *modifier hanyaAdmin*; serta (4) mewajibkan pergerakan status satu arah (*Pending* ke *Diproses* atau *Selesai*) agar riwayat tindak lanjut tidak dapat dimundurkan. Setiap transaksi tulis juga memancarkan *event* *LaporanMasuk* dan *StatusDiubah* sebagai log audit publik. Ringkasan enam fungsi pada *Application Binary Interface* (ABI) beserta pesan *revert* persis pada *VoxCampus.sol* disajikan pada **Table II**.

**Table II.** Ringkasan Fungsi ABI dan Validasi pada VoxCampus.sol

| Fungsi ABI | Jenis | Pemanggil | Validasi, Pesan *Revert*, dan Efek |
| :--- | :--- | :--- | :--- |
| *admin()* | *view* | Publik | Mengembalikan alamat dompet admin dari *constructor* |
| *jumlahLaporan()* | *view* | Publik | Mengembalikan panjang larik *laporan* (*laporan.length*) |
| *laporan(uint256)* | *view* | Publik | Mengembalikan enam bidang *struct Laporan* pada indeks *id* |
| *laporanSaya()* | *view* | Pelapor | Mengembalikan larik ID laporan milik *msg.sender* |
| *kirimLaporan(Kategori, string)* | Tulis | Pengguna | *Revert* *"Isi laporan kosong"* (0 byte) atau *"Isi laporan terlalu panjang"* (>280 byte); simpan *Pending*; *emit LaporanMasuk* |
| *ubahStatus(uint256, Status, string)* | Tulis | Admin | *Revert* *"Bukan admin"* (*hanyaAdmin*), *"Laporan tidak ada"*, *"Status hanya boleh maju"*, atau *"Catatan terlalu panjang"* (>200 byte); *emit StatusDiubah* |

## C. Implementasi Frontend DApp

Antarmuka web dibangun menggunakan HTML, CSS, JavaScript modular, *ethers.js* v6 (*^6.13.0*), dan Vite (*^7.0.0*) pada server lokal *http://localhost:5173/*. Kode sumber tersedia pada repositori GitHub di https://github.com/ikyy29/ProjekBC_FrontEnd. Proyek memisahkan konfigurasi jaringan (*src/config.js*) dari logika aplikasi (*src/main.js*), struktur tampilan (*index.html*, *src/style.css*, *src/theme.js*), serta salinan kontrak (*contracts/VoxCampus.sol*). Berkas *config.js* pada repositori memuat alamat *deployment* demo dari kode sumber yang sama; pengujian pada Bagian 4 memakai *deployment* 0x1d305eFc3791cFe5BCd4fD2A222bC63bB67e3fDb.

Logika *src/main.js* memisahkan jalur baca dan jalur tulis secara tegas. Pengunjung tanpa dompet langsung memuat data papan secara paralel (*Promise.all*) melalui *JsonRpcProvider* pada RPC publik, sedangkan pengguna yang menghubungkan MetaMask memakai *BrowserProvider* (*window.ethereum*) dengan verifikasi *chainId* 11155111n dan objek *Signer* untuk menandatangani transaksi. Sebelum transaksi dikirim, validasi ukuran teks memakai *TextEncoder* guna menghitung panjang byte UTF-8 agar selaras dengan *bytes(...).length* di Solidity. Setelah transaksi disiarkan, aplikasi menunggu konfirmasi blok lewat *await tx.wait()* dan memeriksa *receipt.status === 1* sebelum memuat ulang papan serta menampilkan tautan Sepolia Etherscan.

Untuk menjaga keamanan klien, seluruh teks laporan publik dirender memakai properti *textContent*—bukan *innerHTML*—agar masukan tidak dapat menyisipkan HTML maupun skrip (*Cross-Site Scripting* atau XSS). Di sisi dompet, pendengar *accountsChanged* dan *chainChanged* pada *window.ethereum* segera mengosongkan referensi kontrak dan menyembunyikan panel admin bila akun atau jaringan berubah, sehingga mencegah pengiriman transaksi pada konteks yang keliru.

## D. Pembaruan Antarmuka Pengguna Pasca-Pengujian

Setelah seluruh 12 skenario uji pada antarmuka awal diselesaikan (Bagian 4), lapisan tampilan pada *index.html*, *src/style.css*, dan *src/theme.js* diperbarui dengan bilah navigasi, bagian *hero*, kartu statistik, alur tiga langkah pengiriman laporan, serta pengalih mode terang dan gelap berbasis *localStorage* dan *prefers-color-scheme*. Perubahan tersebut hanya menyentuh lapisan presentasi; logika interaksi *ethers.js* v6 pada *src/main.js* dan kontrak *VoxCampus.sol* tidak berubah. Tampilan antarmuka pascapembaruan ditunjukkan pada Bagian 4.
