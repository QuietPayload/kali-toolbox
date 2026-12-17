#!/usr/bin/env python3
"""Kali Toolbox: a safe, menu-driven installer/catalog for Kali Linux tools.

This utility installs packages from Kali's configured APT repositories.
It does not exploit systems, scan targets automatically, or bypass authorization.
Use security tools only on systems you own or have explicit permission to test.
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from dataclasses import dataclass

@dataclass(frozen=True)
class Tool:
    package: str
    category: str
    description: str
    risk: str = "dual-use"

TOOLS = [
    Tool("nmap", "Reconnaissance", "Network discovery and service enumeration"),
    Tool("masscan", "Reconnaissance", "High-speed port scanner; use only with authorization"),
    Tool("dnsutils", "Reconnaissance", "DNS lookup utilities (dig, nslookup)"),
    Tool("whois", "Reconnaissance", "Domain and IP registration lookups"),
    Tool("theharvester", "OSINT", "Collect publicly available names, emails and hosts"),
    Tool("recon-ng", "OSINT", "Modular open-source intelligence framework"),
    Tool("maltego", "OSINT", "Link-analysis platform (availability may vary by repository)"),
    Tool("amass", "OSINT", "Attack-surface mapping and asset discovery"),
    Tool("subfinder", "OSINT", "Passive subdomain discovery"),
    Tool("whatweb", "Web Assessment", "Identify web technologies"),
    Tool("nikto", "Web Assessment", "Web server checks"),
    Tool("gobuster", "Web Assessment", "Directory, DNS and virtual-host discovery"),
    Tool("ffuf", "Web Assessment", "Web fuzzing"),
    Tool("feroxbuster", "Web Assessment", "Content discovery"),
    Tool("burpsuite", "Web Assessment", "Web application testing proxy"),
    Tool("zaproxy", "Web Assessment", "Web application security scanner"),
    Tool("sqlmap", "Web Assessment", "SQL injection testing automation"),
    Tool("wapiti", "Web Assessment", "Web application vulnerability scanner"),
    Tool("wfuzz", "Web Assessment", "Web application fuzzing"),
    Tool("whatweb", "Web Assessment", "Web technology fingerprinting"),
    Tool("wireshark", "Network Analysis", "Packet capture and protocol analysis"),
    Tool("tshark", "Network Analysis", "Command-line packet analyzer"),
    Tool("tcpdump", "Network Analysis", "Packet capture from the terminal"),
    Tool("ettercap-text-only", "Network Analysis", "Network traffic analysis and testing"),
    Tool("bettercap", "Network Analysis", "Network assessment framework"),
    Tool("netcat-openbsd", "Network Analysis", "TCP/UDP networking utility"),
    Tool("socat", "Network Analysis", "Advanced socket relay utility"),
    Tool("aircrack-ng", "Wireless Security", "Wireless network security auditing suite"),
    Tool("kismet", "Wireless Security", "Wireless network detector and monitor"),
    Tool("reaver", "Wireless Security", "WPS security auditing tool"),
    Tool("wifite", "Wireless Security", "Wireless auditing helper; authorized labs only"),
    Tool("bluez", "Wireless Security", "Bluetooth protocol stack and utilities"),
    Tool("hcxdumptool", "Wireless Security", "Wireless capture utility; authorized labs only"),
    Tool("hashcat", "Password Auditing", "Password hash recovery and auditing"),
    Tool("john", "Password Auditing", "John the Ripper password auditing suite"),
    Tool("hydra", "Password Auditing", "Login auditing tool; authorized testing only"),
    Tool("crunch", "Password Auditing", "Wordlist generator"),
    Tool("seclists", "Password Auditing", "Security testing wordlists"),
    Tool("cewl", "Password Auditing", "Custom wordlist generator"),
    Tool("ophcrack", "Password Auditing", "Windows password auditing utility"),
    Tool("metasploit-framework", "Exploitation Labs", "Framework for validating vulnerabilities in labs"),
    Tool("searchsploit", "Exploitation Labs", "Search local Exploit-DB copies"),
    Tool("exploitdb", "Exploitation Labs", "Exploit-DB archive"),
    Tool("set", "Social Engineering Labs", "Social-Engineer Toolkit; use only in controlled labs"),
    Tool("yersinia", "Network Testing", "Layer 2 protocol security testing"),
    Tool("snmp", "Network Testing", "SNMP utilities"),
    Tool("onesixtyone", "Network Testing", "SNMP community-string auditing"),
    Tool("ike-scan", "Network Testing", "IKE/IPsec discovery and testing"),
    Tool("enum4linux-ng", "Enumeration", "Windows/Samba enumeration"),
    Tool("smbclient", "Enumeration", "SMB client utilities"),
    Tool("samba", "Enumeration", "SMB/CIFS file and printer services"),
    Tool("ldap-utils", "Enumeration", "LDAP query utilities"),
    Tool("rpcbind", "Enumeration", "RPC service utilities"),
    Tool("gdb", "Reverse Engineering", "GNU debugger"),
    Tool("radare2", "Reverse Engineering", "Reverse engineering framework"),
    Tool("ghidra", "Reverse Engineering", "Software reverse engineering suite"),
    Tool("binwalk", "Reverse Engineering", "Firmware analysis utility"),
    Tool("strings", "Reverse Engineering", "Extract printable strings from binaries"),
    Tool("strace", "Reverse Engineering", "Trace system calls"),
    Tool("ltrace", "Reverse Engineering", "Trace library calls"),
    Tool("checksec", "Binary Security", "Inspect binary security properties"),
    Tool("pwntools", "Binary Security", "Python framework for CTF and exploit development"),
    Tool("file", "Forensics", "Identify file types"),
    Tool("exiftool", "Forensics", "Read and write file metadata"),
    Tool("foremost", "Forensics", "File carving"),
    Tool("scalpel", "Forensics", "File carving utility"),
    Tool("sleuthkit", "Forensics", "Digital forensics command-line tools"),
    Tool("autopsy", "Forensics", "Digital forensics graphical platform"),
    Tool("volatility3", "Memory Forensics", "Memory forensics framework"),
    Tool("yara", "Malware Analysis", "Identify and classify files with rules"),
    Tool("clamav", "Malware Analysis", "Antivirus scanning toolkit"),
    Tool("pev", "Malware Analysis", "PE file analysis tools"),
    Tool("olevba", "Malware Analysis", "Analyze suspicious Office documents"),
    Tool("chkrootkit", "Host Security", "Check for signs of known rootkits"),
    Tool("rkhunter", "Host Security", "Rootkit and local security checks"),
    Tool("lynis", "Host Security", "System security auditing"),
    Tool("auditd", "Host Security", "Linux audit framework"),
    Tool("ufw", "Host Security", "Uncomplicated firewall"),
    Tool("fail2ban", "Host Security", "Intrusion prevention for repeated failed logins"),
    Tool("docker.io", "Development", "Container runtime"),
    Tool("git", "Development", "Version control"),
    Tool("python3-pip", "Development", "Python package installer"),
    Tool("python3-venv", "Development", "Python virtual environments"),
    Tool("build-essential", "Development", "Compiler and build tools"),
    Tool("curl", "Utilities", "Transfer data from URLs"),
    Tool("wget", "Utilities", "Download files"),
    Tool("jq", "Utilities", "Process JSON from the command line"),
    Tool("tmux", "Utilities", "Terminal multiplexer"),
    Tool("htop", "Utilities", "Interactive process viewer"),
    Tool("gparted", "Utilities", "Partition editor"),
]

# Remove duplicate package entries while preserving the first description.
_seen = set()
TOOLS = [t for t in TOOLS if not (t.package.strip() in _seen or _seen.add(t.package.strip()))]

def run(command: list[str], *, check: bool = True) -> int:
    try:
        return subprocess.run(command, check=check).returncode
    except FileNotFoundError:
        print(f"Missing command: {command[0]}")
        return 127
    except subprocess.CalledProcessError as exc:
        return exc.returncode

def categories() -> list[str]:
    return sorted({t.category for t in TOOLS})

def list_tools(category: str | None = None) -> None:
    selected = [t for t in TOOLS if category is None or t.category.lower() == category.lower()]
    if not selected:
        print("No catalog entries found.")
        return
    for cat in sorted({t.category for t in selected}):
        print(f"\\n[{cat}]")
        for t in selected:
            if t.category == cat:
                print(f"  {t.package:<24} {t.description}")

def apt_install(packages: list[str]) -> None:
    if shutil.which("apt") is None:
        print("APT was not found. This installer is intended for Kali Linux.")
        raise SystemExit(1)
    if not packages:
        print("No packages selected.")
        return
    if not shutil.which("sudo") and hasattr(__import__("os"), "geteuid") and __import__("os").geteuid() != 0:
        print("Install sudo or run this script as root.")
        raise SystemExit(1)
    print("Packages to install:", ", ".join(packages))
    if input("Continue? [y/N] ").strip().lower() != "y":
        print("Cancelled.")
        return
    cmd = ["apt", "install", "-y", *packages]
    if shutil.which("sudo") and __import__("os").geteuid() != 0:
        cmd = ["sudo", *cmd]
    run(cmd, check=False)

def main() -> None:
    parser = argparse.ArgumentParser(description="Kali Toolbox — catalog and install Kali security tools.")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("list", help="List all catalog tools")
    sub.add_parser("categories", help="List tool categories")
    cat = sub.add_parser("show", help="Show tools in one category")
    cat.add_argument("category")
    install = sub.add_parser("install", help="Install one or more APT package names")
    install.add_argument("packages", nargs="+")
    search = sub.add_parser("search", help="Search the catalog by name or description")
    search.add_argument("term")
    sub.add_parser("update", help="Refresh APT package indexes")
    args = parser.parse_args()

    if args.command == "list":
        list_tools()
    elif args.command == "categories":
        print("\\n".join(categories()))
    elif args.command == "show":
        list_tools(args.category)
    elif args.command == "install":
        apt_install(args.packages)
    elif args.command == "search":
        term = args.term.lower()
        matches = [t for t in TOOLS if term in t.package.lower() or term in t.description.lower() or term in t.category.lower()]
        for t in matches:
            print(f"{t.package:<24} [{t.category}] {t.description}")
        if not matches:
            print("No match in the built-in catalog. Try: apt-cache search <term>")
    elif args.command == "update":
        cmd = ["apt", "update"]
        if shutil.which("sudo") and __import__("os").geteuid() != 0:
            cmd = ["sudo", *cmd]
        run(cmd, check=False)

if __name__ == "__main__":
    main()
