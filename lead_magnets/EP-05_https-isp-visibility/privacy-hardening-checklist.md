# Privacy Hardening Checklist (DoH + ECH + Encrypted Tunnel Setup)

Companion guide for **EP-05: What HTTPS Actually Hides (And What Your ISP Still Sees)**.

## What HTTPS Protects vs. What Leaks by Default

| Signal | Standard HTTPS | + DoH & ECH | + Audited VPN Tunnel |
| :--- | :---: | :---: | :---: |
| Passwords, Messages, Cookies, URL Path (`/private`) | Hidden | Hidden | Hidden |
| DNS Domain Lookups (`secret-site.com`) | **Visible to ISP** | Hidden | Hidden |
| TLS ClientHello SNI Hostname | **Visible to ISP** | Hidden (on ECH servers) | Hidden |
| Destination Server IP Address | **Visible to ISP** | **Visible to ISP** | Hidden from ISP |

---

## Step 1: Enable DNS over HTTPS (DoH) in 30 Seconds
- **Chrome / Brave / Edge:** `Settings -> Privacy and security -> Security -> Use secure DNS -> Select Cloudflare (1.1.1.1) or Quad9 (9.9.9.9)`
- **Firefox:** `Settings -> Privacy & Security -> DNS over HTTPS -> Increased or Max Protection`
- **OS-Level (Windows 11):** `Settings -> Network & Internet -> DNS server assignment -> Manual -> IPv4: 1.1.1.1 (DNS over HTTPS: On automatic template)`

## Step 2: Verify Encrypted Client Hello (ECH)
1. Use a modern browser (Firefox 118+, Chrome 117+, Edge 117+, Safari 18+) with **DoH enabled** (ECH requires HTTPS DNS records fetched over DoH!).
2. Visit `https://defo.ie/ech-check.php` or `https://crypto.cloudflare.com/cdn-cgi/trace` and confirm `sni=encrypted`.

## Step 3: Seal Destination IPs on Untrusted Networks
- On public Wi-Fi or ISP networks with strict metadata logging, route traffic through an audited WireGuard-based VPN tunnel (no-logs audited providers such as NordVPN, Surfshark, or Mullvad) so your local ISP only observes encrypted UDP packets to one tunnel endpoint.
