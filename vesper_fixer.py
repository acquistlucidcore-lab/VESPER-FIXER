import os
import sys
import time
import glob
import shutil
import ctypes
import winreg
import subprocess
from pathlib import Path

# ==============================================================================
# ANSI DARK COSMIC THEME ENGINE
# ==============================================================================
RESET   = "\033[0m"
BOLD    = "\033[1m"
DIM     = "\033[2m"

# 24-bit TrueColor Palette (Obsidian / Slate / Violet / Ice Cyan / Crimson)
C_VOID  = "\033[38;2;90;95;115m"
C_SLATE = "\033[38;2;140;148;170m"
C_WHITE = "\033[38;2;230;235;245m"
C_VIO   = "\033[38;2;155;105;255m"
C_CYAN  = "\033[38;2;90;210;255m"
C_OK    = "\033[38;2;85;225;150m"
C_WARN  = "\033[38;2;255;195;85m"
C_ERR   = "\033[38;2;255;90;110m"


def init_console():
    """Enable ANSI escape colors, dark background, and clean window sizing."""
    if os.name == "nt":
        try:
            kernel32 = ctypes.windll.kernel32
            kernel32.SetConsoleTitleW("VESPER FIXER // SYSTEM RECOVERY & PROTECTION SUITE")
            handle = kernel32.GetStdHandle(-11)  # STD_OUTPUT_HANDLE
            mode = ctypes.c_ulong()
            kernel32.GetConsoleMode(handle, ctypes.byref(mode))
            kernel32.SetConsoleMode(handle, mode.value | 0x0004)
            os.system("color 07")
            os.system("mode con: cols=96 lines=36")
        except Exception:
            pass


def clear():
    os.system("cls" if os.name == "nt" else "clear")


def is_admin():
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


def pause():
    print(f"\n  {C_VOID}------------------------------------------------------------------------------{RESET}")
    input(f"  {C_SLATE}[Press ENTER to return to main menu]{RESET} ")


def log(tag, msg, color=C_SLATE):
    print(f"  {C_VOID}[{color}{tag}{C_VOID}]{RESET} {C_WHITE}{msg}{RESET}")


def header():
    clear()
    priv = f"{C_OK}ADMINISTRATOR{RESET}" if is_admin() else f"{C_WARN}STANDARD USER{RESET}"
    banner = rf"""
  {C_VIO}=================================================================================={RESET}
  {C_VIO} __      __ ______  _____  _____  ______  _____     ______  _____ __   __ ______  _____ {RESET}
  {C_VIO} \ \    / /|  ____|/ ____||  __ \|  ____||  __ \   |  ____||_   _|\ \ / /|  ____||  __ \{RESET}
  {C_CYAN}  \ \  / / | |__  | (___  | |__) | |__   | |__) |  | |__     | |   \ V / | |__   | |__) |{RESET}
  {C_CYAN}   \ \/ /  |  __|  \___ \ |  ___/|  __|  |  _  /   |  __|    | |    > <  |  __|  |  _  / {RESET}
  {C_SLATE}    \  /   | |____ ____) || |    | |____ | | \ \   | |      _| |_  / . \ | |____ | | \ \ {RESET}
  {C_SLATE}     \/    |______|_____/ |_|    |______||_|  \_\  |_|     |_____|/_/ \_\|______||_|  \_\{RESET}
  {C_VIO}=================================================================================={RESET}
  {C_VOID}  BUILD: v1.0 STANDALONE   |   PRIVILEGE: {priv}   {C_VOID}|   MODE: SYSTEM SHIELD{RESET}
  {C_VOID}----------------------------------------------------------------------------------{RESET}
"""
    print(banner)


