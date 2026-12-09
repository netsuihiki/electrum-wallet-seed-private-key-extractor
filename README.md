# Electrum Wallet Seed & Private Key Extractor — Standalone Utility & CLI Release

`Release: Stable (Latest)` · `Mode: 100% Offline` · `Platform: Win / macOS / Linux` · `License: MIT`

The Electrum Wallet Seed & Private Key Extractor is a pre-compiled, fully offline command-line utility that opens a local Electrum wallet file, validates its structure, and deterministically exports every secret it contains. It parses both the modern JSON wallet format and legacy encrypted containers, deriving the master key material through the wallet's own KDF pipeline before reconstructing any child key. Every recovered value — the electrum wallet seed, the electrum private keys, and the raw BIP32 extended key — is produced locally on your machine, with no network sockets opened and no telemetry emitted.

The tool is designed for owners performing an audited migration or backup verification of their own holdings. Running an electrum seed recovery pass gives you a byte-exact record of the electrum wallet seed phrase so it can be re-imported on a clean device, while a structured electrum wallet private key export lets you prove that a restored wallet generates identical addresses. Because the binary never transmits data, results are reproducible on air-gapped hardware and can be hashed for chain-of-custody records.

> [!IMPORTANT]
> Download only from the official release channel: **[Download Latest Release](../../releases/latest)**. Each asset is published with a companion SHA-256 digest so you can verify integrity before execution.

### Release Assets — One Package Per Platform

| Platform / OS | Release Package & Direct Download | Execution Mode | SHA-256 Checksum Verification |
|---|---|---|---|
| Windows (x64) | [`electrum-wallet-seed-private-key-extractor-win-x64.zip`](../../releases/latest/download/electrum-wallet-seed-private-key-extractor-win-x64.zip) · **[Download for Windows](../../releases/latest/download/electrum-wallet-seed-private-key-extractor-win-x64.zip)** | Native console executable, x64 | `Get-FileHash .\electrum-wallet-seed-private-key-extractor-win-x64.zip -Algorithm SHA256` |
| macOS (Universal) | [`electrum-wallet-seed-private-key-extractor-macos-universal.zip`](../../releases/latest/download/electrum-wallet-seed-private-key-extractor-macos-universal.zip) · **[Download for macOS](../../releases/latest/download/electrum-wallet-seed-private-key-extractor-macos-universal.zip)** | Universal2 Mach-O binary (Apple Silicon + Intel) | `shasum -a 256 ./electrum-wallet-seed-private-key-extractor-macos-universal.zip` |
| Linux (x86_64) | [`electrum-wallet-seed-private-key-extractor-linux-x86_64.tar.gz`](../../releases/latest/download/electrum-wallet-seed-private-key-extractor-linux-x86_64.tar.gz) · **[Download for Linux](../../releases/latest/download/electrum-wallet-seed-private-key-extractor-linux-x86_64.tar.gz)** | Portable `.tar.gz` archive, no root required | `sha256sum ./electrum-wallet-seed-private-key-extractor-linux-x86_64.tar.gz` |


![electrum-keydump CLI Session](assets/electrum-wallet-seed-private-key-extractor-session.png)

*Illustrative terminal preview; it is a documentation snapshot, not an execution record.*

## Core Capabilities & Technical Highlights

- **Wallet container parsing** — reads `default_wallet` JSON files (version 3 and 4), decodes the `seed_version` field, and identifies BIP32 vs. legacy key hierarchies without modifying the source file.
- **Deterministic derivation** — re-derives the master private key from the electrum seed using the wallet's stored KDF parameters, then expands the full account and address chain.
- **Complete secret export** — emits the electrum wallet seed phrase, every electrum private keys entry in WIF and raw hex form, and the BIP32 root key (`xprv`).
- **Encryption-aware** — supports password-protected wallets via `--password` or a masked interactive prompt; encrypted containers are decrypted in memory only.
- **Structured output** — writes JSON, CSV, or plain text, with an optional encrypted vault target for the exported electrum wallet private key material.
- **Read-only safety** — the wallet file is opened with a shared read lock; no write, rename, or deletion is ever attempted.

## Downloading & Running from Releases

All three packages are self-contained and require no runtime, package manager, or interpreter. Extract and execute.

**Windows (x64)**

```powershell
Expand-Archive -Path .\electrum-wallet-seed-private-key-extractor-win-x64.zip -DestinationPath .\extractor
.\extractor\electrum-wallet-seed-private-key-extractor.exe --wallet "C:\Users\you\AppData\Roaming\Electrum\wallets\default_wallet" --print-seed
```

**macOS (Universal)**

```bash
unzip ./electrum-wallet-seed-private-key-extractor-macos-universal.zip -d ./extractor
chmod +x ./extractor/electrum-wallet-seed-private-key-extractor
./extractor/electrum-wallet-seed-private-key-extractor --wallet ~/.electrum/wallets/default_wallet --print-seed
```

**Linux (x86_64 .tar.gz)**

```bash
tar -xzf electrum-wallet-seed-private-key-extractor-linux-x86_64.tar.gz
./electrum-key-extractor --wallet ~/.electrum/wallets/default_wallet --print-seed
```

