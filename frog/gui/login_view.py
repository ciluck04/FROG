import tkinter as tk
from tkinter import Entry, Button, messagebox
import tkinter.font as tkFont
from PIL import Image, ImageTk
import csv
from pathlib import Path

from frog.logic.common import (
    open_registration, open_user_panel, open_admin_panel, CUSTOMER_FILE
)

def start_login_gui():
    window = tk.Tk()
    window.title("Żabka logowanie")
    window.state('zoomed')

    static_path = Path(__file__).parent.parent / "static"

    original_bg_image = Image.open(static_path / "LOGIN.png")

    canvas = tk.Canvas(window)
    canvas.pack(fill="both", expand=True)

    bold_font1 = tkFont.Font(family="Arial", size=16, weight="bold")
    small_font1 = tkFont.Font(family="Arial", size=12)

    text_elements = []
    center_x = 720
    offset_y = 80

    def draw_static_elements():
        canvas.delete("all")
        width = window.winfo_width()
        height = window.winfo_height()
        resized_bg = original_bg_image.resize((width, height), Image.LANCZOS)
        bg_photo = ImageTk.PhotoImage(resized_bg)
        canvas.bg_photo = bg_photo
        canvas.create_image(0, 0, image=bg_photo, anchor="nw")

        text_elements.clear()
        text_elements.append(canvas.create_text(center_x, offset_y, anchor="nw", text="Zaloguj się:", font=bold_font1, fill="black"))
        text_elements.append(canvas.create_text(center_x, offset_y + 35, anchor="nw", text="Wpisz swój login:", font=small_font1, fill="black"))
        text_elements.append(canvas.create_text(center_x, offset_y + 95, anchor="nw", text="Wpisz swoje hasło:", font=small_font1, fill="black"))
        text_elements.append(canvas.create_text(center_x + 40, offset_y + 200, anchor="nw", text="Lub zaloguj się przez:", font=bold_font1, fill="black"))

    draw_static_elements()

    username = Entry(window, fg='black', bg="#f0f0f0", font=('Arial', 10), bd=0)
    username.place(x=center_x, y=offset_y + 60, width=300, height=30)

    password = Entry(window, fg='black', bg="#f0f0f0", font=('Arial', 10), show="*", bd=0)
    password.place(x=center_x, y=offset_y + 120, width=300, height=30)

    def login():
        login_input = username.get().strip()
        pass_input = password.get().strip()

        if not login_input or not pass_input:
            messagebox.showwarning("Błąd", "Wpisz login i hasło.")
            return

        if login_input == "admin" and pass_input == "admin":
            window.destroy()
            open_admin_panel()
            return

        try:
            with open(CUSTOMER_FILE, newline='', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)
                for row in reader:
                    if row["USERNAME"] == login_input and row["PASSWORD"] == pass_input:
                        window.destroy()
                        open_user_panel(login_input)
                        return
        except FileNotFoundError:
            messagebox.showerror("Błąd", "Plik customers.csv nie został znaleziony.")
            return

        messagebox.showerror("Błąd", "Nieprawidłowy login lub hasło.")

    Button(window, text="Zaloguj się", fg="black", width=30, height=1, font=small_font1,
           command=login).place(x=center_x + 20, y=offset_y + 170)

    try:
        img2 = Image.open(static_path / "FACEBOOK.png").resize((50, 50), Image.BOX)
        obrazek2 = ImageTk.PhotoImage(img2)
        Button(window, image=obrazek2,
               command=lambda: messagebox.showinfo("Box:", 'Prace techniczne trwają, prosimy o cierpliwość.'),
               borderwidth=0).place(x=center_x + 120, y=offset_y + 240)
        canvas.obrazek2 = obrazek2
    except Exception:
        pass

    try:
        img1 = Image.open(static_path / "GOOGLE.png").resize((50, 50), Image.BOX)
        obrazek1 = ImageTk.PhotoImage(img1)
        Button(window, image=obrazek1,
               command=lambda: messagebox.showinfo("Box:", 'Prace techniczne trwają, prosimy o cierpliwość.'),
               borderwidth=0).place(x=center_x + 200, y=offset_y + 240)
        canvas.obrazek1 = obrazek1
    except Exception:
        pass

    Button(window, text="Przypomnij hasło", fg="black", width=20, height=1, font=small_font1,
           command=lambda: messagebox.showinfo("Box:", 'Prace techniczne trwają, prosimy o cierpliwość.')).place(x=center_x, y=offset_y + 300)

    Button(window, text="Zarejestruj się", fg="black", width=20, height=1, font=small_font1,
           command=lambda: open_registration(window)).place(x=center_x + 200, y=offset_y + 300)

    window.bind("<Configure>", lambda event: draw_static_elements())
    window.mainloop()
