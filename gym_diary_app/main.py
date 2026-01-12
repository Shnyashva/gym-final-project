import tkinter as tk
from gym_diary_app.gui import GymDiaryApp

if __name__ == "__main__":
    root = tk.Tk()
    app = GymDiaryApp(root)
    root.mainloop()