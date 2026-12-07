# 02 — Users, Groups, Unix Permissions & POSIX ACLs

## 1. Account & Group Setup (`devteam` Scenario)

To simulate least-privilege team access on a Linux server without sharing credentials:
- `dodi` (UID/GID `1000`): owner / operator account.
- `amina` (UID `1002`): member of secondary group `devteam`.
- `karim`: account outside `devteam` used to validate access denial (and later granted fine-grained read-only access in the POSIX ACL extension).

```bash
# Inspect existing accounts and groups before mutating
getent passwd amina
getent group devteam

# Create only if absent
sudo groupadd devteam
sudo adduser amina
sudo adduser karim
sudo usermod -aG devteam amina   # -aG appends without wiping existing secondary groups

# Verify membership
id amina
id karim
getent group devteam
```

> **Operational note:** Adding a user to a new secondary group requires a fresh login session (or `sudo -u <user>`) for the updated group list to apply. Limit `sudo` membership to authorized administrators and never grant admin rights to service accounts.

---

## 2. Unix Permissions & Real `Permission denied` Diagnostic

### Target Permissions Matrix
| Path | Owner:Group | Mode | Meaning |
| :--- | :--- | :---: | :--- |
| `/srv/devteam` | `dodi:devteam` | `750` (`drwxr-x---`) | Owner `rwx`, group `r-x` (traverse + list), others `---` |
| `/srv/devteam/projet.txt` | `dodi:devteam` | `640` (`-rw-r-----`) | Owner `rw-`, group `r--`, others `---` |
| Collaborative write variant | `dodi:devteam` | `2770` dir / `660` file | `setgid` (`2`) ensures new files inherit `devteam` group ownership |

### Reproducible Setup & Verification Commands
```bash
sudo mkdir -p /srv/devteam
sudo chown dodi:devteam /srv/devteam
sudo chmod 750 /srv/devteam

printf "Projet test\n" | sudo tee /srv/devteam/projet.txt >/dev/null
sudo chown dodi:devteam /srv/devteam/projet.txt
sudo chmod 640 /srv/devteam/projet.txt

# Diagnostic verification chain
ls -ld /srv/devteam
ls -l /srv/devteam/projet.txt
namei -l /srv/devteam/projet.txt
id amina
sudo -u amina cat /srv/devteam/projet.txt
sudo -u karim cat /srv/devteam/projet.txt
```

### Diagnostic Trace Recorded
- During the lab run, `sudo -u amina cat /srv/devteam/projet.txt` returned **`Permission denied`**.
- **Troubleshooting checklist before changing any permission bit:**
  1. Inspect every parent directory's execute (`x`) traversal bit with `namei -l /srv/devteam/projet.txt`.
  2. Verify file ownership & group (`ls -l`) and whether ACL masks override group rights (`getfacl`).
  3. Confirm effective groups in the target execution context (`sudo -u amina id`).

---

## 3. POSIX ACL Extension (Reproducible Procedure — To Validate in VM)

> **Status:** Studied & documented procedure (not yet validated with captured VM output; run in an isolated VM and record results in [`docs/lab-journal.md`](lab-journal.md)).

When requirements go beyond Unix's 3 classes (`user`, `group`, `other`) — for example granting `karim` read-only access to a `devteam` shared directory without adding him to `devteam`:

```bash
sudo apt install acl
sudo groupadd compta
sudo mkdir -p /srv/acl-lab
sudo chown dodi:devteam /srv/acl-lab
sudo chmod 2770 /srv/acl-lab

# Grant karim read + traverse on existing directory and as default ACL for new files
sudo setfacl -m u:karim:rx /srv/acl-lab
sudo setfacl -m d:u:karim:rx /srv/acl-lab
getfacl /srv/acl-lab

# Test expected behavior (read allowed, creation denied)
sudo -u dodi touch /srv/acl-lab/test.txt
getfacl /srv/acl-lab/test.txt
sudo -u karim cat /srv/acl-lab/test.txt
sudo -u karim touch /srv/acl-lab/interdit.txt   # Expected: Permission denied

# Cleanup extended ACLs
# sudo setfacl -x u:karim /srv/acl-lab
# sudo setfacl -b /srv/acl-lab
```

**Key pitfalls:**
- Always inspect the ACL `mask::` entry, which caps effective permissions for named users and groups.
- Default ACLs (`d:u:...`) only apply to **newly created** entries — they do not retroactively update existing files.
- **Linux vs. Windows mental model:** Unix permissions + POSIX ACLs correspond to Windows **NTFS ACLs** (assigned via Active Directory security groups), whereas **GPOs** govern machine/user behavior rather than acting as a direct `chmod` equivalent.
