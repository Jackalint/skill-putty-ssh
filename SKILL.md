---
name: putty-ssh
description: "Execute commands on a remote host via SSH using plink (PuTTY Link). Supports password auth, key auth, port forwarding, and saved sessions — no sshpass required."
category: tools
requires: {}
requires_approval: true
requires_root: never
---

Run commands on a remote host over SSH with plink (PuTTY Link). Non-interactive only — always requires a command (or `no_shell: true` for port-forward-only sessions). `-batch` mode disables all interactive prompts. Password authentication works natively via `-pw` or, more safely, `-pwfile`.

Security note: `-pw <password>` exposes the password on the local process command line — any user who can read `/proc` or run `ps` can see it. Prefer `password_file` (`-pwfile`) for any sensitive use. The handler redacts passwords from logs either way.

## Parameters
- `target` (required, string) — hostname or IP (`host`, `user@host`); if user omitted, `username` is used. Use `load_session` instead of `target` to load a saved PuTTY session.
- `command` (optional, string) — command to execute on the remote host. Required unless `command_file`, `no_shell`, or `tunnel` is set.
- `command_file` (optional, string) — path to a local file containing the remote commands (plink `-m`). Use this for multi-line scripts to avoid shell-escaping issues.
- `username` (optional, string) — SSH username (ignored if `target` contains `@`).
- `password` (optional, string) — SSH password (plink `-pw`). Exposed on the local process list — prefer `password_file`.
- `password_file` (optional, string) — path to a file containing the password (plink `-pwfile`). Safer than `password`.
- `port` (optional, integer) — SSH port (default 22).
- `key_file` (optional, string) — path to private key. PuTTY .ppk works on all versions; plink ≥0.75 also reads OpenSSH-format keys directly, so .ppk conversion is not always required.
- `hostkey` (optional, string) — expected host key fingerprint(s). May be a single SHA256 fingerprint or a comma-separated list (plink supports multiple acceptable keys for rotation scenarios).
- `load_session` (optional, string) — name of a saved PuTTY session to load (plink `-load`).
- `verbose` (optional, boolean) — pass `-v` for SSH negotiation/auth debug output.
- `compression` (optional, boolean) — enable SSH compression (`-C`).
- `agent_forward` (optional, boolean) — `true` enables agent forwarding (`-A`), `false` disables (`-a`).
- `x11_forward` (optional, boolean) — `true` enables X11 forwarding (`-X`), `false` disables (`-x`).
- `pty` (optional, boolean) — `true` forces a PTY (`-t`, needed for remote `sudo` without NOPASSWD), `false` disables (`-T`).
- `local_forward` (optional, string) — local port forward, e.g. `"8080:internal:80"` (plink `-L`). May be a list to set multiple.
- `remote_forward` (optional, string) — remote port forward (plink `-R`). May be a list.
- `dynamic_forward` (optional, string) — dynamic SOCKS forward, e.g. `"1080"` (plink `-D`). May be a list.
- `no_shell` (optional, boolean) — `-N`, do not start a shell/command (port-forward only). Suppresses the `command` requirement.
- `tunnel` (optional, string) — `-nc host:port`, open a raw TCP tunnel to `host:port` via the SSH server (use as `ProxyCommand` source). Suppresses the `command` requirement.
- `no_antispoof` (optional, boolean) — `-no-antispoof`, skip the SSH trailer prompt.
- `timeout` (optional, integer) — command timeout in seconds (default 60).

## Returns
Stdout and stderr from the remote command. On non-zero exit, stderr is appended after a `--- stderr ---` marker.

## Notes
- plink itself does not need sudo. If your remote command requires privilege, include `sudo` in the `command` value and consider setting `pty: true` so the remote `sudo` can prompt (or rely on NOPASSWD).
- First connection to a new host without `hostkey` fails in `-batch` mode — plink refuses unknown hosts. Get the fingerprint with one of:
  - `ssh-keyscan -t ed25519,rsa host | ssh-keygen -lf -` (most reliable)
  - run `plink user@host` once *without* `-batch` and accept the key
  Do NOT rely on `plink -batch ... | grep "host key"` — in batch mode plink prints a rejection message, not a fingerprint.
- `hostkey` accepts a comma-separated list; the handler will pass each as a separate `-hostkey` flag.

## See Also
- `-L`/`-R`/`-D` for tunnels, `-N` no-shell, `-nc` raw tunnels — all exposed above.
- `pscp`/`psftp` (from the same `putty-tools` package) for file transfer.
