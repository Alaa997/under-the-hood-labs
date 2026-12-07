# Passkey Migration Guide (WebAuthn & Phishing-Resistant Auth)

## 1. Why Passwords + SMS/TOTP Still Fail
Reverse-proxy phishing kits (`Evilginx`, `Modlishka`) sit transparently between the user and the real site. Because passwords and 6-digit TOTP codes are **shared secrets**, the user submits them to `evil-bank.com`, which forwards them to `bank.com` in real time and steals the session cookie.

---

## 2. How Passkeys (FIDO2 / WebAuthn) Stop Phishing Mathematically

| Step | What Happens | Security Property |
| :--- | :--- | :--- |
| **1. Registration** | Device generates ECDSA (`P-256`) keypair in hardware (Secure Enclave / TPM) | **Private Key never leaves device**; only Public Key is stored on server |
| **2. Challenge** | Server sends random 32-byte `challenge` nonce + `rpId: "bank.com"` | Prevents replay attacks |
| **3. Origin Binding** | Browser signs `(challenge, origin)` **only** if TLS origin matches `rpId` | `evil-bank.com` != `bank.com` -> **Signing aborted by OS** |

---

## 3. Production Rollout Checklist (For Users & Teams)
1. **Always register at least 2 authenticators:** Your synced Passkey (iCloud Keychain / Google Password Manager / 1Password) **plus** one physical hardware key (e.g., YubiKey) stored safely.
2. **Backend libraries:** Use `@simplewebauthn/server` (Node/TS) or `py_webauthn` (Python) rather than rolling raw CBOR/COSE verification.
3. **Never fall back to SMS OTP silently** for high-privilege accounts — require Passkey or hardware FIDO2 for admin/billing actions.
