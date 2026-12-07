# 03 — Services (`systemd`), Diagnostics, VPS Audit & Backup Hygiene

## 1. Processes, `systemd` & `journalctl`

A `systemd` unit reporting `active (running)` does **not** guarantee that its HTTP endpoint or database backend responds properly — service status must always be paired with application health checks and log inspection.

```bash
# Process lifecycle & signals (test only on harmless lab processes)
ps -eo pid,ppid,cmd
sleep 300 &
echo $!
jobs
kill <PID>           # SIGTERM: graceful shutdown (reserve kill -9 / SIGKILL as last resort)

# Service health & journal inspection
systemctl status nginx
systemctl --failed
sudo journalctl -u ssh -n 50 --no-pager
sudo journalctl -u ssh | grep -Ei "error|failed|invalid"
sudo journalctl -p err -b --no-pager
```

> **Confirmed caveat observed on VPS:** Running `journalctl -u nginx -n 50 --no-pager` without sufficient journal group permissions printed `No entries` alongside a permissions warning. Empty output from an unprivileged shell does **not** prove the absence of errors — always re-run with `sudo` or an account in `systemd-journal`.

---

## 2. Creating a Custom `systemd` Service Unit

An example production-style unit for a Python HTTP API is provided in [`config/mon-api.service`](../config/mon-api.service) (`Type=simple`, dedicated non-root `User`, explicit `WorkingDirectory`, virtualenv `ExecStart`, and `Restart=on-failure`).

```bash
sudo cp config/mon-api.service /etc/systemd/system/mon-api.service
sudo systemctl daemon-reload
sudo systemctl enable --now mon-api
systemctl status mon-api
sudo journalctl -u mon-api -n 50 --no-pager
ss -lntp
curl -fsS http://127.0.0.1:8080/health
```

**Fast startup-failure triage:**
- `FileNotFoundError` → check `WorkingDirectory` and relative paths.
- `PermissionError` → test file/socket access directly as the configured `User`.
- `ModuleNotFoundError` → verify `ExecStart` points to the `.venv/bin/python` interpreter.
- One-off batch jobs → use `Type=oneshot` instead of `Restart=on-failure`.

---

## 3. Historical VPS Resource Audit (Confirmed Snapshot — Nov. 2, 2026)

Environment: Ubuntu 24.04.4 · Kernel `6.8.0-147-generic` · KVM/OpenStack virtualization.

| Indicator | Observed Value | Interpretation |
| :--- | :--- | :--- |
| **Uptime** | `10 days 6 h` | Stable host without unexpected reboots |
| **Load average** | `0.52 / 0.43 / 0.43` | Low runnable/I/O-wait queue relative to vCPU count |
| **Memory (`free -h`)** | `6.7 / 7.6 GiB` | Always check `available` (not just `used`) due to Linux page cache |
| **Swap** | `4.0 / 4.0 GiB` | Full swap indicates past pressure; check active paging via `vmstat 1 5` (`si`/`so`) |
| **Root disk (`/dev/sda1`)** | `39 / 48 Go (82%)` | Approaching warning threshold — inspect growth before PostgreSQL/Docker stalls |
| **Inodes (`df -i`)** | `6%` | Healthy (a disk can run out of inodes even with free gigabytes) |
| **Services** | `nginx` active · `0` failed units | Clean `systemd` unit state |

### Diagnostic Command Playbook
```bash
uptime
free -h
vmstat 1 5
df -h && df -i
lsblk
du -xhd1 /var 2>/dev/null | sort -h
ps aux --sort=-%mem | head
ps aux --sort=-%cpu | head
ss -lntp
docker system df
docker compose ps
docker compose logs --tail 100
```

---

## 4. Incident Analysis — Disk Saturation from Unrotated Backups

- **Observed incident:** A scheduled database dump running every 5 minutes without rotation gradually filled the VPS filesystem.
- **Preventive controls:**
  1. Inventory backup jobs and define explicit retention / rotation limits.
  2. Monitor both block usage (`df -h`) and inode usage (`df -i`) with proactive alert thresholds (e.g., 75% / 85%).
  3. Never delete live database data files or Docker volumes blindly during an incident; verify open file handles (`lsof +L1`) and Docker disk breakdown (`docker system df`) first.
  4. Apply the **3-2-1 backup principle** (3 copies, 2 media types, 1 offsite + immutability where supported) and verify **RTO / RPO** through periodic restore drills — remember that **RAID and snapshots are not backups**.

### Reproducible Backup & Integrity Verification Lab (`tar` + `sha256sum` + `diff`)
```bash
mkdir -p ~/backup-lab ~/restore-lab
tar -czf ~/backup-lab/entreprise.tar.gz -C ~ entreprise
tar -tzf ~/backup-lab/entreprise.tar.gz
sha256sum ~/backup-lab/entreprise.tar.gz > ~/backup-lab/entreprise.tar.gz.sha256
sha256sum -c ~/backup-lab/entreprise.tar.gz.sha256
tar -xzf ~/backup-lab/entreprise.tar.gz -C ~/restore-lab
diff -r ~/entreprise ~/restore-lab/entreprise
```
*(For live PostgreSQL databases, always dump logically with `pg_dump` and validate restoration into an isolated test database rather than copying raw data directories online.)*
