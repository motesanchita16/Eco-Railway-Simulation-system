# modules/gui.py
import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk
import os
import time
import math

from modules.signals import Signals

ASSETS_DIR = os.path.join(os.path.dirname(__file__), "..", "assets")

class RailwayGUI:
    """
    Tkinter GUI for Automatic Railway Simulator — Eco Mode.
    Displays track, train, signals, and energy dashboard.
    """

    def __init__(self, simulator, eco_mode):
        self.sim = simulator
        self.eco = eco_mode
        self.signals = Signals()

        # Tkinter root window
        self.root = tk.Tk()
        self.root.title("EcoRail-Intelligent Simulation System")
        self.root.geometry("880x420")
        self.root.resizable(False, False)

        # Canvas for track
        self.canvas = tk.Canvas(self.root, width=760, height=200, bg="#f3f3f3")
        self.canvas.place(x=20, y=20)

        # Dashboard frame (energy stats, buttons).
        self.info_frame = tk.Frame(self.root, width=840, height=160)
        self.info_frame.place(x=20, y=240)

        # Dashboard labels
        self.eco_label = tk.Label(self.info_frame, font=("Algerian", 14,))
        self.eco_label.grid(row=0, column=0, sticky="w", padx=8, pady=4)

        self.energy_label = tk.Label(self.info_frame, font=("Times New Roman", 12))
        self.energy_label.grid(row=1, column=0, sticky="w", padx=8, pady=2)

        self.carbon_label = tk.Label(self.info_frame, font=("Times New Roman", 12))
        self.carbon_label.grid(row=2, column=0, sticky="w", padx=8, pady=2)

        self.saving_label = tk.Label(self.info_frame, font=("Times New Roman", 11))
        self.saving_label.grid(row=1, column=1, sticky="w", padx=8, pady=2)

        # Energy bar
        self.energy_bar_canvas = tk.Canvas(self.info_frame, width=300, height=18, bg="#ffffff", bd=1, relief="sunken")
        self.energy_bar_canvas.grid(row=3, column=0, columnspan=2, padx=8, pady=8, sticky="w")

        self.energy_bar_text = tk.Label(self.info_frame, font=("Times New Roman", 10))
        self.energy_bar_text.grid(row=4, column=0, padx=8, pady=0, sticky="w")

        # Reset button
        self.reset_button = tk.Button(
            self.info_frame,
            text="Reset Train Position",
            command=self.reset_train,
            bg="#00cc66",       
            fg="black",        
            font=("Times New Roman", 12),
            relief="raised",   
            bd=1               
        )
        self.reset_button.grid(row=0, column=1, sticky="e", padx=8, pady=4)

        # Hover effect
        def on_enter(e):
            self.reset_button.config(bg="#00994d")

        def on_leave(e):
            self.reset_button.config(bg="#00cc66")

        self.reset_button.bind("<Enter>", on_enter)
        self.reset_button.bind("<Leave>", on_leave)


        # Load images
        self.train_img = self.load_image("train.png", (80, 40))
        self.leaf_img = self.load_image("leaf.png", (28, 28))

        # Canvas items
        self.train_item = None
        self.leaf_item = None
        self.signal_items = [None, None, None]

        # Draw static track
        self.draw_static_track()

        # Start GUI update loop
        self._update_gui_loop()

    def load_image(self, filename, size=None):
        path = os.path.join(ASSETS_DIR, filename)
        try:
            img = Image.open(path)
            if size:
                img = img.resize(size, Image.Resampling.LANCZOS)
            return ImageTk.PhotoImage(img)
        except Exception as e:
            print(f"[Image Load Error] {filename}: {e}")
            return None

    def draw_static_track(self):
        pad = self.sim.track_padding
        bw = self.sim.block_width
        for i in range(3):
            x1 = pad + i * bw
            x2 = x1 + bw
            self.canvas.create_rectangle(x1, 40, x2, 120, fill="#dddddd", outline="#999999")
            self.canvas.create_line(x2, 40, x2, 120, fill="#999999")
            sx = x1 + bw / 2
            sy = 24
            self.canvas.create_oval(sx-10, sy-10, sx+10, sy+10, fill="gray", tags=f"signal_bg_{i}")

    def draw_train(self, x):
        y = 80
        if self.train_item is None:
            if self.train_img:
                self.train_item = self.canvas.create_image(x, y, anchor="nw", image=self.train_img)
            else:
                self.train_item = self.canvas.create_rectangle(x, y-15, x+60, y+15, fill="#2b79c7", outline="#123")
        else:
            coords = self.canvas.coords(self.train_item)
            dx = x - coords[0] if coords else 0
            self.canvas.move(self.train_item, dx, 0)

    def draw_leaf(self, show):
        if show:
            if self.leaf_item is None:
                x, y = 12, 8
                if self.leaf_img:
                    self.leaf_item = self.canvas.create_image(x, y, anchor="nw", image=self.leaf_img)
                else:
                    self.leaf_item = self.canvas.create_oval(x, y, x+18, y+18, fill="#2ecc71", outline="")
        else:
            if self.leaf_item:
                self.canvas.delete(self.leaf_item)
                self.leaf_item = None

    def draw_signals(self, blocks):
        for i in range(3):
            sx = self.sim.track_padding + i * self.sim.block_width + self.sim.block_width / 2
            sy = 24
            color = "green"
            if blocks[i]:
                color = "red"
            elif i > 0 and blocks[i-1]:
                color = "yellow"

            img = getattr(self.signals, color, None)

            self.canvas.delete(f"signal_img_{i}")
            if img:
                self.canvas.create_image(sx-12, sy-12, anchor="nw", image=img, tags=f"signal_img_{i}")
            else:
                self.canvas.create_oval(sx-10, sy-10, sx+10, sy+10, fill=color, tags=f"signal_img_{i}")

    def update_dashboard(self):
        totals = self.eco.get_totals()
        savings = self.eco.estimate_savings()

        self.energy_label.config(text=f"Energy: {totals['energy']:.3f} units")
        self.carbon_label.config(text=f"Carbon: {totals['carbon']:.3f} units")
        self.saving_label.config(text=f"Recent Energy Saved: {savings['recent_energy_saved']:.3f} units")

        cap = max(1.0, totals['energy'] + savings['recent_energy_saved'])
        proportion = min(1.0, totals['energy'] / cap)
        w, h = 300, 18
        fill_w = int(proportion * w)

        self.energy_bar_canvas.delete("all")
        self.energy_bar_canvas.create_rectangle(0, 0, w, h, fill="#eee", outline="#ccc")
        self.energy_bar_canvas.create_rectangle(0, 0, fill_w, h, fill="#2b79c7", outline="")
        self.energy_bar_text.config(text=f"Lifetime Energy: {totals['energy']:.3f} | Recent Saved: {savings['recent_energy_saved']:.3f}")

    def reset_train(self):
        self.sim.reset_position()

    def _update_gui_loop(self):
        self.draw_train(self.sim.get_train_x())
        self.draw_leaf(self.eco.is_eco_on())
        self.draw_signals(self.sim.get_blocks())

        if self.eco.is_eco_on():
            self.eco_label.config(text="🌿 ECO MODE ON", fg="#2a9d37")
        else:
            self.eco_label.config(text="Normal Mode", fg="#333333")

        self.update_dashboard()
        self.root.after(int(self.sim.update_interval * 1000), self._update_gui_loop)

    def start(self):
        self.root.mainloop()