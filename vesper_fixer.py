import os
import re
import csv
import sys
import json
import time
import glob
import shutil
import ctypes
import winreg
import hashlib
import subprocess
from pathlib import Path
from datetime import datetime

# ==============================================================================
# ANSI DARK COSMIC THEME ENGINE (NO EMOJIS / PURE ENGLISH ASCII)
# ==============================================================================
RESET   = "\033[0m"
BOLD    = "\033[1m"
DIM     = "\033[2m"

C_VOID  = "\033[38;2;90;95;115m"
C_SLATE = "\033[38;2;140;148;170m"
C_WHITE = "\033[38;2;232;236;246m"
C_VIO   = "\033[38;2;155;105;255m"
C_CYAN  = "\033[38;2;90;210;255m"
C_OK    = "\033[38;2;85;225;150m"
C_WARN  = "\033[38;2;255;195;85m"
C_ERR   = "\033[38;2;255;90;110m"

SELF_PATHS = set()
for _p in [sys.executable, os.path.abspath(sys.argv[0]), getattr(sys, "_MEIPASS", "")]:
    if _p:
        SELF_PATHS.add(os.path.normcase(os.path.normpath(_p)))

SCAN_EXTENSIONS = {
    ".exe", ".bat", ".cmd", ".ps1", ".vbs", ".vbe", ".js", ".jse",
    ".hta", ".py", ".pyw", ".scr", ".pif", ".com", ".wsf", ".msi", ".lnk"
}

QUARANTINE_DIR = r"C:\VESPER_QUARANTINE"
MAX_INSPECT_BYTES = 30 * 1024 * 1024  # 30 MB per file


def init_console():
    """Enable ANSI TrueColor rendering, dark console theme, and wide layout."""
    if os.name == "nt":
        try:
            kernel32 = ctypes.windll.kernel32
            kernel32.SetConsoleTitleW("VESPER FIXER v4.0 // ANTI-LOCKER, MALWARE SHIELD & AUTO-FIX")
            handle = kernel32.GetStdHandle(-11)
            mode = ctypes.c_ulong()
            kernel32.GetConsoleMode(handle, ctypes.byref(mode))
            kernel32.SetConsoleMode(handle, mode.value | 0x0004)
            os.system("color 07")
            os.system("mode con: cols=112 lines=40")
        except Exception:
            pass


def clear():
    os.system("cls" if os.name == "nt" else "clear")


def is_admin():
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


def ts():
    return datetime.now().strftime("%H:%M:%S")


def log(tag, msg, color=C_SLATE):
    print(f"  {C_VOID}[{ts()}] [{color}{tag:<8}{C_VOID}]{RESET} {C_WHITE}{msg}{RESET}", flush=True)


def log_dim(tag, msg, color=C_VOID):
    print(f"  {C_VOID}[{ts()}] [{color}{tag:<8}{C_VOID}] {C_SLATE}{msg}{RESET}", flush=True)


def pause():
    print(f"\n  {C_VOID}------------------------------------------------------------------------------------------------{RESET}")
    input(f"  {C_SLATE}[Press ENTER to return to main menu]{RESET} ")


def header():
    clear()
    priv = f"{C_OK}ADMINISTRATOR{RESET}" if is_admin() else f"{C_WARN}STANDARD USER{RESET}"
    banner = rf"""
  {C_VIO}================================================================================================{RESET}
  {C_VIO} __      __ ______  _____  _____  ______  _____     ______  _____ __   __ ______  _____        {RESET}
  {C_VIO} \ \    / /|  ____|/ ____||  __ \|  ____||  __ \   |  ____||_   _|\ \ / /|  ____||  __ \       {RESET}
  {C_CYAN}  \ \  / / | |__  | (___  | |__) | |__   | |__) |  | |__     | |   \ V / | |__   | |__) |      {RESET}
  {C_CYAN}   \ \/ /  |  __|  \___ \ |  ___/|  __|  |  _  /   |  __|    | |    > <  |  __|  |  _  /       {RESET}
  {C_SLATE}    \  /   | |____ ____) || |    | |____ | | \ \   | |      _| |_  / . \ | |____ | | \ \       {RESET}
  {C_SLATE}     \/    |______|_____/ |_|    |______||_|  \_\  |_|     |_____|/_/ \_\|______||_|  \_\      {RESET}
  {C_VIO}================================================================================================{RESET}
  {C_VOID}  BUILD: v4.0 ANTI-LOCKER SHIELD   |   PRIVILEGE: {priv}   {C_VOID}|   FEED: LIVE REAL-TIME{RESET}
  {C_VOID}------------------------------------------------------------------------------------------------{RESET}
"""
    print(banner, flush=True)


def show_fix_done(module_title, summary_items):
    """Display the prominent FIX DONE completion banner and summary metrics."""
    done_art = rf"""
  {C_OK}================================================================================================{RESET}
  {C_OK}   ______  _____ __   __    _____    ____   _   _  ______  {RESET}
  {C_OK}  |  ____||_   _|\ \ / /   |  __ \  / __ \ | \ | ||  ____| {RESET}
  {C_CYAN}  | |__     | |   \ V /    | |  | || |  | ||  \| || |__    {RESET}
  {C_CYAN}  |  __|    | |    > <     | |  | || |  | || . ` ||  __|   {RESET}
  {C_OK}  | |      _| |_  / . \    | |__| || |__| || |\  || |____  {RESET}
  {C_OK}  |_|     |_____|/_/ \_\   |_____/  \____/ |_| \_||______| {RESET}
  {C_OK}================================================================================================{RESET}
  {BOLD}{C_OK}  STATUS  :: FIX DONE  |  MODULE: {module_title}{RESET}
  {C_VOID}------------------------------------------------------------------------------------------------{RESET}"""
    print(done_art, flush=True)
    for label, val in summary_items:
        print(f"  {C_VIO}  >>{RESET} {C_SLATE}{label:<38}{RESET} {C_WHITE}{val}{RESET}", flush=True)
    print(f"  {C_OK}================================================================================================{RESET}", flush=True)


def run_live_command(cmd, tag="EXEC"):
    try:
        proc = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            errors="replace"
        )
        if proc.stdout:
            for line in proc.stdout:
                cleaned = line.strip()
                if cleaned:
                    log(tag, cleaned, C_SLATE)
        proc.wait()
        return proc.returncode
    except Exception as e:
        log("ERR", f"Command failed: {e}", C_ERR)
        return 1


def run_ps(cmd, timeout=30):
    try:
        res = subprocess.run(
            ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", cmd],
            capture_output=True, text=True, errors="replace", timeout=timeout
        )
        return res.stdout.strip(), res.returncode
    except Exception as e:
        return str(e), 1


def is_self_file(path):
    if not path:
        return False
    norm = os.path.normcase(os.path.normpath(path))
    if norm in SELF_PATHS:
        return True
    meipass = getattr(sys, "_MEIPASS", "")
    if meipass and norm.startswith(os.path.normcase(os.path.normpath(meipass))):
        return True
    base = os.path.basename(norm)
    if base in ("vesper_fixer.exe", "vesper_fixer.py"):
        return True
    return False


def extract_exe_path(command_str):
    """Extract an executable or script file path from a command line string."""
    if not command_str:
        return None
    expanded = os.path.expandvars(command_str.strip())
    m = re.search(
        r'([A-Za-z]:\\[^"\r\n<>|]+?\.(?:exe|bat|cmd|ps1|vbs|vbe|js|jse|hta|py|pyw|scr|com|wsf))',
        expanded, re.IGNORECASE
    )
    if m:
        p = m.group(1).strip()
        if os.path.isfile(p):
            return p
    return None


def is_suspicious_location(path):
    """Return True if a binary resides in a common malware drop folder."""
    if not path:
        return False
    low = os.path.normcase(os.path.normpath(path))
    risky_roots = [
        os.path.normcase(os.environ.get("TEMP", "")),
        r"c:\windows\temp",
        os.path.normcase(os.path.join(os.environ.get("USERPROFILE", ""), "downloads")),
        os.path.normcase(os.path.join(os.environ.get("USERPROFILE", ""), "desktop")),
        os.path.normcase(os.path.join(os.environ.get("USERPROFILE", ""), "onedrive", "desktop")),
        r"c:\users\public",
        r"c:\programdata",
        os.path.normcase(os.environ.get("APPDATA", "")),
        os.path.normcase(os.environ.get("LOCALAPPDATA", "")),
    ]
    trusted_substrings = (
        "\\microsoft\\", "\\google\\", "\\discord\\", "\\discordptb\\", "\\discordcanary\\",
        "\\brave\\", "\\mozilla\\", "\\nvidia\\", "\\amd\\", "\\intel\\", "\\steam\\",
        "\\spotify\\", "\\vscode\\", "\\programs\\python\\", "\\programs\\microsoft vs code\\",
        "\\packages\\", "\\githubdesktop\\", "\\onedrive\\", "\\cursor\\", "\\windowsapps\\"
    )
    if any(t in low for t in trusted_substrings):
        return False
    for r in risky_roots:
        if r and low.startswith(r):
            return True
    return False


# ==============================================================================
# THREAT, GRABBER, LOCKER & PERSISTENCE SIGNATURE ENGINE
# ==============================================================================
WEBHOOK_RE = re.compile(
    r"https?://(?:ptb\.|canary\.)?discord(?:app)?\.com/api/web" + r"hooks/\d+/[A-Za-z0-9_\-]{20,}",
    re.IGNORECASE
)
TELEGRAM_RE = re.compile(
    r"https?://api\.tele" + r"gram\.org/bot\d+:[A-Za-z0-9_\-]{20,}",
    re.IGNORECASE
)

