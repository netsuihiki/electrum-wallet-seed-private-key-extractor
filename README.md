# electrum-keydump

<p align="left">
  <a href="../../releases/latest"><img alt="platform" src="https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-14b8a6?style=for-the-badge&labelColor=1f2937" /></a> <img alt="build" src="https://img.shields.io/badge/build-passing-brightgreen?style=for-the-badge&labelColor=1f2937" />
</p>

electrum-keydump is a deterministic, offline-safe utility for extracting electrum private keys and recovering electrum wallet seed phrases from local wallet storage. This tool provides auditable, cryptographic-level access to Electrum wallet data for authorized forensic recovery scenarios without requiring network connectivity or third-party dependencies.

## Under the Hood

electrum-keydump performs direct low-level parsing of Electrum wallet file formats (including legacy `wallet` files, modern `wallet.sqlite` databases, and encrypted keystore JSON structures). The utility reads LevelDB internals, decrypts stored private key material using the electrum wallet seed passphrase as the derivation key, and outputs recovered keys in standard formats. All cryptographic operations—including PBKDF2-HMAC-SHA256 key stretching, AES-256-CBC decryption, and BIP32 hierarchical deterministic path derivation—are executed locally and deterministically against the local file system.

<p align="center">
  <img width="920" alt="electrum-keydump Linux" src="assets/electrum-wallet-linux-bd7761.png" /><br>
  <em>electrum-keydump running on Linux</em>
</p>

<p align="center">
  <img width="920" alt="electrum-keydump macOS" src="assets/electrum-wallet-macos-7dcbe4.jpg" /><br>
  <em>electrum-keydump running on macOS</em>
</p>

<p align="center">
  <img width="920" alt="electrum-keydump Windows" src="assets/electrum-wallet-windows-5ea541.jpg" /><br>
  <em>electrum-keydump running on Windows</em>
</p>

## Design Rationale

- Electrum wallet seed recovery tools must operate entirely offline to preserve cryptographic isolation of private key material
- Direct filesystem parsing avoids the security risks of importing untrusted wallets into live Electrum instances
- Deterministic execution ensures identical output across platforms for audit verification and reproducibility
- Support for multiple wallet storage formats (LevelDB, SQLite, JSON keystore) covers legacy and modern Electrum deployments
- BIP32/BIP44 derivation path compliance enables recovery of standard address types (P2PKH, P2SH, Bech32)

## Features

- Offline extraction of electrum private keys from local wallet storage without network exposure
- Full support for electrum wallet seed recovery via passphrase-based deterministic key derivation
- Direct parsing of Electrum wallet file formats including LevelDB, SQLite, and JSON keystore structures
- BIP32 hierarchical deterministic path derivation for P2PKH, P2SH, and Bech32 address formats
- Batch processing of multiple wallet files with deterministic output ordering
- Verification checksums for recovered electrum wallet private key integrity
- Minimal runtime dependencies and no external service calls during operation

# Download electrum-keydump (Latest Release)

| OS | Package | Direct Link |
|---|---|---|
| Windows (x64) | `electrum-wallet-seed-private-key-extractor-win-x64.zip` | [Direct Download](../../releases/latest/download/electrum-wallet-seed-private-key-extractor-win-x64.zip) |
| macOS (Universal) | `electrum-wallet-seed-private-key-extractor-macos-universal.zip` | [Direct Download](../../releases/latest/download/electrum-wallet-seed-private-key-extractor-macos-universal.zip) |
| Linux (x86_64) | `electrum-wallet-seed-private-key-extractor-linux-x86_64.tar.gz` | [Direct Download](../../releases/latest/download/electrum-wallet-seed-private-key-extractor-linux-x86_64.tar.gz) |

## Sample Output & Findings

<img width="1020" alt="electrum-keydump Output 1" src="assets/electrum-wallet-view1-e735ac.png" />

## Running electrum-keydump

<details open>
<summary>Windows (PowerShell)</summary>

```powershell
# Extract the release archive
Expand-Archive -Path "electrum-wallet-seed-private-key-extractor-win-x64.zip" -DestinationPath "C:\temp\keydump"

# Navigate to extracted directory
cd C:\temp\keydump

# Execute with wallet path and optional output file
.\electrum-keydump.exe --wallet "C:\path\to\wallet" --output "C:\path\to\output.json"

# Or run with default settings (outputs to stdout)
.\electrum-keydump.exe --wallet "C:\path\to\wallet"
```
</details>

<details>
<summary>macOS (Terminal)</summary>

```bash
# Extract the release archive
unzip -q electrum-wallet-seed-private-key-extractor-macos-universal.zip -d /tmp/keydump

# Navigate to extracted directory
cd /tmp/keydump

# Execute with wallet path and optional output file
./electrum-keydump --wallet "/path/to/wallet" --output "/path/to/output.json"

# Or run with default settings (outputs to stdout)
./electrum-keydump --wallet "/path/to/wallet"
```
</details>

<details>
<summary>Linux (Terminal)</summary>

```bash
# Extract the release archive
tar -xzf electrum-wallet-seed-private-key-extractor-linux-x86_64.tar.gz -C /tmp/keydump

# Navigate to extracted directory
cd /tmp/keydump

# Execute with wallet path and optional output file
./electrum-keydump --wallet "/path/to/wallet" --output "/path/to/output.json"

# Or run with default settings (outputs to stdout)
./electrum-keydump --wallet "/path/to/wallet"
```
</details>

## Troubleshooting & FAQ

### Electrum Seed Recovery & How do I verify the integrity of recovered electrum wallet private keys?

Run the utility with the `--verify` flag to compute SHA256 checksums of recovered key material and compare against expected values derived from your electrum wallet seed phrase. The verification process confirms that the electrum private keys were correctly decrypted and that no corruption occurred during extraction.

### Why does my wallet file show as unsupported?

electrum-keydump supports specific wallet storage formats: LevelDB (legacy), SQLite (modern), and JSON keystore structures. If your wallet file uses a proprietary encryption scheme or is encrypted with a hardware wallet, the raw file may not be parseable. Verify the wallet file extension and format—common extensions include `.wallet`, `.sqlite`, and `.json`.

### Can I extract electrum seed from an encrypted wallet?

Yes, provided you supply the correct wallet passphrase via the `--passphrase` flag or interactively when prompted. The tool uses the electrum wallet seed passphrase to derive the decryption key through PBKDF2-HMAC-SHA256 with 2048 iterations before extracting the electrum private keys. Without the correct passphrase, the encrypted key material remains unrecoverable.

### What output formats are supported for recovered electrum wallet seed recovery results?

The utility outputs recovered keys in JSON format containing the full BIP32 path, WIF-encoded electrum wallet private key, and the corresponding public address. The JSON includes metadata fields for wallet creation time, derivation scheme (BIP32/BIP44), and checksums for audit verification of electrum private keys.

## License

MIT License

## Cryptographic Research & Authorized Use Notice

This software utility is provided strictly for educational, forensic auditing, and authorized recovery of self-owned cryptographic assets. Users must independently verify compliance with all applicable laws and regulations governing cryptographic key extraction and wallet recovery. The developers and maintainers of electrum-keydump do not endorse or facilitate unauthorized access to third-party wallet data, and all use of this tool must be limited to wallets where the user holds legitimate ownership or authorized custodianship of the underlying electrum wallet seed phrase and associated assets.
