# Kali Toolbox

A lightweight, menu-driven catalog and APT installer for common Kali Linux security tools.

## What it does
- Lists tools by category.
- Searches the built-in catalog.
- Installs selected package names from your configured Kali APT repositories.
- Uses a confirmation prompt before installation.

## Safety
This is a package manager/catalog, not an exploit launcher. Many security tools are dual-use.
Only test systems you own or have explicit written permission to assess. Do not use this tool
to access accounts, devices, networks, or data without authorization.

## Requirements
- Kali Linux (or a Debian-based system with APT; package availability may differ)
- Python 3
- sudo privileges for package installation

## Install / run
```bash
git clone https://github.com/QuietPayload/kali-toolbox.git
cd kali-toolbox
python3 kali_toolbox.py categories
python3 kali_toolbox.py list
python3 kali_toolbox.py search nmap
python3 kali_toolbox.py install nmap
```

Refresh package indexes:
```bash
python3 kali_toolbox.py update
```

Show one category:
```bash
python3 kali_toolbox.py show "Web Assessment"
```

## Important notes
- The catalog is a curated starter list, not a claim to include every available Kali package.
- Package names and availability can change. Check `apt-cache policy PACKAGE` before installing.
- For the full official package catalogue, use `apt-cache search .` or the Kali package tracker.
- No packages are installed automatically when the script starts.
