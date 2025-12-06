# modules/eco_mode.py
import time
from collections import deque

class EcoMode:
    """
    Encapsulates eco-mode logic and energy calculations.
    This class is thread-safe enough for our simple use-case.
    """

    def __init__(self):
        self._eco = False
        self.eco_speed = 1.6
        self.normal_speed_equivalent_energy_factor = 0.12  
        self.carbon_factor = 0.07 

        # Rolling stats
        self.total_energy = 0.0
        self.total_carbon = 0.0

        # track recent history 
        self.history = deque(maxlen=500)  

        self.normal_speed_baseline = 4.0

    def set_mode(self, on: bool):
        self._eco = bool(on)

    def is_eco_on(self):
        return self._eco

    def calculate_energy(self, speed):
        """
        Convert speed (pixels/tick) -> energy units for this tick
        """
        return speed * self.normal_speed_equivalent_energy_factor

    def calculate_carbon(self, energy):
        return energy * self.carbon_factor

    def record_usage(self, speed):
        """
        Called every simulation tick to record instantaneous usage.
        """
        energy = self.calculate_energy(speed)
        carbon = self.calculate_carbon(energy)
        self.total_energy += energy
        self.total_carbon += carbon
        self.history.append((time.time(), speed, energy, carbon))

    def get_totals(self):
        return {
            "energy": self.total_energy,
            "carbon": self.total_carbon
        }

    def estimate_savings(self):
        """
        Estimate savings by comparing actual usage vs baseline usage had the train run at normal baseline speed.
        This returns cumulative saved energy and saved carbon.
        """
        baseline_energy = 0.0
        for _, _, _, _ in self.history:
            
            pass

        baseline_energy_per_tick = self.normal_speed_baseline * self.normal_speed_equivalent_energy_factor
        ticks = len(self.history) if len(self.history) > 0 else 1
        baseline_total_recent = baseline_energy_per_tick * ticks
        actual_recent = sum(e for (_, _, e, _) in list(self.history))
        energy_saved_recent = max(0.0, baseline_total_recent - actual_recent)

        carbon_saved_recent = energy_saved_recent * self.carbon_factor

      
        avg_energy_tick = (sum(e for (_, _, e, _) in self.history) / ticks) if ticks else self.normal_speed_equivalent_energy_factor
        lifetime_ticks_est = self.total_energy / avg_energy_tick if avg_energy_tick else 0.0
        lifetime_baseline = lifetime_ticks_est * baseline_energy_per_tick
        lifetime_saved = max(0.0, lifetime_baseline - self.total_energy)
        lifetime_carbon_saved = lifetime_saved * self.carbon_factor

        return {
            "recent_energy_saved": energy_saved_recent,
            "recent_carbon_saved": carbon_saved_recent,
            "lifetime_energy_saved_est": lifetime_saved,
            "lifetime_carbon_saved_est": lifetime_carbon_saved
        }

    def get_history(self):
        return list(self.history)
