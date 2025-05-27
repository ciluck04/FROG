import random
import tkinter as tk
import tkinter.font as tkFont
from tkinter import IntVar, Entry, Label, Button, Checkbutton, messagebox
from pathlib import Path
import csv
from PIL import Image, ImageTk

from frog.logic.common import (
    safe_call, open_login, accept_policy,
    CUSTOMER_FILE, ADDRESS_FILE, SHOPPING_LISTS_DIR
)


def center_window(window, width, height):
    screen_width = window.winfo_screenwidth()
    screen_height = window.winfo_screenheight()
    x = int((screen_width / 2) - (width / 2))
    y = int((screen_height / 2) - (height / 2))
    window.geometry(f"{width}x{height}+{x}+{y}")


def start_registration_gui():
    static_path = Path(__file__).parent.parent / "static"

    def show_screen2(login, password):
        window1.destroy()
        window2 = tk.Tk()
        window2.title("Dane osobowe")
        window2.configure(bg="#EDFFD5")
        center_window(window2, 600, 400)

        tk.Label(window2, text="Imię:", font=small_font1, bg="#EDFFD5").place(x=100, y=50)
        first_name = Entry(window2, font=('Arial', 10))
        first_name.place(x=250, y=50, width=200)

        tk.Label(window2, text="Nazwisko:", font=small_font1, bg="#EDFFD5").place(x=100, y=100)
        last_name = Entry(window2, font=('Arial', 10))
        last_name.place(x=250, y=100, width=200)

        def go_to_address_screen():
            imie = first_name.get().strip()
            nazwisko = last_name.get().strip()

            if not imie or not nazwisko:
                messagebox.showwarning("Błąd", "Imię i nazwisko są wymagane.")
                return

            window2.destroy()
            show_screen3(login, password, imie, nazwisko)

        Button(window2, text="Dalej", command=go_to_address_screen, font=small_font1).place(x=250, y=180)
        window2.mainloop()

    def show_screen3(login, password, first_name, last_name):
        window3 = tk.Tk()
        window3.title("Adres zamieszkania")
        window3.configure(bg="#EDFFD5")
        center_window(window3, 700, 500)

        tk.Label(window3, text="Ulica:", font=small_font1, bg="#EDFFD5").place(x=100, y=50)
        street = Entry(window3, font=('Arial', 12))
        street.place(x=300, y=50, width=250)

        tk.Label(window3, text="Numer domu:", font=small_font1, bg="#EDFFD5").place(x=100, y=100)
        house_number = Entry(window3, font=('Arial', 12))
        house_number.place(x=300, y=100, width=100)

        tk.Label(window3, text="Kod pocztowy:", font=small_font1, bg="#EDFFD5").place(x=100, y=150)
        postal_code = Entry(window3, font=('Arial', 12))
        postal_code.place(x=300, y=150, width=100)

        tk.Label(window3, text="Miejscowość:", font=small_font1, bg="#EDFFD5").place(x=100, y=200)
        city = Entry(window3, font=('Arial', 12))
        city.place(x=300, y=200, width=200)

        @safe_call
        def finalize_registration():
            street_val = street.get().strip()
            house_val = house_number.get().strip()
            code_val = postal_code.get().strip()
            city_val = city.get().strip()

            if not all([street_val, house_val, code_val, city_val]):
                messagebox.showwarning("Błąd", "Wszystkie pola adresu są wymagane.")
                return

            existing_ids = set()
            if CUSTOMER_FILE.exists():
                with open(CUSTOMER_FILE, newline='', encoding='utf-8') as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        uid = row.get("user_id") or row.get("USER_ID")
                        if uid:
                            existing_ids.add(str(uid))

            while True:
                user_id = str(random.randint(1000, 9999))
                if user_id not in existing_ids:
                    break

            file_exists = CUSTOMER_FILE.exists()
            with open(CUSTOMER_FILE, "a", newline='', encoding='utf-8') as cust_file:
                cust_writer = csv.DictWriter(cust_file, fieldnames=[
                    "user_id", "username", "password", "first_name", "last_name"
                ])
                if not file_exists:
                    cust_writer.writeheader()
                cust_writer.writerow({
                    "user_id": user_id,
                    "username": login,
                    "password": password,
                    "first_name": first_name,
                    "last_name": last_name
                })

            addr_exists = ADDRESS_FILE.exists()
            with open(ADDRESS_FILE, "a", newline='', encoding='utf-8') as addr_file:
                addr_writer = csv.DictWriter(addr_file, fieldnames=[
                    "user_id", "street", "house_number", "postal_code", "city"
                ])
                if not addr_exists:
                    addr_writer.writeheader()
                addr_writer.writerow({
                    "user_id": user_id,
                    "street": street_val,
                    "house_number": house_val,
                    "postal_code": code_val,
                    "city": city_val
                })

            SHOPPING_LISTS_DIR.mkdir(parents=True, exist_ok=True)
            with open(SHOPPING_LISTS_DIR / f"{user_id}.txt", "w", encoding="utf-8") as f:
                f.write("")

            messagebox.showinfo("Sukces", f"Zarejestrowano użytkownika {login} (ID: {user_id})!")
            window3.destroy()
            open_login(None)

        Button(window3, text="Zakończ", command=finalize_registration, font=small_font1).place(x=300, y=270)
        window3.mainloop()

    window1 = tk.Tk()
    window1.title("Żabka rejestracja")
    window1.state("zoomed")

    original_bg_image = Image.open(static_path / "REJESTRACJA.png")
    canvas = tk.Canvas(window1)
    canvas.pack(fill="both", expand=True)

    bold_font1 = tkFont.Font(family="Arial", size=16, weight="bold")
    global small_font1
    small_font1 = tkFont.Font(family="Arial", size=12)

    text_elements = []

    def draw_static_elements():
        canvas.delete("all")
        width = window1.winfo_width()
        height = window1.winfo_height()
        resized_bg = original_bg_image.resize((width, height), Image.Resampling.LANCZOS)
        bg_photo = ImageTk.PhotoImage(resized_bg)
        canvas.bg_photo = bg_photo
        canvas.create_image(0, 0, image=bg_photo, anchor="nw")

        text_elements.clear()
        text_elements.append(canvas.create_text(700, 70, anchor="nw", text="Rejestracja:", font=bold_font1, fill="black"))
        text_elements.append(canvas.create_text(700, 105, anchor="nw", text="Login:", font=small_font1, fill="black"))
        text_elements.append(canvas.create_text(700, 170, anchor="nw", text="Hasło:", font=small_font1, fill="black"))
        text_elements.append(canvas.create_text(935, 300, anchor="nw", text="Masz już konto?", font=small_font1, fill="black"))
        text_elements.append(canvas.create_text(1050, 145, anchor="nw", text="Akceptuje regulamin", font=small_font1, fill="black"))
        text_elements.append(canvas.create_text(1050, 175, anchor="nw", text="Akceptuję Politykę prywatności", font=small_font1, fill="black"))

        nonlocal error_text_id
        error_text_id = canvas.create_text(1050, 200, anchor="nw", text="", font=small_font1, fill="red")
        text_elements.append(error_text_id)

    error_text_id = None
    draw_static_elements()

    username = Entry(window1, fg='black', font=('Arial', 10))
    username.place(x=700, y=135, width=300, height=30)

    password = Entry(window1, fg='black', font=('Arial', 10), show="*")
    password.place(x=700, y=200, width=300, height=30)

    terms_var = IntVar()
    privacy_var = IntVar()

    Checkbutton(window1, variable=terms_var, bg="#EDFFD5",
                command=lambda: accept_policy(terms_var, privacy_var, canvas, error_text_id)).place(x=1020, y=140)

    Checkbutton(window1, variable=privacy_var, bg="#EDFFD5",
                command=lambda: accept_policy(terms_var, privacy_var, canvas, error_text_id)).place(x=1020, y=170)

    @safe_call
    def validate_and_next():
        ### Funkcja: validate_and_next
        ### Cel: Waliduje dane logowania użytkownika podczas rejestracji.
        ### Sprawdza, czy podano login i hasło oraz czy zaznaczono wymagane zgody.
        ### Jeśli wszystko jest poprawne i login jest wolny, przechodzi do kolejnego etapu rejestracji.

        login = username.get().strip()  # Pobiera login z pola tekstowego
        passwd = password.get().strip()  # Pobiera hasło z pola tekstowego

        # Sprawdzenie czy login i hasło zostały wprowadzone
        if not login or not passwd:
            messagebox.showwarning("Błąd", "Login i hasło są wymagane.")
            return

        # Sprawdzenie czy zaakceptowano regulamin i politykę prywatności
        if not (terms_var.get() and privacy_var.get()):
            messagebox.showwarning("Błąd", "Musisz zaakceptować regulamin i politykę prywatności.")
            return

        # Sprawdzenie czy plik klientów istnieje
        if CUSTOMER_FILE.exists():
            with open(CUSTOMER_FILE, newline='', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    # Jeśli login już istnieje – wyświetl błąd
                    if row.get("username") == login:
                        messagebox.showerror("Błąd", "Ten login jest już zajęty. Wybierz inny.")
                        return

        # Jeśli wszystko poprawne – przejdź do kolejnego ekranu rejestracji
        show_screen2(login, passwd)

        show_screen2(login, passwd)

    Button(window1, text="Zarejestruj się", fg="black", width=30, height=1,
           font=small_font1, command=validate_and_next).place(x=850, y=250)

    Button(window1, text="Zaloguj się", fg="black", width=20, height=1, font=small_font1,
           command=lambda: open_login(window1)).place(x=900, y=350)

    window1.bind("<Configure>", lambda event: draw_static_elements())
    window1.mainloop()