# Dynamically joined byte patterns so the scanner itself does not trigger false positives
THREAT_RULES = [
    ("GRABBER", "Discord Encrypted Token Prefix", 45,
     [("dqw4w9" + "wgxcq").encode()]),
    ("GRABBER", "Discord LevelDB Token Storage Access", 35,
     [("local storage\\level" + "db").encode(), ("local storage/level" + "db").encode()]),
    ("GRABBER", "Discord API User / Billing Extraction", 30,
     [("discord.com/api/v9/users/@" + "me").encode(), ("discordapp.com/api/v9/users/@" + "me").encode(),
      ("billing/payment-" + "sources").encode()]),
    ("STEALER", "Browser Credential / Cookie Database Target", 35,
     [("login " + "data").encode(), ("network\\cook" + "ies").encode(), ("web " + "data").encode()]),
    ("STEALER", "Windows DPAPI Master Key Decryption", 35,
     [("cryptunprotect" + "data").encode(), ("os_crypt" + "\x22").encode(), ("encrypted_" + "key").encode()]),
    ("STEALER", "Crypto Wallet File Targeting", 35,
     [("exodus\\" + "exodus.wallet").encode(), ("nkbihfbeogaeaoehlefnkodbefgpg" + "knn").encode(),
      ("atomic\\local " + "storage").encode()]),
    ("LOCKER", "Workstation Lock / Forced Screen Lock Call", 45,
     [("lockwork" + "station").encode(), ("user32.dll,lockwork" + "station").encode()]),
    ("LOCKER", "Task Manager / Regedit / CMD Locker Policy Tampering", 55,
     [("disable" + "taskmgr").encode(), ("disableregistry" + "tools").encode(),
      ("disablelock" + "workstation").encode(), ("block" + "input").encode()]),
    ("LOCKER", "Explorer / TaskMgr Kill + Fullscreen Lock Behavior", 35,
     [("taskkill /f /im task" + "mgr.exe").encode(), ("overrideredirect(" + "true)").encode(),
      ("-top" + "most").encode()]),
    ("PERSIST", "Hidden Startup / Scheduled Task / Winlogon Persistence", 40,
     [("schtasks /create" + " ").encode(), ("currentversion\\win" + "logon").encode(),
      ("currentversion\\" + "run").encode()]),
    ("SPYWARE", "Keylogger / Screen Capture API Calls", 25,
     [("setwindowshook" + "ex").encode(), ("getasynckey" + "state").encode(), ("imagegrab." + "grab").encode()]),
    ("EVASION", "Windows Defender Tampering / Exclusion Injection", 55,
     [("add-mppreference" + " -exclusion").encode(), ("disable" + "realtimemonitoring").encode(),
      ("set-mppreference" + " -disable").encode()]),
    ("DROPPER", "Obfuscated PowerShell Execution / Payload Download", 35,
     [("-encoded" + "command").encode(), ("download" + "string(").encode(), ("frombase64" + "string").encode(),
      ("invoke-exp" + "ression").encode()]),
    ("RANSOM", "Shadow Copy / Backup Deletion Command", 55,
     [("vssadmin delete " + "shadows").encode(), ("wbadmin delete " + "catalog").encode()]),
    ("FLOODER", "Mass File Creation / Desktop Flood Pattern", 35,
     [("vesper_" + "{}").encode(), ("vesper_" + "%").encode()]),
]


def compute_sha256(filepath):
    h = hashlib.sha256()
    try:
        with open(filepath, "rb") as f:
            while True:
                chunk = f.read(65536)
                if not chunk:
                    break
                h.update(chunk)
        return h.hexdigest()
    except Exception:
        return "UNAVAILABLE"


def is_hidden_or_system_file(filepath):
    try:
        attrs = ctypes.windll.kernel32.GetFileAttributesW(str(filepath))
        if attrs != -1:
            return bool(attrs & 0x02) or bool(attrs & 0x04)  # HIDDEN or SYSTEM
    except Exception:
        pass
    return False


def defender_scan_file(filepath):
    """Run Windows Defender engine scan on a single target file."""
    mp_cmd = r"C:\Program Files\Windows Defender\MpCmdRun.exe"
    if not os.path.isfile(mp_cmd):
        return "UNAVAILABLE", "MpCmdRun.exe not found"
    try:
        res = subprocess.run(
            [mp_cmd, "-Scan", "-ScanType", "3", "-File", filepath, "-DisableRemediation"],
            capture_output=True, text=True, errors="replace", timeout=45
        )
        out = (res.stdout + "\n" + res.stderr).strip()
        if res.returncode == 2 or ("found" in out.lower() and "no threats" not in out.lower()):
            return "THREAT", out
        return "CLEAN", out
    except subprocess.TimeoutExpired:
        return "TIMEOUT", "Defender scan timed out"
    except Exception as e:
        return "ERROR", str(e)


def analyze_file_deep(filepath, run_defender=False, verbose=True):
    """
    Deep live inspection for webhooks, grabbers, stealers, lockers, hidden droppers,
    persistence installers, and Windows Defender verification.
    """
    result = {
        "path": filepath,
        "size": 0,
        "sha256": "",
        "score": 0,
        "verdict": "SAFE",
        "webhooks": [],
        "telegrams": [],
        "hits": [],
        "defender": "SKIPPED",
        "error": None,
    }

    if not os.path.isfile(filepath):
        result["error"] = "File not found."
        return result

    try:
        size = os.path.getsize(filepath)
        result["size"] = size
        if verbose:
            log("HASH", f"Computing SHA-256 for {os.path.basename(filepath)} ({size:,} bytes)...", C_VIO)
            result["sha256"] = compute_sha256(filepath)
            log("HASH", f"SHA-256: {result['sha256']}", C_SLATE)

        with open(filepath, "rb") as f:
            raw = f.read(MAX_INSPECT_BYTES)
    except Exception as e:
        result["error"] = f"Could not read file: {e}"
        return result

    ascii_blob = raw.replace(b"\x00", b"")
    lower_blob = ascii_blob.lower()
    text_blob = ascii_blob.decode("latin-1", errors="ignore")

    if verbose:
        log("SCAN", "Inspecting binary/script for Webhooks, Telegram APIs, Grabbers & Lockers...", C_CYAN)

    # 1. Discord Webhooks
    webhooks = sorted(set(WEBHOOK_RE.findall(text_blob)))
    if webhooks:
        result["webhooks"] = webhooks
        result["score"] += 65
        result["hits"].append(("WEBHOOK", f"Embedded Discord Webhook URL detected ({len(webhooks)} found)", 65))
        if verbose:
            for wh in webhooks:
                log("ALERT", f"DISCORD WEBHOOK FOUND -> {wh}", C_ERR)

    # 2. Telegram Exfil APIs
    telegrams = sorted(set(TELEGRAM_RE.findall(text_blob)))
    if telegrams:
        result["telegrams"] = telegrams
        result["score"] += 65
        result["hits"].append(("EXFIL", f"Embedded Telegram Bot Exfil API detected ({len(telegrams)} found)", 65))
        if verbose:
            for tg in telegrams:
                log("ALERT", f"TELEGRAM EXFIL BOT FOUND -> {tg}", C_ERR)

    # 3. Signature Matrix (Grabber / Stealer / Locker / Persistence / Dropper)
    for category, desc, weight, patterns in THREAT_RULES:
        for pat in patterns:
            if pat in lower_blob:
                result["score"] += weight
                result["hits"].append((category, desc, weight))
                if verbose:
                    log("HIT", f"[{category}] {desc} (+{weight} risk)", C_WARN if weight < 45 else C_ERR)
                break

    # 4. Double-Extension Disguise Heuristic (e.g. photo.jpg.exe or notes.txt.exe)
    base_low = os.path.basename(filepath).lower()
    if re.search(r"\.(?:txt|jpg|jpeg|png|pdf|doc|docx|mp3|mp4|zip)\.(?:exe|scr|bat|cmd|vbs|ps1|pif)$", base_low):
        result["score"] += 55
        result["hits"].append(("DISGUISE", "Double-extension executable disguise detected", 55))
        if verbose:
            log("ALERT", "[DISGUISE] Fake document/media double extension detected (+55 risk)", C_ERR)

    # 5. Hidden / System Executable in User Drop Folder
    if is_hidden_or_system_file(filepath) and is_suspicious_location(filepath):
        result["score"] += 30
        result["hits"].append(("STEALTH", "Hidden/System executable located in user drop folder", 30))
        if verbose:
            log("HIT", "[STEALTH] File has Hidden/System attributes inside a drop directory (+30 risk)", C_WARN)

    # 6. UPX Packer Heuristic
    if (b"upx0" in lower_blob or b"upx1" in lower_blob) and result["score"] >= 25:
        result["score"] += 20
        result["hits"].append(("PACKER", "UPX-packed binary combined with threat indicators", 20))
        if verbose:
            log("HIT", "[PACKER] UPX-packed binary combined with suspicious signatures (+20 risk)", C_WARN)

    # 7. Optional Windows Defender Engine Scan
    if run_defender:
        if verbose:
            log("DEFEND", "Running live Windows Defender engine scan on target file...", C_VIO)
        d_status, _ = defender_scan_file(filepath)
        result["defender"] = d_status
        if d_status == "THREAT":
            result["score"] += 100
            result["hits"].append(("DEFENDER", "Flagged as MALWARE by Windows Defender Engine", 100))
            if verbose:
                log("ALERT", "WINDOWS DEFENDER CONFIRMED MALWARE!", C_ERR)
        elif d_status == "CLEAN":
            if verbose:
                log("OK", "Windows Defender engine reported no signature match.", C_OK)
        else:
            if verbose:
                log_dim("INFO", f"Defender scan status: {d_status}", C_VOID)

    if result["score"] >= 60:
        result["verdict"] = "DANGEROUS / MALWARE"
    elif result["score"] >= 30:
        result["verdict"] = "SUSPICIOUS"
    else:
        result["verdict"] = "SAFE"

    return result


