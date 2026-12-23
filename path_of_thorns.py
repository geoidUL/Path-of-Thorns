#!/usr/bin/env python3
"""
Path of Thorns — Linux Desktop Launcher

Backend priority order:
  1. GTK 3 + WebKit2GTK (4.1 / 4.0)      — native OS window + disk save.json
  2. GTK 4 + WebKitGTK (6.0)             — native OS window + disk save.json
  3. PyQt6 / PySide6 / PyQt5 WebEngine   — native OS window + disk save.json
  4. Chromium-family standalone app mode — frameless offline app window
     (native or Flatpak: Chromium, Chrome, Brave, Vivaldi, Edge, etc.)
  5. GNOME Web (Epiphany) app mode       — standalone WebKitGTK window
  6. Firefox-family standalone window    — isolated chromeless profile
     (native or Flatpak: Firefox, LibreWolf, Floorp, Zen)

Pass --native-only to disable app-window browser fallbacks (steps 4–6).
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

APP_ID = "io.github.geoidul.pathofthorns"
APP_NAME = "Path of Thorns"
APP_SLUG = "path-of-thorns"
APP_VERSION = "1.0.0"

ROOT_DIR = Path(__file__).resolve().parent
GAME_HTML = ROOT_DIR / "app" / "game.html"
ICON_PNG = ROOT_DIR / "assets" / "icon.png"
ICON_SVG = ROOT_DIR / "assets" / "icon.svg"

CHROMIUM_BINS = (
    "chromium",
    "chromium-browser",
    "google-chrome",
    "google-chrome-stable",
    "brave",
    "brave-browser",
    "brave-browser-stable",
    "vivaldi",
    "vivaldi-stable",
    "microsoft-edge",
    "microsoft-edge-stable",
    "ungoogled-chromium",
    "opera",
)

CHROMIUM_FLATPAKS = (
    "org.chromium.Chromium",
    "com.google.Chrome",
    "com.brave.Browser",
    "com.vivaldi.Vivaldi",
    "com.microsoft.Edge",
    "io.github.ungoogled_software.ungoogled_chromium",
)

FIREFOX_BINS = (
    "firefox",
    "firefox-esr",
    "librewolf",
    "floorp",
    "zen-browser",
)

FIREFOX_FLATPAKS = (
    "org.mozilla.firefox",
    "io.gitlab.librewolf-community",
    "one.ablaze.floorp",
)


def get_data_dir() -> Path:
    xdg_data = os.environ.get("XDG_DATA_HOME")
    base = Path(xdg_data) if xdg_data else (Path.home() / ".local" / "share")
    data_dir = base / APP_SLUG
    data_dir.mkdir(parents=True, exist_ok=True)
    return data_dir


def get_save_path() -> Path:
    return get_data_dir() / "save.json"


def load_save_json() -> str:
    path = get_save_path()
    if path.is_file():
        try:
            raw = path.read_text(encoding="utf-8")
            json.loads(raw)  # validate JSON
            return raw
        except Exception:
            pass
    return ""


def write_save_data(data: dict) -> None:
    if not isinstance(data, dict):
        return
    path = get_save_path()
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp, path)


def list_flatpak_apps() -> set[str]:
    if not shutil.which("flatpak"):
        return set()
    try:
        res = subprocess.run(
            ["flatpak", "list", "--app", "--columns=application"],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        if res.returncode == 0:
            return {line.strip() for line in res.stdout.splitlines() if line.strip()}
    except Exception:
        pass
    return set()


def find_chromium_app_cmd(flatpaks: set[str] | None = None) -> tuple[str, list[str]] | None:
    for name in CHROMIUM_BINS:
        exe = shutil.which(name)
        if exe:
            return (f"native ({name})", [exe])
    if flatpaks is None:
        flatpaks = list_flatpak_apps()
    for app_id in CHROMIUM_FLATPAKS:
        if app_id in flatpaks:
            return (
                f"flatpak ({app_id})",
                [
                    "flatpak",
                    "run",
                    f"--filesystem={ROOT_DIR}:ro",
                    f"--filesystem={get_data_dir()}:rw",
                    app_id,
                ],
            )
    return None


def find_firefox_cmd(flatpaks: set[str] | None = None) -> tuple[str, list[str]] | None:
    for name in FIREFOX_BINS:
        exe = shutil.which(name)
        if exe:
            return (f"native ({name})", [exe])
    if flatpaks is None:
        flatpaks = list_flatpak_apps()
    for app_id in FIREFOX_FLATPAKS:
        if app_id in flatpaks:
            return (
                f"flatpak ({app_id})",
                [
                    "flatpak",
                    "run",
                    f"--filesystem={ROOT_DIR}:ro",
                    f"--filesystem={get_data_dir()}:rw",
                    app_id,
                ],
            )
    return None


def probe_gtk3() -> tuple[str | None, str]:
    try:
        import gi
        last_err = "WebKit2 4.1/4.0 not available"
        for ver in ("4.1", "4.0"):
            try:
                gi.require_version("Gtk", "3.0")
                gi.require_version("WebKit2", ver)
                from gi.repository import Gtk, WebKit2  # noqa: F401
                return ver, f"OK (WebKit2 {ver})"
            except Exception as exc:
                last_err = f"{type(exc).__name__}: {exc}"
        return None, last_err
    except Exception as exc:
        return None, f"{type(exc).__name__}: {exc}"


def probe_gtk4() -> tuple[bool, str]:
    try:
        import gi
        gi.require_version("Gtk", "4.0")
        gi.require_version("WebKit", "6.0")
        from gi.repository import Gtk, WebKit  # noqa: F401
        return True, "OK (WebKit 6.0)"
    except Exception as exc:
        return False, f"{type(exc).__name__}: {exc}"


def probe_qt(binding: str) -> tuple[bool, str]:
    try:
        __import__(f"{binding}.QtWebEngineWidgets")
        return True, f"OK ({binding} QtWebEngine)"
    except Exception as exc:
        return False, f"{type(exc).__name__}: {exc}"


def run_diagnostics() -> int:
    flatpaks = list_flatpak_apps()
    print(f"{APP_NAME} v{APP_VERSION} — Runtime Diagnostics")
    print(f"Python           : {sys.version.split()[0]}")
    print(f"Session          : {os.environ.get('XDG_SESSION_TYPE', 'unknown')}")
    print(f"Game bundle      : {GAME_HTML} ({'OK' if GAME_HTML.is_file() else 'MISSING'})")
    print(f"Save file        : {get_save_path()}")
    print(f"Icon PNG         : {ICON_PNG} ({'OK' if ICON_PNG.is_file() else 'MISSING'})")
    print(f"GTK3/WebKit2     : {probe_gtk3()[1]}")
    print(f"GTK4/WebKit6     : {probe_gtk4()[1]}")
    for binding in ("PyQt6", "PySide6", "PyQt5"):
        print(f"{binding:<17}: {probe_qt(binding)[1]}")
    chrom = find_chromium_app_cmd(flatpaks)
    print(f"Chromium app     : {chrom[0] if chrom else 'not found'}")
    print(f"Epiphany app     : {'OK' if shutil.which('epiphany') else 'not found'}")
    ff = find_firefox_cmd(flatpaks)
    print(f"Firefox fallback : {ff[0] if ff else 'not found'}")
    return 0


def launch_gtk3(start_fullscreen: bool = False, dev_mode: bool = False) -> tuple[bool, str]:
    ver, status = probe_gtk3()
    if ver is None:
        return False, status
    try:
        from gi.repository import Gdk, GLib, Gtk, WebKit2
    except Exception as exc:
        return False, f"{type(exc).__name__}: {exc}"

    GLib.set_prgname(APP_SLUG)
    GLib.set_application_name(APP_NAME)

    class PathOfThornsWindow(Gtk.ApplicationWindow):
        def __init__(self, app: Gtk.Application):
            super().__init__(application=app, title=APP_NAME)
            self.is_fullscreen = False
            self.set_default_size(1280, 720)
            self.set_position(Gtk.WindowPosition.CENTER)
            try:
                self.set_role(APP_ID)
                self.set_wmclass(APP_SLUG, APP_ID)
            except Exception:
                pass

            if ICON_PNG.is_file():
                try:
                    self.set_icon_from_file(str(ICON_PNG))
                except Exception:
                    pass

            rgba = Gdk.RGBA()
            rgba.parse("#050713")

            ucm = WebKit2.UserContentManager()
            ucm.register_script_message_handler("potNative")
            ucm.connect("script-message-received::potNative", self.on_native_msg)

            init_save = load_save_json()
            init_js = (
                "window.__POT_NATIVE__ = true;\n"
                f"window.__POT_INITIAL_SAVE__ = {json.dumps(init_save)};\n"
            )
            script = WebKit2.UserScript(
                init_js,
                WebKit2.UserContentInjectedFrames.TOP_FRAME,
                WebKit2.UserScriptInjectionTime.START,
                None,
                None,
            )
            ucm.add_script(script)

            data_dir = str(get_data_dir() / "webkit_data")
            cache_dir = str(get_data_dir() / "webkit_cache")
            if hasattr(WebKit2, "WebsiteDataManager") and hasattr(
                WebKit2.WebView, "new_with_context_and_user_content_manager"
            ):
                data_mgr = WebKit2.WebsiteDataManager(
                    base_data_directory=data_dir,
                    base_cache_directory=cache_dir,
                )
                web_ctx = WebKit2.WebContext.new_with_website_data_manager(data_mgr)
                self.webview = WebKit2.WebView.new_with_context_and_user_content_manager(
                    web_ctx, ucm
                )
            else:
                self.webview = WebKit2.WebView.new_with_user_content_manager(ucm)
            self.webview.set_background_color(rgba)

            settings = self.webview.get_settings()
            settings.set_enable_javascript(True)
            settings.set_enable_webaudio(True)
            settings.set_enable_webgl(True)
            settings.set_allow_file_access_from_file_urls(True)
            settings.set_enable_developer_extras(dev_mode)
            settings.set_enable_page_cache(False)
            if hasattr(settings, "set_media_playback_requires_user_gesture"):
                settings.set_media_playback_requires_user_gesture(False)
            if hasattr(settings, "set_hardware_acceleration_policy"):
                settings.set_hardware_acceleration_policy(
                    WebKit2.HardwareAccelerationPolicy.ALWAYS
                )

            self.webview.connect("context-menu", lambda *args: not dev_mode)
            self.webview.connect("decide-policy", self.on_decide_policy)

            self.add(self.webview)
            self.connect("window-state-event", self.on_window_state)
            self.webview.load_uri(GAME_HTML.as_uri())
            self.show_all()

            if start_fullscreen:
                self.fullscreen()

        def on_decide_policy(self, _webview, decision, decision_type):
            if decision_type == WebKit2.PolicyDecisionType.NAVIGATION_ACTION:
                uri = decision.get_navigation_action().get_request().get_uri() or ""
                if not uri.startswith("file://") and uri not in ("about:blank", ""):
                    decision.ignore()
                    return True
            elif decision_type == WebKit2.PolicyDecisionType.NEW_WINDOW_ACTION:
                decision.ignore()
                return True
            return False

        def on_window_state(self, _widget, event):
            self.is_fullscreen = bool(event.new_window_state & Gdk.WindowState.FULLSCREEN)

        def on_native_msg(self, _ucm, js_result):
            try:
                raw = (
                    js_result.get_js_value().to_string()
                    if hasattr(js_result, "get_js_value")
                    else js_result.to_string()
                )
                payload = json.loads(raw)
            except Exception:
                return
            action = payload.get("action")
            if action == "save":
                write_save_data(payload.get("data", {}))
            elif action == "toggle_fullscreen":
                if self.is_fullscreen:
                    self.unfullscreen()
                else:
                    self.fullscreen()
            elif action == "quit":
                self.get_application().quit()

    class PathOfThornsApp(Gtk.Application):
        def __init__(self):
            super().__init__(application_id=APP_ID)
            self.win = None

        def do_activate(self):
            if self.win is None:
                self.win = PathOfThornsWindow(self)
            self.win.present()

    try:
        PathOfThornsApp().run([])
        return True, "OK"
    except Exception as exc:
        return False, f"{type(exc).__name__}: {exc}"


def launch_gtk4(start_fullscreen: bool = False, dev_mode: bool = False) -> tuple[bool, str]:
    ok, status = probe_gtk4()
    if not ok:
        return False, status
    try:
        from gi.repository import Gdk, GLib, Gtk, WebKit
    except Exception as exc:
        return False, f"{type(exc).__name__}: {exc}"

    GLib.set_prgname(APP_SLUG)
    GLib.set_application_name(APP_NAME)

    class PathOfThornsWindow4(Gtk.ApplicationWindow):
        def __init__(self, app: Gtk.Application):
            super().__init__(application=app, title=APP_NAME)
            self.is_fullscreen = False
            self.set_default_size(1280, 720)

            rgba = Gdk.RGBA()
            rgba.parse("#050713")

            ucm = WebKit.UserContentManager()
            ucm.register_script_message_handler("potNative", None)
            ucm.connect("script-message-received::potNative", self.on_native_msg)

            init_save = load_save_json()
            init_js = (
                "window.__POT_NATIVE__ = true;\n"
                f"window.__POT_INITIAL_SAVE__ = {json.dumps(init_save)};\n"
            )
            script = WebKit.UserScript(
                init_js,
                WebKit.UserContentInjectedFrames.TOP_FRAME,
                WebKit.UserScriptInjectionTime.START,
                None,
                None,
            )
            ucm.add_script(script)

            data_dir = str(get_data_dir() / "webkit_data")
            cache_dir = str(get_data_dir() / "webkit_cache")
            try:
                net_session = WebKit.NetworkSession.new(data_dir, cache_dir)
                self.webview = WebKit.WebView(
                    network_session=net_session, user_content_manager=ucm
                )
            except Exception:
                self.webview = WebKit.WebView(user_content_manager=ucm)

            self.webview.set_background_color(rgba)
            settings = self.webview.get_settings()
            settings.set_enable_javascript(True)
            settings.set_enable_webgl(True)
            settings.set_allow_file_access_from_file_urls(True)
            settings.set_enable_developer_extras(dev_mode)
            if hasattr(settings, "set_enable_webaudio"):
                settings.set_enable_webaudio(True)
            if hasattr(settings, "set_enable_page_cache"):
                settings.set_enable_page_cache(False)
            if hasattr(settings, "set_media_playback_requires_user_gesture"):
                settings.set_media_playback_requires_user_gesture(False)
            if hasattr(settings, "set_hardware_acceleration_policy"):
                settings.set_hardware_acceleration_policy(
                    WebKit.HardwareAccelerationPolicy.ALWAYS
                )

            self.webview.connect("context-menu", lambda *args: not dev_mode)
            self.webview.connect("decide-policy", self.on_decide_policy)

            self.set_child(self.webview)
            self.connect("notify::fullscreened", self.on_fullscreen_changed)
            self.webview.load_uri(GAME_HTML.as_uri())

            if start_fullscreen:
                self.fullscreen()

        def on_decide_policy(self, _webview, decision, decision_type):
            if decision_type == WebKit.PolicyDecisionType.NAVIGATION_ACTION:
                uri = decision.get_navigation_action().get_request().get_uri() or ""
                if not uri.startswith("file://") and uri not in ("about:blank", ""):
                    decision.ignore()
                    return True
            elif decision_type == WebKit.PolicyDecisionType.NEW_WINDOW_ACTION:
                decision.ignore()
                return True
            return False

        def on_fullscreen_changed(self, *_args):
            self.is_fullscreen = bool(self.is_fullscreened())

        def on_native_msg(self, _ucm, js_result):
            try:
                raw = (
                    js_result.get_js_value().to_string()
                    if hasattr(js_result, "get_js_value")
                    else js_result.to_string()
                )
                payload = json.loads(raw)
            except Exception:
                return
            action = payload.get("action")
            if action == "save":
                write_save_data(payload.get("data", {}))
            elif action == "toggle_fullscreen":
                if self.is_fullscreen:
                    self.unfullscreen()
                else:
                    self.fullscreen()
            elif action == "quit":
                self.get_application().quit()

    class PathOfThornsApp4(Gtk.Application):
        def __init__(self):
            super().__init__(application_id=APP_ID)
            self.win = None

        def do_activate(self):
            if self.win is None:
                self.win = PathOfThornsWindow4(self)
            self.win.present()

    try:
        PathOfThornsApp4().run([])
        return True, "OK"
    except Exception as exc:
        return False, f"{type(exc).__name__}: {exc}"


def launch_qt(binding: str, start_fullscreen: bool = False, dev_mode: bool = False) -> tuple[bool, str]:
    ok, status = probe_qt(binding)
    if not ok:
        return False, status
    try:
        QtCore = __import__(f"{binding}.QtCore", fromlist=["Qt", "QUrl"])
        QtGui = __import__(f"{binding}.QtGui", fromlist=["QColor", "QIcon"])
        QtWebCore = __import__(
            f"{binding}.QtWebEngineCore", fromlist=["QWebEnginePage", "QWebEngineScript"]
        )
        QtWebWidgets = __import__(
            f"{binding}.QtWebEngineWidgets", fromlist=["QWebEngineView"]
        )
        QtWidgets = __import__(
            f"{binding}.QtWidgets", fromlist=["QApplication", "QMainWindow"]
        )
    except Exception as exc:
        return False, f"{type(exc).__name__}: {exc}"

    Qt = QtCore.Qt
    QUrl = QtCore.QUrl
    QColor = QtGui.QColor
    QIcon = QtGui.QIcon
    QWebEnginePage = QtWebCore.QWebEnginePage
    QWebEngineScript = QtWebCore.QWebEngineScript
    QWebEngineView = QtWebWidgets.QWebEngineView
    QApplication = QtWidgets.QApplication
    QMainWindow = QtWidgets.QMainWindow

    qt_app = QApplication(sys.argv)
    qt_app.setApplicationName(APP_NAME)
    if hasattr(qt_app, "setDesktopFileName"):
        qt_app.setDesktopFileName(APP_SLUG)

    win = QMainWindow()
    win.setWindowTitle(APP_NAME)
    win.resize(1280, 720)
    if ICON_PNG.is_file():
        win.setWindowIcon(QIcon(str(ICON_PNG)))

    class NativePage(QWebEnginePage):
        def acceptNavigationRequest(self, url, nav_type, is_main_frame):
            return url.isLocalFile() or url.toString() in ("about:blank", "")

        def javaScriptConsoleMessage(self, level, message, line_number, source_id):
            if message.startswith("__POT_MSG__:"):
                try:
                    payload = json.loads(message[len("__POT_MSG__:"):])
                    action = payload.get("action")
                    if action == "save":
                        write_save_data(payload.get("data", {}))
                    elif action == "toggle_fullscreen":
                        if win.isFullScreen():
                            win.showNormal()
                        else:
                            win.showFullScreen()
                    elif action == "quit":
                        qt_app.quit()
                except Exception:
                    pass

    view = QWebEngineView(win)
    page = NativePage(view)
    page.setBackgroundColor(QColor("#050713"))
    view.setPage(page)

    init_save = load_save_json()
    script = QWebEngineScript()
    script.setName("pot_native_bridge")
    inj = getattr(
        getattr(QWebEngineScript, "InjectionPoint", QWebEngineScript),
        "DocumentCreation",
    )
    world = getattr(
        getattr(QWebEngineScript, "ScriptWorldId", QWebEngineScript),
        "MainWorld",
    )
    script.setInjectionPoint(inj)
    script.setWorldId(world)
    script.setSourceCode(
        "window.__POT_NATIVE__ = true;\n"
        f"window.__POT_INITIAL_SAVE__ = {json.dumps(init_save)};\n"
        "window.__POT_QT_BRIDGE__ = { handleMessage: (s) => console.log('__POT_MSG__:' + s) };\n"
    )
    page.scripts().insert(script)

    if not dev_mode:
        ctx_policy = getattr(getattr(Qt, "ContextMenuPolicy", Qt), "NoContextMenu")
        view.setContextMenuPolicy(ctx_policy)

    view.load(QUrl.fromLocalFile(str(GAME_HTML)))
    win.setCentralWidget(view)
    if start_fullscreen:
        win.showFullScreen()
    else:
        win.show()

    try:
        exec_fn = getattr(qt_app, "exec", None) or qt_app.exec_
        exec_fn()
        return True, "OK"
    except Exception as exc:
        return False, f"{type(exc).__name__}: {exc}"


def _run_app_process(cmd: list[str]) -> bool:
    start = time.monotonic()
    try:
        res = subprocess.run(cmd, check=False)
    except OSError:
        return False
    elapsed = time.monotonic() - start
    return res.returncode == 0 or elapsed >= 2.0


def launch_chromium_app(start_fullscreen: bool = False) -> tuple[bool, str]:
    found = find_chromium_app_cmd()
    if not found:
        return False, "not found"
    label, base_cmd = found
    profile_dir = get_data_dir() / "app_profile"
    profile_dir.mkdir(parents=True, exist_ok=True)
    cmd = base_cmd + [
        f"--app={GAME_HTML.as_uri()}",
        f"--user-data-dir={profile_dir}",
        f"--class={APP_ID}",
        "--window-size=1280,720",
        "--no-first-run",
        "--no-default-browser-check",
        "--password-store=basic",
        "--disable-sync",
        "--disable-extensions",
        "--disable-background-networking",
        "--disable-component-update",
        "--disable-default-apps",
        "--disable-translate",
        "--autoplay-policy=no-user-gesture-required",
    ]
    if start_fullscreen:
        cmd.append("--start-fullscreen")
    if _run_app_process(cmd):
        return True, f"OK ({label})"
    return False, f"failed to start ({label})"


def launch_epiphany_app(start_fullscreen: bool = False) -> tuple[bool, str]:
    exe = shutil.which("epiphany")
    if not exe:
        return False, "not found"
    profile_dir = get_data_dir() / "epiphany_profile"
    profile_dir.mkdir(parents=True, exist_ok=True)
    cmd = [exe, "--application-mode", f"--profile={profile_dir}", GAME_HTML.as_uri()]
    if _run_app_process(cmd):
        return True, "OK (epiphany)"
    return False, "failed to start (epiphany)"


def launch_firefox_app(start_fullscreen: bool = False) -> tuple[bool, str]:
    found = find_firefox_cmd()
    if not found:
        return False, "not found"
    label, base_cmd = found
    profile_dir = get_data_dir() / "firefox_profile"
    chrome_dir = profile_dir / "chrome"
    chrome_dir.mkdir(parents=True, exist_ok=True)

    user_js = profile_dir / "user.js"
    user_js.write_text(
        'user_pref("toolkit.legacyUserProfileCustomizations.stylesheets", true);\n'
        'user_pref("browser.tabs.inTitlebar", 0);\n'
        'user_pref("browser.shell.checkDefaultBrowser", false);\n'
        'user_pref("browser.aboutwelcome.enabled", false);\n'
        'user_pref("trailhead.firstrun.didSeeAboutWelcome", true);\n'
        'user_pref("browser.startup.homepage_override.mstone", "ignore");\n'
        'user_pref("browser.newtabpage.enabled", false);\n'
        'user_pref("datareporting.policy.dataSubmissionEnabled", false);\n'
        'user_pref("datareporting.healthreport.uploadEnabled", false);\n'
        'user_pref("app.normandy.enabled", false);\n'
        'user_pref("media.autoplay.default", 0);\n',
        encoding="utf-8",
    )

    user_chrome = chrome_dir / "userChrome.css"
    user_chrome.write_text(
        "#TabsToolbar, #nav-bar, #PersonalToolbar, #sidebar-box, #sidebar-splitter {\n"
        "  visibility: collapse !important;\n"
        "}\n",
        encoding="utf-8",
    )

    mode_flag = "--kiosk" if start_fullscreen else "--new-window"
    cmd = base_cmd + ["--no-remote", "--profile", str(profile_dir), mode_flag, GAME_HTML.as_uri()]
    if _run_app_process(cmd):
        return True, f"OK ({label})"
    return False, f"failed to start ({label})"


def show_missing_deps_error(details: list[str]) -> None:
    detail_block = "\n".join(f"  • {d}" for d in details)
    msg = (
        f"{APP_NAME} v{APP_VERSION} could not find a desktop webview runtime "
        "or supported standalone app browser.\n\n"
        "Checks performed:\n"
        f"{detail_block}\n\n"
        "Install WebKit2GTK for the native OS window:\n\n"
        "Arch / CachyOS / Manjaro:\n"
        "  sudo pacman -S python-gobject webkit2gtk-4.1 gst-plugins-good\n\n"
        "Fedora:\n"
        "  sudo dnf install python3-gobject webkit2gtk4.1 gstreamer1-plugins-good\n\n"
        "Ubuntu / Debian / Mint / Pop!_OS:\n"
        "  sudo apt install python3-gi gir1.2-webkit2-4.1 gstreamer1.0-plugins-good\n"
    )
    print(msg, file=sys.stderr)
    if shutil.which("zenity"):
        subprocess.run(["zenity", "--error", "--title", APP_NAME, "--text", msg], check=False)
    elif shutil.which("kdialog"):
        subprocess.run(["kdialog", "--error", msg, "--title", APP_NAME], check=False)


def main() -> int:
    args = sys.argv[1:]
    if "--diag" in args:
        return run_diagnostics()
    if "--version" in args:
        print(f"{APP_NAME} v{APP_VERSION}")
        return 0
    if not GAME_HTML.is_file():
        print(f"Error: Game asset missing at {GAME_HTML}", file=sys.stderr)
        return 1

    start_fs = "--fullscreen" in args
    dev_mode = "--dev" in args
    native_only = "--native-only" in args

    attempts: list[str] = []

    for label, fn in (
        ("GTK3/WebKit2", lambda: launch_gtk3(start_fs, dev_mode)),
        ("GTK4/WebKit6", lambda: launch_gtk4(start_fs, dev_mode)),
        ("PyQt6", lambda: launch_qt("PyQt6", start_fs, dev_mode)),
        ("PySide6", lambda: launch_qt("PySide6", start_fs, dev_mode)),
        ("PyQt5", lambda: launch_qt("PyQt5", start_fs, dev_mode)),
    ):
        ok, info = fn()
        if ok:
            return 0
        attempts.append(f"{label}: {info}")

    if not native_only:
        for label, fn in (
            ("Chromium app window", lambda: launch_chromium_app(start_fs)),
            ("Epiphany app window", lambda: launch_epiphany_app(start_fs)),
            ("Firefox app window", lambda: launch_firefox_app(start_fs)),
        ):
            ok, info = fn()
            if ok:
                return 0
            attempts.append(f"{label}: {info}")

    show_missing_deps_error(attempts)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
