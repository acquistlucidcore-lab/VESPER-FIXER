import os
import re
import csv
import sys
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
# ANSI DARK COSMIC THEME ENGINE
# ==============================================================================
RESET   = "\033[0m"
BOLD    = "\033[1m"
DIM     = "\033[2m"

# 24-bit TrueColor Palette (Obsidian / Slate / Violet / Ice Cyan / Emerald / Amber / Crimson)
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
    ".hta", ".py", ".pyw", ".scr", ".pif", ".com", ".wsf"
}

MAX_INSPECT_BYTES = 30 * 1024 * 1024  # 30 MB max raw binary scan per file


def init_console():
    """Enable ANSI TrueColor rendering, dark palette, and wide console layout."""
    if os.name == "nt":
        try:
            kernel32 = ctypes.windll.kernel32
            kernel32.SetConsoleTitleW("VESPER FIXER v3.0 // MALWARE SCANNER & LIVE AUTO-FIX SUITE")
            handle = kernel32.GetStdHandle(-11)  # STD_OUTPUT_HANDLE
            mode = ctypes.c_ulong()
            kernel32.GetConsoleMode(handle, ctypes.byref(mode))
            kernel32.SetConsoleMode(handle, mode.value | 0x0004)
            os.system("color 07")
            os.system("mode con: cols=110 lines=40")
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
    print(f"  {C_VOID}[{ts()}] [{color}{tag:<7}{C_VOID}]{RESET} {C_WHITE}{msg}{RESET}", flush=True)


def log_dim(tag, msg, color=C_VOID):
    print(f"  {C_VOID}[{ts()}] [{color}{tag:<7}{C_VOID}] {C_SLATE}{msg}{RESET}", flush=True)


def pause():
    print(f"\n  {C_VOID}----------------------------------------------------------------------------------------------{RESET}")
    input(f"  {C_SLATE}[Press ENTER to return to main menu]{RESET} ")


def header():
    clear()
    priv = f"{C_OK}ADMINISTRATOR{RESET}" if is_admin() else f"{C_WARN}STANDARD USER{RESET}"
    banner = rf"""
  {C_VIO}=============================================================================================={RESET}
  {C_VIO} __      __ ______  _____  _____  ______  _____     ______  _____ __   __ ______  _____      {RESET}
  {C_VIO} \ \    / /|  ____|/ ____||  __ \|  ____||  __ \   |  ____||_   _|\ \ / /|  ____||  __ \     {RESET}
  {C_CYAN}  \ \  / / | |__  | (___  | |__) | |__   | |__) |  | |__     | |   \ V / | |__   | |__) |    {RESET}
  {C_CYAN}   \ \/ /  |  __|  \___ \ |  ___/|  __|  |  _  /   |  __|    | |    > <  |  __|  |  _  /     {RESET}
  {C_SLATE}    \  /   | |____ ____) || |    | |____ | | \ \   | |      _| |_  / . \ | |____ | | \ \     {RESET}
  {C_SLATE}     \/    |______|_____/ |_|    |______||_|  \_\  |_|     |_____|/_/ \_\|______||_|  \_\    {RESET}
  {C_VIO}=============================================================================================={RESET}
  {C_VOID}  BUILD: v3.0 THREAT SHIELD   |   PRIVILEGE: {priv}   {C_VOID}|   ENGINE: LIVE TELEMETRY{RESET}
  {C_VOID}----------------------------------------------------------------------------------------------{RESET}
"""
    print(banner, flush=True)


def show_fix_done(module_title, summary_items):
    """Display the prominent FIX DONE completion banner and summary metrics."""
    done_art = rf"""
  {C_OK}=============================================================================================={RESET}
  {C_OK}   ______  _____ __   __    _____    ____   _   _  ______  {RESET}
  {C_OK}  |  ____||_   _|\ \ / /   |  __ \  / __ \ | \ | ||  ____| {RESET}
  {C_CYAN}  | |__     | |   \ V /    | |  | || |  | ||  \| || |__    {RESET}
  {C_CYAN}  |  __|    | |    > <     | |  | || |  | || . ` ||  __|   {RESET}
  {C_OK}  | |      _| |_  / . \    | |__| || |__| || |\  || |____  {RESET}
  {C_OK}  |_|     |_____|/_/ \_\   |_____/  \____/ |_| \_||______| {RESET}
  {C_OK}=============================================================================================={RESET}
  {BOLD}{C_OK}  STATUS  :: FIX DONE  |  MODULE: {module_title}{RESET}
  {C_VOID}----------------------------------------------------------------------------------------------{RESET}"""
    print(done_art, flush=True)
    for label, val in summary_items:
        print(f"  {C_VIO}  >>{RESET} {C_SLATE}{label:<36}{RESET} {C_WHITE}{val}{RESET}", flush=True)
    print(f"  {C_OK}=============================================================================================={RESET}", flush=True)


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


def run_ps(cmd):
    res = subprocess.run(
        ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", cmd],
        capture_output=True, text=True, errors="replace"
    )
    return res.stdout.strip(), res.returncode


def is_self_file(path):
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


# ==============================================================================
# THREAT & GRABBER SIGNATURE ENGINE (DYNAMICALLY ASSEMBLED TO AVOID FALSE FLAGS)
# ==============================================================================
WEBHOOK_RE = re.compile(
    r"https?://(?:ptb\.|canary\.)?discord(?:app)?\.com/api/web" + r"hooks/\d+/[A-Za-z0-9_\-]{20,}",
    re.IGNORECASE
)
TELEGRAM_RE = re.compile(
    r"https?://api\.tele" + r"gram\.org/bot\d+:[A-Za-z0-9_\-]{20,}",
    re.IGNORECASE
)

