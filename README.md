# Linux System & Network Administration — Validation Lab

Hands-on personal laboratory documenting Ubuntu Server administration, multi-NIC Netplan networking, Unix permissions & POSIX ACLs, SSH/SCP troubleshooting, `systemd` & `journalctl` diagnostics, VPS resource auditing, and automated Bash/Python validation tooling.

> **Methodology & Transparency:** This repository intentionally separates **confirmed lab observations** from **reproducible procedures & extensions**. Private lab IPs (`10.0.2.15/24`, `192.168.56.101/24`, `192.168.100.107/24`) are documented for reproducibility; public IPs, private keys, tokens, and passwords are never committed.

---

## Lab Architecture & Multi-NIC Topology

![Ubuntu Server 24.04 Multi-NIC Lab & Remote VPS Diagnostics](assets/linux-lab-topology.png)

### Environments Covered
| Environment | OS / Kernel | Purpose |
| :--- | :--- | :--- |
| **VirtualBox VM (`dodivm` / `banc-linux`)** | Ubuntu Server 24.04.5 (16 GB physical host) | Multi-NIC Netplan routing, users/groups, Unix permissions, Bash/Python validation bench |
| **Remote Linux VPS** | Ubuntu 24.04.4 · Kernel `6.8.0-147-generic` (KVM/OpenStack) | Live resource auditing (`free`, `df`, `vmstat`), `systemd`/`journalctl` checks, backup saturation incident analysis |

---

## Automation & Troubleshooting Pipeline

![Linux Validation & Operations Workflow](assets/linux-validation-flow.png)

---

## Repository Structure

```text
linux-admin-validation-lab/
├── README.md
├── LICENSE
├── .gitignore
├── assets/
│   ├── linux-lab-topology.png        # VirtualBox 3-NIC + VPS observability architecture
│   └── linux-validation-flow.png     # Access, Bash, Python/pytest & systemd pipeline
├── config/
│   ├── 99-enp0s9.example.yaml        # Netplan DHCP bridge interface with route-metric: 300
│   ├── mon-api.service               # Example systemd service unit for a Python HTTP API
│   └── parametres.example.json       # Sample anonymized config read & validated by Python
├── docs/
│   ├── 01-network-netplan-ssh.md     # 3-NIC VirtualBox setup, Netplan metrics, SSH/SCP incident
│   ├── 02-users-permissions-acl.md   # devteam Unix permissions (750/640/2770) & POSIX ACL lab
│   ├── 03-services-diagnostics-incidents.md  # systemd, journalctl, VPS audit & 3-2-1 backup test
│   └── lab-journal.md                # Confirmed traces vs. reproducible procedures & screenshot slots
└── scripts/
    ├── verifier_fichier.sh           # File existence & readability check (exit 0 / 1 / 2)
    ├── analyze_logs.sh               # Safe set -euo pipefail error counter across logs/*.log
    ├── test_ping.sh                  # Timestamped PASS/FAIL ICMP probe with filtering caveats
    ├── read_config.py                # Pathlib JSON reader & validator (produit, port, actif)
    ├── mock_health_api.py            # Self-contained stdlib /health HTTP server for bench testing
    ├── test_health.py                # HTTP /health checker (2s timeout, 4096 B cap, UTF-8)
    └── test_validation_bench.py      # Automated pytest suite validating config & HTTP checks
```

---

## Confirmed Lab Highlights

| Topic | Confirmed Trace / Lesson | Reference |
| :--- | :--- | :--- |
| **Multi-NIC Netplan** | `enp0s9` (Bridge) started `DOWN` / `unmanaged` (IPv6 link-local only); configured via `99-enp0s9.yaml` (`dhcp4: true`, `route-metric: 300`) → came **UP** with `192.168.100.107/24` metric 300 | [docs/01-network-netplan-ssh.md](docs/01-network-netplan-ssh.md) |
| **SCP Hostname Trap** | Running `scp` from Ubuntu toward `C:\...` failed with `Could not resolve hostname c` (`C:` parsed as remote host) → resolved by running `scp -r` from Windows CMD in the target folder | [docs/01-network-netplan-ssh.md](docs/01-network-netplan-ssh.md) |
| **Unix Permissions** | Created `dodi` (UID 1000), `amina` (UID 1002 ∈ `devteam`), `/srv/devteam` (`750`), `projet.txt` (`640`); logged real `Permission denied` diagnostic case & `namei -l` checklist | [docs/02-users-permissions-acl.md](docs/02-users-permissions-acl.md) |
| **VPS Resource Audit** | Recorded historical snapshot: uptime `10d 6h`, load `0.52/0.43/0.43`, RAM `6.7/7.6 GiB`, swap `4.0/4.0 GiB`, `/dev/sda1` `39/48 Go (82%)`, inodes `6%`, `nginx` active, `0` failed units | [docs/03-services-diagnostics-incidents.md](docs/03-services-diagnostics-incidents.md) |
| **Journald Permissions** | Observed `journalctl -u nginx -n 50 --no-pager` returning `No entries` with a permissions warning — verifying that empty non-sudo output does not prove zero errors | [docs/03-services-diagnostics-incidents.md](docs/03-services-diagnostics-incidents.md) |
| **Backup Saturation** | Diagnosed root cause of VPS disk saturation caused by unrotated 5-minute DB dumps; documented retention policy, disk/inode alerting, and `tar`/`sha256sum`/`diff` restore tests | [docs/03-services-diagnostics-incidents.md](docs/03-services-diagnostics-incidents.md) |
| **Python JSON Bench** | Resolved `FileNotFoundError` via `Path(__file__).resolve().parent`; confirmed output `A01` on `parametres.json` and extended with strict port/type validation + `pytest` | [scripts/read_config.py](scripts/read_config.py) |

---

## Quickstart — Run the Validation Bench Locally

The Python configuration validator and HTTP `/health` check can be executed immediately on any Linux, macOS, or Windows machine (no VM required):

```bash
# 1. Validate the sample JSON configuration
python3 scripts/read_config.py config/parametres.example.json

# 2. Run the automated pytest validation suite (spins up an ephemeral mock /health server)
python3 -m pip install pytest
python3 -m pytest -v scripts/test_validation_bench.py
```

To run the Bash scripts on Linux (inside an isolated VM):

```bash
chmod +x scripts/verifier_fichier.sh scripts/analyze_logs.sh scripts/test_ping.sh
./scripts/verifier_fichier.sh config/parametres.example.json ; echo "exit=$?"
./scripts/test_ping.sh 127.0.0.1
```

---

## Related Projects

- **[windows-ad-lab](https://github.com/doditpiot/windows-ad-lab)** — Isolated Windows Server 2025 Active Directory (`lab.test`), DNS, OUs, and Windows 11 domain join laboratory.
- **[proxmox-automation-lab](https://github.com/doditpiot/proxmox-automation-lab)** — Three-node nested Proxmox VE cluster with KVM/LXC, Ceph storage, HA failover, Docker Swarm, and Ansible.
- **[Portfolio](https://doditpiot.github.io/hamaili-connected-systems-portfolio/)** — Full connected systems portfolio (Embedded IoT, Networks, Linux, DevOps, and Smart Mobility).

## Author

**Ahmed-Imad Hamaili** — [GitHub](https://github.com/doditpiot) · [LinkedIn](https://www.linkedin.com/in/imad-hamaili-66a43b327/)
