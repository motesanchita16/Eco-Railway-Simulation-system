# main.py
import threading
import time
from modules.simulator import TrainSimulator
from modules.gui import RailwayGUI
from modules.eco_mode import EcoMode

def main():
    # Create eco mode manager
    eco = EcoMode()

    # Create simulator (logic) and GUI
    sim = TrainSimulator(eco_mode=eco)
    gui = RailwayGUI(simulator=sim, eco_mode=eco)

    # Start simulator background thread
    sim_thread = threading.Thread(target=sim.run, daemon=True)
    sim_thread.start()

    # Start GUI mainloop (blocks)
    gui.start()

if __name__ == "__main__":
    main()
