"""Real-time QR Code Generator — a polished, dependency-light desktop app."""

from __future__ import annotations

import tkinter as tk
from tkinter import colorchooser, filedialog, messagebox, ttk
from tkinter import font as tkfont

try:
    import qrcode
    from PIL import Image, ImageColor, ImageDraw, ImageTk
except ImportError as exc:
    raise SystemExit(
        "Missing dependencies. Install them with: python -m pip install -r requirements.txt"
    ) from exc


BG = "#10131b"
PANEL = "#191e29"
PANEL_2 = "#202735"
TEXT = "#f4f6fb"
MUTED = "#9aa5b5"
ACCENT = "#9af05c"
ACCENT_DARK = "#7dc747"
PREVIEW_SIZE = 340


class QRGenerator:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("QR Studio — Real-time QR Generator")
        self.root.geometry("960x680")
        self.root.minsize(780, 590)
        self.root.configure(bg=BG)
        # Use a Tk font object to avoid Tcl parsing differences with multiword
        # font family names (notably on Windows installations).
        self.ui_font = tkfont.nametofont("TkDefaultFont").copy()
        self.ui_font.configure(size=10)
        self.root.option_add("*Font", self.ui_font)

        self.foreground = "#111827"
        self.background = "#ffffff"
        self.error_level = tk.StringVar(value="H — High")
        self.status = tk.StringVar(value="Ready when you are")
        self._image: Image.Image | None = None
        self._photo: ImageTk.PhotoImage | None = None
        self._after_id: str | None = None
        self._configure_styles()
        self._build_ui()
        self.text.bind("<KeyRelease>", self._schedule_update)
        self.text.bind("<<Paste>>", self._schedule_update)
        self.text.bind("<<Cut>>", self._schedule_update)
        self._update_qr()

    def _configure_styles(self) -> None:
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TCombobox", fieldbackground=PANEL_2, background=PANEL_2,
                        foreground=TEXT, arrowcolor=ACCENT, bordercolor=PANEL_2,
                        lightcolor=PANEL_2, darkcolor=PANEL_2, padding=8)
        style.map("TCombobox", fieldbackground=[("readonly", PANEL_2)],
                  foreground=[("readonly", TEXT)])

    def _build_ui(self) -> None:
        header = tk.Frame(self.root, bg=BG)
        header.pack(fill="x", padx=42, pady=(28, 18))
        # Use a plain Tk font family tuple; named multiword font strings are
        # parsed inconsistently by Tk on some Windows installations.
        tk.Label(header, text="QR", font=(self.ui_font, 18, "bold"), fg=ACCENT, bg=BG).pack(side="left")
        title = tk.Frame(header, bg=BG)
        title.pack(side="left", padx=(12, 0))
        tk.Label(title, text="QR STUDIO", font=(self.ui_font, 19, "bold"), fg=TEXT, bg=BG).pack(anchor="w")
        tk.Label(title, text="A little link, ready to scan.", font=(self.ui_font, 10), fg=MUTED, bg=BG).pack(anchor="w")
        tk.Label(header, text="LIVE PREVIEW  ●", font=(self.ui_font, 9, "bold"), fg=ACCENT, bg=BG).pack(side="right", pady=8)

        body = tk.Frame(self.root, bg=BG)
        body.pack(fill="both", expand=True, padx=42, pady=(0, 20))
        body.columnconfigure(0, weight=11, uniform="col")
        body.columnconfigure(1, weight=9, uniform="col")
        body.rowconfigure(0, weight=1)

        editor = tk.Frame(body, bg=PANEL, padx=22, pady=20)
        editor.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        tk.Label(editor, text="YOUR CONTENT", font=(self.ui_font, 9, "bold"), fg=MUTED, bg=PANEL).pack(anchor="w")
        tk.Label(editor, text="What should this QR open?", font=(self.ui_font, 16, "bold"), fg=TEXT, bg=PANEL).pack(anchor="w", pady=(5, 4))
        tk.Label(editor, text="Type a URL, message, Wi-Fi details, or anything else.", font=(self.ui_font, 9), fg=MUTED, bg=PANEL).pack(anchor="w", pady=(0, 13))

        text_wrap = tk.Frame(editor, bg=PANEL_2, padx=1, pady=1)
        text_wrap.pack(fill="both", expand=True)
        self.text = tk.Text(text_wrap, height=7, wrap="word", undo=True, bd=0,
                            bg=PANEL_2, fg=TEXT, insertbackground=ACCENT,
                            selectbackground="#46556b", padx=12, pady=11,
                            font=(self.ui_font, 11), relief="flat")
        self.text.pack(fill="both", expand=True)
        self.text.insert("1.0", "https://github.com/")

        tk.Label(editor, text="ERROR CORRECTION", font=(self.ui_font, 9, "bold"), fg=MUTED, bg=PANEL).pack(anchor="w", pady=(17, 7))
        ttk.Combobox(editor, textvariable=self.error_level,
                     values=("L — Low", "M — Medium", "Q — Quartile", "H — High"),
                     state="readonly").pack(fill="x")
        tk.Label(editor, text="Higher correction makes the code more resilient to damage.",
                 font=(self.ui_font, 8), fg=MUTED, bg=PANEL).pack(anchor="w", pady=(6, 0))

        preview = tk.Frame(body, bg=PANEL, padx=20, pady=20)
        preview.grid(row=0, column=1, sticky="nsew", padx=(12, 0))
        tk.Label(preview, text="YOUR QR CODE", font=(self.ui_font, 9, "bold"), fg=MUTED, bg=PANEL).pack(anchor="w")
        tk.Label(preview, text="Scan it. Share it.", font=(self.ui_font, 16, "bold"), fg=TEXT, bg=PANEL).pack(anchor="w", pady=(5, 14))
        self.canvas = tk.Canvas(preview, width=PREVIEW_SIZE, height=PREVIEW_SIZE,
                               bg="#252c38", highlightthickness=0, bd=0)
        self.canvas.pack(anchor="center", expand=True)
        self.canvas.create_text(PREVIEW_SIZE//2, PREVIEW_SIZE//2, text="Your QR appears here",
                                fill=MUTED, font=(self.ui_font, 11), tags="placeholder")
        self.status_label = tk.Label(preview, textvariable=self.status, font=(self.ui_font, 9), fg=MUTED, bg=PANEL)
        self.status_label.pack(anchor="w", pady=(13, 12))
        buttons = tk.Frame(preview, bg=PANEL)
        buttons.pack(fill="x")
        self._button(buttons, "⬇  Save PNG", self._save, primary=True).pack(side="left", fill="x", expand=True, padx=(0, 5))
        self._button(buttons, "◉  Colors", self._choose_colors).pack(side="left", padx=(5, 0))

        footer = tk.Frame(self.root, bg=BG)
        footer.pack(fill="x", padx=42, pady=(0, 15))
        tk.Label(footer, text="Made for the moments you need a quick, clean QR.",
                 font=(self.ui_font, 8), fg="#6f7a8c", bg=BG).pack(side="left")
        tk.Label(footer, text="PRIVATE BY DESIGN  ·  RUNS ON YOUR COMPUTER",
                 font=(self.ui_font, 8, "bold"), fg="#6f7a8c", bg=BG).pack(side="right")

    @staticmethod
    def _button(parent: tk.Widget, label: str, command, primary: bool = False) -> tk.Button:
        return tk.Button(parent, text=label, command=command,
                         bg=ACCENT if primary else PANEL_2,
                         fg="#152012" if primary else TEXT,
                         activebackground=ACCENT_DARK if primary else "#2b3545",
                         activeforeground=TEXT if not primary else "#152012",
                         relief="flat", bd=0, padx=13, pady=10,
                         font=(self.ui_font, 9, "bold"), cursor="hand2")

    def _schedule_update(self, _event=None) -> None:
        if self._after_id is not None:
            self.root.after_cancel(self._after_id)
        self._after_id = self.root.after(120, self._update_qr)

    def _update_qr(self) -> None:
        self._after_id = None
        content = self.text.get("1.0", "end-1c").strip()
        self.canvas.delete("qr")
        if not content:
            self._image = None
            self._photo = None
            self.canvas.itemconfigure("placeholder", text="Start typing to make a QR")
            self.status.set("Waiting for content")
            return
        correction = {"L": qrcode.constants.ERROR_CORRECT_L,
                      "M": qrcode.constants.ERROR_CORRECT_M,
                      "Q": qrcode.constants.ERROR_CORRECT_Q,
                      "H": qrcode.constants.ERROR_CORRECT_H}[self.error_level.get()[0]]
        qr = qrcode.QRCode(version=None, error_correction=correction,
                           box_size=10, border=4)
        qr.add_data(content)
        qr.make(fit=True)
        image = qr.make_image(fill_color=self.foreground, back_color=self.background).convert("RGB")
        self._image = image
        preview = image.resize((PREVIEW_SIZE, PREVIEW_SIZE), Image.Resampling.NEAREST)
        self._photo = ImageTk.PhotoImage(preview)
        self.canvas.itemconfigure("placeholder", text="")
        self.canvas.create_image(PREVIEW_SIZE//2, PREVIEW_SIZE//2, image=self._photo, tags="qr")
        self.status.set(f"{len(content):,} characters  ·  {qr.modules_count} × {qr.modules_count} modules")

    def _choose_colors(self) -> None:
        fg = colorchooser.askcolor(self.foreground, title="Choose QR color", parent=self.root)
        if fg and fg[1]:
            self.foreground = fg[1]
        bg = colorchooser.askcolor(self.background, title="Choose background color", parent=self.root)
        if bg and bg[1]:
            self.background = bg[1]
        self._update_qr()

    def _save(self) -> None:
        if self._image is None:
            messagebox.showinfo("Nothing to save", "Add some content first to create your QR code.", parent=self.root)
            return
        path = filedialog.asksaveasfilename(parent=self.root, title="Save your QR code",
                                            defaultextension=".png",
                                            filetypes=(("PNG image", "*.png"), ("All files", "*.*")),
                                            initialfile="qr-code.png")
        if path:
            self._image.save(path, format="PNG")
            self.status.set("QR saved successfully")


def main() -> None:
    root = tk.Tk()
    QRGenerator(root)
    root.mainloop()


if __name__ == "__main__":
    main()

