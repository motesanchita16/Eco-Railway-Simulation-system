# modules/simulator.py
import time
import threading

class TrainSimulator:
    """
    Controls train position, block occupancy, and notifies EcoMode.
    This class runs in background thread and updates state which GUI reads.
    """
    def __init__(self, eco_mode):
        # Link to EcoMode manager 
        self.eco_mode = eco_mode

        # Track settings (3 blocks horizontally)
        self.block_width = 200
        self.track_padding = 50

        # Train state
        self.train_x = 0  
        self.train_length = 60
        self.direction = 1  

        # Speeds 
        self.normal_speed = 4.0
        self.eco_speed = 1.6 

        # Simulation control
        self.running = True
        self.update_interval = 0.03 

        self.blocks = [False, False, False] 

        self.reset_position()

    def reset_position(self):
        self.train_x = self.track_padding - self.train_length
        self.direction = 1

    def get_block_index_for_x(self, x):
        """
        Return block index (0..2) depending on train's middle x.
        """
        mid = x + self.train_length / 2
        for i in range(3):
            start = self.track_padding + i * self.block_width
            end = start + self.block_width
            if start <= mid < end:
                return i

        return None

    def update_blocks(self):

        self.blocks = [False, False, False]
        idx = self.get_block_index_for_x(self.train_x)
        if idx is not None:
            self.blocks[idx] = True

    def run(self):
        """
        Main loop for updating train position and eco-mode state.
        """
        while self.running:
            
            idx = self.get_block_index_for_x(self.train_x)
            if idx is None:
               
                blocks_empty = all(not b for b in self.blocks)
                self.eco_mode.set_mode(blocks_empty)
            else:
                ahead_empty = True
                for j in range(idx+1, idx+3):
                    if 0 <= j < 3 and self.blocks[j]:
                        ahead_empty = False
                self.eco_mode.set_mode(ahead_empty)

            # Choose speed
            speed = self.eco_mode.eco_speed if self.eco_mode.is_eco_on() else self.normal_speed

            # Move train
            self.train_x += self.direction * speed

            self.update_blocks()

            right_end = self.track_padding + 3 * self.block_width
            left_start = self.track_padding - self.train_length
            if self.train_x > right_end:
                self.direction = -1
                self.train_x = right_end
            elif self.train_x < left_start:
                self.direction = 1
                self.train_x = left_start

            # Let eco_mode compute energy stats for this tick
            self.eco_mode.record_usage(speed)

            time.sleep(self.update_interval)

    # API helpers for GUI to get state
    def get_train_x(self):
        return self.train_x

    def get_blocks(self):
        return list(self.blocks)

    def stop(self):
        self.running = False
