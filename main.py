"""YT MP3 Downloader – prosta aplikacja okienkowa do pobierania z YouTube muzyki (MP3)
lub teledysków (MP4).

Autor: MatiMajefffa

Wymaga: yt-dlp (pip), FFmpeg (konwersja do MP3), zalecane Deno (runtime JS dla YouTube).
"""

import json
import queue
import shutil
import sys
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, ttk

import yt_dlp

__author__ = "MatiMajefffa"
__version__ = "1.0"

APP_NAME = "YT MP3 Downloader"
APP_TITLE = f"{APP_NAME} – by {__author__}"
CONFIG_FILE = Path.home() / ".yt_mp3_downloader.json"
DEFAULT_FOLDER = Path.home() / "Music"

def resource_path(name: str) -> Path:
    """Ścieżka do pliku obok main.py – działa też w .exe z PyInstallera."""
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    return base / name


COLOR_OK = "#1e7e34"
COLOR_ERR = "#c0392b"
COLOR_INFO = "#2c3e50"


# ---------------------------------------------------------------- konfiguracja
def load_config() -> dict:
    try:
        return json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def save_config(cfg: dict) -> None:
    try:
        CONFIG_FILE.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
    except OSError:
        pass


# -------------------------------------------------------------- pobieranie
class Downloader:
    """Uruchamia yt-dlp w osobnym wątku i wysyła zdarzenia do kolejki GUI."""

    def __init__(self, events: queue.Queue):
        self.events = events
        self.done_titles: list[str] = []
        self.fmt = "mp3"

    def _emit(self, kind: str, **data):
        self.events.put((kind, data))

    def _progress_hook(self, d: dict):
        info = d.get("info_dict") or {}
        title = info.get("title", "")
        idx, total = info.get("playlist_index"), info.get("n_entries")
        prefix = f"[{idx}/{total}] " if idx and total else ""

        if d["status"] == "downloading":
            size = d.get("total_bytes") or d.get("total_bytes_estimate")
            pct = d.get("downloaded_bytes", 0) / size * 100 if size else None
            self._emit("progress", percent=pct, text=f"{prefix}Pobieranie: {title}")
        elif d["status"] == "finished":
            what = "Konwersja do MP3" if self.fmt == "mp3" else "Przetwarzanie wideo"
            self._emit("converting", text=f"{prefix}{what}: {title}")

    def _postprocessor_hook(self, d: dict):
        if d["status"] == "finished" and d.get("postprocessor") == "MoveFiles":
            title = (d.get("info_dict") or {}).get("title", "?")
            self.done_titles.append(title)
            self._emit("track_done", title=title)

    def run(self, url: str, folder: str, whole_playlist: bool, fmt: str = "mp3"):
        self.fmt = fmt
        opts = {
            "outtmpl": str(Path(folder) / "%(title)s.%(ext)s"),
            "noplaylist": not whole_playlist,
            "ignoreerrors": "only_download",  # błąd jednego utworu nie przerywa playlisty
            "writethumbnail": True,
            "progress_hooks": [self._progress_hook],
            "postprocessor_hooks": [self._postprocessor_hook],
            "quiet": True,
            "no_warnings": True,
        }
        if fmt == "mp3":
            opts["format"] = "bestaudio/best"
            opts["postprocessors"] = [
                {"key": "FFmpegExtractAudio", "preferredcodec": "mp3", "preferredquality": "0"},
                {"key": "FFmpegMetadata"},
                {"key": "EmbedThumbnail"},
            ]
        else:  # mp4 z teledyskiem
            opts["format"] = "bv*+ba/b"
            # H.264 + AAC = MP4, który otworzy się na każdym telefonie, TV i odtwarzaczu
            opts["format_sort"] = ["vcodec:h264", "res", "acodec:m4a"]
            opts["merge_output_format"] = "mp4"
            opts["postprocessors"] = [
                {"key": "FFmpegMetadata"},
                {"key": "EmbedThumbnail"},
            ]
        try:
            with yt_dlp.YoutubeDL(opts) as ydl:
                ydl.download([url])
        except yt_dlp.utils.DownloadError as e:
            self._emit("error", text=str(e).replace("ERROR: ", ""))
            return
        except Exception as e:  # noqa: BLE001 – pokazujemy każdy błąd w GUI
            self._emit("error", text=f"Nieoczekiwany błąd: {e}")
            return
        self._emit("all_done", titles=self.done_titles)