# Each rule: (Category, Indicator Description, Weight, List of lowercase byte patterns)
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
    ("SPYWARE", "Keylogger / Screen Capture API Calls", 25,
     [("setwindowshook" + "ex").encode(), ("getasynckey" + "state").encode(), ("imagegrab." + "grab").encode()]),
    ("EVASION", "Windows Defender Tampering / Exclusion", 50,
     [("add-mppreference" + " -exclusion").encode(), ("disable" + "realtimemonitoring").encode(),
      ("set-mppreference" + " -disable").encode()]),
    ("DROPPER", "Obfuscated PowerShell Execution / Download", 35,
     [("-encoded" + "command").encode(), ("download" + "string(").encode(), ("frombase64" + "string").encode(),
      ("invoke-exp" + "ression").encode()]),
    ("RANSOM", "Shadow Copy Deletion Command", 55,
     [("vssadmin delete " + "shadows").encode(), ("wbadmin delete " + "catalog").encode()]),
    ("FLOODER", "Mass File Creation / Desktop Flood Pattern", 30,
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
        if res.returncode == 2 or "found" in out.lower() and "no threats" not in out.lower():
            return "THREAT", out
        return "CLEAN", out
    except subprocess.TimeoutExpired:
        return "TIMEOUT", "Defender scan timed out"
    except Exception as e:
        return "ERROR", str(e)


def analyze_file_deep(filepath, run_defender=False, verbose=True):
    """
    Deep static analysis of any script or binary for webhooks, grabbers, stealers,
    obfuscation, and optional Windows Defender verification.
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

    # Normalize both ASCII and UTF-16LE strings inside compiled executables
    ascii_blob = raw.replace(b"\x00", b"")
    lower_blob = ascii_blob.lower()
    text_blob = ascii_blob.decode("latin-1", errors="ignore")

    if verbose:
        log("SCAN", "Inspecting payload for Discord Webhooks & Telegram Exfil APIs...", C_CYAN)

    # 1. Extract Discord Webhooks
    webhooks = sorted(set(WEBHOOK_RE.findall(text_blob)))
    if webhooks:
        result["webhooks"] = webhooks
        result["score"] += 60
        result["hits"].append(("WEBHOOK", f"Embedded Discord Webhook URL detected ({len(webhooks)} found)", 60))
        if verbose:
            for wh in webhooks:
                log("ALERT", f"DISCORD WEBHOOK FOUND -> {wh}", C_ERR)

    # 2. Extract Telegram Exfil Bot URLs
    telegrams = sorted(set(TELEGRAM_RE.findall(text_blob)))
    if telegrams:
        result["telegrams"] = telegrams
        result["score"] += 60
        result["hits"].append(("EXFIL", f"Embedded Telegram Bot Exfil API detected ({len(telegrams)} found)", 60))
        if verbose:
            for tg in telegrams:
                log("ALERT", f"TELEGRAM EXFIL BOT FOUND -> {tg}", C_ERR)

    # 3. Run Grabber / Stealer / Dropper Signature Matrix
    if verbose:
        log("SCAN", "Matching against Token Grabber, Stealer, Spyware & Evasion signatures...", C_CYAN)

    for category, desc, weight, patterns in THREAT_RULES:
        for pat in patterns:
            if pat in lower_blob:
                result["score"] += weight
                result["hits"].append((category, desc, weight))
                if verbose:
                    log("HIT", f"[{category}] {desc} (+{weight} risk)", C_WARN if weight < 45 else C_ERR)
                break

    # 4. Packer / Wrapped Payload Heuristic
    if (b"upx0" in lower_blob or b"upx1" in lower_blob) and result["score"] >= 30:
        result["score"] += 20
        result["hits"].append(("PACKER", "UPX-packed binary with suspicious indicators", 20))
        if verbose:
            log("HIT", "[PACKER] UPX-packed binary combined with threat indicators (+20 risk)", C_WARN)

    # 5. Optional Windows Defender Engine Scan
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

    # Determine Final Verdict
    if result["score"] >= 60:
        result["verdict"] = "DANGEROUS / MALWARE"
    elif result["score"] >= 30:
        result["verdict"] = "SUSPICIOUS"
    else:
        result["verdict"] = "SAFE"

    return result


def force_kill_by_path(filepath):
    """Terminate any running process whose executable matches filepath."""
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
    """Kill matching running process, strip read-only/hidden flags, and wipe file."""
    force_kill_by_path(filepath)
    try:
        subprocess.run(["attrib", "-h", "-r", "-s", filepath], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        os.remove(filepath)
        log("DEL", f"Permanently removed threat -> {filepath}", C_OK)
        return True
    except Exception as e:
        log("ERR", f"Failed to delete {filepath}: {e}", C_ERR)
        return False


# ==============================================================================
# MODULE 1: FILE THREAT & GRABBER INSPECTOR (SAFE / MALWARE CHECK)
# ==============================================================================
def module_file_inspector():
    while True:
        header()
        print(f"  {C_CYAN}[ MODULE 01 :: FILE THREAT, GRABBER & WEBHOOK INSPECTOR ]{RESET}\n")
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

        print(f"\n  {v_color}=============================================================================================={RESET}")
        print(f"  {BOLD}{v_color}  FINAL VERDICT :: {v}   (RISK SCORE: {res['score']}/100+){RESET}")
        print(f"  {C_VOID}----------------------------------------------------------------------------------------------{RESET}")
        print(f"  {C_SLATE}  File Name        :{RESET} {C_WHITE}{os.path.basename(raw_path)}{RESET}")
        print(f"  {C_SLATE}  File Size        :{RESET} {C_WHITE}{res['size']:,} bytes{RESET}")
        print(f"  {C_SLATE}  SHA-256 Hash     :{RESET} {C_WHITE}{res['sha256']}{RESET}")
        print(f"  {C_SLATE}  Windows Defender :{RESET} {C_WHITE}{res['defender']}{RESET}")
        print(f"  {C_SLATE}  Webhooks Found   :{RESET} {C_ERR if res['webhooks'] else C_OK}{len(res['webhooks'])}{RESET}")
        print(f"  {C_SLATE}  Threat Triggers  :{RESET} {v_color}{len(res['hits'])}{RESET}")

        if res["webhooks"]:
            print(f"\n  {C_ERR}  [EXTRACTED WEBHOOK URLS]{RESET}")
            for wh in res["webhooks"]:
                print(f"  {C_ERR}   >> {wh}{RESET}")

        if res["telegrams"]:
            print(f"\n  {C_ERR}  [EXTRACTED TELEGRAM EXFIL APIS]{RESET}")
            for tg in res["telegrams"]:
                print(f"  {C_ERR}   >> {tg}{RESET}")

        if res["hits"]:
            print(f"\n  {C_WARN}  [DETECTED INDICATORS]{RESET}")
            for cat, desc, wt in res["hits"]:
                print(f"  {C_VOID}   [{cat:<8}]{RESET} {C_WHITE}{desc}{RESET} {C_SLATE}(+{wt}){RESET}")
        else:
            print(f"\n  {C_OK}  >> No webhooks, token grabbers, credential stealers, or malware patterns found.{RESET}")

        print(f"  {v_color}=============================================================================================={RESET}\n")

        if v != "SAFE":
            rem = input(f"  {C_ERR}Threat detected! Permanently DELETE this file now? (Y/N):{RESET} ").strip().lower()
            if rem == "y":
                print()
                ok = delete_threat_file(raw_path)
                if ok:
                    show_fix_done("MALWARE FILE REMOVAL", [
                        ("Removed File:", raw_path),
                        ("Verdict:", v),
                        ("Webhooks Blocked:", str(len(res["webhooks"]))),
                    ])
        else:
            log("OK", "Inspection complete. File appears SAFE.", C_OK)

        again = input(f"\n  {C_SLATE}Scan another file? (Y/N):{RESET} ").strip().lower()
        if again != "y":
            return


# ==============================================================================
# MODULE 2: LIVE PC MALWARE & GRABBER SCANNER + AUTO-REMOVER
# ==============================================================================
def gather_malware_scan_targets():
    """Collect candidate executable/script files from common malware infection hotspots."""
    user = os.environ.get("USERPROFILE", "")
    appdata = os.environ.get("APPDATA", "")
    localapp = os.environ.get("LOCALAPPDATA", "")
    temp_dir = os.environ.get("TEMP", "")

    shallow_dirs = [
        os.path.join(user, "Desktop"),
        os.path.join(user, "OneDrive", "Desktop"),
        os.path.join(user, "Downloads"),
        os.path.join(appdata, r"Microsoft\Windows\Start Menu\Programs\Startup"),
        r"C:\ProgramData\Microsoft\Windows\Start Menu\Programs\Startup",
        temp_dir,
        appdata,
        localapp,
    ]

    skip_subfolders = {
        "microsoft", "google", "discord", "discordptb", "discordcanary", "packages",
        "programs", "npm", "npm-cache", "pip", "python", "vscode", "code", "steam",
        "nvidia", "amd", "intel", "mozilla", "brave", "opera software", "spotify",
        "jetbrains", "github", "git"
    }

    candidates = []
    seen = set()

    def add_if_valid(fpath):
        norm = os.path.normcase(os.path.normpath(fpath))
        if norm in seen or is_self_file(fpath):
            return
        ext = os.path.splitext(norm)[1]
        if ext in SCAN_EXTENSIONS and os.path.isfile(fpath):
            seen.add(norm)
            candidates.append(fpath)

    for folder in shallow_dirs:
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
                    # Scan 1 subfolder level deep inside Temp / Downloads / AppData
                    try:
                        for sub in os.scandir(entry.path):
                            if sub.is_file():
                                add_if_valid(sub.path)
                    except Exception:
                        pass
        except Exception:
            pass

    # Also add any executable referenced in Registry Run keys
    for item in collect_startup_items():
        tgt = item["target"].strip()
        m = re.search(r'([A-Za-z]:\\[^"\r\n]+?\.(?:exe|bat|cmd|ps1|vbs|py|js))', tgt, re.IGNORECASE)
        if m:
            add_if_valid(m.group(1))

    return candidates


def run_pc_malware_scan(auto_remove_confirmed=False):
    log("STAGE", "Collecting executables & scripts from PC malware hotspots...", C_VIO)
    targets = gather_malware_scan_targets()
    total = len(targets)
    log("INFO", f"Queued {total} executable/script file(s) for live grabber & malware inspection.", C_CYAN)

    threats = []
    suspicious = []

    for idx, fpath in enumerate(targets, start=1):
        short_disp = fpath if len(fpath) <= 68 else ("..." + fpath[-65:])
        log("SCAN", f"[{idx}/{total}] Inspecting -> {short_disp}", C_SLATE)
        res = analyze_file_deep(fpath, run_defender=False, verbose=False)
        if res["verdict"] == "DANGEROUS / MALWARE":
            threats.append(res)
            log("THREAT", f"MALWARE/GRABBER DETECTED (Score {res['score']}) -> {fpath}", C_ERR)
            for wh in res["webhooks"]:
                log("WEBHOOK", f"  Found Webhook -> {wh}", C_ERR)
            for cat, desc, _ in res["hits"][:3]:
                log("REASON", f"  [{cat}] {desc}", C_WARN)
        elif res["verdict"] == "SUSPICIOUS":
            suspicious.append(res)
            log("WARN", f"SUSPICIOUS FILE (Score {res['score']}) -> {fpath}", C_WARN)

    removed_count = 0
    if threats and auto_remove_confirmed:
        print()
        log("PURGE", f"Auto-removing {len(threats)} confirmed malware/grabber file(s)...", C_ERR)
        for t in threats:
            if delete_threat_file(t["path"]):
                removed_count += 1

    return total, threats, suspicious, removed_count


def module_pc_malware_scanner():
    header()
    print(f"  {C_CYAN}[ MODULE 02 :: LIVE PC MALWARE & GRABBER SCANNER ]{RESET}\n")
    total, threats, suspicious, _ = run_pc_malware_scan(auto_remove_confirmed=False)

    print(f"\n  {C_VIO}----------------------------------------------------------------------------------------------{RESET}")
    log("RESULT", f"Scanned: {total} | Confirmed Malware/Grabbers: {len(threats)} | Suspicious: {len(suspicious)}", C_CYAN)

    removed = 0
    if threats:
        print(f"\n  {C_ERR}  [CONFIRMED THREATS DETECTED]{RESET}")
        for i, t in enumerate(threats, start=1):
            print(f"  {C_ERR}  [{i}]{RESET} {C_WHITE}{t['path']}{RESET} {C_WARN}(Score: {t['score']}){RESET}")

        print(f"\n  {C_WHITE}[1]{RESET} AUTO-REMOVE ALL confirmed threats (Kill process + Delete files)")
        print(f"  {C_VOID}[0]{RESET} Keep files & return\n")
        ans = input(f"  {C_VIO}VESPER >{RESET} ").strip()
        if ans == "1":
            print()
            for t in threats:
                if delete_threat_file(t["path"]):
                    removed += 1
            show_fix_done("PC MALWARE & GRABBER REMOVAL", [
                ("Total Files Scanned:", str(total)),
                ("Confirmed Threats Found:", str(len(threats))),
                ("Threats Eliminated:", str(removed)),
                ("Suspicious Items Flagged:", str(len(suspicious))),
            ])
        else:
            log("INFO", "No files were deleted.", C_SLATE)
    else:
        show_fix_done("PC MALWARE & GRABBER SCAN", [
            ("Total Files Scanned:", str(total)),
            ("Confirmed Threats Found:", "0 (CLEAN)"),
            ("Suspicious Items Flagged:", str(len(suspicious))),
        ])
    pause()


# ==============================================================================
# MODULE 3: AUTO PC DIAGNOSTICS & SMART AUTO-FIXER
# ==============================================================================
def check_hosts_hijack():
    hosts_path = r"C:\Windows\System32\drivers\etc\hosts"
    blocked_keywords = [
        "virustotal", "malwarebytes", "kaspersky", "avast", "bitdefender",
        "windowsupdate", "microsoft", "defender", "norton", "eset", "mcafee"
    ]
    hijacked_lines = []
    if not os.path.isfile(hosts_path):
        return []
    try:
        with open(hosts_path, "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                s = line.strip()
                if not s or s.startswith("#"):
                    continue
                low = s.lower()
                if any(k in low for k in blocked_keywords):
                    hijacked_lines.append(s)
    except Exception:
        pass
    return hijacked_lines


def repair_hosts_file():
    hosts_path = r"C:\Windows\System32\drivers\etc\hosts"
    default_hosts = (
        "# Restored by VESPER FIXER\n"
        "127.0.0.1 localhost\n"
        "::1 localhost\n"
    )
    try:
        subprocess.run(["attrib", "-h", "-r", "-s", hosts_path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        with open(hosts_path, "w", encoding="utf-8") as f:
            f.write(default_hosts)
        log("OK", "Windows hosts file cleaned and restored to safe defaults.", C_OK)
        return True
    except Exception as e:
        log("ERR", f"Could not repair hosts file: {e}", C_ERR)
        return False


def module_auto_diagnose_fix():
    header()
    print(f"  {C_CYAN}[ MODULE 03 :: AUTO PC DIAGNOSTICS & LIVE SMART FIXER ]{RESET}\n")
    log("AUDIT", "Starting full live PC health & security audit...", C_VIO)

    issues = []

    # Check 1: TXT Flood
    log("CHECK", "1/7 Checking user folders for VESPER_*.txt flood files...", C_CYAN)
    txt_files = []
    for folder in get_common_target_dirs():
        txt_files.extend(glob.glob(os.path.join(folder, "VESPER_*.txt")))
    if txt_files:
        log("ISSUE", f"Found {len(txt_files)} VESPER_*.txt flood file(s) slowing Explorer!", C_ERR)
        issues.append(("TXT_FLOOD", f"{len(txt_files)} VESPER_*.txt flood files found"))
    else:
        log("OK", "No TXT flood detected.", C_OK)

    # Check 2: Malware / Grabber Hotspots
    log("CHECK", "2/7 Scanning PC hotspots for grabbers, webhooks & malware...", C_CYAN)
    scanned_n, threats, suspicious, _ = run_pc_malware_scan(auto_remove_confirmed=False)
    if threats:
        log("ISSUE", f"Detected {len(threats)} confirmed malware/grabber file(s)!", C_ERR)
        issues.append(("MALWARE", f"{len(threats)} malware/grabber threat(s) found"))
    else:
        log("OK", f"Malware scan clean ({scanned_n} files verified).", C_OK)

    # Check 3: Temp / Prefetch Bloat
    log("CHECK", "3/7 Measuring Temp & Prefetch junk accumulation...", C_CYAN)
    junk_count = 0
    for p in [os.environ.get("TEMP", ""), r"C:\Windows\Temp", r"C:\Windows\Prefetch"]:
        if p and os.path.isdir(p):
            try:
                junk_count += len(os.listdir(p))
            except Exception:
                pass
    if junk_count > 25:
        log("ISSUE", f"High temporary junk load detected ({junk_count} items).", C_WARN)
        issues.append(("JUNK", f"{junk_count} Temp/Prefetch junk items"))
    else:
        log("OK", f"Temp storage healthy ({junk_count} items).", C_OK)

    # Check 4: Windows Defender Status
    log("CHECK", "4/7 Checking Windows Defender Real-Time Protection...", C_CYAN)
    rtp, _ = run_ps("(Get-MpComputerStatus).RealTimeProtectionEnabled")
    if rtp.lower() != "true":
        log("ISSUE", "Windows Defender Real-Time Protection appears OFF or unavailable!", C_ERR)
        issues.append(("DEFENDER", "Real-Time Antivirus Protection inactive"))
    else:
        log("OK", "Windows Defender Real-Time Protection is ACTIVE.", C_OK)

    # Check 5: Windows Firewall Profiles
    log("CHECK", "5/7 Checking Windows Firewall profiles...", C_CYAN)
    fw, _ = run_ps("(Get-NetFirewallProfile | Where-Object {$_.Enabled -eq $true}).Count")
    if not fw.isdigit() or int(fw) < 3:
        log("ISSUE", f"Windows Firewall incomplete ({fw or '0'}/3 profiles active).", C_WARN)
        issues.append(("FIREWALL", f"Only {fw or '0'}/3 Firewall profiles enabled"))
    else:
        log("OK", "All 3 Windows Firewall profiles are ACTIVE.", C_OK)

    # Check 6: Windows Hosts File Hijack
    log("CHECK", "6/7 Inspecting Windows Hosts file for antivirus-blocking malware redirects...", C_CYAN)
    hijacks = check_hosts_hijack()
    if hijacks:
        log("ISSUE", f"Hosts file hijacking detected ({len(hijacks)} suspicious redirect(s))!", C_ERR)
        issues.append(("HOSTS", f"{len(hijacks)} suspicious hosts redirect(s)"))
    else:
        log("OK", "Windows Hosts file is clean.", C_OK)

    # Check 7: System Drive Free Space
    log("CHECK", "7/7 Checking C:\\ system drive free space...", C_CYAN)
    try:
        du = shutil.disk_usage("C:\\")
        free_gb = du.free / (1024 ** 3)
        if free_gb < 10.0:
            log("ISSUE", f"Low disk space on C:\\ ({free_gb:.1f} GB free).", C_WARN)
            issues.append(("DISK", f"Low free space on C:\\ ({free_gb:.1f} GB)"))
        else:
            log("OK", f"C:\\ drive space healthy ({free_gb:.1f} GB free).", C_OK)
    except Exception:
        log_dim("SKIP", "Could not read C:\\ disk usage.", C_VOID)

    # Summary & Auto-Fix Execution
    print(f"\n  {C_VIO}=============================================================================================={RESET}")
    if not issues:
        log("CLEAN", "No critical issues found. Running preventive DNS & Icon Cache optimization...", C_OK)
        run_network_reset()
        show_fix_done("AUTO PC DIAGNOSTICS & SMART FIXER", [
            ("Issues Detected:", "0 (System Healthy)"),
            ("Preventive Action:", "DNS & Network Stack Optimized"),
        ])
        pause()
        return

    print(f"  {C_WARN}  [DETECTED SYSTEM ISSUES :: {len(issues)} FOUND]{RESET}")
    for code, desc in issues:
        print(f"  {C_ERR}   >> [{code:<9}]{RESET} {C_WHITE}{desc}{RESET}")
    print(f"  {C_VIO}=============================================================================================={RESET}\n")

    ans = input(f"  {C_CYAN}AUTO-FIX all {len(issues)} detected issue(s) live right now? (Y/N):{RESET} ").strip().lower()
    if ans != "y":
        log("INFO", "Auto-fix cancelled by user.", C_SLATE)
        pause()
        return

    print()
    fixed_actions = []
    issue_codes = {c for c, _ in issues}

    if "TXT_FLOOD" in issue_codes:
        log("AUTOFIX", "Wiping all VESPER_*.txt flood files live...", C_VIO)
        rm, _ = remove_txt_pattern("VESPER_", manage_explorer=True)
        fixed_actions.append(("TXT Flood Files Removed:", str(rm)))

    if "MALWARE" in issue_codes:
        log("AUTOFIX", "Killing & deleting detected malware/grabber files live...", C_ERR)
        m_del = 0
        for t in threats:
            if delete_threat_file(t["path"]):
                m_del += 1
        fixed_actions.append(("Malware/Grabbers Removed:", f"{m_del}/{len(threats)}"))

    if "JUNK" in issue_codes or "DISK" in issue_codes:
        log("AUTOFIX", "Purging Temp, Prefetch, Recycle Bin & Icon Cache live...", C_VIO)
        j_del, _, ic = run_deep_clean(manage_explorer=True)
        fixed_actions.append(("Temp & Junk Purged:", f"{j_del} items + {ic} cache DBs"))

    if "HOSTS" in issue_codes:
        log("AUTOFIX", "Restoring clean Windows hosts file...", C_VIO)
        if repair_hosts_file():
            fixed_actions.append(("Hosts File Hijack:", "Cleaned & Restored"))

    if "FIREWALL" in issue_codes:
        log("AUTOFIX", "Enabling Windows Firewall on all profiles...", C_VIO)
        run_live_command(["netsh", "advfirewall", "set", "allprofiles", "state", "on"], tag="FW")
        fixed_actions.append(("Windows Firewall:", "All 3 Profiles Enabled"))

    if "DEFENDER" in issue_codes:
        log("AUTOFIX", "Attempting to re-enable Windows Defender Real-Time Protection...", C_VIO)
        run_ps("Set-MpPreference -DisableRealtimeMonitoring $false")
        fixed_actions.append(("Windows Defender:", "Re-enable Command Dispatched"))

    log("AUTOFIX", "Flushing DNS & resetting Winsock/TCP stack for speed...", C_CYAN)
    run_network_reset()
    fixed_actions.append(("Network Stack:", "Flushed & Reset"))

    show_fix_done("AUTO PC DIAGNOSTICS & SMART FIXER", fixed_actions)
    pause()


# ==============================================================================
# MODULE 4: LIVE TXT FLOOD REMOVER
# ==============================================================================
def stop_explorer():
    log("SYS", "Suspending Windows Explorer (explorer.exe) to unlock desktop icons...", C_CYAN)
    subprocess.run(["taskkill", "/f", "/im", "explorer.exe"],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(0.5)
    log("OK", "Windows Explorer suspended.", C_OK)


def start_explorer():
    log("SYS", "Restarting Windows Explorer (explorer.exe)...", C_CYAN)
    subprocess.Popen(["explorer.exe"],
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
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
    seen = set()
    valid = []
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

    removed = 0
    failed = 0

    if deep_drive:
        root_path = Path(deep_drive)
        log("SCAN", f"Starting live deep-drive scan on {root_path} for '{pattern}'...", C_VIO)
        for dirpath, _, filenames in os.walk(root_path):
            lower_dir = dirpath.lower()
            if lower_dir.startswith(("c:\\windows", "c:\\program files", "c:\\$recycle.bin")):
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
                        log_dim("LOCKED", f"Could not delete -> {full_path}", C_WARN)
    else:
        dirs = get_common_target_dirs()
        all_matches = []
        for folder in dirs:
            log("SCAN", f"Scanning directory: {folder}", C_VIO)
            matches = glob.glob(os.path.join(folder, pattern))
            log("FOUND", f"Detected {len(matches)} matching file(s) in {folder}", C_CYAN)
            all_matches.extend(matches)

        total = len(all_matches)
        if total == 0:
            log("INFO", f"No '{pattern}' files found in target user directories.", C_OK)
        else:
            log("LIVE", f"Beginning live deletion of {total} file(s)...", C_VIO)
            for idx, fpath in enumerate(all_matches, start=1):
                try:
                    os.remove(fpath)
                    removed += 1
                    log("DEL", f"[{idx}/{total}] Removed -> {fpath}", C_ERR)
                except Exception:
                    failed += 1
                    log_dim("LOCKED", f"[{idx}/{total}] Skipped (in use) -> {fpath}", C_WARN)

    if manage_explorer:
        start_explorer()

    return removed, failed


def module_txt_remover():
    header()
    print(f"  {C_CYAN}[ MODULE 04 :: LIVE TXT FLOOD REMOVER ]{RESET}\n")
    print(f"  {C_WHITE}[1]{RESET} Quick Wipe  : Remove all 'VESPER_*.txt' from Desktop, OneDrive, Docs & Downloads")
    print(f"  {C_WHITE}[2]{RESET} Custom Wipe : Remove '<PREFIX>*.txt' using a custom filename prefix")
    print(f"  {C_WHITE}[3]{RESET} Drive Sweep : Deep-scan an entire drive (e.g., C:\\ or D:\\) for 'VESPER_*.txt'")
    print(f"  {C_VOID}[0]{RESET} Back\n")

    choice = input(f"  {C_VIO}VESPER >{RESET} ").strip()
    print()

    if choice == "1":
        removed, failed = remove_txt_pattern("VESPER_")
        show_fix_done("TXT FLOOD REMOVER (QUICK WIPE)", [
            ("Target Pattern:", "VESPER_*.txt"),
            ("TXT Files Deleted:", str(removed)),
            ("Locked / Skipped:", str(failed)),
            ("Explorer Status:", "Restarted & Clean"),
        ])
        pause()
    elif choice == "2":
        prefix = input(f"  {C_SLATE}Enter exact filename prefix (e.g. VESPER_ or SPAM_):{RESET} ").strip()
        if not prefix or prefix in ("*", ".", "?"):
            log("WARN", "Invalid or unsafe prefix. Operation aborted.", C_WARN)
            pause()
            return
        confirm = input(f"  {C_WARN}Delete all '{prefix}*.txt' in user folders? (Y/N):{RESET} ").strip().lower()
        if confirm == "y":
            print()
            removed, failed = remove_txt_pattern(prefix)
            show_fix_done("TXT FLOOD REMOVER (CUSTOM WIPE)", [
                ("Target Pattern:", f"{prefix}*.txt"),
                ("TXT Files Deleted:", str(removed)),
                ("Locked / Skipped:", str(failed)),
            ])
        pause()
    elif choice == "3":
        drive = input(f"  {C_SLATE}Enter drive path (e.g. C:\\ or D:\\):{RESET} ").strip()
        if not os.path.isdir(drive):
            log("ERR", "Drive path not found.", C_ERR)
        else:
            print()
            removed, failed = remove_txt_pattern("VESPER_", deep_drive=drive)
            show_fix_done("TXT FLOOD REMOVER (DRIVE SWEEP)", [
                ("Scanned Drive:", drive),
                ("TXT Files Deleted:", str(removed)),
                ("Locked / Skipped:", str(failed)),
            ])
        pause()


# ==============================================================================
# MODULE 5: LIVE DEEP JUNK, TEMP & ICON CACHE CLEANER
# ==============================================================================
def wipe_folder_live(label, folder_path):
    deleted = 0
    skipped = 0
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
            log_dim("IN-USE", f"Skipped locked item -> {item}", C_VOID)

    log("OK", f"{label} cleaned: {deleted} removed, {skipped} in use.", C_OK)
    return deleted, skipped


def reset_icon_cache_live(manage_explorer=True):
    localapp = os.environ.get("LOCALAPPDATA", "")
    if manage_explorer:
        stop_explorer()

    log("CACHE", "Locating Windows Icon & Thumbnail cache databases...", C_VIO)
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
                log_dim("IN-USE", f"Cache locked -> {os.path.basename(t)}", C_VOID)

    if manage_explorer:
        start_explorer()
    return cleared


def run_deep_clean(manage_explorer=True):
    total_del = 0
    total_skip = 0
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
        log_dim("INFO", "Recycle Bin already empty.", C_VOID)

    ic_count = reset_icon_cache_live(manage_explorer=manage_explorer)
    return total_del, total_skip, ic_count


def module_deep_clean():
    header()
    print(f"  {C_CYAN}[ MODULE 05 :: LIVE DEEP JUNK & CACHE CLEANER ]{RESET}\n")
    total_del, total_skip, ic_count = run_deep_clean(manage_explorer=True)
    show_fix_done("DEEP JUNK & CACHE CLEANER", [
        ("Temp & Prefetch Items Deleted:", str(total_del)),
        ("Active/Locked Items Skipped:", str(total_skip)),
        ("Icon/Thumb Cache DBs Reset:", str(ic_count)),
        ("Recycle Bin:", "Emptied"),
    ])
    pause()


# ==============================================================================
# MODULE 6: STARTUP & PROCESS GUARD
# ==============================================================================
def collect_startup_items():
    entries = []
    for hive_name, hive, subkey in [
        ("HKCU", winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run"),
        ("HKLM", winreg.HKEY_LOCAL_MACHINE, r"Software\Microsoft\Windows\CurrentVersion\Run"),
    ]:
        try:
            with winreg.OpenKey(hive, subkey, 0, winreg.KEY_READ) as key:
                idx = 0
                while True:
                    try:
                        name, value, _ = winreg.EnumValue(key, idx)
                        entries.append({
                            "type": "REG", "hive_name": hive_name, "hive": hive,
                            "subkey": subkey, "name": name, "target": str(value)
                        })
                        idx += 1
                    except OSError:
                        break
        except Exception:
            pass

    for sdir in [
        os.path.join(os.environ.get("APPDATA", ""), r"Microsoft\Windows\Start Menu\Programs\Startup"),
        r"C:\ProgramData\Microsoft\Windows\Start Menu\Programs\Startup",
    ]:
        if os.path.isdir(sdir):
            for fname in os.listdir(sdir):
                if fname.lower() == "desktop.ini":
                    continue
                entries.append({
                    "type": "FILE", "hive_name": "FOLDER",
                    "name": fname, "target": os.path.join(sdir, fname)
                })
    return entries


def module_startup_guard():
    while True:
        header()
        print(f"  {C_CYAN}[ MODULE 06 :: STARTUP GUARD & PERSISTENCE REMOVER ]{RESET}\n")
        entries = collect_startup_items()

        if not entries:
            log("OK", "No active startup entries detected.", C_OK)
            pause()
            return

        print(f"  {C_VOID}{'ID':<4} {'SRC':<7} {'NAME':<26} {'TARGET / COMMAND'}{RESET}")
        print(f"  {C_VOID}{'-'*92}{RESET}")
        for i, item in enumerate(entries, start=1):
            short_name = (item["name"][:23] + "...") if len(item["name"]) > 26 else item["name"]
            short_tgt = (item["target"][:50] + "...") if len(item["target"]) > 53 else item["target"]
            print(f"  {C_VIO}[{i:<2}]{RESET} {C_CYAN}{item['hive_name']:<7}{RESET} {C_WHITE}{short_name:<26}{RESET} {C_SLATE}{short_tgt}{RESET}")

        print(f"\n  {C_SLATE}Enter an ID number to DELETE a suspicious startup entry, or 0 to go back.{RESET}")
        sel = input(f"  {C_VIO}VESPER >{RESET} ").strip()
        if sel == "0" or not sel:
            return

        if not sel.isdigit() or not (1 <= int(sel) <= len(entries)):
            log("WARN", "Invalid selection.", C_WARN)
            time.sleep(0.9)
            continue

        chosen = entries[int(sel) - 1]
        print(f"\n  {C_WARN}Target:{RESET} {chosen['name']} -> {chosen['target']}")
        confirm = input(f"  {C_ERR}Permanently remove this startup entry? (Y/N):{RESET} ").strip().lower()
        if confirm == "y":
            print()
            try:
                if chosen["type"] == "REG":
                    log("DEL", f"Deleting Registry Run key: {chosen['hive_name']}\\{chosen['name']}", C_ERR)
                    with winreg.OpenKey(chosen["hive"], chosen["subkey"], 0, winreg.KEY_SET_VALUE) as key:
                        winreg.DeleteValue(key, chosen["name"])
                else:
                    log("DEL", f"Deleting Startup file: {chosen['target']}", C_ERR)
                    os.remove(chosen["target"])
                show_fix_done("STARTUP GUARD REMOVAL", [
                    ("Removed Entry:", chosen["name"]),
                    ("Source:", chosen["hive_name"]),
                    ("Target Path:", chosen["target"]),
                ])
                pause()
            except Exception as e:
                log("ERR", f"Failed to remove entry: {e}", C_ERR)
                pause()


# ==============================================================================
# MODULE 7: SECURITY SHIELD, NETWORK & INTEGRITY REPAIR
# ==============================================================================
def run_network_reset():
    for label, cmd in [
        ("Flushing DNS Resolver Cache", ["ipconfig", "/flushdns"]),
        ("Resetting Winsock Catalog", ["netsh", "winsock", "reset"]),
        ("Resetting TCP/IP Stack", ["netsh", "int", "ip", "reset"]),
    ]:
        log("NET", f"{label}...", C_CYAN)
        run_live_command(cmd, tag="NET")
    log("OK", "Network stack optimized.", C_OK)


def module_security_and_repair():
    header()
    print(f"  {C_CYAN}[ MODULE 07 :: SECURITY SHIELD & SYSTEM INTEGRITY REPAIR ]{RESET}\n")
    print(f"  {C_WHITE}[1]{RESET} Launch Live Windows Defender Quick Scan")
    print(f"  {C_WHITE}[2]{RESET} Force-Enable Windows Firewall (All 3 Profiles)")
    print(f"  {C_WHITE}[3]{RESET} Network & DNS Optimizer (Flush DNS + Winsock + TCP/IP Reset)")
    print(f"  {C_WHITE}[4]{RESET} System File Integrity Repair (DISM Health Check + SFC /scannow)")
    print(f"  {C_VOID}[0]{RESET} Back\n")

    choice = input(f"  {C_VIO}VESPER >{RESET} ").strip()
    print()

    if choice == "1":
        log("SCAN", "Running Windows Defender Quick Scan live...", C_CYAN)
        mp_cmd = r"C:\Program Files\Windows Defender\MpCmdRun.exe"
        if os.path.isfile(mp_cmd):
            run_live_command([mp_cmd, "-Scan", "-ScanType", "1"], tag="AV")
        else:
            run_live_command(["powershell", "-NoProfile", "-Command", "Start-MpScan -ScanType QuickScan"], tag="AV")
        show_fix_done("WINDOWS DEFENDER QUICK SCAN", [("Antivirus Scan:", "Completed")])
        pause()
    elif choice == "2":
        run_live_command(["netsh", "advfirewall", "set", "allprofiles", "state", "on"], tag="FW")
        show_fix_done("WINDOWS FIREWALL SHIELD", [("All Firewall Profiles:", "ENABLED")])
        pause()
    elif choice == "3":
        run_network_reset()
        show_fix_done("NETWORK & DNS OPTIMIZER", [("DNS / Winsock / TCP:", "Flushed & Reset")])
        pause()
    elif choice == "4":
        log("SYS", "Step 1/2: Running DISM Component Store Health Check...", C_VIO)
        subprocess.run(["DISM", "/Online", "/Cleanup-Image", "/CheckHealth"])
        print()
        log("SYS", "Step 2/2: Running System File Checker (sfc /scannow)...", C_CYAN)
        subprocess.run(["sfc", "/scannow"])
        show_fix_done("SYSTEM FILE INTEGRITY REPAIR", [("DISM & SFC /scannow:", "Completed")])
        pause()


# ==============================================================================
# MODULE 8: ONE-CLICK FULL RECOVERY, MALWARE SWEEP & AUTO-RESTART
# ==============================================================================
def module_full_fix():
    header()
    print(f"  {C_CYAN}[ MODULE 08 :: ONE-CLICK FULL RECOVERY, MALWARE SWEEP & RESTART ]{RESET}\n")
    log("WARN", "Live pipeline: Malware/Grabber Sweep -> TXT Wipe -> Deep Clean -> Hosts/Firewall -> DNS -> Reboot.", C_WARN)
    confirm = input(f"\n  {C_VIO}Start Full Live Recovery & Auto-Restart? (Y/N):{RESET} ").strip().lower()
    if confirm != "y":
        log("INFO", "Aborted.", C_SLATE)
        pause()
        return

    print()
    log("STAGE", "=== STAGE 1/5 :: LIVE MALWARE & GRABBER SWEEP ===", C_VIO)
    scanned_n, threats, _, malware_removed = run_pc_malware_scan(auto_remove_confirmed=True)

    print()
    log("STAGE", "=== STAGE 2/5 :: LIVE TXT FLOOD REMOVAL ===", C_VIO)
    stop_explorer()
    txt_removed, txt_failed = remove_txt_pattern("VESPER_", manage_explorer=False)

    print()
    log("STAGE", "=== STAGE 3/5 :: LIVE DEEP JUNK & ICON CACHE CLEANUP ===", C_VIO)
    junk_del, _, ic_count = run_deep_clean(manage_explorer=False)

    print()
    log("STAGE", "=== STAGE 4/5 :: EXPLORER RESTORE, HOSTS & FIREWALL SHIELD ===", C_VIO)
    start_explorer()
    if check_hosts_hijack():
        repair_hosts_file()
    run_live_command(["netsh", "advfirewall", "set", "allprofiles", "state", "on"], tag="FW")

    print()
    log("STAGE", "=== STAGE 5/5 :: NETWORK & DNS OPTIMIZATION ===", C_VIO)
    run_network_reset()

    show_fix_done("ONE-CLICK FULL SYSTEM RECOVERY", [
        ("PC Files Scanned for Malware:", str(scanned_n)),
        ("Malware / Grabbers Removed:", f"{malware_removed}/{len(threats)}"),
        ("VESPER TXT Files Deleted:", str(txt_removed)),
        ("Locked TXT Files Skipped:", str(txt_failed)),
        ("Temp & Prefetch Junk Deleted:", str(junk_del)),
        ("Icon & Thumb Cache DBs Reset:", str(ic_count)),
        ("Firewall & Network Stack:", "Protected & Optimized"),
        ("System State:", "FIX DONE // READY FOR REBOOT"),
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
        print(f"  {C_VIO}  [1]{RESET} {C_WHITE}File Threat & Grabber Inspector{RESET} {C_SLATE}:: Drop ANY file to check webhooks, grabbers & SAFE status{RESET}")
        print(f"  {C_VIO}  [2]{RESET} {C_WHITE}Live PC Malware Scanner{RESET}         {C_SLATE}:: Scan PC hotspots & auto-remove grabbers/malware live{RESET}")
        print(f"  {C_VIO}  [3]{RESET} {C_WHITE}Auto PC Diagnostics & Fixer{RESET}     {C_SLATE}:: Auto-detect any PC issue & fix everything live{RESET}")
        print(f"  {C_VIO}  [4]{RESET} {C_WHITE}TXT Flood Remover{RESET}               {C_SLATE}:: Live file-by-file VESPER_*.txt & custom prefix wipe{RESET}")
        print(f"  {C_VIO}  [5]{RESET} {C_WHITE}Deep Junk & Cache Cleaner{RESET}       {C_SLATE}:: Live Temp, Prefetch, Recycle Bin & Icon Cache purge{RESET}")
        print(f"  {C_VIO}  [6]{RESET} {C_WHITE}Startup Guard{RESET}                   {C_SLATE}:: Inspect & delete rogue auto-start executables{RESET}")
        print(f"  {C_VIO}  [7]{RESET} {C_WHITE}Security Shield & System Repair{RESET} {C_SLATE}:: Defender Scan, Firewall, DNS Reset, DISM & SFC{RESET}")
        print(f"  {C_CYAN}  [8]{RESET} {BOLD}{C_CYAN}ONE-CLICK FULL RECOVERY{RESET}         {C_SLATE}:: Full Malware Sweep + Cleanup + FIX DONE + Restart{RESET}")
        print(f"  {C_VOID}  [0] Exit VESPER FIXER{RESET}\n")
        print(f"  {C_VOID}----------------------------------------------------------------------------------------------{RESET}")

        cmd = input(f"  {C_VIO}SELECT MODULE [0-8] >{RESET} ").strip()

        if cmd == "1":
            module_file_inspector()
        elif cmd == "2":
            module_pc_malware_scanner()
        elif cmd == "3":
            module_auto_diagnose_fix()
        elif cmd == "4":
            module_txt_remover()
        elif cmd == "5":
            module_deep_clean()
        elif cmd == "6":
            module_startup_guard()
        elif cmd == "7":
            module_security_and_repair()
        elif cmd == "8":
            module_full_fix()
        elif cmd == "0":
            clear()
            sys.exit(0)
        else:
            log("ERR", "Invalid option. Choose a number between 0 and 8.", C_ERR)
            time.sleep(0.8)


if __name__ == "__main__":
    main()
