import os
import platform
import socket
import subprocess
from datetime import datetime


def check_system_vulnerabilities():
    """
    Educational local system security scanner.
    Checks basic security information on the machine
    running Cyber Master.
    """

    results = []

    system = platform.system()
    hostname = socket.gethostname()

    # -----------------------------
    # SYSTEM INFORMATION
    # -----------------------------
    results.append({
        "check": "Operating System",
        "status": "INFO",
        "details": platform.platform()
    })

    results.append({
        "check": "Hostname",
        "status": "INFO",
        "details": hostname
    })

    # -----------------------------
    # LOCALHOST CHECK
    # -----------------------------
    try:
        ip_address = socket.gethostbyname(hostname)

        results.append({
            "check": "Local IP",
            "status": "INFO",
            "details": ip_address
        })

    except Exception:
        results.append({
            "check": "Local IP",
            "status": "WARNING",
            "details": "Unable to determine local IP address"
        })

    # -----------------------------
    # COMMON SECURITY CHECKS
    # -----------------------------

    # Check whether firewall command is available
    firewall_status = "UNKNOWN"

    try:
        if system == "Windows":
            command = [
                "powershell",
                "-Command",
                "Get-NetFirewallProfile | Select-Object Name,Enabled"
            ]

            output = subprocess.check_output(
                command,
                text=True,
                stderr=subprocess.DEVNULL
            )

            if "True" in output:
                firewall_status = "ACTIVE"
            else:
                firewall_status = "CHECK REQUIRED"

        elif system == "Linux":
            command = ["sh", "-c", "ufw status"]

            output = subprocess.check_output(
                command,
                text=True,
                stderr=subprocess.DEVNULL
            )

            if "active" in output.lower():
                firewall_status = "ACTIVE"
            else:
                firewall_status = "CHECK REQUIRED"

    except Exception:
        firewall_status = "UNKNOWN"

    results.append({
        "check": "Firewall",
        "status": firewall_status,
        "details": "Local firewall status"
    })

    # -----------------------------
    # CHECK COMMONLY USED PORTS
    # -----------------------------

    common_ports = {
        21: "FTP",
        22: "SSH",
        23: "Telnet",
        25: "SMTP",
        53: "DNS",
        80: "HTTP",
        443: "HTTPS",
        3306: "MySQL"
    }

    open_ports = []

    for port, service in common_ports.items():

        try:
            sock = socket.socket(
                socket.AF_INET,
                socket.SOCK_STREAM
            )

            sock.settimeout(0.3)

            result = sock.connect_ex(
                ("127.0.0.1", port)
            )

            sock.close()

            if result == 0:
                open_ports.append({
                    "port": port,
                    "service": service
                })

        except Exception:
            pass

    for item in open_ports:
        results.append({
            "check": f"Port {item['port']}",
            "status": "OPEN",
            "details": item["service"]
        })

    # -----------------------------
    # SECURITY SCORE
    # -----------------------------

    warnings = len([
        r for r in results
        if r["status"] in ["WARNING", "CHECK REQUIRED"]
    ])

    open_port_count = len(open_ports)

    score = 100

    score -= warnings * 10
    score -= open_port_count * 3

    score = max(0, min(100, score))

    if score >= 80:
        risk = "LOW"
    elif score >= 50:
        risk = "MEDIUM"
    else:
        risk = "HIGH"

    return {
        "scanner": "Cyber Master System Vulnerability Scanner",
        "scan_time": datetime.now().isoformat(),
        "system": system,
        "hostname": hostname,
        "security_score": score,
        "risk_level": risk,
        "results": results
    }