from datetime import datetime
import pandas as pd
from tkinter import messagebox
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATABASE_DIR = BASE_DIR / "DATABASE"
SHOPPING_LISTS_DIR = DATABASE_DIR / "Shopping Lists"

CUSTOMER_FILE = DATA_DIR / "customers.csv"
ADDRESS_FILE = DATA_DIR / "address.csv"
PRODUCTS_FILE = DATA_DIR / "products.xlsx"

def safe_call(func):
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except Exception as e:
            messagebox.showerror("Błąd", f"Wystąpił błąd w funkcji {func.__name__}: {e}")
            return None
    return wrapper

def accept_policy(terms_var, privacy_var, canvas, error_text_id):
    if not terms_var.get() and not privacy_var.get():
        canvas.itemconfig(error_text_id, text="Prosimy o zaakceptowanie regulaminu i polityki prywatności", fill="red")
    elif not terms_var.get():
        canvas.itemconfig(error_text_id, text="Prosimy o zaakceptowanie regulaminu", fill="red")
    elif not privacy_var.get():
        canvas.itemconfig(error_text_id, text="Prosimy o zaakceptowanie polityki prywatności", fill="red")
    else:
        canvas.itemconfig(error_text_id, text="✔️ Zaakceptowano", fill="green")

def open_registration(old_window):
    from frog.gui import register_view as registration
    if old_window:
        old_window.destroy()
    registration.start_registration_gui()


def open_login(old_window):
    from frog.gui import login_view as login
    if old_window:
        old_window.destroy()
    login.start_login_gui()


def open_user_panel(username):
    from frog.gui import user_panel as user
    user.start_user_window(username)


def open_admin_panel():
    from frog.gui import admin_panel as administrator
    administrator.start_admin_window()

def update_date_purchase(product_name, file_path=PRODUCTS_FILE):
    from openpyxl import load_workbook

    now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    wb = load_workbook(file_path)
    ws = wb.active

    for row in ws.iter_rows(min_row=2):
        if row[1].value == product_name:
            row[3].value = now
            break

    wb.save(file_path)