# --------------------------------------------------------------------- GUI
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        self.geometry("560x390")
        self.minsize(480, 370)
        self.last_fmt = "mp3"
        self.resizable(True, False)
        self._set_icon()

        self.cfg = load_config()
        self.events: queue.Queue = queue.Queue()
        self.worker: threading.Thread | None = None

        self._build_ui()
        self._check_ffmpeg()
        self.after(100, self._poll_events)

    # ---- ikona
    def _set_icon(self):
        if sys.platform == "win32":
            # własna ikona na pasku zadań zamiast ikony Pythona
            try:
                import ctypes
                ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("ytmp3.downloader")
            except Exception:  # noqa: BLE001
                pass
            ico = resource_path("icon.ico")
            if ico.exists():
                try:
                    self.iconbitmap(default=str(ico))
                    return
                except tk.TclError:
                    pass
        png = resource_path("icon.png")
        if png.exists():
            try:
                self._icon_img = tk.PhotoImage(file=str(png))
                self.iconphoto(True, self._icon_img)
            except tk.TclError:
                pass

    # ---- budowa okna
    def _build_ui(self):
        style = ttk.Style(self)
        if "vista" in style.theme_names():
            style.theme_use("vista")
        style.configure("Big.TButton", font=("Segoe UI", 11, "bold"), padding=8)

        root = ttk.Frame(self, padding=16)
        root.pack(fill="both", expand=True)
        root.columnconfigure(0, weight=1)

        # komunikat u góry
        self.status = tk.Label(root, text="Wklej link i wybierz folder.", anchor="w",
                               font=("Segoe UI", 10, "bold"), fg=COLOR_INFO,
                               wraplength=520, justify="left")
        self.status.grid(row=0, column=0, columnspan=2, sticky="we", pady=(0, 12))

        # link
        ttk.Label(root, text="Link z YouTube (utwór lub playlista):").grid(row=1, column=0, sticky="w")
        self.url_var = tk.StringVar()
        self.url_entry = ttk.Entry(root, textvariable=self.url_var)
        self.url_entry.grid(row=2, column=0, columnspan=2, sticky="we", pady=(2, 10))
        self.url_entry.bind("<Return>", lambda _e: self.start_download())
        self._add_paste_menu(self.url_entry)

        # folder
        ttk.Label(root, text="Folder docelowy:").grid(row=3, column=0, sticky="w")
        self.folder_var = tk.StringVar(value=self.cfg.get("folder", str(DEFAULT_FOLDER)))
        ttk.Entry(root, textvariable=self.folder_var).grid(row=4, column=0, sticky="we", pady=(2, 8))
        ttk.Button(root, text="Wybierz…", command=self.choose_folder).grid(
            row=4, column=1, padx=(8, 0), pady=(2, 8))

        # format
        fmt_frame = ttk.Frame(root)
        fmt_frame.grid(row=5, column=0, columnspan=2, sticky="w", pady=(0, 4))
        ttk.Label(fmt_frame, text="Format:").pack(side="left", padx=(0, 10))
        self.format_var = tk.StringVar(value=self.cfg.get("format", "mp3"))
        ttk.Radiobutton(fmt_frame, text="MP3 – sama muzyka", value="mp3",
                        variable=self.format_var).pack(side="left", padx=(0, 16))
        ttk.Radiobutton(fmt_frame, text="MP4 – z teledyskiem", value="mp4",
                        variable=self.format_var).pack(side="left")

        # opcja playlisty
        self.playlist_var = tk.BooleanVar(value=self.cfg.get("playlist", True))
        ttk.Checkbutton(root, text="Jeśli link jest z playlisty – pobierz całą playlistę",
                        variable=self.playlist_var).grid(row=6, column=0, columnspan=2, sticky="w")

        # pasek postępu + opis
        self.progress = ttk.Progressbar(root, mode="determinate", maximum=100)
        self.progress.grid(row=7, column=0, columnspan=2, sticky="we", pady=(12, 2))
        self.progress_text = ttk.Label(root, text="", foreground="#555")
        self.progress_text.grid(row=8, column=0, columnspan=2, sticky="w")

        # przycisk
        self.btn = ttk.Button(root, text="Pobierz", style="Big.TButton", command=self.start_download)
        self.btn.grid(row=9, column=0, columnspan=2, sticky="we", pady=(12, 0))

        # stopka z autorem
        ttk.Label(root, text=f"{APP_NAME} v{__version__}  •  © 2026 {__author__}",
                  foreground="#888", font=("Segoe UI", 8)).grid(
            row=10, column=0, columnspan=2, pady=(10, 0))

        self.url_entry.focus_set()

    def _add_paste_menu(self, entry: ttk.Entry):
        menu = tk.Menu(self, tearoff=0)
        menu.add_command(label="Wklej", command=lambda: entry.event_generate("<<Paste>>"))
        menu.add_command(label="Wyczyść", command=lambda: self.url_var.set(""))
        entry.bind("<Button-3>", lambda e: menu.tk_popup(e.x_root, e.y_root))

    # ---- akcje
    def _check_ffmpeg(self):
        if not shutil.which("ffmpeg"):
            self.set_status("Nie znaleziono FFmpeg – zainstaluj: winget install Gyan.FFmpeg "
                            "i uruchom aplikację ponownie.", COLOR_ERR)
            self.btn.state(["disabled"])

    def choose_folder(self):
        folder = filedialog.askdirectory(initialdir=self.folder_var.get() or str(Path.home()),
                                         title="Wybierz folder na muzykę")
        if folder:
            self.folder_var.set(folder)

    def set_status(self, text: str, color: str = COLOR_INFO):
        self.status.config(text=text, fg=color)

    def start_download(self):
        if self.worker and self.worker.is_alive():
            return
        url = self.url_var.get().strip()
        folder = self.folder_var.get().strip()

        if not url.startswith(("http://", "https://")):
            self.set_status("Wklej poprawny link (zaczynający się od https://).", COLOR_ERR)
            return
        try:
            Path(folder).mkdir(parents=True, exist_ok=True)
        except OSError:
            self.set_status("Nie można utworzyć ani otworzyć wybranego folderu.", COLOR_ERR)
            return

        fmt = self.format_var.get()
        self.cfg.update(folder=folder, playlist=self.playlist_var.get(), format=fmt)
        save_config(self.cfg)
        self.last_fmt = fmt

        self.btn.state(["disabled"])
        self.btn.config(text="Pobieranie…")
        self.set_status("Łączenie z YouTube…")
        self._indeterminate(True)
        self.progress_text.config(text="")

        dl = Downloader(self.events)
        self.worker = threading.Thread(target=dl.run,
                                       args=(url, folder, self.playlist_var.get(), fmt),
                                       daemon=True)
        self.worker.start()

    def _indeterminate(self, on: bool):
        if on:
            self.progress.config(mode="indeterminate")
            self.progress.start(12)
        else:
            self.progress.stop()
            self.progress.config(mode="determinate")

    def _finish(self):
        self._indeterminate(False)
        self.btn.state(["!disabled"])
        self.btn.config(text="Pobierz")

    # ---- obsługa zdarzeń z wątku pobierania
    def _poll_events(self):
        try:
            while True:
                kind, data = self.events.get_nowait()
                self._handle(kind, data)
        except queue.Empty:
            pass
        self.after(100, self._poll_events)

    def _handle(self, kind: str, data: dict):
        if kind == "progress":
            if data["percent"] is None:
                if str(self.progress["mode"]) != "indeterminate":
                    self._indeterminate(True)
            else:
                self._indeterminate(False)
                self.progress["value"] = data["percent"]
            self.progress_text.config(text=data["text"])
            self.set_status("Pobieranie…")
        elif kind == "converting":
            self._indeterminate(True)
            self.progress_text.config(text=data["text"])
        elif kind == "track_done":
            self.set_status(f"✔ Pobrano: {data['title']}", COLOR_OK)
        elif kind == "all_done":
            self._finish()
            titles = data["titles"]
            self.progress["value"] = 100 if titles else 0
            self.progress_text.config(text="")
            if not titles:
                self.set_status("Nic nie zostało pobrane – sprawdź link "
                                "(prywatne filmy/playlisty nie działają).", COLOR_ERR)
            elif len(titles) == 1:
                what = "Piosenka została pobrana" if self.last_fmt == "mp3" else "Teledysk został pobrany"
                self.set_status(f"✔ {what}: {titles[0]}", COLOR_OK)
            else:
                what = "piosenek (MP3)" if self.last_fmt == "mp3" else "teledysków (MP4)"
                self.set_status(f"✔ Pobrano {len(titles)} {what} do: {self.folder_var.get()}",
                                COLOR_OK)
            self.url_var.set("")
        elif kind == "error":
            self._finish()
            self.progress["value"] = 0
            self.progress_text.config(text="")
            self.set_status(f"✖ Błąd: {data['text']}", COLOR_ERR)


if __name__ == "__main__":
    App().mainloop()
