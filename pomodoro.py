import threading
import time
from tkinter import messagebox

class Pomodoro:
    def __init__(self, label):
        self.label = label
        self.running = False
        self.time_left = 0

    def start(self, minutes, mode="Work"):
        if self.running:
            return

        try:
            self.time_left = int(minutes) * 60
        except:
            messagebox.showerror("Error", "Enter a number")
            return

        self.running = True
        self.mode = mode
        threading.Thread(target=self.countdown, daemon=True).start()

    def countdown(self):
        while self.time_left > 0 and self.running:
            m = self.time_left // 60
            s = self.time_left % 60
            self.label.config(text=f"{self.mode}: {m:02d}:{s:02d}")
            time.sleep(1)
            self.time_left -= 1

        if self.time_left == 0:
            messagebox.showinfo(self.mode, f"{self.mode} finished!")
            self.running = False

    def stop(self):
        self.running = False