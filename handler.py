import os
import shutil
import subprocess

from modules.log_bridge import log_error, log_info
from modules.safe_exec import safe_run, _redact_argv as _redact


def _as_list(v):
    if v is None:
        return []
    if isinstance(v, (list, tuple)):
        return [str(x) for x in v if x not in (None, "")]
    s = str(v).strip()
    if not s:
        return []
    # comma-separated convenience for single-string inputs
    if "," in s and not s.startswith("/"):
        return [p.strip() for p in s.split(",") if p.strip()]
    return [s]


def handle_putty_ssh(args):
    target = args.get("target") or ""
    command = args.get("command") or ""
    command_file = args.get("command_file") or ""
    username = args.get("username") or ""
    password = args.get("password") or ""
    password_file = args.get("password_file") or ""
    port = args.get("port") or 22
    key_file = args.get("key_file") or ""
    hostkey = args.get("hostkey") or ""
    load_session = args.get("load_session") or ""
    verbose = bool(args.get("verbose"))
    compression = bool(args.get("compression"))
    agent_forward = args.get("agent_forward")
    x11_forward = args.get("x11_forward")
    pty = args.get("pty")
    local_forward = args.get("local_forward")
    remote_forward = args.get("remote_forward")
    dynamic_forward = args.get("dynamic_forward")
    no_shell = bool(args.get("no_shell"))
    tunnel = args.get("tunnel") or ""
    no_antispoof = bool(args.get("no_antispoof"))
    timeout_val = args.get("timeout") or 60

    if not target and not load_session:
        return "Error: 'target' (or 'load_session') is required"
    if not command and not command_file and not no_shell and not tunnel:
        return "Error: one of 'command', 'command_file', 'no_shell', or 'tunnel' must be provided"

    plink_path = shutil.which("plink")
    if not plink_path:
        return "Error: plink not installed. This skill's INSTALL.md provides the install procedure (putty-tools package)."

    if key_file and not os.path.isfile(key_file):
        return f"Error: key_file not found: {key_file}"
    if password_file and not os.path.isfile(password_file):
        return f"Error: password_file not found: {password_file}"
    if command_file and not os.path.isfile(command_file):
        return f"Error: command_file not found: {command_file}"

    # Compose user@host
    if target and "@" in target:
        user_host = target
    elif username and target:
        user_host = f"{username}@{target}"
    else:
        user_host = target  # may be empty if load_session is used alone

    argv = [plink_path, "-batch"]

    if verbose:
        argv.append("-v")
    if compression:
        argv.append("-C")
    if agent_forward is True:
        argv.append("-A")
    elif agent_forward is False:
        argv.append("-a")
    if x11_forward is True:
        argv.append("-X")
    elif x11_forward is False:
        argv.append("-x")
    if pty is True:
        argv.append("-t")
    elif pty is False:
        argv.append("-T")
    if no_antispoof:
        argv.append("-no-antispoof")

    if password:
        argv += ["-pw", str(password)]
    if password_file:
        argv += ["-pwfile", str(password_file)]
    if key_file:
        argv += ["-i", str(key_file)]
    for hk in _as_list(hostkey):
        argv += ["-hostkey", hk]
    if load_session:
        argv += ["-load", str(load_session)]

    for lf in _as_list(local_forward):
        argv += ["-L", lf]
    for rf in _as_list(remote_forward):
        argv += ["-R", rf]
    for df in _as_list(dynamic_forward):
        argv += ["-D", df]

    try:
        argv += ["-P", str(int(port))]
    except (TypeError, ValueError):
        return f"Error: invalid port value: {port!r}"

    if no_shell:
        argv.append("-N")

    if user_host:
        argv.append(user_host)

    if tunnel:
        argv += ["-nc", str(tunnel)]
    elif command_file:
        argv += ["-m", str(command_file)]
    elif command and not no_shell:
        argv.append(command)

    log_info(f"Running plink: {_redact(argv)}")

    try:
        result = safe_run(
            argv,
            timeout=timeout_val,
        )

        output = result.stdout.strip() if result.stdout else ""
        if result.returncode != 0 and result.stderr and result.stderr.strip():
            if output:
                output += "\n--- stderr ---\n" + result.stderr.strip()
            else:
                output = result.stderr.strip()
        if result.returncode != 0 and not output:
            return f"plink exited with code {result.returncode}"

        if not output:
            return "(no output)"
        if len(output) > 8000:
            output = output[:8000] + f"\n... [truncated at 8000 chars; total {len(output)} chars] ..."
        return output

    except subprocess.TimeoutExpired:
        log_error(
            "plink command timed out",
            extra={"target": target, "argv": _redact(argv)},
        )
        return (
            f"Error: plink timed out after {timeout_val} seconds. "
            "This may be a slow remote command, or connection setup "
            "(DNS, TCP, host-key rejection in -batch mode) never completed."
        )
    except FileNotFoundError:
        return "Error: plink not found on system PATH"
    except PermissionError as e:
        log_error(
            "Permission denied running plink",
            exception=e,
            extra={"argv": _redact(argv)},
        )
        return "Error: Permission denied running plink"
    except Exception as e:
        log_error("ssh handler failed", exception=e, extra={"target": target})
        return f"Error running plink: {e}"
