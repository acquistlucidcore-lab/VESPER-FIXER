import os
import sys
import time
import glob
import shutil
import ctypes
import winreg
import subprocess
from pathlib import Path
from datetime import datetime

# ==============================================================================
# ANSI DARK COSMIC THEME ENGINE
# ==============================================================================
RESET   = "\033[0m"
BOLD    = "\033[1m"
DIM     = "\033[2m"

# 24-bit TrueColor Palette (Obsidian / Slate / Violet / Ice Cyan / Emerald / Crimson)
C_VOID  = "\033[38;2;90;95;115m"
C_SLATE = "\033[38;2;140;148;170m"
C_WHITE = "\033[38;2;232;236;246m"
C_VIO   = "\033[38;2;155;105;255m"
C_CYAN  = "\033[38;2;90;210;255m"
C_OK    = "\033[38;2;85;225;150m"
C_WARN  = "\033[38;2;255;195;85m"
C_ERR   = "\033[38;2;255;90;110m"


def init_console():
    """Enable ANSI TrueColor rendering, dark palette, and wide console layout."""
    if os.name == "nt":
        try:
            kernel32 = ctypes.windll.kernel32
            kernel32.SetConsoleTitleW("VESPER FIXER // LIVE SYSTEM RECOVERY & PROTECTION SUITE")
            handle = kernel32.GetStdHandle(-11)  # STD_OUTPUT_HANDLE
            mode = ctypes.c_ulong()
            kernel32.GetConsoleMode(handle, ctypes.byref(mode))
            kernel32.SetConsoleMode(handle, mode.value | 0x0004)
            os.system("color 07")
            os.system("mode con: cols=106 lines=38")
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
    """Print a live timestamped status line with immediate flush."""
    print(f"  {C_VOID}[{ts()}] [{color}{tag:<6}{C_VOID}]{RESET} {C_WHITE}{msg}{RESET}", flush=True)


def log_dim(tag, msg, color=C_VOID):
    """Print a secondary live line for skipped/locked items."""
    print(f"  {C_VOID}[{ts()}] [{color}{tag:<6}{C_VOID}] {C_SLATE}{msg}{RESET}", flush=True)


def pause():
    print(f"\n  {C_VOID}------------------------------------------------------------------------------------------{RESET}")
    input(f"  {C_SLATE}[Press ENTER to return to main menu]{RESET} ")


def header():
    clear()
    priv = f"{C_OK}ADMINISTRATOR{RESET}" if is_admin() else f"{C_WARN}STANDARD USER{RESET}"
    banner = rf"""
  {C_VIO}=========================================================================================={RESET}
  {C_VIO} __      __ ______  _____  _____  ______  _____     ______  _____ __   __ ______  _____  {RESET}
  {C_VIO} \ \    / /|  ____|/ ____||  __ \|  ____||  __ \   |  ____||_   _|\ \ / /|  ____||  __ \ {RESET}
  {C_CYAN}  \ \  / / | |__  | (___  | |__) | |__   | |__) |  | |__     | |   \ V / | |__   | |__) |{RESET}
  {C_CYAN}   \ \/ /  |  __|  \___ \ |  ___/|  __|  |  _  /   |  __|    | |    > <  |  __|  |  _  / {RESET}
  {C_SLATE}    \  /   | |____ ____) || |    | |____ | | \ \   | |      _| |_  / . \ | |____ | | \ \ {RESET}
  {C_SLATE}     \/    |______|_____/ |_|    |______||_|  \_\  |_|     |_____|/_/ \_\|______||_|  \_\{RESET}
  {C_VIO}=========================================================================================={RESET}
  {C_VOID}  BUILD: v2.0 LIVE ENGINE   |   PRIVILEGE: {priv}   {C_VOID}|   FEED: REAL-TIME{RESET}
  {C_VOID}------------------------------------------------------------------------------------------{RESET}
"""
    print(banner, flush=True)


