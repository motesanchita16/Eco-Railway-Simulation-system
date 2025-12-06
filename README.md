# Automatic Railway Simulator — Energy Optimization (Advanced)

## Description
This is an advanced simulation of an automatic railway signaling system that includes an **Eco Mode (Train Energy Optimization)**. When the track ahead is clear, the simulator switches to Eco Mode: the train glides slower, energy usage lowers, and the GUI shows an Eco leaf icon plus energy & carbon stats.

## Features
- 3-block track simulation
- Smooth train animation (left-right back-and-forth)
- Block occupancy detection and signals (red/yellow/green)
- Eco Mode detection when future blocks are empty
- Energy & carbon estimation and recent/lifetime savings display
- Fallback drawing if image assets are missing

## How to run
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
