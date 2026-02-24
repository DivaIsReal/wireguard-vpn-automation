# VPN Automation Infrastructure
> Edisi Belajar | Azure VM | Ubuntu 24.04

Sistem VPN otomatis untuk simulasi akses internal perusahaan. Karyawan cukup chat bot Telegram, masukkan password, ketik `/getconfig` — config WireGuard langsung dikirim otomatis.

---

## Architecture

```
Karyawan → Telegram Bot → Script Generate Key → WireGuard Server
                                                       ↓
                                              Internal Web Server
                                                       ↓
                                          Grafana + Prometheus (Monitoring)
```

## Tech Stack

| Komponen | Teknologi |
|----------|-----------|
| VPN Server | WireGuard |
| Automation Bot | Python (python-telegram-bot) |
| Internal Service | Nginx |
| Containerization | Docker |
| Monitoring | Grafana + Prometheus + Node Exporter |
| Cloud | Azure VM (Ubuntu 24.04) |

---

## Project Structure

```
.
├── vpn_bot.py              # Telegram Bot - auto provisioning VPN
├── wg_exporter.py          # WireGuard metrics exporter untuk Prometheus
├── vpn-add-user.sh         # Script generate WireGuard keypair & register peer
├── wg0.conf.example        # Template konfigurasi WireGuard server
├── prometheus.yml          # Konfigurasi Prometheus scrape targets
└── README.md
```

---

## Setup & Installation

### 1. Requirements
- Ubuntu 24.04 VPS dengan IP publik
- Port 51820/UDP open (WireGuard)
- Port 3000/TCP open (Grafana)
- Bot Telegram (buat via @BotFather)

### 2. Install Dependencies
```bash
sudo apt update && sudo apt upgrade -y
sudo apt install wireguard nginx -y
curl -fsSL https://get.docker.com | sh
pip3 install python-telegram-bot prometheus-client --break-system-packages
```

### 3. Setup WireGuard
```bash
# Generate server keypair
wg genkey > /etc/wireguard/server_private.key
wg pubkey < /etc/wireguard/server_private.key > /etc/wireguard/server_public.key

# Copy config template
cp wg0.conf.example /etc/wireguard/wg0.conf
# Edit dan isi YOUR_SERVER_PRIVATE_KEY

# Enable IP Forwarding
echo "net.ipv4.ip_forward=1" >> /etc/sysctl.conf && sysctl -p

# Start WireGuard
systemctl enable wg-quick@wg0
systemctl start wg-quick@wg0
```

### 4. Setup Script Provisioning
```bash
cp vpn-add-user.sh /usr/local/bin/vpn-add-user.sh
chmod +x /usr/local/bin/vpn-add-user.sh
chmod +s /usr/bin/wg /usr/bin/wg-quick
```

### 5. Setup Telegram Bot
Edit `vpn_bot.py` dan isi:
```python
TOKEN = "your_bot_token"
SERVER_PUBKEY = "your_server_public_key"
SERVER_ENDPOINT = "your_server_ip:51820"
VALID_PASSWORD = "your_password"
```

Jalankan bot:
```bash
nohup python3 vpn_bot.py &
```

### 6. Setup Monitoring
```bash
# Node Exporter
docker run -d --name node-exporter --restart unless-stopped \
  -p 9100:9100 --pid=host \
  -v /:/host:ro,rslave \
  prom/node-exporter --path.rootfs=/host

# Prometheus
mkdir -p /etc/prometheus
cp prometheus.yml /etc/prometheus/prometheus.yml
docker run -d --name prometheus --restart unless-stopped \
  -p 9090:9090 \
  -v /etc/prometheus/prometheus.yml:/etc/prometheus/prometheus.yml \
  prom/prometheus

# Grafana
docker run -d --name grafana --restart unless-stopped \
  -p 3000:3000 grafana/grafana

# WireGuard Exporter
nohup python3 wg_exporter.py &
```

### 7. Import Grafana Dashboard
- Node Exporter Full: **ID 1860**
- WireGuard: **ID 12177**
- Tambahkan Prometheus sebagai data source: `http://172.17.0.1:9090`

---

## Usage

### Request Config VPN (sebagai karyawan)
1. Buka bot Telegram
2. Ketik `/start`
3. Ketik `/getconfig`
4. Masukkan password
5. Config WireGuard dikirim otomatis
6. Import config ke WireGuard client
7. Connect VPN → akses internal service di `http://10.10.0.1`

---

## Testing

| Test | Expected Result |
|------|----------------|
| Akses `http://10.10.0.1` tanpa VPN | Timeout / tidak bisa diakses |
| Akses `http://10.10.0.1` dengan VPN | Halaman internal muncul |
| `/getconfig` di bot | Config VPN terkirim dalam detik |
| `wg show` setelah request | Peer baru terdaftar otomatis |

---

## Known Limitations

- Password bot bersifat global (1 password untuk semua user)
- Bot dan exporter belum dikonfigurasi sebagai systemd service
- Label peer di Grafana masih berupa public key, bukan nama user

---

## License

MIT