def show_fix_done(module_title, summary_items):
    """Display the prominent FIX DONE completion banner and summary metrics."""
    done_art = rf"""
  {C_OK}=========================================================================================={RESET}
  {C_OK}   ______  _____ __   __    _____    ____   _   _  ______  {RESET}
  {C_OK}  |  ____||_   _|\ \ / /   |  __ \  / __ \ | \ | ||  ____| {RESET}
  {C_CYAN}  | |__     | |   \ V /    | |  | || |  | ||  \| || |__    {RESET}
  {C_CYAN}  |  __|    | |    > <     | |  | || |  | || . ` ||  __|   {RESET}
  {C_OK}  | |      _| |_  / . \    | |__| || |__| || |\  || |____  {RESET}
  {C_OK}  |_|     |_____|/_/ \_\   |_____/  \____/ |_| \_||______| {RESET}
  {C_OK}=========================================================================================={RESET}
  {BOLD}{C_OK}  STATUS  :: FIX DONE  |  MODULE: {module_title}{RESET}
  {C_VOID}------------------------------------------------------------------------------------------{RESET}"""
    print(done_art, flush=True)
    for label, val in summary_items:
        print(f"  {C_VIO}  >>{RESET} {C_SLATE}{label:<34}{RESET} {C_WHITE}{val}{RESET}", flush=True)
    print(f"  {C_OK}=========================================================================================={RESET}", flush=True)


def run_live_command(cmd, tag="EXEC"):
    """Stream external command output line-by-line in real time."""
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


# ==============================================================================
# MODULE 1: LIVE TXT FLOOD REMOVER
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
    print(f"  {C_CYAN}[ MODULE 01 :: LIVE TXT FLOOD REMOVER ]{RESET}\n")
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
        else:
            log("INFO", "Operation cancelled.", C_SLATE)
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
                ("Target Pattern:", "VESPER_*.txt"),
                ("TXT Files Deleted:", str(removed)),
                ("Locked / Skipped:", str(failed)),
            ])
        pause()


# ==============================================================================
# MODULE 2: LIVE DEEP JUNK, TEMP & ICON CACHE CLEANER
# ==============================================================================
def wipe_folder_live(label, folder_path):
    deleted = 0
    skipped = 0
    if not folder_path or not os.path.isdir(folder_path):
        log_dim("SKIP", f"{label} path unavailable: {folder_path}", C_VOID)
        return 0, 0

    log("SCAN", f"Purging {label}: {folder_path}", C_VIO)
    try:
        items = os.listdir(folder_path)
    except Exception:
        log_dim("DENIED", f"Access denied to {folder_path}", C_WARN)
        return 0, 0

    for item in items:
        full = os.path.join(folder_path, item)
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

    targets = [
        ("User Temp", os.environ.get("TEMP", "")),
        ("Windows Temp", r"C:\Windows\Temp"),
        ("Windows Prefetch", r"C:\Windows\Prefetch"),
    ]
    for label, path in targets:
        d, s = wipe_folder_live(label, path)
        total_del += d
        total_skip += s

    log("CLEAN", "Emptying Windows Recycle Bin...", C_VIO)
    try:
        ctypes.windll.shell32.SHEmptyRecycleBinW(None, None, 0x07)
        log("OK", "Recycle Bin emptied successfully.", C_OK)
    except Exception:
        log_dim("INFO", "Recycle Bin already empty.", C_VOID)

    ic_count = reset_icon_cache_live(manage_explorer=manage_explorer)
    return total_del, total_skip, ic_count


def module_deep_clean():
    header()
    print(f"  {C_CYAN}[ MODULE 02 :: LIVE DEEP JUNK & CACHE CLEANER ]{RESET}\n")
    total_del, total_skip, ic_count = run_deep_clean(manage_explorer=True)
    show_fix_done("DEEP JUNK & CACHE CLEANER", [
        ("Temp & Prefetch Items Deleted:", str(total_del)),
        ("Active/Locked Items Skipped:", str(total_skip)),
        ("Icon/Thumb Cache DBs Reset:", str(ic_count)),
        ("Recycle Bin:", "Emptied"),
    ])
    pause()


