# Lab Verification Journal & Evidence Matrix

Every entry below strictly distinguishes **Confirmed** observations (from November 2026 lab sessions or automated local `pytest` runs) from **Reproducible Procedures** awaiting fresh VirtualBox screenshot capture.

| # | Area | Status | Evidence / Observed Trace | Recommended VM Screenshot Slot |
| :-: | :--- | :---: | :--- | :--- |
| 01 | Ubuntu VM & VPS kernel audit | **Confirmed** | Ubuntu 24.04.5 VM (`dodivm`/`banc-linux`) & Ubuntu 24.04.4 VPS (`6.8.0-147-generic`, KVM/OpenStack) | `evidence/01-host-os-info.png` |
| 02 | Users & groups (`devteam`) | **Confirmed** | `dodi` (UID/GID 1000), `amina` (UID 1002 ∈ `devteam`), `karim` initially absent | `evidence/02-id-amina-devteam.png` |
| 03 | Unix permissions diagnostic | **Confirmed** | `/srv/devteam` (`750`), `projet.txt` (`640`), `sudo -u amina cat` returned `Permission denied` (diagnostic case logged; post-fix pass to re-capture) | `evidence/03-permissions-test.png` |
| 04 | POSIX ACLs (`setfacl`/`getfacl`) | **To Validate** | Procedure documented in `docs/02-users-permissions-acl.md`; run in isolated VM and verify `karim` read-only access | `evidence/04-acl-getfacl.png` |
| 05 | 3-NIC Netplan (`enp0s9` DHCP) | **Confirmed** | `enp0s9` started `DOWN`/`unmanaged` → configured `99-enp0s9.yaml` (`metric 300`) → `UP` with `192.168.100.107/24` | `evidence/05-netplan-ip-route.png` |
| 06 | SSH / SCP incident (`C:` host) | **Confirmed** | `scp` from Linux to `C:\...` failed (`Could not resolve hostname c`); fixed by running `scp -r` from Windows CMD | `evidence/06-ssh-scp-fix.png` |
| 07 | VPS resources & `journalctl` | **Confirmed** | Uptime `10d 6h`, load `0.52/0.43/0.43`, RAM `6.7/7.6 GiB`, swap `4.0/4.0 GiB`, disk `82%`, inodes `6%`, `nginx` active, `0` failed units, non-sudo `journalctl` permissions warning | `evidence/07-vps-resources.png` |
| 08 | Bash scripts (`verifier_fichier.sh`, `test_ping.sh`) | **Reproducible** | Exit codes `0`/`1`/`2` & timestamped ping logic implemented in `scripts/`; re-run in Linux VM to capture terminal logs | `evidence/08-bash-checks.png` |
| 09 | Python JSON config (`A01`) + `pytest` bench | **Confirmed** | `prgrm1.py` resolved `FileNotFoundError` → output `A01`; extended `read_config.py`, `test_health.py`, and `test_validation_bench.py` verified via `pytest -v` | `evidence/09-pytest-pass.png` |
| 10 | Custom `systemd` unit (`mon-api.service`) | **To Validate** | Unit template ready in `config/mon-api.service`; deploy in VM and verify `systemctl status` + `curl /health` | `evidence/10-systemd-mon-api.png` |
| 11 | Backup & restore (`tar`/`sha256sum`/`diff`) | **To Validate** | Procedure ready in `docs/03-services-diagnostics-incidents.md`; verify integrity hash & zero diff | `evidence/11-backup-restore.png` |

## Evidence Capture Standard (Per Run)
When adding raw screenshots or terminal outputs under `evidence/`, record:
1. Date & VM/host identifier (anonymized)
2. Precondition
3. Exact command executed
4. Observed output & exit code (`$?`)
5. Any discrepancy, root cause, fix applied, and post-fix verification
