<div align="center">

# `putty-ssh`

### Putty-SSH

_Execute commands on a remote host via SSH using plink (PuTTY Link). Supports password auth, key auth, port forwarding, and saved sessions — no sshpass required._

[![MITRE ATT&CK](https://img.shields.io/static/v1?label=MITRE+ATT%26CK&message=Lateral+Movement&color=43aa8b&style=for-the-badge)](https://attack.mitre.org/tactics/TA0008/) ![approval](https://img.shields.io/static/v1?label=approval&message=required&color=critical&style=for-the-badge) ![root](https://img.shields.io/static/v1?label=root&message=never&color=success&style=for-the-badge)

</div>

---

## Overview

Run commands on a remote host over SSH with plink (PuTTY Link). Non-interactive only — always requires a command (or `no_shell: true` for port-forward-only sessions). `-batch` mode disables all interactive prompts. Password authentication works natively via `-pw` or, more safely, `-pwfile`.

## At a Glance

| Property | Value |
| :--- | :--- |
| **MITRE ATT&CK Tactic** | [Lateral Movement](https://attack.mitre.org/tactics/TA0008/) (`TA0008`) |
| **Requires Approval** | Yes |
| **Requires Root** | Never |
| **Install Timeout** | `120s` |

## Installation

<details open>
<summary><b>&nbsp;Install</b></summary>

```bash
sudo apt install -y putty-tools
```

</details>

<details>
<summary><b>&nbsp;Verify installation</b></summary>

```bash
command -v plink >/dev/null && plink -V >/dev/null 2>&1
```

</details>

<details>
<summary><b>&nbsp;Uninstall</b></summary>

```bash
sudo apt remove -y putty-tools
```

</details>

> [!NOTE]
> Installing the putty-tools apt package (plink, puttygen, pscp, psftp).

## Documentation

| File | Contents |
| :--- | :--- |
| [`SKILL.md`](SKILL.md) | Parameter reference, returns, examples, edge cases |
| [`INSTALL.md`](INSTALL.md) | Install / uninstall pipeline |
| [`handler.py`](handler.py) | Python implementation |

---

<div align="center">

<sub>Part of the <b>OpenWar</b> <code>skills/tools</code> collection</sub>

</div>