def force_kill_by_path(filepath):
    """Terminate any running process whose executable matches filepath."""
    if not filepath:
        return False
    target_norm = os.path.normcase(os.path.normpath(filepath))
    target_name = os.path.basename(filepath)
    killed = False
    out, _ = run_ps("Get-CimInstance Win32_Process | Select-Object ProcessId,Name,ExecutablePath | ConvertTo-Csv -NoTypeInformation")
    reader = csv.DictReader(out.splitlines())
    for row in reader:
        ep = (row.get("ExecutablePath") or "").strip()
        pid = (row.get("ProcessId") or "").strip()
        name = (row.get("Name") or "").strip()
        if pid.isdigit() and ((ep and os.path.normcase(os.path.normpath(ep)) == target_norm) or name.lower() == target_name.lower()):
            if int(pid) == os.getpid():
                continue
            log("KILL", f"Terminating active process PID {pid} ({name})...", C_ERR)
            subprocess.run(["taskkill", "/f", "/pid", pid], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            killed = True
    return killed


def delete_threat_file(filepath):
    """Kill matching running process, strip hidden/readonly/system flags, and delete file."""
    if not filepath or is_self_file(filepath):
        return False
    force_kill_by_path(filepath)
    try:
        subprocess.run(["attrib", "-h", "-r", "-s", filepath], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        os.remove(filepath)
        log("DEL", f"Permanently wiped file -> {filepath}", C_OK)
        return True
    except Exception as e:
        log("ERR", f"Failed to delete {filepath}: {e}", C_ERR)
        return False


def quarantine_threat_file(filepath):
    """Kill matching process and neutralize file inside C:\\VESPER_QUARANTINE."""
    if not filepath or is_self_file(filepath):
        return False
    force_kill_by_path(filepath)
    try:
        os.makedirs(QUARANTINE_DIR, exist_ok=True)
        subprocess.run(["attrib", "-h", "-r", "-s", filepath], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        dest = os.path.join(QUARANTINE_DIR, f"{stamp}_{os.path.basename(filepath)}.vesper_quarantine")
        shutil.move(filepath, dest)
        log("VAULT", f"Quarantined & neutralized -> {dest}", C_WARN)
        return True
    except Exception as e:
        log("ERR", f"Failed to quarantine {filepath}: {e}", C_ERR)
        return False


# ==============================================================================
# MODULE 1: FILE THREAT, GRABBER, WEBHOOK & LOCKER INSPECTOR
# ==============================================================================
def module_file_inspector():
    while True:
        header()
        print(f"  {C_CYAN}[ MODULE 01 :: FILE THREAT, GRABBER, WEBHOOK & LOCKER INSPECTOR ]{RESET}\n")
        print(f"  {C_SLATE}Drag & drop ANY file (.exe, .py, .bat, .ps1, .js, .vbs, .dll) into this window")
        print(f"  or paste its full path, then press ENTER. Type 0 to return to menu.{RESET}\n")

        raw_path = input(f"  {C_VIO}FILE PATH >{RESET} ").strip().strip('"').strip("'")
        if not raw_path or raw_path == "0":
            return

        if not os.path.isfile(raw_path):
            log("ERR", f"File does not exist: {raw_path}", C_ERR)
            pause()
            continue

        print()
        log("START", f"Initiating live deep inspection of: {raw_path}", C_VIO)
        res = analyze_file_deep(raw_path, run_defender=True, verbose=True)

        if res["error"]:
            log("ERR", res["error"], C_ERR)
            pause()
            continue

        v = res["verdict"]
        v_color = C_OK if v == "SAFE" else (C_WARN if v == "SUSPICIOUS" else C_ERR)

        print(f"\n  {v_color}================================================================================================{RESET}")
        print(f"  {BOLD}{v_color}  FINAL VERDICT :: {v}   (RISK SCORE: {res['score']}/100+){RESET}")
        print(f"  {C_VOID}------------------------------------------------------------------------------------------------{RESET}")
        print(f"  {C_SLATE}  File Name        :{RESET} {C_WHITE}{os.path.basename(raw_path)}{RESET}")
        print(f"  {C_SLATE}  File Size        :{RESET} {C_WHITE}{res['size']:,} bytes{RESET}")
        print(f"  {C_SLATE}  SHA-256 Hash     :{RESET} {C_WHITE}{res['sha256']}{RESET}")
        print(f"  {C_SLATE}  Windows Defender :{RESET} {C_WHITE}{res['defender']}{RESET}")
        print(f"  {C_SLATE}  Webhooks Found   :{RESET} {C_ERR if res['webhooks'] else C_OK}{len(res['webhooks'])}{RESET}")
        print(f"  {C_SLATE}  Threat Triggers  :{RESET} {v_color}{len(res['hits'])}{RESET}")

        if res["webhooks"]:
            print(f"\n  {C_ERR}  [EXTRACTED DISCORD WEBHOOKS]{RESET}")
            for wh in res["webhooks"]:
                print(f"  {C_ERR}   >> {wh}{RESET}")

        if res["telegrams"]:
            print(f"\n  {C_ERR}  [EXTRACTED TELEGRAM EXFIL APIS]{RESET}")
            for tg in res["telegrams"]:
                print(f"  {C_ERR}   >> {tg}{RESET}")

        if res["hits"]:
            print(f"\n  {C_WARN}  [DETECTED THREAT INDICATORS]{RESET}")
            for cat, desc, wt in res["hits"]:
                print(f"  {C_VOID}   [{cat:<8}]{RESET} {C_WHITE}{desc}{RESET} {C_SLATE}(+{wt}){RESET}")
        else:
            print(f"\n  {C_OK}  >> No webhooks, token grabbers, lockers, stealers, or malware patterns detected.{RESET}")

        print(f"  {v_color}================================================================================================{RESET}\n")

        if v != "SAFE":
            print(f"  {C_WHITE}[1]{RESET} Permanently DELETE this file (Kill running process + Wipe)")
            print(f"  {C_WHITE}[2]{RESET} QUARANTINE this file (Neutralize into {QUARANTINE_DIR})")
            print(f"  {C_VOID}[0]{RESET} Leave file untouched\n")
            act = input(f"  {C_VIO}ACTION >{RESET} ").strip()
            if act == "1":
                print()
                if delete_threat_file(raw_path):
                    show_fix_done("MALWARE / SUSPICIOUS FILE DELETED", [
                        ("Removed File:", raw_path),
                        ("Verdict:", v),
                        ("Webhooks Blocked:", str(len(res["webhooks"]))),
                    ])
            elif act == "2":
                print()
                if quarantine_threat_file(raw_path):
                    show_fix_done("FILE QUARANTINED", [
                        ("Original File:", raw_path),
                        ("Vault Location:", QUARANTINE_DIR),
                        ("Verdict:", v),
                    ])
        else:
            log("OK", "Inspection complete. File appears SAFE.", C_OK)

        again = input(f"\n  {C_SLATE}Scan another file? (Y/N):{RESET} ").strip().lower()
        if again != "y":
            return


# ==============================================================================
# MODULE 2: LIVE PC MALWARE, SUSPICIOUS FILE & ACTIVE PROCESS HUNTER
# ==============================================================================
def get_suspicious_running_processes():
    """Find running processes executing from Temp, Downloads, Desktop, AppData, or ProgramData."""
    found = []
    seen = set()
    out, _ = run_ps("Get-CimInstance Win32_Process | Select-Object ProcessId,Name,ExecutablePath | ConvertTo-Csv -NoTypeInformation")
    reader = csv.DictReader(out.splitlines())
    for row in reader:
        pid = (row.get("ProcessId") or "").strip()
        name = (row.get("Name") or "").strip()
        ep = (row.get("ExecutablePath") or "").strip()
        if not ep or not os.path.isfile(ep) or is_self_file(ep):
            continue
        if pid.isdigit() and int(pid) == os.getpid():
            continue
        if is_suspicious_location(ep):
            norm = os.path.normcase(os.path.normpath(ep))
            if norm not in seen:
                seen.add(norm)
                found.append({"pid": pid, "name": name, "path": ep})
    return found


def gather_malware_scan_targets():
    """Collect executable/script files from all malware drop folders, startup, scheduled tasks & processes."""
    user = os.environ.get("USERPROFILE", "")
    appdata = os.environ.get("APPDATA", "")
    localapp = os.environ.get("LOCALAPPDATA", "")
    temp_dir = os.environ.get("TEMP", "")

    hotspots = [
        os.path.join(user, "Desktop"),
        os.path.join(user, "OneDrive", "Desktop"),
        os.path.join(user, "Downloads"),
        os.path.join(user, "Documents"),
        os.path.join(appdata, r"Microsoft\Windows\Start Menu\Programs\Startup"),
        r"C:\ProgramData\Microsoft\Windows\Start Menu\Programs\Startup",
        temp_dir,
        r"C:\Windows\Temp",
        r"C:\Users\Public",
        r"C:\ProgramData",
        appdata,
        localapp,
    ]

    skip_subfolders = {
        "microsoft", "google", "discord", "discordptb", "discordcanary", "packages",
        "programs", "npm", "npm-cache", "pip", "python", "vscode", "code", "steam",
        "nvidia", "amd", "intel", "mozilla", "brave", "opera software", "spotify",
        "jetbrains", "github", "git", "windowsapps", "package cache", "vesper_quarantine"
    }

    candidates = []
    seen = set()

    def add_if_valid(fpath):
        if not fpath:
            return
        norm = os.path.normcase(os.path.normpath(fpath))
        if norm in seen or is_self_file(fpath):
            return
        ext = os.path.splitext(norm)[1]
        if ext in SCAN_EXTENSIONS and os.path.isfile(fpath):
            seen.add(norm)
            candidates.append(fpath)

    # 1. Active processes running from drop locations
    for proc in get_suspicious_running_processes():
        add_if_valid(proc["path"])

    # 2. Startup Registry & Folder payloads
    for item in collect_startup_items():
        p = extract_exe_path(item["target"])
        if p:
            add_if_valid(p)

    # 3. Suspicious Scheduled Task payloads
    for task in collect_suspicious_scheduled_tasks():
        if task.get("payload_path"):
            add_if_valid(task["payload_path"])

    # 4. Hotspot directories (root + 1 subfolder level)
    for folder in hotspots:
        if not folder or not os.path.isdir(folder):
            continue
        try:
            for entry in os.scandir(folder):
                if entry.is_file():
                    add_if_valid(entry.path)
                elif entry.is_dir():
                    low_name = entry.name.lower()
                    if low_name in skip_subfolders or low_name.startswith("_mei"):
                        continue
                    try:
                        for sub in os.scandir(entry.path):
                            if sub.is_file():
                                add_if_valid(sub.path)
                    except Exception:
                        pass
        except Exception:
            pass

    return candidates


def run_pc_malware_scan(auto_remove_malware=False, auto_remove_suspicious=False):
    log("STAGE", "Mapping running processes, startup drops, scheduled tasks & user hotspots...", C_VIO)
    targets = gather_malware_scan_targets()
    total = len(targets)
    log("INFO", f"Queued {total} executable/script file(s) for live malware, locker & grabber analysis.", C_CYAN)

    threats = []
    suspicious = []

    for idx, fpath in enumerate(targets, start=1):
        short_disp = fpath if len(fpath) <= 68 else ("..." + fpath[-65:])
        log("SCAN", f"[{idx}/{total}] Inspecting -> {short_disp}", C_SLATE)
        res = analyze_file_deep(fpath, run_defender=False, verbose=False)

        if res["verdict"] == "DANGEROUS / MALWARE":
            threats.append(res)
            log("MALWARE", f"CONFIRMED THREAT (Score {res['score']}) -> {fpath}", C_ERR)
            for wh in res["webhooks"]:
                log("WEBHOOK", f"  Webhook -> {wh}", C_ERR)
            for cat, desc, _ in res["hits"][:3]:
                log("REASON", f"  [{cat}] {desc}", C_WARN)
        elif res["verdict"] == "SUSPICIOUS":
            suspicious.append(res)
            log("SUSPECT", f"SUSPICIOUS FILE (Score {res['score']}) -> {fpath}", C_WARN)
            for cat, desc, _ in res["hits"][:2]:
                log_dim("REASON", f"  [{cat}] {desc}", C_WARN)

    removed_m = 0
    removed_s = 0
    if threats and auto_remove_malware:
        print()
        log("PURGE", f"Auto-killing & removing {len(threats)} confirmed malware/locker file(s)...", C_ERR)
        for t in threats:
            if delete_threat_file(t["path"]):
                removed_m += 1

    if suspicious and auto_remove_suspicious:
        print()
        log("PURGE", f"Auto-removing {len(suspicious)} suspicious file(s)...", C_WARN)
        for s in suspicious:
            if delete_threat_file(s["path"]):
                removed_s += 1

    return total, threats, suspicious, removed_m, removed_s


def module_pc_malware_scanner():
    header()
    print(f"  {C_CYAN}[ MODULE 02 :: LIVE PC MALWARE, LOCKER & SUSPICIOUS FILE SCANNER ]{RESET}\n")
    total, threats, suspicious, _, _ = run_pc_malware_scan(False, False)

    print(f"\n  {C_VIO}------------------------------------------------------------------------------------------------{RESET}")
    log("RESULT", f"Scanned: {total} | Confirmed Malware/Lockers: {len(threats)} | Suspicious Files: {len(suspicious)}", C_CYAN)

    if not threats and not suspicious:
        show_fix_done("PC MALWARE & SUSPICIOUS FILE SCAN", [
            ("Total Executables/Scripts Scanned:", str(total)),
            ("Confirmed Malware / Lockers:", "0 (CLEAN)"),
            ("Suspicious Files:", "0 (CLEAN)"),
        ])
        pause()
        return

    if threats:
        print(f"\n  {C_ERR}  [CONFIRMED MALWARE / LOCKERS / GRABBERS :: {len(threats)}]{RESET}")
        for i, t in enumerate(threats, start=1):
            print(f"  {C_ERR}  [M{i}]{RESET} {C_WHITE}{t['path']}{RESET} {C_WARN}(Score: {t['score']}){RESET}")

    if suspicious:
        print(f"\n  {C_WARN}  [SUSPICIOUS FILES :: {len(suspicious)}]{RESET}")
        for i, s in enumerate(suspicious, start=1):
            print(f"  {C_WARN}  [S{i}]{RESET} {C_WHITE}{s['path']}{RESET} {C_SLATE}(Score: {s['score']}){RESET}")

    print(f"\n  {C_WHITE}[1]{RESET} DELETE ALL Confirmed Malware + ALL Suspicious Files (Full Purge)")
    print(f"  {C_WHITE}[2]{RESET} DELETE Confirmed Malware ONLY & QUARANTINE Suspicious Files (Recommended)")
    print(f"  {C_WHITE}[3]{RESET} DELETE Confirmed Malware ONLY")
    print(f"  {C_VOID}[0]{RESET} Leave untouched & return\n")

    ans = input(f"  {C_VIO}VESPER >{RESET} ").strip()
    del_m, del_s, quar_s = 0, 0, 0

    if ans == "1":
        print()
        for t in threats:
            if delete_threat_file(t["path"]):
                del_m += 1
        for s in suspicious:
            if delete_threat_file(s["path"]):
                del_s += 1
        show_fix_done("FULL MALWARE & SUSPICIOUS FILE PURGE", [
            ("Files Scanned:", str(total)),
            ("Confirmed Malware Deleted:", f"{del_m}/{len(threats)}"),
            ("Suspicious Files Deleted:", f"{del_s}/{len(suspicious)}"),
        ])
    elif ans == "2":
        print()
        for t in threats:
            if delete_threat_file(t["path"]):
                del_m += 1
        for s in suspicious:
            if quarantine_threat_file(s["path"]):
                quar_s += 1
        show_fix_done("MALWARE DELETED & SUSPICIOUS QUARANTINED", [
            ("Files Scanned:", str(total)),
            ("Confirmed Malware Deleted:", f"{del_m}/{len(threats)}"),
            ("Suspicious Files Quarantined:", f"{quar_s}/{len(suspicious)} -> {QUARANTINE_DIR}"),
        ])
    elif ans == "3":
        print()
        for t in threats:
            if delete_threat_file(t["path"]):
                del_m += 1
        show_fix_done("CONFIRMED MALWARE REMOVAL", [
            ("Files Scanned:", str(total)),
            ("Confirmed Malware Deleted:", f"{del_m}/{len(threats)}"),
        ])
    else:
        log("INFO", "No files were modified.", C_SLATE)
    pause()


# ==============================================================================
# MODULE 3: ANTI-LOCKER & PERSISTENCE DESTROYER (TASKS, WINLOGON, POLICIES)
# ==============================================================================
def collect_suspicious_scheduled_tasks():
    """Inspect non-Microsoft Windows Scheduled Tasks for locker/malware persistence."""
    ps_cmd = (
        "Get-ScheduledTask | Where-Object { $_.TaskPath -notlike '\\Microsoft\\Windows\\*' -and $_.State -ne 'Disabled' } "
        "| ForEach-Object { "
        "$act = ($_.Actions | ForEach-Object { ($_.Execute + ' ' + $_.Arguments).Trim() }) -join ' ; '; "
        "[PSCustomObject]@{ TaskName=$_.TaskName; TaskPath=$_.TaskPath; Action=$act } "
        "} | ConvertTo-Json -Depth 3"
    )
    out, rc = run_ps(ps_cmd, timeout=25)
    if rc != 0 or not out:
        return []

    try:
        data = json.loads(out)
        if isinstance(data, dict):
            data = [data]
    except Exception:
        return []

    risky_tokens = (
        "\\temp\\", "\\appdata\\", "\\downloads\\", "\\desktop\\", "\\public\\",
        "\\programdata\\", "powershell", "cmd.exe", "wscript", "cscript", "mshta",
        "rundll32", "python", "lockworkstation", "vesper_"
    )
    trusted_tasks = (
        "googleupdate", "edgeupdate", "onedrive", "nvidia", "amd", "intel",
        "adobe", "mozilla", "brave", "opera", "discord"
    )

    suspicious_tasks = []
    for item in data:
        tname = str(item.get("TaskName") or "")
        tpath = str(item.get("TaskPath") or "\\")
        action = str(item.get("Action") or "")
        low_act = action.lower()
        low_name = tname.lower()

        if any(tr in low_name or tr in low_act for tr in trusted_tasks):
            continue

        payload = extract_exe_path(action)
        if any(rt in low_act for rt in risky_tokens) or (payload and is_suspicious_location(payload)):
            if payload and is_self_file(payload):
                continue
            suspicious_tasks.append({
                "name": tname,
                "path": tpath,
                "full_name": f"{tpath}{tname}",
                "action": action,
                "payload_path": payload,
            })
    return suspicious_tasks


def delete_scheduled_task(task_info, delete_payload=True):
    full_name = task_info["full_name"]
    log("TASKDEL", f"Deleting scheduled task -> {full_name}", C_ERR)
    res = subprocess.run(["schtasks", "/delete", "/tn", full_name, "/f"],
                         capture_output=True, text=True, errors="replace")
    ok = (res.returncode == 0)
    if ok:
        log("OK", f"Scheduled task removed: {full_name}", C_OK)
    else:
        log("WARN", f"Could not remove task via schtasks: {res.stderr.strip() or res.stdout.strip()}", C_WARN)

    if delete_payload and task_info.get("payload_path") and os.path.isfile(task_info["payload_path"]):
        delete_threat_file(task_info["payload_path"])
    return ok


def check_and_repair_winlogon_and_policies(apply_fix=True):
    """Detect & fix Winlogon Shell/Userinit hijacks and Locker registry restrictions."""
    findings = []
    fixed = 0

    # 1. HKLM Winlogon Shell & Userinit
    winlogon_key = r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\Winlogon"
    try:
        access = winreg.KEY_READ | (winreg.KEY_SET_VALUE if apply_fix else 0)
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, winlogon_key, 0, access) as key:
            shell_val, _ = winreg.QueryValueEx(key, "Shell")
            if str(shell_val).strip().lower() != "explorer.exe":
                findings.append(f"HKLM Winlogon Shell hijacked: '{shell_val}'")
                log("HIJACK", f"HKLM Winlogon Shell tampered -> '{shell_val}'", C_ERR)
                if apply_fix:
                    winreg.SetValueEx(key, "Shell", 0, winreg.REG_SZ, "explorer.exe")
                    log("REPAIR", "Restored HKLM Winlogon Shell -> 'explorer.exe'", C_OK)
                    fixed += 1

            userinit_val, _ = winreg.QueryValueEx(key, "Userinit")
            expected_ui = r"C:\Windows\system32\userinit.exe,"
            if str(userinit_val).strip().lower() not in (expected_ui.lower(), expected_ui[:-1].lower()):
                findings.append(f"HKLM Winlogon Userinit hijacked: '{userinit_val}'")
                log("HIJACK", f"HKLM Winlogon Userinit tampered -> '{userinit_val}'", C_ERR)
                if apply_fix:
                    winreg.SetValueEx(key, "Userinit", 0, winreg.REG_SZ, expected_ui)
                    log("REPAIR", f"Restored HKLM Winlogon Userinit -> '{expected_ui}'", C_OK)
                    fixed += 1
    except Exception:
        pass

    # 2. HKCU Winlogon Shell (malware often plants user-level Shell override)
    try:
        access = winreg.KEY_READ | (winreg.KEY_SET_VALUE if apply_fix else 0)
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, winlogon_key, 0, access) as key:
            hkcu_shell, _ = winreg.QueryValueEx(key, "Shell")
            if hkcu_shell:
                findings.append(f"HKCU Winlogon Shell hijack: '{hkcu_shell}'")
                log("HIJACK", f"HKCU Winlogon Shell hijack found -> '{hkcu_shell}'", C_ERR)
                if apply_fix:
                    winreg.DeleteValue(key, "Shell")
                    log("REPAIR", "Deleted rogue HKCU Winlogon Shell override.", C_OK)
                    fixed += 1
    except Exception:
        pass

    # 3. Locker System Policy Restrictions (DisableTaskMgr, DisableRegistryTools, DisableCMD, NoRun, DisableLockWorkstation)
    policy_checks = [
        (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Policies\System", "DisableTaskMgr"),
        (winreg.HKEY_LOCAL_MACHINE, r"Software\Microsoft\Windows\CurrentVersion\Policies\System", "DisableTaskMgr"),
        (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Policies\System", "DisableRegistryTools"),
        (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Policies\System", "DisableLockWorkstation"),
        (winreg.HKEY_CURRENT_USER, r"Software\Policies\Microsoft\Windows\System", "DisableCMD"),
        (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Policies\Explorer", "NoRun"),
    ]
    for hive, subkey, val_name in policy_checks:
        try:
            access = winreg.KEY_READ | (winreg.KEY_SET_VALUE if apply_fix else 0)
            with winreg.OpenKey(hive, subkey, 0, access) as key:
                val, _ = winreg.QueryValueEx(key, val_name)
                if str(val) not in ("0", ""):
                    findings.append(f"Locker policy active: {val_name}={val}")
                    log("LOCKER", f"Detected active locker restriction -> {val_name}={val}", C_ERR)
                    if apply_fix:
                        winreg.DeleteValue(key, val_name)
                        log("UNLOCK", f"Removed locker restriction -> {val_name}", C_OK)
                        fixed += 1
        except Exception:
            pass

    return findings, fixed


def collect_startup_items():
    """Collect all Startup entries across HKCU/HKLM Run, RunOnce, Policies Run, and Startup Folders."""
    entries = []
    reg_locations = [
        ("HKCU-Run", winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run"),
        ("HKCU-Once", winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\RunOnce"),
        ("HKCU-Pol", winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Policies\Explorer\Run"),
        ("HKLM-Run", winreg.HKEY_LOCAL_MACHINE, r"Software\Microsoft\Windows\CurrentVersion\Run"),
        ("HKLM-Once", winreg.HKEY_LOCAL_MACHINE, r"Software\Microsoft\Windows\CurrentVersion\RunOnce"),
        ("HKLM-Pol", winreg.HKEY_LOCAL_MACHINE, r"Software\Microsoft\Windows\CurrentVersion\Policies\Explorer\Run"),
    ]
    for hive_name, hive, subkey in reg_locations:
        try:
            with winreg.OpenKey(hive, subkey, 0, winreg.KEY_READ) as key:
                idx = 0
                while True:
                    try:
                        name, value, _ = winreg.EnumValue(key, idx)
                        payload = extract_exe_path(str(value))
                        susp = bool(payload and is_suspicious_location(payload)) or any(
                            k in str(value).lower() for k in ("powershell", "wscript", "mshta", "\\temp\\", "cmd /c")
                        )
                        entries.append({
                            "type": "REG", "hive_name": hive_name, "hive": hive,
                            "subkey": subkey, "name": name, "target": str(value),
                            "payload_path": payload, "suspicious": susp,
                        })
                        idx += 1
                    except OSError:
                        break
        except Exception:
            pass

    for label, sdir in [
        ("USR-STUP", os.path.join(os.environ.get("APPDATA", ""), r"Microsoft\Windows\Start Menu\Programs\Startup")),
        ("ALL-STUP", r"C:\ProgramData\Microsoft\Windows\Start Menu\Programs\Startup"),
    ]:
        if os.path.isdir(sdir):
            for fname in os.listdir(sdir):
                if fname.lower() == "desktop.ini":
                    continue
                full = os.path.join(sdir, fname)
                if is_self_file(full):
                    continue
                entries.append({
                    "type": "FILE", "hive_name": label,
                    "name": fname, "target": full,
                    "payload_path": full, "suspicious": True,
                })
    return entries


def remove_startup_entry(chosen, delete_payload=True):
    try:
        if chosen["type"] == "REG":
            log("REGDEL", f"Deleting Registry persistence -> {chosen['hive_name']}\\{chosen['name']}", C_ERR)
            with winreg.OpenKey(chosen["hive"], chosen["subkey"], 0, winreg.KEY_SET_VALUE) as key:
                winreg.DeleteValue(key, chosen["name"])
        else:
            log("FILEDEL", f"Deleting Startup folder item -> {chosen['target']}", C_ERR)
            delete_threat_file(chosen["target"])
        if delete_payload and chosen.get("payload_path") and os.path.isfile(chosen["payload_path"]):
            if not is_self_file(chosen["payload_path"]):
                delete_threat_file(chosen["payload_path"])
        return True
    except Exception as e:
        log("ERR", f"Failed to remove persistence entry: {e}", C_ERR)
        return False


def module_anti_locker_persistence():
    header()
    print(f"  {C_CYAN}[ MODULE 03 :: ANTI-LOCKER & PERSISTENCE DESTROYER ]{RESET}\n")
    log("SCAN", "1/4 Auditing Winlogon Shell/Userinit & Locker Policy Locks...", C_VIO)
    wl_findings, wl_fixed = check_and_repair_winlogon_and_policies(apply_fix=True)
    if not wl_findings:
        log("OK", "Winlogon Shell, Userinit & System Policies are clean.", C_OK)

    log("SCAN", "2/4 Hunting hidden Scheduled Tasks pointing to Temp/AppData/Scripts...", C_VIO)
    susp_tasks = collect_suspicious_scheduled_tasks()
    if susp_tasks:
        for t in susp_tasks:
            log("TASK", f"SUSPICIOUS TASK: {t['full_name']} -> {t['action']}", C_ERR)
    else:
        log("OK", "No suspicious Scheduled Tasks detected.", C_OK)

    log("SCAN", "3/4 Auditing Registry Run/RunOnce/Policies & Startup Folders...", C_VIO)
    startup_all = collect_startup_items()
    susp_startup = [e for e in startup_all if e["suspicious"]]
    if susp_startup:
        for e in susp_startup:
            log("PERSIST", f"SUSPICIOUS STARTUP [{e['hive_name']}]: {e['name']} -> {e['target']}", C_WARN)
    else:
        log("OK", "No suspicious Startup/Run persistence entries detected.", C_OK)

    log("SCAN", "4/4 Checking active processes running from Temp/AppData/Downloads/Public...", C_VIO)
    susp_procs = get_suspicious_running_processes()
    bad_procs = []
    for p in susp_procs:
        res = analyze_file_deep(p["path"], run_defender=False, verbose=False)
        if res["verdict"] != "SAFE":
            bad_procs.append((p, res))
            log("PROCESS", f"MALICIOUS/SUSPICIOUS RUNNING PROCESS PID {p['pid']} ({res['verdict']}) -> {p['path']}", C_ERR)
    if not bad_procs:
        log("OK", "No malicious running processes found in drop directories.", C_OK)

    total_found = len(susp_tasks) + len(susp_startup) + len(bad_procs)
    print(f"\n  {C_VIO}------------------------------------------------------------------------------------------------{RESET}")

    if total_found == 0:
        show_fix_done("ANTI-LOCKER & PERSISTENCE DESTROYER", [
            ("Winlogon / Policy Locks Repaired:", str(wl_fixed)),
            ("Suspicious Scheduled Tasks:", "0 (CLEAN)"),
            ("Suspicious Startup Entries:", "0 (CLEAN)"),
            ("Rogue Background Processes:", "0 (CLEAN)"),
        ])
        pause()
        return

    print(f"  {C_WARN}  Found {len(susp_tasks)} task(s), {len(susp_startup)} startup entry(s), and {len(bad_procs)} rogue process(es).{RESET}\n")
    print(f"  {C_WHITE}[1]{RESET} DESTROY ALL detected tasks, persistence keys, rogue processes & their payload files")
    print(f"  {C_WHITE}[2]{RESET} Review & delete Startup entries manually")
    print(f"  {C_VOID}[0]{RESET} Return to menu\n")

    choice = input(f"  {C_VIO}VESPER >{RESET} ").strip()
    if choice == "1":
        print()
        t_rm, s_rm, p_rm = 0, 0, 0
        for t in susp_tasks:
            if delete_scheduled_task(t, delete_payload=True):
                t_rm += 1
        for e in susp_startup:
            if remove_startup_entry(e, delete_payload=True):
                s_rm += 1
        for p, _ in bad_procs:
            if delete_threat_file(p["path"]):
                p_rm += 1
        show_fix_done("ANTI-LOCKER & PERSISTENCE DESTROYED", [
            ("Winlogon / Policy Locks Repaired:", str(wl_fixed)),
            ("Scheduled Tasks Destroyed:", f"{t_rm}/{len(susp_tasks)}"),
            ("Startup Persistence Wiped:", f"{s_rm}/{len(susp_startup)}"),
            ("Rogue Processes Terminated & Wiped:", f"{p_rm}/{len(bad_procs)}"),
        ])
        pause()
    elif choice == "2":
        module_startup_guard()


# ==============================================================================
# MODULE 4: PROACTIVE PC HARDENING & DEFENDER EXCLUSION SHIELD
# ==============================================================================
def check_hosts_hijack():
    hosts_path = r"C:\Windows\System32\drivers\etc\hosts"
    blocked_keywords = [
        "virustotal", "malwarebytes", "kaspersky", "avast", "bitdefender",
        "windowsupdate", "microsoft", "defender", "norton", "eset", "mcafee"
    ]
    hijacked = []
    if not os.path.isfile(hosts_path):
        return []
    try:
        with open(hosts_path, "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                s = line.strip()
                if not s or s.startswith("#"):
                    continue
                if any(k in s.lower() for k in blocked_keywords):
                    hijacked.append(s)
    except Exception:
        pass
    return hijacked


def repair_hosts_file():
    hosts_path = r"C:\Windows\System32\drivers\etc\hosts"
    try:
        subprocess.run(["attrib", "-h", "-r", "-s", hosts_path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        with open(hosts_path, "w", encoding="utf-8") as f:
            f.write("# Restored by VESPER FIXER v4.0\n127.0.0.1 localhost\n::1 localhost\n")
        log("OK", "Windows hosts file cleaned & restored.", C_OK)
        return True
    except Exception as e:
        log("ERR", f"Could not repair hosts file: {e}", C_ERR)
        return False


def strip_rogue_defender_exclusions():
    """Find and remove malicious Windows Defender path/process exclusions."""
    removed = 0
    out, _ = run_ps("(Get-MpPreference).ExclusionPath | ConvertTo-Json")
    if out:
        try:
            paths = json.loads(out)
            if isinstance(paths, str):
                paths = [paths]
            for ep in paths:
                if not ep:
                    continue
                low = ep.lower().strip()
                if low in ("c:\\", "c:", "d:\\", "d:") or any(
                    k in low for k in ("\\temp", "\\appdata", "\\downloads", "\\desktop", "\\public", "\\users\\")
                ):
                    log("EXCLUS", f"Removing rogue Defender ExclusionPath -> {ep}", C_ERR)
                    safe_ep = ep.replace("'", "''")
                    run_ps(f"Remove-MpPreference -ExclusionPath '{safe_ep}'")
                    removed += 1
        except Exception:
            pass

    out_p, _ = run_ps("(Get-MpPreference).ExclusionProcess | ConvertTo-Json")
    if out_p:
        try:
            procs = json.loads(out_p)
            if isinstance(procs, str):
                procs = [procs]
            for pr in procs:
                if not pr:
                    continue
                log("EXCLUS", f"Removing Defender ExclusionProcess -> {pr}", C_WARN)
                safe_pr = pr.replace("'", "''")
                run_ps(f"Remove-MpPreference -ExclusionProcess '{safe_pr}'")
                removed += 1
        except Exception:
            pass
    return removed


def run_proactive_hardening():
    summary = []

    log("SHIELD", "1/6 Stripping unauthorized Windows Defender exclusions...", C_VIO)
    ex_rm = strip_rogue_defender_exclusions()
    log("OK", f"Removed {ex_rm} rogue Defender exclusion(s).", C_OK)
    summary.append(("Rogue Defender Exclusions Stripped:", str(ex_rm)))

    log("SHIELD", "2/6 Enforcing Defender Real-Time, Behavior Monitoring & PUA Blocking...", C_VIO)
    run_ps("Set-MpPreference -DisableRealtimeMonitoring $false -DisableBehaviorMonitoring $false -PUAProtection Enabled")
    log("OK", "Defender protection policies enforced.", C_OK)
    summary.append(("Defender Real-Time & PUA Block:", "ENFORCED"))

    log("SHIELD", "3/6 Enabling Windows Firewall across Domain, Private & Public profiles...", C_VIO)
    run_live_command(["netsh", "advfirewall", "set", "allprofiles", "state", "on"], tag="FW")
    summary.append(("Windows Firewall Profiles:", "ALL 3 ENABLED"))

    log("SHIELD", "4/6 Checking Windows hosts file for antivirus-blocking redirects...", C_VIO)
    hijacks = check_hosts_hijack()
    if hijacks:
        repair_hosts_file()
        summary.append(("Hosts File Hijack:", f"CLEANED ({len(hijacks)} blocked entries)"))
    else:
        log("OK", "Windows hosts file is clean.", C_OK)
        summary.append(("Hosts File:", "CLEAN"))

    log("SHIELD", "5/6 Exposing real file extensions in Explorer (blocks fake .txt.exe traps)...", C_VIO)
    try:
        adv_key = r"Software\Microsoft\Windows\CurrentVersion\Explorer\Advanced"
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, adv_key, 0, winreg.KEY_SET_VALUE) as key:
            winreg.SetValueEx(key, "HideFileExt", 0, winreg.REG_DWORD, 0)
        log("OK", "Explorer set to display full file extensions (HideFileExt=0).", C_OK)
        summary.append(("Fake Extension Trap Shield:", "ENABLED (Real Extensions Visible)"))
    except Exception:
        log_dim("SKIP", "Could not update Explorer HideFileExt setting.", C_VOID)

    log("SHIELD", "6/6 Verifying Winlogon & Locker Policy locks...", C_VIO)
    _, wl_fixed = check_and_repair_winlogon_and_policies(apply_fix=True)
    summary.append(("Winlogon / Policy Locks Repaired:", str(wl_fixed)))

    return summary


def module_hardening_shield():
    header()
    print(f"  {C_CYAN}[ MODULE 04 :: PROACTIVE PC HARDENING & ANTI-REINFECTION SHIELD ]{RESET}\n")
    summary = run_proactive_hardening()
    show_fix_done("PROACTIVE PC HARDENING SHIELD", summary)
    pause()


# ==============================================================================
# MODULE 5: AUTO PC DIAGNOSTICS & LIVE SMART FIXER
# ==============================================================================
def module_auto_diagnose_fix():
    header()
    print(f"  {C_CYAN}[ MODULE 05 :: AUTO PC DIAGNOSTICS & LIVE SMART FIXER ]{RESET}\n")
    log("AUDIT", "Running full 8-point live security, anti-locker & health audit...", C_VIO)

    issues = []

    # 1. TXT Flood
    log("CHECK", "1/8 Checking user folders for VESPER_*.txt flood files...", C_CYAN)
    txt_files = []
    for folder in get_common_target_dirs():
        txt_files.extend(glob.glob(os.path.join(folder, "VESPER_*.txt")))
    if txt_files:
        log("ISSUE", f"Found {len(txt_files)} VESPER_*.txt flood file(s)!", C_ERR)
        issues.append(("TXT_FLOOD", f"{len(txt_files)} VESPER_*.txt flood files"))
    else:
        log("OK", "No TXT flood found.", C_OK)

    # 2. Malware, Lockers & Suspicious Files
    log("CHECK", "2/8 Scanning active processes & hotspots for malware, lockers & suspicious files...", C_CYAN)
    scanned_n, threats, suspicious, _, _ = run_pc_malware_scan(False, False)
    if threats or suspicious:
        log("ISSUE", f"Found {len(threats)} confirmed malware & {len(suspicious)} suspicious file(s)!", C_ERR)
        issues.append(("MALWARE", f"{len(threats)} malware + {len(suspicious)} suspicious file(s)"))
    else:
        log("OK", f"Malware & suspicious file scan clean ({scanned_n} checked).", C_OK)

    # 3. Scheduled Tasks & Startup Persistence
    log("CHECK", "3/8 Auditing Scheduled Tasks, Startup folders & Registry Run keys...", C_CYAN)
    susp_tasks = collect_suspicious_scheduled_tasks()
    susp_startup = [e for e in collect_startup_items() if e["suspicious"]]
    if susp_tasks or susp_startup:
        log("ISSUE", f"Found {len(susp_tasks)} suspicious task(s) & {len(susp_startup)} startup persistence entry(s)!", C_ERR)
        issues.append(("PERSIST", f"{len(susp_tasks)} tasks + {len(susp_startup)} startup entries"))
    else:
        log("OK", "Scheduled Tasks & Startup persistence are clean.", C_OK)

    # 4. Winlogon & Locker Policy Locks
    log("CHECK", "4/8 Inspecting Winlogon Shell/Userinit & Locker Policy restrictions...", C_CYAN)
    wl_findings, _ = check_and_repair_winlogon_and_policies(apply_fix=False)
    if wl_findings:
        log("ISSUE", f"Detected {len(wl_findings)} Winlogon/Policy locker tampering item(s)!", C_ERR)
        issues.append(("LOCKER_REG", f"{len(wl_findings)} Winlogon/Policy lock(s)"))
    else:
        log("OK", "Winlogon & System Policies intact.", C_OK)

    # 5. Temp / Prefetch Bloat
    log("CHECK", "5/8 Checking Temp & Prefetch junk load...", C_CYAN)
    junk_count = 0
    for p in [os.environ.get("TEMP", ""), r"C:\Windows\Temp", r"C:\Windows\Prefetch"]:
        if p and os.path.isdir(p):
            try:
                junk_count += len(os.listdir(p))
            except Exception:
                pass
    if junk_count > 25:
        log("ISSUE", f"High temporary junk load ({junk_count} items).", C_WARN)
        issues.append(("JUNK", f"{junk_count} Temp/Prefetch junk items"))
    else:
        log("OK", f"Temp storage clean ({junk_count} items).", C_OK)

    # 6. Windows Defender & Firewall
    log("CHECK", "6/8 Verifying Defender Real-Time Protection & Firewall profiles...", C_CYAN)
    rtp, _ = run_ps("(Get-MpComputerStatus).RealTimeProtectionEnabled")
    fw, _ = run_ps("(Get-NetFirewallProfile | Where-Object {$_.Enabled -eq $true}).Count")
    if rtp.lower() != "true" or not fw.isdigit() or int(fw) < 3:
        log("ISSUE", f"Security shield degraded (Defender={rtp or 'OFF'}, Firewall={fw or '0'}/3).", C_ERR)
        issues.append(("SHIELD", "Defender/Firewall hardening needed"))
    else:
        log("OK", "Defender & Firewall active.", C_OK)

    # 7. Hosts File Hijack
    log("CHECK", "7/8 Inspecting Windows hosts file...", C_CYAN)
    hijacks = check_hosts_hijack()
    if hijacks:
        log("ISSUE", f"Hosts file hijack detected ({len(hijacks)} suspicious entry(s))!", C_ERR)
        issues.append(("HOSTS", f"{len(hijacks)} hosts hijack redirect(s)"))
    else:
        log("OK", "Hosts file clean.", C_OK)

    # 8. System Drive Free Space
    log("CHECK", "8/8 Checking C:\\ drive free space...", C_CYAN)
    try:
        free_gb = shutil.disk_usage("C:\\").free / (1024 ** 3)
        if free_gb < 10.0:
            log("ISSUE", f"Low disk space on C:\\ ({free_gb:.1f} GB free).", C_WARN)
            issues.append(("DISK", f"Low disk space ({free_gb:.1f} GB)"))
        else:
            log("OK", f"C:\\ free space healthy ({free_gb:.1f} GB).", C_OK)
    except Exception:
        pass

    print(f"\n  {C_VIO}================================================================================================{RESET}")
    if not issues:
        log("CLEAN", "No active threats or system defects found. Applying preventive hardening & DNS flush...", C_OK)
        run_proactive_hardening()
        run_network_reset()
        show_fix_done("AUTO PC DIAGNOSTICS & SMART FIXER", [
            ("Issues Detected:", "0 (System Clean)"),
            ("Preventive Shield:", "Hardening & DNS Flush Applied"),
        ])
        pause()
        return

    print(f"  {C_WARN}  [DETECTED SYSTEM & SECURITY ISSUES :: {len(issues)} FOUND]{RESET}")
    for code, desc in issues:
        print(f"  {C_ERR}   >> [{code:<10}]{RESET} {C_WHITE}{desc}{RESET}")
    print(f"  {C_VIO}================================================================================================{RESET}\n")

    ans = input(f"  {C_CYAN}AUTO-FIX all {len(issues)} detected issue(s) live right now? (Y/N):{RESET} ").strip().lower()
    if ans != "y":
        log("INFO", "Auto-fix cancelled.", C_SLATE)
        pause()
        return

    print()
    fixed_actions = []
    codes = {c for c, _ in issues}

    if "PERSIST" in codes:
        t_rm = sum(1 for t in susp_tasks if delete_scheduled_task(t, delete_payload=True))
        s_rm = sum(1 for e in susp_startup if remove_startup_entry(e, delete_payload=True))
        fixed_actions.append(("Persistence Tasks / Startup Removed:", f"{t_rm} tasks, {s_rm} startup entries"))

    if "MALWARE" in codes:
        m_rm = sum(1 for t in threats if delete_threat_file(t["path"]))
        s_rm = sum(1 for s in suspicious if delete_threat_file(s["path"]))
        fixed_actions.append(("Malware & Suspicious Files Wiped:", f"{m_rm} malware, {s_rm} suspicious"))

    if "TXT_FLOOD" in codes:
        rm, _ = remove_txt_pattern("VESPER_", manage_explorer=True)
        fixed_actions.append(("TXT Flood Files Deleted:", str(rm)))

    if "JUNK" in codes or "DISK" in codes:
        j_del, _, ic = run_deep_clean(manage_explorer=True)
        fixed_actions.append(("Temp & Icon Cache Cleared:", f"{j_del} junk + {ic} cache DBs"))

    hard_summary = run_proactive_hardening()
    fixed_actions.extend(hard_summary[:3])
    run_network_reset()
    fixed_actions.append(("Network Stack:", "Flushed & Reset"))

    show_fix_done("AUTO PC DIAGNOSTICS & SMART FIXER", fixed_actions)
    pause()


# ==============================================================================
# MODULE 6: LIVE TXT FLOOD REMOVER
# ==============================================================================
def stop_explorer():
    log("SYS", "Suspending Windows Explorer (explorer.exe) to unlock desktop icons...", C_CYAN)
    subprocess.run(["taskkill", "/f", "/im", "explorer.exe"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(0.5)
    log("OK", "Windows Explorer suspended.", C_OK)


def start_explorer():
    log("SYS", "Restarting Windows Explorer (explorer.exe)...", C_CYAN)
    subprocess.Popen(["explorer.exe"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(0.8)
    log("OK", "Windows Explorer restored.", C_OK)


def get_common_target_dirs():
    userprofile = os.environ.get("USERPROFILE", "")
    public = os.environ.get("PUBLIC", "")
    candidates = [
        os.path.join(userprofile, "Desktop"),
        os.path.join(userprofile, "OneDrive", "Desktop"),
        os.path.join(public, "Desktop"),
        os.path.join(userprofile, "Documents"),
        os.path.join(userprofile, "Downloads"),
    ]
    seen, valid = set(), []
    for d in candidates:
        norm = os.path.normcase(os.path.normpath(d)) if d else ""
        if d and os.path.isdir(d) and norm not in seen:
            seen.add(norm)
            valid.append(d)
    return valid


def remove_txt_pattern(prefix="VESPER_", deep_drive=None, manage_explorer=True):
    pattern = f"{prefix}*.txt"
    if manage_explorer:
        stop_explorer()

    removed, failed = 0, 0
    if deep_drive:
        root_path = Path(deep_drive)
        log("SCAN", f"Live deep-drive scan on {root_path} for '{pattern}'...", C_VIO)
        for dirpath, _, filenames in os.walk(root_path):
            if dirpath.lower().startswith(("c:\\windows", "c:\\program files", "c:\\$recycle.bin")):
                continue
            for fname in filenames:
                if fname.lower().startswith(prefix.lower()) and fname.lower().endswith(".txt"):
                    full_path = os.path.join(dirpath, fname)
                    try:
                        os.remove(full_path)
                        removed += 1
                        log("DEL", f"[#{removed}] Removed -> {full_path}", C_ERR)
                    except Exception:
                        failed += 1
                        log_dim("LOCKED", f"Skipped -> {full_path}", C_WARN)
    else:
        all_matches = []
        for folder in get_common_target_dirs():
            log("SCAN", f"Scanning directory: {folder}", C_VIO)
            matches = glob.glob(os.path.join(folder, pattern))
            log("FOUND", f"Detected {len(matches)} matching file(s) in {folder}", C_CYAN)
            all_matches.extend(matches)

        total = len(all_matches)
        if total == 0:
            log("INFO", f"No '{pattern}' files found.", C_OK)
        else:
            for idx, fpath in enumerate(all_matches, start=1):
                try:
                    os.remove(fpath)
                    removed += 1
                    log("DEL", f"[{idx}/{total}] Removed -> {fpath}", C_ERR)
                except Exception:
                    failed += 1
                    log_dim("LOCKED", f"[{idx}/{total}] Skipped -> {fpath}", C_WARN)

    if manage_explorer:
        start_explorer()
    return removed, failed


def module_txt_remover():
    header()
    print(f"  {C_CYAN}[ MODULE 06 :: LIVE TXT FLOOD REMOVER ]{RESET}\n")
    print(f"  {C_WHITE}[1]{RESET} Quick Wipe  : Remove all 'VESPER_*.txt' from Desktop, OneDrive, Docs & Downloads")
    print(f"  {C_WHITE}[2]{RESET} Custom Wipe : Remove '<PREFIX>*.txt' using a custom filename prefix")
    print(f"  {C_WHITE}[3]{RESET} Drive Sweep : Deep-scan an entire drive (e.g., C:\\ or D:\\) for 'VESPER_*.txt'")
    print(f"  {C_VOID}[0]{RESET} Back\n")

    choice = input(f"  {C_VIO}VESPER >{RESET} ").strip()
    print()

    if choice == "1":
        rm, fl = remove_txt_pattern("VESPER_")
        show_fix_done("TXT FLOOD REMOVER (QUICK WIPE)", [
            ("Target Pattern:", "VESPER_*.txt"),
            ("TXT Files Deleted:", str(rm)),
            ("Locked / Skipped:", str(fl)),
        ])
        pause()
    elif choice == "2":
        prefix = input(f"  {C_SLATE}Enter exact filename prefix (e.g. VESPER_ or SPAM_):{RESET} ").strip()
        if not prefix or prefix in ("*", ".", "?"):
            log("WARN", "Invalid prefix.", C_WARN)
            pause()
            return
        if input(f"  {C_WARN}Delete all '{prefix}*.txt' in user folders? (Y/N):{RESET} ").strip().lower() == "y":
            print()
            rm, fl = remove_txt_pattern(prefix)
            show_fix_done("TXT FLOOD REMOVER (CUSTOM WIPE)", [
                ("Target Pattern:", f"{prefix}*.txt"),
                ("TXT Files Deleted:", str(rm)),
                ("Locked / Skipped:", str(fl)),
            ])
        pause()
    elif choice == "3":
        drive = input(f"  {C_SLATE}Enter drive path (e.g. C:\\ or D:\\):{RESET} ").strip()
        if os.path.isdir(drive):
            print()
            rm, fl = remove_txt_pattern("VESPER_", deep_drive=drive)
            show_fix_done("TXT FLOOD REMOVER (DRIVE SWEEP)", [
                ("Scanned Drive:", drive),
                ("TXT Files Deleted:", str(rm)),
                ("Locked / Skipped:", str(fl)),
            ])
        else:
            log("ERR", "Drive path not found.", C_ERR)
        pause()


# ==============================================================================
# MODULE 7: DEEP JUNK CLEANER, STARTUP GUARD & SYSTEM REPAIR
# ==============================================================================
def wipe_folder_live(label, folder_path):
    deleted, skipped = 0, 0
    if not folder_path or not os.path.isdir(folder_path):
        return 0, 0
    log("SCAN", f"Purging {label}: {folder_path}", C_VIO)
    try:
        items = os.listdir(folder_path)
    except Exception:
        return 0, 0

    for item in items:
        full = os.path.join(folder_path, item)
        if is_self_file(full):
            continue
        try:
            if os.path.isfile(full) or os.path.islink(full):
                os.unlink(full)
                deleted += 1
                log("JUNK", f"Deleted file -> {full}", C_CYAN)
            elif os.path.isdir(full):
                shutil.rmtree(full)
                deleted += 1
                log("JUNK", f"Deleted folder -> {full}", C_CYAN)
        except Exception:
            skipped += 1
            log_dim("IN-USE", f"Skipped locked -> {item}", C_VOID)
    log("OK", f"{label} cleaned: {deleted} removed, {skipped} in use.", C_OK)
    return deleted, skipped


def reset_icon_cache_live(manage_explorer=True):
    localapp = os.environ.get("LOCALAPPDATA", "")
    if manage_explorer:
        stop_explorer()
    targets = [os.path.join(localapp, "IconCache.db")]
    explorer_dir = os.path.join(localapp, "Microsoft", "Windows", "Explorer")
    if os.path.isdir(explorer_dir):
        targets.extend(glob.glob(os.path.join(explorer_dir, "iconcache*")))
        targets.extend(glob.glob(os.path.join(explorer_dir, "thumbcache*")))
    cleared = 0
    for t in targets:
        if os.path.isfile(t):
            try:
                os.remove(t)
                cleared += 1
                log("CACHE", f"Cleared cache DB -> {t}", C_CYAN)
            except Exception:
                pass
    if manage_explorer:
        start_explorer()
    return cleared


def run_deep_clean(manage_explorer=True):
    total_del, total_skip = 0, 0
    for label, path in [
        ("User Temp", os.environ.get("TEMP", "")),
        ("Windows Temp", r"C:\Windows\Temp"),
        ("Windows Prefetch", r"C:\Windows\Prefetch"),
    ]:
        d, s = wipe_folder_live(label, path)
        total_del += d
        total_skip += s

    log("CLEAN", "Emptying Windows Recycle Bin...", C_VIO)
    try:
        ctypes.windll.shell32.SHEmptyRecycleBinW(None, None, 0x07)
        log("OK", "Recycle Bin emptied.", C_OK)
    except Exception:
        pass

    ic = reset_icon_cache_live(manage_explorer=manage_explorer)
    return total_del, total_skip, ic


def run_network_reset():
    for label, cmd in [
        ("Flushing DNS Resolver Cache", ["ipconfig", "/flushdns"]),
        ("Resetting Winsock Catalog", ["netsh", "winsock", "reset"]),
        ("Resetting TCP/IP Stack", ["netsh", "int", "ip", "reset"]),
    ]:
        log("NET", f"{label}...", C_CYAN)
        run_live_command(cmd, tag="NET")
    log("OK", "Network stack optimized.", C_OK)


def module_startup_guard():
    while True:
        header()
        print(f"  {C_CYAN}[ STARTUP GUARD :: MANUAL PERSISTENCE MANAGER ]{RESET}\n")
        entries = collect_startup_items()
        if not entries:
            log("OK", "No active startup entries found.", C_OK)
            pause()
            return

        print(f"  {C_VOID}{'ID':<4} {'FLAG':<6} {'SRC':<10} {'NAME':<24} {'TARGET / COMMAND'}{RESET}")
        print(f"  {C_VOID}{'-'*94}{RESET}")
        for i, item in enumerate(entries, start=1):
            flag = f"{C_ERR}SUSP{RESET}" if item["suspicious"] else f"{C_OK}OK  {RESET}"
            sn = (item["name"][:21] + "...") if len(item["name"]) > 24 else item["name"]
            st = (item["target"][:42] + "...") if len(item["target"]) > 45 else item["target"]
            print(f"  {C_VIO}[{i:<2}]{RESET} {flag}  {C_CYAN}{item['hive_name']:<10}{RESET} {C_WHITE}{sn:<24}{RESET} {C_SLATE}{st}{RESET}")

        print(f"\n  {C_SLATE}Enter ID to DELETE entry (+ its payload file), or 0 to go back.{RESET}")
        sel = input(f"  {C_VIO}VESPER >{RESET} ").strip()
        if sel == "0" or not sel:
            return
        if not sel.isdigit() or not (1 <= int(sel) <= len(entries)):
            continue

        chosen = entries[int(sel) - 1]
        print(f"\n  {C_WARN}Target:{RESET} {chosen['name']} -> {chosen['target']}")
        if input(f"  {C_ERR}Delete this startup entry & payload? (Y/N):{RESET} ").strip().lower() == "y":
            print()
            if remove_startup_entry(chosen, delete_payload=True):
                show_fix_done("STARTUP ENTRY REMOVED", [
                    ("Removed Entry:", chosen["name"]),
                    ("Source:", chosen["hive_name"]),
                ])
            pause()


def module_maintenance_hub():
    header()
    print(f"  {C_CYAN}[ MODULE 07 :: DEEP CLEAN, DEFENDER, NETWORK & SYSTEM REPAIR ]{RESET}\n")
    print(f"  {C_WHITE}[1]{RESET} Deep Junk & Icon Cache Cleaner (Temp, Prefetch, Recycle Bin, Icon Cache)")
    print(f"  {C_WHITE}[2]{RESET} Startup Guard (Inspect & Remove Registry Run / Startup Entries)")
    print(f"  {C_WHITE}[3]{RESET} Launch Live Windows Defender Quick Scan")
    print(f"  {C_WHITE}[4]{RESET} Network & DNS Optimizer (Flush DNS + Winsock + TCP/IP Reset)")
    print(f"  {C_WHITE}[5]{RESET} System Integrity Repair (DISM Health Check + SFC /scannow)")
    print(f"  {C_VOID}[0]{RESET} Back\n")

    choice = input(f"  {C_VIO}VESPER >{RESET} ").strip()
    print()
    if choice == "1":
        d, s, ic = run_deep_clean(manage_explorer=True)
        show_fix_done("DEEP JUNK & CACHE CLEANER", [
            ("Temp & Prefetch Deleted:", str(d)),
            ("Locked Items Skipped:", str(s)),
            ("Icon/Thumb Cache DBs Reset:", str(ic)),
        ])
        pause()
    elif choice == "2":
        module_startup_guard()
    elif choice == "3":
        log("SCAN", "Launching Windows Defender Quick Scan live...", C_CYAN)
        mp_cmd = r"C:\Program Files\Windows Defender\MpCmdRun.exe"
        if os.path.isfile(mp_cmd):
            run_live_command([mp_cmd, "-Scan", "-ScanType", "1"], tag="AV")
        else:
            run_live_command(["powershell", "-NoProfile", "-Command", "Start-MpScan -ScanType QuickScan"], tag="AV")
        show_fix_done("WINDOWS DEFENDER QUICK SCAN", [("Antivirus Scan:", "Completed")])
        pause()
    elif choice == "4":
        run_network_reset()
        show_fix_done("NETWORK & DNS OPTIMIZER", [("DNS / Winsock / TCP:", "Flushed & Reset")])
        pause()
    elif choice == "5":
        log("SYS", "Step 1/2: DISM Component Store Health Check...", C_VIO)
        subprocess.run(["DISM", "/Online", "/Cleanup-Image", "/CheckHealth"])
        print()
        log("SYS", "Step 2/2: System File Checker (sfc /scannow)...", C_CYAN)
        subprocess.run(["sfc", "/scannow"])
        show_fix_done("SYSTEM FILE INTEGRITY REPAIR", [("DISM & SFC /scannow:", "Completed")])
        pause()


# ==============================================================================
# MODULE 8: ONE-CLICK TOTAL LOCKDOWN, MALWARE/LOCKER WIPE & AUTO-RESTART
# ==============================================================================
def module_full_lockdown_recovery():
    header()
    print(f"  {C_CYAN}[ MODULE 08 :: ONE-CLICK TOTAL RECOVERY, ANTI-LOCKER WIPE & RESTART ]{RESET}\n")
    log("WARN", "Full Pipeline: Persistence Destroy -> Malware/Suspicious Wipe -> TXT Wipe -> Deep Clean -> Hardening -> Reboot.", C_WARN)
    confirm = input(f"\n  {C_VIO}Start Full Live Lockdown Recovery & Auto-Restart? (Y/N):{RESET} ").strip().lower()
    if confirm != "y":
        log("INFO", "Aborted.", C_SLATE)
        pause()
        return

    print()
    log("STAGE", "=== STAGE 1/6 :: ANTI-LOCKER & PERSISTENCE DESTRUCTION ===", C_VIO)
    _, wl_fixed = check_and_repair_winlogon_and_policies(apply_fix=True)
    susp_tasks = collect_suspicious_scheduled_tasks()
    tasks_rm = sum(1 for t in susp_tasks if delete_scheduled_task(t, delete_payload=True))
    susp_startup = [e for e in collect_startup_items() if e["suspicious"]]
    startup_rm = sum(1 for e in susp_startup if remove_startup_entry(e, delete_payload=True))

    print()
    log("STAGE", "=== STAGE 2/6 :: LIVE MALWARE, LOCKER & SUSPICIOUS FILE SWEEP ===", C_VIO)
    scanned_n, threats, suspicious, m_del, s_del = run_pc_malware_scan(
        auto_remove_malware=True, auto_remove_suspicious=True
    )

    print()
    log("STAGE", "=== STAGE 3/6 :: LIVE TXT FLOOD REMOVAL ===", C_VIO)
    stop_explorer()
    txt_rm, txt_fl = remove_txt_pattern("VESPER_", manage_explorer=False)

    print()
    log("STAGE", "=== STAGE 4/6 :: LIVE DEEP JUNK & ICON CACHE PURGE ===", C_VIO)
    junk_del, _, ic_cnt = run_deep_clean(manage_explorer=False)

    print()
    log("STAGE", "=== STAGE 5/6 :: EXPLORER RESTORE & PROACTIVE HARDENING SHIELD ===", C_VIO)
    start_explorer()
    run_proactive_hardening()

    print()
    log("STAGE", "=== STAGE 6/6 :: NETWORK & DNS STACK OPTIMIZATION ===", C_VIO)
    run_network_reset()

    show_fix_done("ONE-CLICK TOTAL LOCKDOWN RECOVERY", [
        ("Winlogon / Policy Locks Repaired:", str(wl_fixed)),
        ("Suspicious Scheduled Tasks Wiped:", f"{tasks_rm}/{len(susp_tasks)}"),
        ("Startup Persistence Entries Wiped:", f"{startup_rm}/{len(susp_startup)}"),
        ("Files Scanned for Threats:", str(scanned_n)),
        ("Confirmed Malware / Lockers Wiped:", f"{m_del}/{len(threats)}"),
        ("Suspicious Files Wiped:", f"{s_del}/{len(suspicious)}"),
        ("VESPER TXT Flood Files Deleted:", str(txt_rm)),
        ("Temp / Prefetch / Icon Cache:", f"{junk_del} junk + {ic_cnt} cache DBs"),
        ("Proactive Security Hardening:", "DEFENDER + FIREWALL + HOSTS + ANTI-TRAP"),
        ("System State:", "FIX DONE // REBOOTING PC"),
    ])

    print()
    for sec in range(5, 0, -1):
        log("REBOOT", f"FIX DONE! Restarting PC in {sec} second(s)...", C_OK)
        time.sleep(1)

    subprocess.run(["shutdown", "/r", "/t", "0"])
    time.sleep(3)


# ==============================================================================
# MAIN MENU LOOP
# ==============================================================================
def main():
    init_console()
    while True:
        header()
        print(f"  {C_VIO}  [1]{RESET} {C_WHITE}File Threat & Grabber Inspector{RESET} {C_SLATE}:: Drop ANY file to check webhooks, lockers & SAFE status{RESET}")
        print(f"  {C_VIO}  [2]{RESET} {C_WHITE}Live Malware & Suspicious Scan{RESET}  {C_SLATE}:: Scan processes & hotspots, delete/quarantine threats{RESET}")
        print(f"  {C_VIO}  [3]{RESET} {C_WHITE}Anti-Locker & Persistence Wipe{RESET}  {C_SLATE}:: Destroy hidden Tasks, Winlogon hijacks & Locker locks{RESET}")
        print(f"  {C_VIO}  [4]{RESET} {C_WHITE}Proactive PC Hardening Shield{RESET}   {C_SLATE}:: Strip Defender exclusions, lock Firewall & file traps{RESET}")
        print(f"  {C_VIO}  [5]{RESET} {C_WHITE}Auto PC Diagnostics & Fixer{RESET}     {C_SLATE}:: 8-point live PC audit + auto-fix every issue found{RESET}")
        print(f"  {C_VIO}  [6]{RESET} {C_WHITE}TXT Flood Remover{RESET}               {C_SLATE}:: Live file-by-file VESPER_*.txt & custom prefix wipe{RESET}")
        print(f"  {C_VIO}  [7]{RESET} {C_WHITE}Deep Clean, Startup & Repair{RESET}    {C_SLATE}:: Temp/Cache purge, Startup Guard, Defender, DNS & SFC{RESET}")
        print(f"  {C_CYAN}  [8]{RESET} {BOLD}{C_CYAN}ONE-CLICK TOTAL RECOVERY{RESET}        {C_SLATE}:: Full Anti-Locker + Malware Wipe + Hardening + Reboot{RESET}")
        print(f"  {C_VOID}  [0] Exit VESPER FIXER{RESET}\n")
        print(f"  {C_VOID}------------------------------------------------------------------------------------------------{RESET}")

        cmd = input(f"  {C_VIO}SELECT MODULE [0-8] >{RESET} ").strip()

        if cmd == "1":
            module_file_inspector()
        elif cmd == "2":
            module_pc_malware_scanner()
        elif cmd == "3":
            module_anti_locker_persistence()
        elif cmd == "4":
            module_hardening_shield()
        elif cmd == "5":
            module_auto_diagnose_fix()
        elif cmd == "6":
            module_txt_remover()
        elif cmd == "7":
            module_maintenance_hub()
        elif cmd == "8":
            module_full_lockdown_recovery()
        elif cmd == "0":
            clear()
            sys.exit(0)
        else:
            log("ERR", "Invalid option. Choose a number between 0 and 8.", C_ERR)
            time.sleep(0.8)


if __name__ == "__main__":
    main()
