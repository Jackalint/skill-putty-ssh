---
tool: putty-ssh
check: command -v plink >/dev/null && plink -V >/dev/null 2>&1
install: sudo apt install -y putty-tools
uninstall: sudo apt remove -y putty-tools
timeout: 120
startup_message: "Installing the putty-tools apt package (plink, puttygen, pscp, psftp)."
---