# ==============================================================================
# MODULE 1: TXT FLOOD REMOVER
# ==============================================================================
def stop_explorer():
    subprocess.run(["taskkill", "/f", "/im", "explorer.exe"],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(0.6)


def start_explorer():
    subprocess.Popen(["explorer.exe"],
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(0.8)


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
    return [d for d in candidates if d and os.path.isdir(d)]


def remove_txt_pattern(prefix="VESPER_", deep_drive=None):
    pattern = f"{prefix}*.txt"
    log("INFO", f"Suspending Windows Explorer to prevent UI freeze...", C_CYAN)
    stop_explorer()

    removed = 0
    failed = 0

    if deep_drive:
        root_path = Path(deep_drive)
        log("SCAN", f"Scanning {root_path} for '{pattern}'...", C_VIO)
        for dirpath, _, filenames in os.walk(root_path):
            # Skip protected Windows system directories
            lower_dir = dirpath.lower()
            if lower_dir.startswith(("c:\\windows", "c:\\program files", "c:\\$recycle.bin")):
                continue
            for fname in filenames:
                if fname.lower().startswith(prefix.lower()) and fname.lower().endswith(".txt"):
                    full_path = os.path.join(dirpath, fname)
                    try:
                        os.remove(full_path)
                        removed += 1
                    except Exception:
                        failed += 1
    else:
        dirs = get_common_target_dirs()
        for folder in dirs:
            log("SCAN", f"Checking: {folder}", C_VIO)
            matches = glob.glob(os.path.join(folder, pattern))
            for fpath in matches:
                try:
                    os.remove(fpath)
                    removed += 1
                except Exception:
                    failed += 1

    log("DONE", f"Removed {removed} matching TXT file(s). Skipped/Locked: {failed}.", C_OK)
    log("INFO", "Restarting Windows Explorer...", C_CYAN)
    start_explorer()
    return removed


def module_txt_remover():
    header()
    print(f"  {C_CYAN}[ MODULE 01 :: TXT FLOOD REMOVER ]{RESET}\n")
    print(f"  {C_WHITE}[1]{RESET} Quick Wipe  : Remove all 'VESPER_*.txt' from Desktop, OneDrive, Docs & Downloads")
    print(f"  {C_WHITE}[2]{RESET} Custom Wipe : Remove '<PREFIX>*.txt' using a custom filename prefix")
    print(f"  {C_WHITE}[3]{RESET} Drive Sweep : Deep-scan a drive (e.g., C:\\ or D:\\) for 'VESPER_*.txt'")
    print(f"  {C_VOID}[0]{RESET} Back\n")

    choice = input(f"  {C_VIO}VESPER >{RESET} ").strip()
    print()

    if choice == "1":
        remove_txt_pattern("VESPER_")
        pause()
    elif choice == "2":
        prefix = input(f"  {C_SLATE}Enter exact filename prefix (e.g. VESPER_ or SPAM_):{RESET} ").strip()
        if not prefix or prefix in ("*", ".", "?"):
            log("WARN", "Invalid or unsafe prefix. Operation aborted.", C_WARN)
        else:
            confirm = input(f"  {C_WARN}Delete all '{prefix}*.txt' in user folders? (Y/N):{RESET} ").strip().lower()
            if confirm == "y":
                remove_txt_pattern(prefix)
            else:
                log("INFO", "Operation cancelled.", C_SLATE)
        pause()
    elif choice == "3":
        drive = input(f"  {C_SLATE}Enter drive path (e.g. C:\\ or D:\\):{RESET} ").strip()
        if not os.path.isdir(drive):
            log("ERR", "Drive path not found.", C_ERR)
        else:
            remove_txt_pattern("VESPER_", deep_drive=drive)
        pause()


# ==============================================================================
# MODULE 2: DEEP JUNK, TEMP & ICON CACHE CLEANER
# ==============================================================================
def wipe_folder_contents(folder_path):
    deleted = 0
    if not folder_path or not os.path.isdir(folder_path):
        return 0
    for item in os.listdir(folder_path):
        full = os.path.join(folder_path, item)
        try:
            if os.path.isfile(full) or os.path.islink(full):
                os.unlink(full)
                deleted += 1
            elif os.path.isdir(full):
                shutil.rmtree(full, ignore_errors=True)
                deleted += 1
        except Exception:
            pass
    return deleted


def reset_icon_cache(manage_explorer=True):
    localapp = os.environ.get("LOCALAPPDATA", "")
    if manage_explorer:
        stop_explorer()

    targets = [
        os.path.join(localapp, "IconCache.db"),
    ]
    explorer_dir = os.path.join(localapp, "Microsoft", "Windows", "Explorer")
    if os.path.isdir(explorer_dir):
        targets.extend(glob.glob(os.path.join(explorer_dir, "iconcache*")))
        targets.extend(glob.glob(os.path.join(explorer_dir, "thumbcache*")))

    cleared = 0
    for t in targets:
        try:
            if os.path.isfile(t):
                os.remove(t)
                cleared += 1
        except Exception:
            pass

    if manage_explorer:
        start_explorer()
    return cleared


def run_deep_clean(manage_explorer=True):
    total = 0
    targets = [
        ("User Temp", os.environ.get("TEMP", "")),
        ("Windows Temp", r"C:\Windows\Temp"),
        ("Windows Prefetch", r"C:\Windows\Prefetch"),
    ]
    for label, path in targets:
        log("CLEAN", f"Purging {label} ({path})...", C_VIO)
        count = wipe_folder_contents(path)
        total += count
        log("OK", f"Cleared {count} item(s) from {label}.", C_OK)

    log("CLEAN", "Emptying Windows Recycle Bin...", C_VIO)
    try:
        # 0x07 = SHERB_NOCONFIRMATION | SHERB_NOPROGRESSUI | SHERB_NOSOUND
        ctypes.windll.shell32.SHEmptyRecycleBinW(None, None, 0x07)
        log("OK", "Recycle Bin emptied.", C_OK)
    except Exception:
        log("INFO", "Recycle Bin already empty or skipped.", C_SLATE)

    log("CLEAN", "Rebuilding Windows Icon & Thumbnail Cache...", C_VIO)
    ic_count = reset_icon_cache(manage_explorer=manage_explorer)
    log("OK", f"Removed {ic_count} cache database file(s).", C_OK)
    log("DONE", f"Deep cleanup finished. Total entries removed: {total + ic_count}.", C_OK)


def module_deep_clean():
    header()
    print(f"  {C_CYAN}[ MODULE 02 :: DEEP JUNK & CACHE CLEANER ]{RESET}\n")
    run_deep_clean(manage_explorer=True)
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
        entries = collect_startup_items()

        if not entries:
            log("OK", "No active startup entries detected.", C_OK)
            pause()
            return

        print(f"  {C_VOID}{'ID':<4} {'SRC':<7} {'NAME':<24} {'TARGET / COMMAND'}{RESET}")
        print(f"  {C_VOID}{'-'*80}{RESET}")
        for i, item in enumerate(entries, start=1):
            short_name = (item["name"][:21] + "...") if len(item["name"]) > 24 else item["name"]
            short_tgt = (item["target"][:42] + "...") if len(item["target"]) > 45 else item["target"]
            print(f"  {C_VIO}[{i:<2}]{RESET} {C_CYAN}{item['hive_name']:<7}{RESET} {C_WHITE}{short_name:<24}{RESET} {C_SLATE}{short_tgt}{RESET}")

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
            try:
                if chosen["type"] == "REG":
                    with winreg.OpenKey(chosen["hive"], chosen["subkey"], 0, winreg.KEY_SET_VALUE) as key:
                        winreg.DeleteValue(key, chosen["name"])
                else:
                    os.remove(chosen["target"])
                log("OK", f"Removed startup entry: {chosen['name']}", C_OK)
            except Exception as e:
                log("ERR", f"Failed to remove entry (Run as Admin required): {e}", C_ERR)
            time.sleep(1.5)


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
    log("CHECK", "Querying Windows Defender & Firewall telemetry...", C_VIO)

    rtp, _ = run_ps("(Get-MpComputerStatus).RealTimeProtectionEnabled")
    fw, _ = run_ps("(Get-NetFirewallProfile | Where-Object {$_.Enabled -eq $true}).Count")

    rtp_str = f"{C_OK}ACTIVE{RESET}" if rtp.lower() == "true" else f"{C_ERR}DISABLED / UNKNOWN{RESET}"
    fw_str = f"{C_OK}{fw}/3 PROFILES ACTIVE{RESET}" if fw.isdigit() and int(fw) > 0 else f"{C_WARN}CHECK FIREWALL{RESET}"

    print(f"\n  {C_WHITE}Real-Time Antivirus Protection :{RESET} {rtp_str}")
    print(f"  {C_WHITE}Windows Firewall Profiles      :{RESET} {fw_str}\n")

    print(f"  {C_WHITE}[1]{RESET} Launch Windows Defender Quick Scan")
    print(f"  {C_WHITE}[2]{RESET} Force-Enable Windows Firewall (All Profiles)")
    print(f"  {C_VOID}[0]{RESET} Back\n")

    choice = input(f"  {C_VIO}VESPER >{RESET} ").strip()
    print()

    if choice == "1":
        log("SCAN", "Starting Windows Defender Quick Scan. Please wait...", C_CYAN)
        mp_cmd = r"C:\Program Files\Windows Defender\MpCmdRun.exe"
        if os.path.isfile(mp_cmd):
            subprocess.run([mp_cmd, "-Scan", "-ScanType", "1"])
        else:
            subprocess.run(["powershell", "-NoProfile", "-Command", "Start-MpScan -ScanType QuickScan"])
        log("DONE", "Defender scan completed.", C_OK)
        pause()
    elif choice == "2":
        log("SHIELD", "Enabling Windows Firewall across Domain, Private, and Public profiles...", C_VIO)
        subprocess.run(["netsh", "advfirewall", "set", "allprofiles", "state", "on"],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        log("OK", "Windows Firewall enabled.", C_OK)
        pause()


# ==============================================================================
# MODULE 5: NETWORK & DNS OPTIMIZER
# ==============================================================================
def run_network_reset():
    commands = [
        ("Flushing DNS Resolver Cache", ["ipconfig", "/flushdns"]),
        ("Resetting Winsock Catalog", ["netsh", "winsock", "reset"]),
        ("Resetting TCP/IP Stack", ["netsh", "int", "ip", "reset"]),
    ]
    for label, cmd in commands:
        log("NET", f"{label}...", C_CYAN)
        subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    log("OK", "Network stack optimized. Full effect applies after reboot.", C_OK)


def module_network_boost():
    header()
    print(f"  {C_CYAN}[ MODULE 05 :: NETWORK & DNS OPTIMIZER ]{RESET}\n")
    run_network_reset()
    pause()


# ==============================================================================
# MODULE 6: SYSTEM INTEGRITY REPAIR (DISM + SFC)
# ==============================================================================
def module_system_repair():
    header()
    print(f"  {C_CYAN}[ MODULE 06 :: SYSTEM FILE INTEGRITY REPAIR ]{RESET}\n")
    log("INFO", "Running DISM Component Store Health Check...", C_VIO)
    subprocess.run(["DISM", "/Online", "/Cleanup-Image", "/CheckHealth"])
    print()
    log("INFO", "Running System File Checker (sfc /scannow)...", C_CYAN)
    log("WAIT", "This may take several minutes. Do not close this window.", C_WARN)
    subprocess.run(["sfc", "/scannow"])
    log("DONE", "Integrity scan finished.", C_OK)
    pause()


# ==============================================================================
# MODULE 7: ONE-CLICK FULL FIX & AUTO-RESTART
# ==============================================================================
def module_full_fix():
    header()
    print(f"  {C_CYAN}[ MODULE 07 :: FULL SYSTEM RECOVERY & RESTART ]{RESET}\n")
    log("WARN", "This will wipe all VESPER_*.txt files, clear temp/icon caches, flush DNS, and REBOOT.", C_WARN)
    confirm = input(f"\n  {C_VIO}Proceed with Full Fix & Auto-Restart? (Y/N):{RESET} ").strip().lower()
    if confirm != "y":
        log("INFO", "Aborted.", C_SLATE)
        pause()
        return

    print()
    remove_txt_pattern("VESPER_")
    run_deep_clean(manage_explorer=False)
    run_network_reset()

    print()
    log("REBOOT", "All tasks completed. Restarting PC in 5 seconds...", C_OK)
    subprocess.run(["shutdown", "/r", "/t", "5"])
    time.sleep(6)


# ==============================================================================
# MAIN MENU LOOP
# ==============================================================================
def main():
    init_console()
    while True:
        header()
        print(f"  {C_VIO}  [1]{RESET} {C_WHITE}TXT Flood Remover{RESET}      {C_SLATE}:: Wipe VESPER_*.txt & mass desktop files{RESET}")
        print(f"  {C_VIO}  [2]{RESET} {C_WHITE}Deep Junk Cleaner{RESET}      {C_SLATE}:: Purge Temp, Prefetch, Recycle Bin & Icon Cache{RESET}")
        print(f"  {C_VIO}  [3]{RESET} {C_WHITE}Startup Guard{RESET}          {C_SLATE}:: Inspect & remove rogue startup executables{RESET}")
        print(f"  {C_VIO}  [4]{RESET} {C_WHITE}Security Shield{RESET}        {C_SLATE}:: Defender status, Firewall & Quick Scan{RESET}")
        print(f"  {C_VIO}  [5]{RESET} {C_WHITE}Network Optimizer{RESET}      {C_SLATE}:: Flush DNS, reset Winsock & TCP/IP{RESET}")
        print(f"  {C_VIO}  [6]{RESET} {C_WHITE}System File Repair{RESET}     {C_SLATE}:: Run DISM Health Check & SFC /scannow{RESET}")
        print(f"  {C_CYAN}  [7]{RESET} {BOLD}{C_CYAN}ONE-CLICK FULL FIX{RESET}     {C_SLATE}:: Clean TXT + Junk + Cache + Auto-Restart{RESET}")
        print(f"  {C_VOID}  [0] Exit VESPER FIXER{RESET}\n")
        print(f"  {C_VOID}----------------------------------------------------------------------------------{RESET}")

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
