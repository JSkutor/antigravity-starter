---
name: windows-app
description: "Build native Windows desktop utilities using pywebview (Edge WebView2 HTML/CSS UI) + Python Win32 backend (RegisterHotKey global hotkeys, single-instance Win32 mutex, pystray system tray, reliable foreground window restore, clipboard automation, screen capture, folder watchers, zero-admin Startup registration) and package fast-launching executables with PyInstaller --onedir."
---

# Native Windows Desktop App Builder (`pywebview` + Win32)

Use this skill whenever the user wants a standalone Windows desktop utility — such as a global-hotkey launcher, clipboard manager, always-on-top memo/timer/translator widget, folder watcher, screenshot tool, or desktop automation dashboard — without installing Visual Studio, .NET SDK, Rust, or Node.js.

---

## Step 1: Install Windows App Dependencies (On Demand)

On first use, explain briefly in Korean and install the `windows-app` dependency group inside `.venv`:

```bash
uv sync --inexact --group windows-app
```

This provides `pywebview` (uses Windows' built-in Edge WebView2), `pystray`, `pyinstaller`, `pyperclip`, `mss`, `watchdog`, and `pywin32` (on Windows). All visible app titles, buttons, tray menus, and notifications MUST be written in natural Korean per `AGENTS.md`.

---

## Architecture & Low-Level Win32 Invariants

Store each app in its own folder under `apps/<app-slug>/`:

```text
apps/<app-slug>/
├── main.py             # Entry point: single-instance mutex, DPI awareness, hotkey/tray threads, --smoke-test, webview.start()
├── backend.py          # Python API class exposed to JS via js_api (file I/O, clipboard, OS actions)
├── win32_helpers.py    # ctypes Win32 wrappers (CreateMutexW, RegisterHotKey, foreground restore, startup registry)
├── ui/
│   ├── index.html      # Clean, responsive Korean desktop UI (<meta charset="utf-8">)
│   ├── styles.css
│   └── app.js          # Calls window.pywebview.api.<method>()
└── assets/
    └── icon.ico        # Multi-resolution ICO generated via Pillow
```

### Invariant 1: Frozen-Safe Resource Path Helper (`Path` Wrapping Mandatory!)
In PyInstaller builds, `sys._MEIPASS` is a **`str`**, NOT a `pathlib.Path`. Never write bare `getattr(sys, "_MEIPASS", Path(__file__).parent)` (which crashes `.exe` builds with `TypeError: str / str`). ALWAYS wrap with `Path(...)`:

```python
import sys
from pathlib import Path

def resource_path(rel_path: str) -> Path:
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    return base / rel_path
```

### Invariant 2: Single-Instance Guard (`CreateMutexW`)
Users frequently double-click a tray utility `.exe` twice, spawning duplicate tray icons and hotkey conflicts. Always acquire a named Win32 mutex at startup (keep a reference to the handle for the lifetime of the process):

```python
import ctypes
from ctypes import wintypes

ERROR_ALREADY_EXISTS = 183

def acquire_single_instance(mutex_name: str):
    if sys.platform != "win32":
        return True
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.CreateMutexW.argtypes = [wintypes.LPVOID, wintypes.BOOL, wintypes.LPCWSTR]
    kernel32.CreateMutexW.restype = wintypes.HANDLE
    handle = kernel32.CreateMutexW(None, False, mutex_name)
    if not handle or ctypes.get_last_error() == ERROR_ALREADY_EXISTS:
        return None
    return handle  # Store in a global variable so GC never closes it!
```

### Invariant 3: Main-Thread & Daemon-Thread Isolation (Prevent UI Freezes & Zombie Processes)
- `webview.start()` **MUST run on the main thread**.
- Run blocking listeners on **daemon threads** (`daemon=True`):
  - Win32 Global Hotkey loop (`RegisterHotKey` + `GetMessageW`)
  - System Tray icon loop (`pystray.Icon.run`)
  - File/folder watchers (`watchdog.Observer`) or clipboard pollers
- **Clean Tray Quit Sequence**: Calling `sys.exit()` inside a `pystray` menu callback only exits the daemon thread and leaves `webview.start()` hanging! Always quit cleanly by:
  1. Setting `app_state.is_quitting = True`
  2. Calling `hotkey_thread.stop()` and `tray_icon.stop()`
  3. Calling `window.destroy()` (which cleanly exits `webview.start()` on the main thread).

### Invariant 4: Official Win32 `RegisterHotKey` With Conflict Detection (Avoid Antivirus False Positives)
- NEVER use low-level keylogger hooks (`SetWindowsHookEx` / the `keyboard` package), which trigger Windows Defender false positives.
- Use `user32.RegisterHotKey` via `ctypes` (zero admin rights required) and **report registration success/failure via `threading.Event`** so `main.py` can notify the user in Korean if another program already owns that shortcut:

```python
import ctypes
from ctypes import wintypes
import threading

MOD_ALT = 0x0001
MOD_CONTROL = 0x0002
MOD_SHIFT = 0x0004
MOD_WIN = 0x0008
MOD_NOREPEAT = 0x4000
WM_HOTKEY = 0x0312
WM_QUIT = 0x0012


class GlobalHotkeyThread(threading.Thread):
    def __init__(self, modifiers: int, vk_code: int, callback):
        super().__init__(daemon=True)
        self.modifiers = modifiers | MOD_NOREPEAT
        self.vk_code = vk_code
        self.callback = callback
        self.ready_event = threading.Event()
        self.registered = False
        self._thread_id = None

    def run(self) -> None:
        user32 = ctypes.windll.user32
        kernel32 = ctypes.windll.kernel32
        self._thread_id = kernel32.GetCurrentThreadId()
        hotkey_id = 1
        self.registered = bool(user32.RegisterHotKey(None, hotkey_id, self.modifiers, self.vk_code))
        self.ready_event.set()
        if not self.registered:
            return
        msg = wintypes.MSG()
        try:
            while user32.GetMessageW(ctypes.byref(msg), None, 0, 0) != 0:
                if msg.message == WM_HOTKEY and msg.wParam == hotkey_id:
                    self.callback()
                user32.TranslateMessage(ctypes.byref(msg))
                user32.DispatchMessageW(ctypes.byref(msg))
        finally:
            user32.UnregisterHotKey(None, hotkey_id)

    def stop(self) -> None:
        if self._thread_id:
            ctypes.windll.user32.PostThreadMessageW(self._thread_id, WM_QUIT, 0, 0)
```

### Invariant 5: High-DPI Sharpness & Reliable Foreground Window Activation
1. Call DPI awareness **before** creating any window so 125%/150% displays stay razor-sharp:
   ```python
   def enable_dpi_awareness() -> None:
       if sys.platform != "win32":
           return
       try:
           ctypes.windll.shcore.SetProcessDpiAwareness(2)
       except Exception:
           try:
               ctypes.windll.user32.SetProcessDPIAware()
           except Exception:
               pass
   ```
2. Note that a `pywebview` `Window` object is NOT an integer Win32 `HWND`. When toggling from hidden/minimized via hotkey, call `window.show()`, `window.restore()`, and bring the window to front via `FindWindowW(None, window_title)`:
   ```python
   SW_RESTORE = 9
   VK_MENU = 0x12
   KEYEVENTF_KEYUP = 0x0002

   def force_foreground_by_title(title: str) -> None:
       if sys.platform != "win32":
           return
       user32 = ctypes.WinDLL("user32", use_last_error=True)
       user32.FindWindowW.argtypes = [wintypes.LPCWSTR, wintypes.LPCWSTR]
       user32.FindWindowW.restype = wintypes.HWND
       user32.ShowWindow.argtypes = [wintypes.HWND, ctypes.c_int]
       user32.SetForegroundWindow.argtypes = [wintypes.HWND]
       hwnd = user32.FindWindowW(None, title)
       if not hwnd:
           return
       user32.ShowWindow(hwnd, SW_RESTORE)
       # Tap synthetic Alt state if needed so Windows allows SetForegroundWindow from background
       user32.keybd_event(VK_MENU, 0, 0, 0)
       user32.SetForegroundWindow(hwnd)
       user32.keybd_event(VK_MENU, 0, KEYEVENTF_KEYUP, 0)
   ```

### Invariant 6: Safe Zero-Admin Startup Registration & UI Polish
- Only enable "윈도우 시작 시 자동 실행" when the user explicitly opts in, using `HKCU\Software\Microsoft\Windows\CurrentVersion\Run` (zero admin rights) and always include an in-app ON/OFF toggle.
- **Quoted Paths & No Console Window**: Always wrap executable/script paths in double quotes inside the `Run` value (handles spaces and Korean folders like `OneDrive\바탕 화면`), and register either the packaged `"<AppSlug>.exe"` OR `'"<venv>\Scripts\pythonw.exe" "<main.py>"'` (never `python.exe`, which pops up a black terminal window on login).
- Keep UI self-contained offline (`<meta charset="utf-8">`, clean system Korean font stack `"Malgun Gothic", sans-serif`), avoid dynamic `innerHTML`, and generate a multi-size `.ico` (`16, 32, 48, 64, 128, 256`) in `assets/icon.ico` via `Pillow`.

---

## Step 2: Non-Blocking Verification (`--smoke-test`) & Live Launch

GUI event loops (`webview.start()`) run indefinitely and will hang a synchronous command call unless handled properly:
1. **Always build a `--smoke-test` flag into `main.py`**:
   - When `--smoke-test` is passed, `webview.start(func=...)` waits ~1.5 seconds after window load, verifies no startup exceptions occurred, calls `window.destroy()`, and exits with code `0`.
   - Run `uv run python apps/<app-slug>/main.py --smoke-test` first to verify clean startup!
2. **Launching interactively for the user (Zero Black Console Window on Windows)**:
   - On Windows, launch unpackaged apps via `.venv\Scripts\pythonw.exe` (e.g., `Start-Process ".venv\Scripts\pythonw.exe" -ArgumentList "apps/<app-slug>/main.py"`) or launch the packaged `--windowed` `.exe` so no stray black console window opens behind the GUI.

---

## Step 3: Package Runnable Windows Executable (Anti-Defender Pattern)

When the user wants a standalone `.exe`:

1. **Prefer `--onedir` Over `--onefile`**:
   - `--onedir` launches in **< 0.5 seconds** and triggers **far fewer Windows Defender false positives** than `--onefile` self-extracting binaries.
2. **Build Command (Single-Line PowerShell-Safe, ASCII Binary Name)**:
   Use an ASCII `--name` (e.g., `<AppSlug>`) for the `.exe` binary to prevent PyInstaller bootloader encoding issues on Korean Windows, while keeping the window title and Desktop `.lnk` shortcut in natural Korean:
   ```powershell
   uv run pyinstaller --noconfirm --clean --onedir --windowed --name "<AppSlug>" --icon "apps/<app-slug>/assets/icon.ico" --add-data "apps/<app-slug>/ui;ui" --add-data "apps/<app-slug>/assets;assets" --distpath "apps/<app-slug>/dist" --workpath "apps/<app-slug>/build" --specpath "apps/<app-slug>" "apps/<app-slug>/main.py"
   ```
   *(On macOS/Linux, replace `;` with `:` in `--add-data`.)*
3. **Desktop Shortcut (Ask User First)**:
   - Using `win32com.client` (`WScript.Shell`) targeting `desktop_dir` from `.local_env.json` (which handles `OneDrive\바탕 화면` redirection!), offer to create a clean Korean-named `.lnk` shortcut pointing to `apps/<app-slug>/dist/<AppSlug>/<AppSlug>.exe`.