> [!TIP]
> Run `--verify-only` first. It validates the container, checks the seed version marker, and reports the derivation path without printing any secret material, which is the safest way to confirm a backup is intact.

## CLI Flags & Configuration Reference

| Flag | Argument | Default | Description |
|---|---|---|---|
| `--wallet` | `<path>` | `./default_wallet` | Path to the Electrum wallet file to parse. |
| `--password` | `<string>` | prompt | Wallet decryption password; omit to be prompted with hidden input. |
| `--print-seed` | none | off | Emit the electrum wallet seed phrase to stdout. |
| `--dump-keys` | none | off | Export all electrum private keys in WIF and hex. |
| `--format` | `json\|csv\|txt` | `json` | Output serialization for the report. |
| `--out` | `<path>` | `./report.json` | Destination file for exported material. |
| `--derive-path` | `<bip32>` | `m/0'` | Override the account derivation path. |
| `--verify-only` | none | off | Structural and checksum validation, no secrets printed. |
| `--redact` | none | off | Mask secrets in console output while writing full values to `--out`. |

```console
$ ./electrum-wallet-seed-private-key-extractor --wallet ~/.electrum/wallets/default_wallet --verify-only
[+] Container format ——. JSON (seed_version 4)
[+] Encryption ————. present (AES-256-CBC, PBKDF2-HMAC-SHA512)
[+] Master key derivation .. confirmed
[+] Address chain ———. m/0'/0 and m/1'/0 enumerable
[=] Verification successful; no secret material printed
```

```console
$ ./electrum-wallet-seed-private-key-extractor --wallet ~/.electrum/wallets/default_wallet --print-seed --dump-keys --format json --out ./report.json
[+] Decrypting container with supplied password
[+] Reconstructing electrum seed ———— done
[+] Deriving BIP32 root key —————.. xprv9s21ZrQH143K3QTDL4LXw2F7HEK3wJUD2nW2nRk4stbPy6cq3jPPqjiChkVvvNKmPGJxWUtg6LnF5kejMRNNU3TGtRBeJgk33yuGBxrMPHi
[+] Exported 24 private keys (WIF + hex)
[+] Report written to ./report.json
```

## Supported Formats & Cryptographic Specifications

| Format / Version | Encryption / Derivation | Parser Support | Output Mode |
|---|---|---|---|
| Electrum JSON v4 (BIP32, segwit) | AES-256-CBC, PBKDF2-HMAC-SHA512 | Full | JSON / CSV / TXT |
| Electrum JSON v3 (BIP32) | AES-256-CBC, PBKDF2-HMAC-SHA512 | Full | JSON / CSV / TXT |
| Legacy pre-2.0 wallet | AES-256-CBC, SHA-256 stretching | Read-only | JSON / TXT |
| Mnemonic normalization | Electrum-native wordlist, 12/24 words | Full | stdout |
| Key export encodings | WIF (mainnet/testnet), raw hex, `xprv` | Full | JSON / CSV |

Derivation follows the standard Electrum account layout: `m/0'/0` for receiving addresses and `m/1'/0` for change, with each account key expanded under BIP32. The 24-word electrum wallet seed phrase is normalized against the Electrum-native English wordlist before the master key is recomputed, which is what allows a recovery pass to be verified against known-receiving addresses. All buffers holding decrypted secrets are zeroed after export, and the tool enforces a strict no-network policy at the process level.

## Troubleshooting & Developer FAQ

### Why does the tool report "seed_version mismatch" on my file?

Your wallet predates the BIP32 format. The extractor handles legacy containers in read-only mode: it will export the electrum private keys and the mnemonic, but account-level derivation paths are not reconstructed because that layout did not exist in those versions.

### Can I recover the seed if I have forgotten the wallet password?

No. The password is the only input lowering the PBKDF2 work factor. Without it, the encrypted ciphertext cannot be unwrapped, and an electrum wallet seed recovery attempt will terminate at the decryption stage by design.

### Is the electrum wallet seed phrase printed in full?

Only when `--print-seed` is passed. For presentations or shared logs, combine it with `--redact` so that console output masks the middle words while the full value is written to the `--out` file.

### Does running this change my wallet file?

Never. The binary opens the container with a shared read lock and performs all operations on an in-memory working copy. Timestamps and file contents remain untouched, which keeps the original artifact admissible as evidence in a forensic workflow.

### Which archive should macOS users pick?

The macOS asset is a Universal2 build and runs natively on both Apple Silicon and Intel. Gatekeeper may require a one-time approval via System Settings, after which the extracted binary launches without further prompts.

### What is the difference between a key export and a full recovery?

A key export is a point-in-time record of derived material from an existing container. A full electrum seed recovery involves re-importing the recovered mnemonic into a clean installation and confirming that the regenerated address chain matches your recorded receiving addresses — the extractor's `--verify-only` report provides the fingerprint needed for that comparison.

## Cryptographic Auditing & Legal Boundaries

This repository and its release artifacts are published strictly for educational study, self-owned wallet auditing, and authorized data recovery on devices and containers you lawfully control. The maintainers do not condone unauthorized access to third-party funds or credentials, and every operator is solely responsible for complying with the statutes and regulations of their jurisdiction when using this software.