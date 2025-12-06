# modules/signals.py
from PIL import Image, ImageTk
import os

ASSETS_DIR = os.path.join(os.path.dirname(__file__), "..", "assets")

def load_image(name, size=None):
    path = os.path.join(ASSETS_DIR, name)
    try:
        img = Image.open(path)
        if size is not None:
            img = img.resize(size, Image.ANTIALIAS)
        return ImageTk.PhotoImage(img)
    except Exception:
        return None

class Signals:
    """
    Very lightweight signal helper to return a color or image for a block's signal.
    """
    def __init__(self):
        # attempt to load images; if fail, GUI will use colored ovals/text
        self.green = load_image("green_signal.png", size=(24,24))
        self.yellow = load_image("yellow_signal.png", size=(24,24))
        self.red = load_image("red_signal.png", size=(24,24))
