"""Windows desktop notification via PowerShell toast or tkinter fallback."""

import subprocess
import platform
import winsound

_IS_WINDOWS = platform.system() == "Windows"


def notify(title, message):
    """Show a desktop notification with sound."""
    success = False
    if _IS_WINDOWS:
        success = _toast_powershell(title, message)
    if not success:
        print(f"\n=== {title} ===\n{message}\n")
    # Always play a system sound
    try:
        winsound.MessageBeep(winsound.MB_ICONINFORMATION)
    except Exception:
        pass


def _toast_powershell(title, message):
    """Try Windows toast notification via PowerShell. Returns True if successful."""
    ps = f'''
Add-Type -AssemblyName System.Windows.Forms
$notify = New-Object System.Windows.Forms.NotifyIcon
$notify.Icon = [System.Drawing.SystemIcons]::Information
$notify.BalloonTipTitle = "{title}"
$notify.BalloonTipText = "{message}"
$notify.Visible = $true
$notify.ShowBalloonTip(5000)
Start-Sleep -Seconds 6
$notify.Visible = $false
$notify.Dispose()
'''
    try:
        subprocess.Popen(
            ["powershell", "-NoProfile", "-Command", ps],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        return True
    except Exception:
        return False