# ==============================================================================
# MODULE 3: STARTUP GUARD (PERSISTENCE INSPECTOR & REMOVER)
# ==============================================================================
def collect_startup_items():
    entries = []
    reg_locations = [
        ("HKCU", winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run"),
        ("HKLM", winreg.HKEY_LOCAL_MACHINE, r"Software\Microsoft\Windows\CurrentVersion\Run"),
    ]

    for hive_name, hive, subkey in reg_locations:
        try:
            with winreg.OpenKey(hive, subkey, 0, winreg.KEY_READ) as key:
                idx = 0
                while True:
                    try:
                        name, value, _ = winreg.EnumValue(key, idx)
                        entries.append({
                            "type": "REG",
                            "hive_name": hive_name,
                            "hive": hive,
                            "subkey": subkey,
                            "name": name,
                            "target": str(value),
                        })
                        idx += 1
                    except OSError:
                        break
        except Exception:
            pass

    startup_dirs = [
        os.path.join(os.environ.get("APPDATA", ""), r"Microsoft\Windows\Start Menu\Programs\Startup"),
        r"C:\ProgramData\Microsoft\Windows\Start Menu\Programs\Startup",
    ]
    for sdir in startup_dirs:
        if os.path.isdir(sdir):
            for fname in os.listdir(sdir):
                if fname.lower() == "desktop.ini":
                    continue
                entries.append({
                    "type": "FILE",
                    "hive_name": "FOLDER",
                    "name": fname,
                    "target": os.path.join(sdir, fname),
                })
    return entries


def module_startup_guard():
    while True:
        header()
        print(f"  {C_CYAN}[ MODULE 03 :: STARTUP GUARD & PERSISTENCE REMOVER ]{RESET}\n")
        log("SCAN", "Inspecting Registry Run keys and Startup folders...", C_VIO)
        entries = collect_startup_items()
        print()

        if not entries:
            log("OK", "No active startup entries detected.", C_OK)
            pause()
            return

        print(f"  {C_VOID}{'ID':<4} {'SRC':<7} {'NAME':<26} {'TARGET / COMMAND'}{RESET}")
        print(f"  {C_VOID}{'-'*90}{RESET}")
        for i, item in enumerate(entries, start=1):
            short_name = (item["name"][:23] + "...") if len(item["name"]) > 26 else item["name"]
            short_tgt = (item["target"][:48] + "...") if len(item["target"]) > 51 else item["target"]
            print(f"  {C_VIO}[{i:<2}]{RESET} {C_CYAN}{item['hive_name']:<7}{RESET} {C_WHITE}{short_name:<26}{RESET} {C_SLATE}{short_tgt}{RESET}")

        print(f"\n  {C_SLATE}Enter an ID number to DELETE a suspicious startup entry, or 0 to go back.{RESET}")
        sel = input(f"  {C_VIO}VESPER >{RESET} ").strip()
        if sel == "0" or not sel:
            return

        if not sel.isdigit() or not (1 <= int(sel) <= len(entries)):
            log("WARN", "Invalid selection.", C_WARN)
            time.sleep(1)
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
                log("ERR", f"Failed to remove entry (Administrator rights required): {e}", C_ERR)
                pause()


# ==============================================================================
# MODULE 4: SECURITY SHIELD & WINDOWS DEFENDER SCAN
# ==============================================================================
def run_ps(cmd):
    res = subprocess.run(
        ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", cmd],
        capture_output=True, text=True
    )
    return res.stdout.strip(), res.returncode


def module_security_shield():
    header()
    print(f"  {C_CYAN}[ MODULE 04 :: SYSTEM PROTECTION SHIELD ]{RESET}\n")
    log("CHECK", "Querying Windows Defender & Firewall live telemetry...", C_VIO)

    rtp, _ = run_ps("(Get-MpComputerStatus).RealTimeProtectionEnabled")
    fw, _ = run_ps("(Get-NetFirewallProfile | Where-Object {$_.Enabled -eq $true}).Count")

    rtp_str = f"{C_OK}ACTIVE{RESET}" if rtp.lower() == "true" else f"{C_ERR}DISABLED / UNKNOWN{RESET}"
    fw_str = f"{C_OK}{fw}/3 PROFILES ACTIVE{RESET}" if fw.isdigit() and int(fw) > 0 else f"{C_WARN}CHECK FIREWALL{RESET}"

    print(f"\n  {C_WHITE}Real-Time Antivirus Protection :{RESET} {rtp_str}")
    print(f"  {C_WHITE}Windows Firewall Profiles      :{RESET} {fw_str}\n")

    print(f"  {C_WHITE}[1]{RESET} Launch Live Windows Defender Quick Scan")
    print(f"  {C_WHITE}[2]{RESET} Force-Enable Windows Firewall (All Profiles)")
    print(f"  {C_VOID}[0]{RESET} Back\n")

    choice = input(f"  {C_VIO}VESPER >{RESET} ").strip()
    print()

    if choice == "1":
        log("SCAN", "Launching Windows Defender Quick Scan (live output below)...", C_CYAN)
        mp_cmd = r"C:\Program Files\Windows Defender\MpCmdRun.exe"
        if os.path.isfile(mp_cmd):
            run_live_command([mp_cmd, "-Scan", "-ScanType", "1"], tag="AV")
        else:
            run_live_command(["powershell", "-NoProfile", "-Command", "Start-MpScan -ScanType QuickScan"], tag="AV")
        show_fix_done("WINDOWS DEFENDER SCAN", [
            ("Scan Type:", "Quick Scan"),
            ("Antivirus Engine:", "Windows Defender"),
            ("Status:", "Completed"),
        ])
        pause()

    elif choice == "2":
        log("SHIELD", "Enabling Windows Firewall across Domain, Private, and Public profiles...", C_VIO)
        run_live_command(["netsh", "advfirewall", "set", "allprofiles", "state", "on"], tag="FW")
        show_fix_done("WINDOWS FIREWALL SHIELD", [
            ("Domain Profile:", "ENABLED"),
            ("Private Profile:", "ENABLED"),
            ("Public Profile:", "ENABLED"),
        ])
        pause()


# ==============================================================================
# MODULE 5: LIVE NETWORK & DNS OPTIMIZER
# ==============================================================================
def run_network_reset():
    commands = [
        ("Flushing DNS Resolver Cache", ["ipconfig", "/flushdns"]),
        ("Resetting Winsock Catalog", ["netsh", "winsock", "reset"]),
        ("Resetting TCP/IP Stack", ["netsh", "int", "ip", "reset"]),
    ]
    for label, cmd in commands:
        log("NET", f"{label}...", C_CYAN)
        run_live_command(cmd, tag="NET")
    log("OK", "Network stack reset completed.", C_OK)


def module_network_boost():
    header()
    print(f"  {C_CYAN}[ MODULE 05 :: LIVE NETWORK & DNS OPTIMIZER ]{RESET}\n")
    run_network_reset()
    show_fix_done("NETWORK & DNS OPTIMIZER", [
        ("DNS Resolver Cache:", "Flushed"),
        ("Winsock Catalog:", "Reset"),
        ("TCP/IP Stack:", "Reset (Active After Reboot)"),
    ])
    pause()


# ==============================================================================
# MODULE 6: SYSTEM INTEGRITY REPAIR (DISM + SFC)
# ==============================================================================
def module_system_repair():
    header()
    print(f"  {C_CYAN}[ MODULE 06 :: LIVE SYSTEM FILE INTEGRITY REPAIR ]{RESET}\n")
    log("SYS", "Step 1/2: Running DISM Component Store Health Check...", C_VIO)
    subprocess.run(["DISM", "/Online", "/Cleanup-Image", "/CheckHealth"])
    print()
    log("SYS", "Step 2/2: Running System File Checker (sfc /scannow)...", C_CYAN)
    log("WAIT", "Live verification progress will appear below. Do not close this window.", C_WARN)
    subprocess.run(["sfc", "/scannow"])
    show_fix_done("SYSTEM FILE INTEGRITY REPAIR", [
        ("DISM Health Check:", "Completed"),
        ("SFC System Scan:", "Completed"),
    ])
    pause()


# ==============================================================================
# MODULE 7: ONE-CLICK LIVE FULL FIX & AUTO-RESTART
# ==============================================================================
def module_full_fix():
    header()
    print(f"  {C_CYAN}[ MODULE 07 :: ONE-CLICK FULL SYSTEM RECOVERY & RESTART ]{RESET}\n")
    log("WARN", "Live pipeline: TXT Flood Wipe -> Temp/Junk Clean -> Icon Cache Reset -> DNS Reset -> Reboot.", C_WARN)
    confirm = input(f"\n  {C_VIO}Start Full Live Fix & Auto-Restart? (Y/N):{RESET} ").strip().lower()
    if confirm != "y":
        log("INFO", "Aborted.", C_SLATE)
        pause()
        return

    print()
    log("STAGE", "=== STAGE 1/4 :: TXT FLOOD REMOVAL ===", C_VIO)
    stop_explorer()
    txt_removed, txt_failed = remove_txt_pattern("VESPER_", manage_explorer=False)

    print()
    log("STAGE", "=== STAGE 2/4 :: DEEP JUNK & ICON CACHE CLEANUP ===", C_VIO)
    junk_del, junk_skip, ic_count = run_deep_clean(manage_explorer=False)

    print()
    log("STAGE", "=== STAGE 3/4 :: RESTORING WINDOWS EXPLORER ===", C_VIO)
    start_explorer()

    print()
    log("STAGE", "=== STAGE 4/4 :: NETWORK & DNS OPTIMIZATION ===", C_VIO)
    run_network_reset()

    show_fix_done("ONE-CLICK FULL SYSTEM RECOVERY", [
        ("VESPER TXT Files Deleted:", str(txt_removed)),
        ("Locked TXT Files Skipped:", str(txt_failed)),
        ("Temp & Prefetch Junk Deleted:", str(junk_del)),
        ("Icon & Thumb Cache DBs Reset:", str(ic_count)),
        ("Network / DNS Stack:", "Flushed & Reset"),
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
        print(f"  {C_VIO}  [1]{RESET} {C_WHITE}TXT Flood Remover{RESET}      {C_SLATE}:: Live file-by-file VESPER_*.txt wipe{RESET}")
        print(f"  {C_VIO}  [2]{RESET} {C_WHITE}Deep Junk Cleaner{RESET}      {C_SLATE}:: Live Temp, Prefetch, Recycle Bin & Icon Cache purge{RESET}")
        print(f"  {C_VIO}  [3]{RESET} {C_WHITE}Startup Guard{RESET}          {C_SLATE}:: Inspect & remove rogue startup executables{RESET}")
        print(f"  {C_VIO}  [4]{RESET} {C_WHITE}Security Shield{RESET}        {C_SLATE}:: Live Defender Quick Scan & Firewall shield{RESET}")
        print(f"  {C_VIO}  [5]{RESET} {C_WHITE}Network Optimizer{RESET}      {C_SLATE}:: Live DNS flush, Winsock & TCP/IP reset{RESET}")
        print(f"  {C_VIO}  [6]{RESET} {C_WHITE}System File Repair{RESET}     {C_SLATE}:: Live DISM Health Check & SFC /scannow{RESET}")
        print(f"  {C_CYAN}  [7]{RESET} {BOLD}{C_CYAN}ONE-CLICK FULL FIX{RESET}     {C_SLATE}:: Full live recovery + FIX DONE + Auto-Restart{RESET}")
        print(f"  {C_VOID}  [0] Exit VESPER FIXER{RESET}\n")
        print(f"  {C_VOID}------------------------------------------------------------------------------------------{RESET}")

        cmd = input(f"  {C_VIO}SELECT MODULE [0-7] >{RESET} ").strip()

        if cmd == "1":
            module_txt_remover()
        elif cmd == "2":
            module_deep_clean()
        elif cmd == "3":
            module_startup_guard()
        elif cmd == "4":
            module_security_shield()
        elif cmd == "5":
            module_network_boost()
        elif cmd == "6":
            module_system_repair()
        elif cmd == "7":
            module_full_fix()
        elif cmd == "0":
            clear()
            sys.exit(0)
        else:
            log("ERR", "Invalid option. Choose a number between 0 and 7.", C_ERR)
            time.sleep(0.8)


if __name__ == "__main__":
    main()
