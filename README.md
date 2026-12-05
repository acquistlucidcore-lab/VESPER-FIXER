# VESPER FIXER v4.0

```text
================================================================================
 __      __ ______  _____  _____  ______  _____     ______  _____ __   __ ______  _____ 
 \ \    / /|  ____|/ ____||  __ \|  ____||  __ \   |  ____||_   _|\ \ / /|  ____||  __ \
  \ \  / / | |__  | (___  | |__) | |__   | |__) |  | |__     | |   \ V / | |__   | |__) |
   \ \/ /  |  __|  \___ \ |  ___/|  __|  |  _  /   |  __|    | |    > <  |  __|  |  _  / 
    \  /   | |____ ____) || |    | |____ | | \ \   | |      _| |_  / . \ | |____ | | \ \ 
     \/    |______|_____/ |_|    |______||_|  \_\  |_|     |_____|/_/ \_\|______||_|  \_\
================================================================================
         ANTI-LOCKER // MALWARE SHIELD // LIVE SYSTEM RECOVERY SUITE
## Complete Feature Breakdown & Capabilities

**VESPER FIXER v4.0** is an all-in-one Windows threat elimination, anti-locker, persistence destruction, and system recovery engine. Every scan, deletion, repair, and hardening step executes with **real-time live console telemetry** (`[HH:MM:SS]` timestamped streaming output) and concludes with a full **FIX DONE** status report.

---

### 1. File Threat, Grabber, Webhook & Locker Inspector (`Module [1]`)
Inspect any suspicious file **before** running it by dragging and dropping the file directly into VESPER FIXER or pasting its full path (supports `.exe`, `.py`, `.bat`, `.cmd`, `.ps1`, `.vbs`, `.js`, `.hta`, `.dll`, `.scr`, and more).

* **Cryptographic Fingerprinting:** Calculates the exact file size and full **SHA-256 hash** of the target file for verification.
* **Webhook & Exfiltration Extractor:** Scans both ASCII and UTF-16LE embedded binary strings to extract and display live **Discord Webhook URLs** (`discord.com`, `discordapp.com`, `ptb`, `canary`) and **Telegram Bot Exfiltration APIs**.
* **Multi-Category Threat Signature Engine:** Deep-scans payloads for:
  * **Discord Token Grabbers:** Encrypted token prefixes, LevelDB storage access, and Discord user/billing API extraction.
  * **Credential & Crypto Stealers:** Browser `Login Data` / cookie database access, Windows DPAPI master key decryption (`CryptUnprotectData`), and crypto wallet targeting (Exodus, MetaMask, Atomic).
  * **PC Lockers & Screen Hijackers:** Forced workstation lock calls (`LockWorkStation`), input blocking (`BlockInput`), fullscreen lock hooks, and Task Manager/Registry/CMD disable commands.
  * **Persistence & Evasion Droppers:** Hidden Scheduled Task creation (`schtasks /create`), Winlogon hijacking, Windows Defender exclusion injection, obfuscated PowerShell downloaders (`-EncodedCommand`, Base64/IEX), shadow-copy ransom commands (`vssadmin delete shadows`), and mass file flooders.
* **Stealth & Disguise Detection:** Flags double-extension traps (such as `document.txt.exe` or `image.jpg.exe`), hidden/system executables planted inside user drop folders, and UPX-packed binaries containing threat indicators.
* **Live Windows Defender Verification:** Invokes the native Windows Defender engine (`MpCmdRun.exe`) directly against the target file.
* **Instant Verdict & Neutralization:** Outputs a clear risk score and final verdict (**SAFE**, **SUSPICIOUS**, or **DANGEROUS / MALWARE**), with one-key options to **kill & permanently delete** the file or **quarantine** it safely inside `C:\VESPER_QUARANTINE`.

---

### 2. Live PC Malware, Locker & Suspicious File Scanner (`Module [2]`)
Performs a live sweep across the highest-risk infection points on Windows to uncover hidden malware, grabbers, lockers, and suspicious payloads already sitting on your machine.

* **Active Process Hunting:** Audits live running Windows processes executing from high-risk drop directories (`%TEMP%`, `C:\Windows\Temp`, `Downloads`, `Desktop`, `OneDrive\Desktop`, `Public`, `ProgramData`, `AppData`, and `LocalAppData`).
* **Cross-Linked Persistence Scanning:** Automatically pulls and inspects executable payloads referenced inside Registry Startup keys, Startup folders, and Scheduled Tasks.
* **Smart Safe-Listing:** Protects core vendor directories and automatically shields `VESPER_FIXER.exe` itself from false triggers.
* **Real-Time Threat Separation:** Displays every file scanned live and categorizes findings into **Confirmed Malware / Lockers / Grabbers** and **Suspicious Files**, showing risk scores and exact triggers.
* **Three Flexible Removal Modes:**
  1. **Full Purge:** Terminates active malicious processes, strips Hidden/System/Read-Only file attributes, and permanently wipes both Confirmed Malware and Suspicious Files.
  2. **Recommended Shield Mode:** Permanently deletes Confirmed Malware while neutralizing Suspicious Files into `C:\VESPER_QUARANTINE` with a `.vesper_quarantine` extension.
  3. **Confirmed Malware Only:** Deletes only verified high-risk threats while leaving lower-risk items untouched.

---

### 3. Anti-Locker & Persistence Destroyer (`Module [3]`)
Designed specifically to stop malware or locker executables that keep re-running or re-locking your PC even after you delete the original file.

* **Winlogon Hijack Repair:** Audits `HKLM` and `HKCU` `Winlogon` keys, restoring tampered `Shell` values back to `explorer.exe`, resetting `Userinit` to `C:\Windows\system32\userinit.exe,`, and removing rogue user-level Shell overrides.
* **Locker Policy Unlocker:** Detects and deletes malicious Windows policy locks that block recovery tools, including `DisableTaskMgr`, `DisableRegistryTools`, `DisableLockWorkstation`, `DisableCMD`, and `NoRun`.
* **Hidden Scheduled Task Hunter:** Inspects non-Microsoft Windows Scheduled Tasks running from `Temp`, `AppData`, `Downloads`, `Desktop`, `Public`, `ProgramData`, or script engines (`PowerShell`, `CMD`, `WScript`, `CScript`, `MSHTA`, `Rundll32`, `Python`), deleting both the Scheduled Task and its hidden payload file.
* **Extended Startup & Process Eradication:** Sweeps `Run`, `RunOnce`, and `Policies\Explorer\Run` keys across both `HKCU` and `HKLM`, both User and System Startup folders, and malicious background processes—wiping persistence entries and their dropped binaries together.

---

### 4. Proactive PC Hardening & Anti-Reinfection Shield (`Module [4]`)
Locks down Windows defenses to prevent malware from disabling security tools or tricking you in the future.

* **Rogue Defender Exclusion Cleaner:** Scans Windows Defender's `ExclusionPath` and `ExclusionProcess` lists and automatically removes unauthorized exclusions (such as `C:\`, `%TEMP%`, `%APPDATA%`, or `Downloads`) planted by malware to evade antivirus detection.
* **Antivirus Policy Enforcement:** Re-enables Windows Defender Real-Time Protection, Behavior Monitoring, and PUA (Potentially Unwanted Application) blocking.
* **Full Firewall Lockdown:** Enables Windows Firewall across all three profiles (**Domain**, **Private**, and **Public**).
* **Hosts File Hijack Protection:** Inspects `C:\Windows\System32\drivers\etc\hosts` for redirects blocking antivirus or security domains (VirusTotal, Malwarebytes, Windows Update, Defender, etc.) and restores a clean default `hosts` file.
* **Anti-Disguise Extension Shield:** Configures Windows Explorer (`HideFileExt=0`) to always display real file extensions, exposing disguised executables like `notes.txt.exe` immediately.

---

### 5. Auto PC Diagnostics & Live Smart Fixer (`Module [5]`)
Runs a fully automated **8-Point Live System & Security Audit** to detect hidden PC issues and repair everything automatically:

1. **TXT Flood Detection:** Scans user directories for mass-generated `VESPER_*.txt` flood files.
2. **Malware & Suspicious File Audit:** Scans live processes and drop hotspots for grabbers, lockers, and suspicious binaries.
3. **Persistence Audit:** Checks Scheduled Tasks, Registry Run keys, and Startup folders for rogue auto-launchers.
4. **Winlogon & Locker Policy Check:** Verifies system shell integrity and checks for disabled recovery tools.
5. **Junk Accumulation Measurement:** Evaluates `User Temp`, `Windows Temp`, and `Prefetch` clutter levels.
6. **Defender & Firewall Health:** Confirms Real-Time Antivirus and all 3 Firewall profiles are active.
7. **Hosts File Integrity Check:** Audits for malicious security-site blocks.
8. **System Drive Space Check:** Checks `C:\` drive free capacity for low-storage slowdowns.

Every detected issue is listed clearly in a summary panel, followed by one-click **Auto-Fix** execution that resolves all problems live and outputs a complete `FIX DONE` report.

---

### 6. Live TXT Flood Remover (`Module [6]`)
Built to instantly recover desktop responsiveness after file-flooding attacks that create thousands of `.txt` files and freeze Windows Explorer.

* **Zero-Lag Explorer Handling:** Temporarily suspends `explorer.exe` before deletion so Windows does not hang trying to refresh thousands of desktop icons, then automatically restarts Explorer once finished.
* **Quick Wipe:** Removes all `VESPER_*.txt` files across Desktop, OneDrive Desktop, Public Desktop, Documents, and Downloads.
* **Custom Prefix Wipe:** Deletes any `<PREFIX>*.txt` flood pattern across user folders with built-in safety checks against unsafe wildcards.
* **Full Drive Sweep:** Deep-scans an entire drive (`C:\`, `D:\`, etc.) while safely skipping protected Windows system folders (`C:\Windows`, `C:\Program Files`, `C:\$Recycle.Bin`).
* **Live File Counter:** Streams every removed file path live (`[0042/5000] Removed -> ...`).

---

### 7. Deep Clean, Startup Guard & System Repair Hub (`Module [7]`)
A dedicated maintenance toolkit for speed restoration, manual startup control, and core OS repair.

* **Deep Junk & Icon Cache Cleaner:** Purges `User Temp`, `Windows Temp`, and `Windows Prefetch` live item-by-item, empties the Windows Recycle Bin silently, and deletes corrupted `IconCache.db`, `iconcache*`, and `thumbcache*` databases so broken or missing desktop icons rebuild cleanly.
* **Interactive Startup Guard:** Displays every Registry and Startup folder item in a structured table tagged with `SUSP` or `OK` indicators, letting you delete any unwanted entry and its target file by ID.
* **Live Windows Defender Quick Scan:** Runs Defender directly inside the VESPER FIXER console with live status output.
* **Network & Latency Optimizer:** Flushes the DNS Resolver Cache (`ipconfig /flushdns`), resets the Winsock Catalog (`netsh winsock reset`), and resets the TCP/IP Stack (`netsh int ip reset`).
* **System Integrity Repair:** Executes Windows `DISM /Online /Cleanup-Image /CheckHealth` followed by `sfc /scannow` to locate and repair corrupted Windows system files.

---

### 8. One-Click Total Lockdown Recovery & Auto-Restart (`Module [8]`)
Executes the entire 6-stage recovery pipeline in one automated pass to restore an infected, locked, or lagging PC to peak speed and security:

1. **Stage 1 — Anti-Locker & Persistence Destruction:** Repairs Winlogon/Policy locks and wipes suspicious Scheduled Tasks and Startup entries.
2. **Stage 2 — Live Malware, Locker & Suspicious Sweep:** Kills active threats and deletes detected malware and suspicious files.
3. **Stage 3 — Live TXT Flood Removal:** Suspends Explorer and purges all `VESPER_*.txt` flood files.
4. **Stage 4 — Live Deep Junk & Icon Cache Purge:** Clears Temp, Prefetch, Recycle Bin, and Icon/Thumbnail cache databases.
5. **Stage 5 — Explorer Restore & Proactive Hardening:** Restarts Explorer, strips rogue Defender exclusions, locks Firewall profiles ON, cleans `hosts`, and enables real file extensions.
6. **Stage 6 — Network Stack Optimization & Reboot:** Resets DNS/Winsock/TCP-IP, displays the full **FIX DONE** metrics banner, and runs a live 5-second countdown before automatically restarting your PC.

---

### Technical Architecture Highlights
* **100% Standalone Executable:** Built entirely with Python standard libraries (`ctypes`, `winreg`, `hashlib`, `subprocess`, `pathlib`, `re`, `json`, `shutil`)—zero third-party pip packages required at runtime.
* **Automatic UAC Elevation:** Compiled with `--uac-admin` so Windows automatically grants Administrator privileges needed for Defender, Firewall, Registry, Scheduled Task, and system file repairs.
* **Live Real-Time Engine:** Every deletion, command output, and threat indicator flushes immediately to the console with timestamps so you always know exactly what is happening on your PC.
* **Safe Quarantine Vault:** Neutralized suspicious files are stored safely under `C:\VESPER_QUARANTINE` with a non-executable `.vesper_quarantine` suffix.
* **Dark Cosmic ASCII Interface:** 24-bit TrueColor ANSI terminal styling designed for clean readability with zero emojis or visual clutter.
