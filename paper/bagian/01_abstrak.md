# Bagian Depan & Abstrak

**Judul (Indonesia):** VoxCampus: Implementasi Frontend DApp Papan Aspirasi dan Pengaduan Pseudonim Berbasis Blockchain Ethereum

**Subjudul (Inggris):** VoxCampus: A Blockchain-Based Pseudonymous Campus Aspiration And Complaint Board DApp

**Penulis:** Muhammad Rizky Hisyam[1], Heri Wijayanto[1]

**Afiliasi:**
- [1] Dept. Informatics Engineering, Mataram University, Jl. Majapahit 62, Mataram, Lombok NTB, INDONESIA

**Email:** f1d02410018@student.unram.ac.id, [PERLU DIISI: Email Penulis 2]

*(Catatan skrip penyusun dokumen: pengaturan BLIND = false secara default; bila BLIND = true, baris penulis, afiliasi, email, dan metadata penulis dihilangkan secara otomatis.)*

---

## Abstract

Campus complaint channels on centralized databases often discourage student reporting because identities may be exposed and records remain vulnerable to unilateral modification or removal. This paper presents VoxCampus, a decentralized application (DApp) providing a pseudonymous campus aspiration and complaint board on the Ethereum Sepolia testnet (chain ID 11155111). The system pairs a Solidity 0.8.26 smart contract deployed via Remix IDE with a Vite web frontend using *ethers.js* v6 and MetaMask. Unauthenticated visitors inspect reports gas-free via public JSON-RPC *eth_call*, whereas students and the administrator issue signed transactions to record immutable entries and advance follow-up statuses under on-chain access control. Testing across twelve positive and negative scenarios—covering walletless reading, report submission, status progression, byte-length limits, network switching, and unauthorized invocations—passed all cases, with successful transactions verifiable on Sepolia Etherscan. Results confirm transparent, tamper-resistant complaint handling while noting that public ledgers provide pseudonymity rather than untraceable identity.

**Key words:** Blockchain, Decentralized Application, Ethereum Sepolia, Pseudonymous Complaint Board, Smart Contract
