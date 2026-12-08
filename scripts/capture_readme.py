"""Capture actual Tk windows under an X11 display for README media.

Run with: xvfb-run -a -s '-screen 0 1280x800x24' python -m scripts.capture_readme
The database is temporary; no user's real reports are accessed.
"""

import tempfile
from pathlib import Path

from PIL import Image, ImageGrab

from riotracker.app import RioTracker
from riotracker.data import BEACHES
from riotracker.store import Store


OUTPUT = Path("docs/media")


def add_sample(store, beach, category, action, quantity, notes):
    lat, lon = BEACHES[beach]
    store.add(beach, category, action, quantity, lat, lon, notes)


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as directory:
        store = Store(directory)
        add_sample(store, "Copacabana", "Plástico", "Recolhimento declarado", 6,
                   "Garrafas recolhidas durante caminhada (exemplo)")
        add_sample(store, "Ipanema", "Metal", "Observação", 2,
                   "Latas próximas à faixa de areia (exemplo)")
        add_sample(store, "Leme", "Vidro", "Observação", 1,
                   "Fragmento de vidro observado (exemplo)")
        app = RioTracker(store)
        app.geometry("1100x750+0+0")
        app.update()
        frames = []
        for tab, filename in ((app.home, "panorama.png"),
                              (app.register, "novo-registro.png"),
                              (app.history, "historico.png")):
            app.tabs.select(tab)
            app.update()
            image = ImageGrab.grab(bbox=(0, 0, 1100, 750))
            image.save(OUTPUT / filename, optimize=True)
            frames.append(image.convert("RGB").quantize(colors=96,
                method=Image.Quantize.FASTOCTREE))
        frames[0].save(OUTPUT / "navegacao.gif", save_all=True,
                       append_images=frames[1:], duration=[1700, 1700, 1700],
                       loop=0, optimize=True, disposal=2)
        app._close()
    for path in sorted(OUTPUT.iterdir()):
        print(f"{path}: {path.stat().st_size} bytes")


if __name__ == "__main__":
    main()
