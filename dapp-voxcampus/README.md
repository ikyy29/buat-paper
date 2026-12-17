# VoxCampus — Papan Aspirasi dan Pengaduan Pseudonim Berbasis Blockchain

Frontend DApp (HTML, CSS, JavaScript, ethers.js v6, Vite) untuk smart contract `contracts/VoxCampus.sol`
pada jaringan Sepolia (chain ID 11155111).

## Struktur folder

- `index.html` — halaman utama DApp
- `src/` — kode frontend (`main.js`, `config.js`, `style.css`, `theme.js`)
- `contracts/` — smart contract Solidity (`VoxCampus.sol`)

## Langkah menjalankan

1. Buka `contracts/VoxCampus.sol` di https://remix.ethereum.org, compile dengan Solidity 0.8.26.
2. Deploy dengan environment **Browser Extension / Injected Provider - MetaMask** pada jaringan Sepolia.
3. Salin **alamat kontrak** hasil deploy, tempel ke `CONTRACT_ADDRESS` di `src/config.js`.
4. Jalankan:

```bash
npm install
npm run dev
```

5. Buka alamat yang tampil di terminal (biasanya http://localhost:5173/). Jangan membuka `index.html` langsung (`file://`).

## Tampilan

Tampilan ala web: navbar, hero, ringkasan, form, papan, dan panel admin, dengan palet biru lembut dan aksen persik.
Tombol bulan/matahari di navbar mengganti **mode terang / gelap** (pilihan diingat di browser; bawaan mengikuti pengaturan perangkat).
Berkas tampilan: `index.html`, `src/style.css`, `src/theme.js`. Logika (`src/main.js`, `src/config.js`, `contracts/VoxCampus.sol`) tidak berubah.

## Peran

| Peran | Akses |
|---|---|
| Pengunjung | Membaca papan tanpa wallet (lewat RPC publik) |
| Pelapor | `kirimLaporan(kategori, isi)` setelah menghubungkan MetaMask |
| Admin (deployer) | `ubahStatus(id, status, catatan)`; status hanya boleh maju |

> Catatan: aplikasi ini **pseudonim**, bukan anonim. Alamat wallet pelapor tercatat publik dan permanen.
> Gunakan wallet khusus dan jangan menulis data pribadi pada isi laporan. Jangan pernah membagikan private key / seed phrase.
