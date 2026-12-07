# 01 — Multi-NIC Ubuntu Networking, Netplan & SSH/SCP

## 1. VirtualBox Network Modes & Interface Layout

The local laboratory VM (`dodivm` / `banc-linux`, Ubuntu Server 24.04.5 on a 16 GB RAM host) uses three virtual NICs so administration, outbound package downloads, and real-LAN visibility remain cleanly separated:

| Interface | VirtualBox Mode | Observed Lab IP | Role | Config File |
| :--- | :--- | :--- | :--- | :--- |
| `enp0s3` | **NAT** | `10.0.2.15/24` | Outbound internet (`apt` updates); no inbound exposure without port forwarding | `/etc/netplan/50-cloud-init.yaml` |
| `enp0s8` | **Host-Only** | `192.168.56.101/24` | Private Host ↔ VM SSH/SCP administration | `/etc/netplan/99-enp0s8.yaml` |
| `enp0s9` | **Bridge (LAN)** | `192.168.100.107/24` | Presence on the physical LAN via DHCP with controlled route priority (`metric 300`) | `/etc/netplan/99-enp0s9.yaml` |

> **Why route metrics matter:** When both NAT (`enp0s3`) and Bridge (`enp0s9`) receive a DHCP default gateway, setting `route-metric: 300` on `enp0s9` ensures predictable default-route selection instead of ambiguous routing flips.

---

## 2. Confirmed Troubleshooting Case — `enp0s9` Unmanaged / No IPv4

### Initial Observation
- `enp0s9` appeared `DOWN`.
- After `sudo ip link set enp0s9 up`, the interface only held an IPv6 link-local address (`fe80::…`) and **no IPv4**.
- `nmcli` was not installed (server image uses `systemd-networkd`), and `networkctl status enp0s9` reported **`unmanaged`**.
- Inspection of `/etc/netplan/` revealed `50-cloud-init.yaml`, `99-enp0s8.yaml`, and a stale backup file (`99-enp0s8.yamlO`); `sudo netplan get` confirmed only `enp0s3` and `enp0s8` were managed.

### Resolution & Verification Commands
See anonymized template: [`config/99-enp0s9.example.yaml`](../config/99-enp0s9.example.yaml).

```bash
# Enforce strict permissions required by Netplan
sudo chmod 600 /etc/netplan/99-enp0s9.yaml

# Validate syntax before applying
sudo netplan generate

# Apply with automatic rollback (prefer running from local VM console to avoid SSH lockout)
sudo netplan try

# Verify link state, IPv4 assignment, and routing table metrics
ip -br addr
ip route
ping -c 4 1.1.1.1
```

**Confirmed result:** `enp0s9` transitioned to `UP` and received **`192.168.100.107/24`** via DHCP with **`metric 300`**.

---

## 3. SSH Hardening Basics & Real SCP Path Incident

### OpenSSH Server Setup & Key-Based Auth
```bash
sudo apt install openssh-server
sudo systemctl enable --now ssh
sudo systemctl status ssh
ss -lntp

# From the host workstation:
ssh-keygen -t ed25519
ssh-copy-id dodi@192.168.56.101
ssh -v dodi@192.168.56.101
```

> Always verify the server host-key fingerprint on first connection; never disable `StrictHostKeyChecking` to silence an unexpected mismatch alert. Note that `ssh` uses lowercase `-p <port>`, whereas `scp` uses uppercase `-P <port>`.

### Real Incident — Windows Path Passed Inside Linux `scp`
- **Symptom:** Running `scp` from inside the Ubuntu shell with destination `C:\Stage_Projet\Last_OVH` failed with:
  ```text
  Could not resolve hostname c: Name or service not known
  ```
- **Root Cause:** In `scp` syntax (`host:path`), the colon in `C:\...` is interpreted as a remote hostname named `c`.
- **Fix:** Execute `scp` from the Windows host terminal (`CMD` / PowerShell) inside the target local directory, pulling only the required project folder (never mirroring an entire server blindly or pulling secrets):
  ```cmd
  cd /d C:\Stage_Projet\Last_OVH
  scp -r ubuntu@<VPS_HOST>:/home/ubuntu/<project-dir> .
  ```
