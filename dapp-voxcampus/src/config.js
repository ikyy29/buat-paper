// Ganti dengan alamat hasil deploy VoxCampus di Sepolia (bukan alamat wallet,
// bukan alamat dari Remix VM). Contoh bentuk: "0x" + 40 digit heksadesimal.
export const CONTRACT_ADDRESS = "0x09aa1D4BB0acf20Ac44BD4838a8Cf942D673b858";

export const SEPOLIA_CHAIN_ID = 11155111n;

// RPC publik hanya untuk MEMBACA papan tanpa wallet (pengunjung).
export const RPC_URL_PUBLIK = "https://ethereum-sepolia-rpc.publicnode.com";

// Dipakai untuk membentuk tautan SETELAH transaksi benar-benar memiliki hash.
export const EXPLORER_TX = "https://sepolia.etherscan.io/tx/";
