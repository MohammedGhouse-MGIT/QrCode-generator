<div align="center">

# QR Studio

### A little link, ready to scan.

Create beautiful QR codes as you type. Preview instantly, pick your colors, and export a crisp PNG — all from a small Python desktop app.

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-9AF05C?style=for-the-badge)
![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-202735?style=for-the-badge)

</div>

---

## A fresh QR, in real time

Paste a website, jot down a message, or enter any text. QR Studio refreshes the preview while you type, with a short debounce so it stays smooth. Save a high-resolution PNG whenever it looks right.

### Highlights

- **Live preview** — see your code update as you edit.
- **Any text or URL** — encode links, notes, contact snippets, Wi-Fi strings, and more.
- **Choose your colors** — personalize both the modules and background.
- **Four correction levels** — trade QR density for resilience to damage.
- **Crisp PNG export** — download a clean image at the QR's native resolution.
- **Local and private** — generation happens on your computer; content is never uploaded.
- **No API keys or account** — install the dependencies and go.

<img src="https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSOvKPG92gEOzGn5E_piUhzItYXc4WCZE1wyiu8JMgbVw&s=10"
     alt="Image"
     width="400">


## Quick start

### 1. Get the code

```bash
git clone https://github.com/YOUR-USERNAME/qr-studio.git
cd qr-studio
```

Or download this repository as a ZIP and extract it.

### 2. Create an environment (recommended)

```bash
python -m venv .venv
```

Activate it:

```bash
# Windows PowerShell
.venv\Scripts\Activate.ps1

# macOS / Linux
source .venv/bin/activate
```

### 3. Install and launch

```bash
python -m pip install -r requirements.txt
python app.py
```

Python 3.10 or newer is recommended. The app uses Tkinter for its desktop window; Tkinter is included with most standard Python installers. On some Linux distributions, install the `python3-tk` OS package if it is missing.

## How to use

1. Enter or paste content in the left panel.
2. Watch the QR preview refresh automatically.
3. Optionally select an error-correction level or custom foreground and background colors.
4. Choose **Save PNG** and pick where to store the image.

The color picker remembers the current colors while the app is open. For the easiest scanning, use a dark foreground on a light background and keep strong contrast.

## Error correction

QR Studio supports the standard QR error-correction levels:

| Level | Approximate recovery | Good for |
|:--|:--|:--|
| L — Low | 7% | Short, compact codes |
| M — Medium | 15% | Everyday use |
| Q — Quartile | 25% | A little extra durability |
| H — High | 30% | Greater damage tolerance |

Higher correction levels add redundancy and can make the QR code denser. Capacity depends on the content and correction level.

## Repository layout

```text
qr-studio/
├── app.py            # Desktop application
├── requirements.txt  # Python dependencies
├── LICENSE           # MIT license
└── README.md
```

## Troubleshooting

**`No module named 'qrcode'` or `'PIL'`**

Install project dependencies with `python -m pip install -r requirements.txt` using the same Python environment that launches the app.

**Tkinter is missing**

Use the official Python installer on Windows or macOS. On Debian or Ubuntu, install Tkinter with `sudo apt install python3-tk`.

**The preview looks too small or large when scanned**

The exported PNG is saved at its original, high-resolution size. Try increasing display or print size and use a darker foreground with a lighter background.

## Contributing

Ideas and pull requests are welcome. For a new feature, please open an issue first so we can talk through the simplest useful version.

## License

This project is available under the [MIT License](LICENSE).

<div align="center">

Made with Python · Built for quick sharing

</div>
