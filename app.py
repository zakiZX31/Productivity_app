
import tkinter as tk
from tkinter import messagebox
from database import Database
from auth import Auth
from pomodoro import Pomodoro

class App:
    def __init__(self):
        self.db = Database()
        self.user_id = None

        self.root = tk.Tk()
        self.root.title("Productivity App - Hazzab zakaria and belaguid zakaria")
        self.root.geometry("420x550")

        self.login_screen()

    # ---------------- LOGIN ----------------
    def login_screen(self):
        self.clear()

        tk.Label(self.root, text="Login").pack()

        self.u = tk.Entry(self.root)
        self.u.pack()

        self.p = tk.Entry(self.root, show="*")
        self.p.pack()

        tk.Button(self.root, text="Login", command=self.login).pack()
        tk.Button(self.root, text="Register", command=self.register).pack()

    def login(self):
        self.db.cursor.execute(
            "SELECT id FROM users WHERE username=? AND password=?",
            (self.u.get(), Auth.hash_password(self.p.get()))
        )
        user = self.db.cursor.fetchone()

        if user:
            self.user_id = user[0]
            self.main_screen()
        else:
            messagebox.showerror("Error", "Wrong login")

    def register(self):
        try:
            self.db.cursor.execute(
                "INSERT INTO users VALUES (NULL, ?, ?)",
                (self.u.get(), Auth.hash_password(self.p.get()))
            )
            self.db.conn.commit()
            messagebox.showinfo("OK", "Account created")
        except:
            messagebox.showerror("Error", "User exists")

    # ---------------- MAIN ----------------
    def main_screen(self):
        self.clear()

        # TASKS
        self.task_entry = tk.Entry(self.root)
        self.task_entry.pack()

        tk.Button(self.root, text="Add Task", command=self.add_task).pack()

        self.listbox = tk.Listbox(self.root)
        self.listbox.pack(fill="both", expand=True)

        tk.Button(self.root, text="Done ✔", command=self.mark_done).pack()
        tk.Button(self.root, text="Delete", command=self.delete_task).pack()

        # POMODORO
        tk.Label(self.root, text="Pomodoro").pack()

        self.timer_label = tk.Label(self.root, text="00:00")
        self.timer_label.pack()

        tk.Label(self.root, text="Work (minutes)").pack()
        self.work_entry = tk.Entry(self.root)
        self.work_entry.insert(0, "00:00")
        self.work_entry.pack()

        tk.Label(self.root, text="Break (minutes)").pack()
        self.break_entry = tk.Entry(self.root)
        self.break_entry.insert(0, "00:00")
        self.break_entry.pack()

        self.pomodoro = Pomodoro(self.timer_label)

        tk.Button(self.root, text="Start Work",
                  command=lambda: self.pomodoro.start(self.work_entry.get(), "Work")).pack()

        tk.Button(self.root, text="Start Break",
                  command=lambda: self.pomodoro.start(self.break_entry.get(), "Break")).pack()

        tk.Button(self.root, text="Stop", command=self.pomodoro.stop).pack()

        tk.Button(self.root, text="Logout", command=self.login_screen).pack()

        self.load_tasks()

    # ---------------- TASKS ----------------
    def add_task(self):
        title = self.task_entry.get()
        if title:
            self.db.cursor.execute(
                "INSERT INTO tasks VALUES (NULL, ?, 0, ?)",
                (title, self.user_id)
            )
            self.db.conn.commit()
            self.task_entry.delete(0, tk.END)
            self.load_tasks()

    def load_tasks(self):
        self.listbox.delete(0, tk.END)
        self.db.cursor.execute(
            "SELECT title, done FROM tasks WHERE user_id=?",
            (self.user_id,)
        )
        for title, done in self.db.cursor.fetchall():
            mark = "✔ " if done else ""
            self.listbox.insert(tk.END, mark + title)

    def mark_done(self):
        try:
            index = self.listbox.curselection()[0]
            text = self.listbox.get(index).replace("✔ ", "")
            self.db.cursor.execute(
                "UPDATE tasks SET done=1 WHERE title=? AND user_id=?",
                (text, self.user_id)
            )
            self.db.conn.commit()
            self.load_tasks()
        except:
            pass

    def delete_task(self):
        try:
            index = self.listbox.curselection()[0]
            text = self.listbox.get(index).replace("✔ ", "")
            self.db.cursor.execute(
                "DELETE FROM tasks WHERE title=? AND user_id=?",
                (text, self.user_id)
            )
            self.db.conn.commit()
            self.load_tasks()
        except:
            pass

    def clear(self):
        for w in self.root.winfo_children():
            w.destroy()

    def run(self):
        self.root.mainloop()