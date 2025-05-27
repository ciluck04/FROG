import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from pathlib import Path

from frog.logic.product_logic import (
    load_products, add_product, update_product_quantity,
    delete_product
)
from frog.logic.user_logic import (
    load_users, add_user, delete_user, get_user_id
)
from frog.logic.common import (
    open_login, safe_call, update_date_purchase, SHOPPING_LISTS_DIR
)


def center_window(win, width, height):
    win.update_idletasks()
    screen_width = win.winfo_screenwidth()
    screen_height = win.winfo_screenheight()
    x = int((screen_width / 2) - (width / 2))
    y = int((screen_height / 2) - (height / 2))
    win.geometry(f"{width}x{height}+{x}+{y}")


def start_admin_window():
    window = tk.Tk()
    window.title("Panel Administratora")
    window.configure(bg="#EDFFD5")
    center_window(window, 800, 600)

    notebook = ttk.Notebook(window)
    notebook.pack(fill='both', expand=True)

    user_frame = tk.Frame(notebook, bg="#EDFFD5")
    notebook.add(user_frame, text="Zarządzanie użytkownikami")

    user_tree = ttk.Treeview(user_frame, columns=("USER_ID", "USERNAME", "FIRST_NAME", "LAST_NAME"), show='headings')
    for col in user_tree["columns"]:
        user_tree.heading(col, text=col)
        user_tree.column(col, width=150)
    user_tree.pack(fill='both', expand=True, padx=10, pady=10)

    user_button_frame = tk.Frame(user_frame, bg="#EDFFD5")
    user_button_frame.pack(pady=5)

    def refresh_users():
        for row in user_tree.get_children():
            user_tree.delete(row)
        df = load_users()
        for _, row in df.iterrows():
            user_tree.insert("", tk.END, values=(row['USER_ID'], row['USERNAME'], row['FIRST_NAME'], row['LAST_NAME']))

    def open_add_user():
        win = tk.Toplevel(window)
        win.title("Dodaj użytkownika")
        win.configure(bg="#EDFFD5")
        center_window(win, 300, 250)

        entries = {}
        for label in ["USERNAME", "PASSWORD", "FIRST_NAME", "LAST_NAME"]:
            tk.Label(win, text=label, bg="#EDFFD5").pack()
            entry = tk.Entry(win)
            entry.pack()
            entries[label] = entry

        @safe_call
        def save():
            if add_user(entries["USERNAME"].get(), entries["PASSWORD"].get(), entries["FIRST_NAME"].get(), entries["LAST_NAME"].get()):
                messagebox.showinfo("Sukces", "Dodano użytkownika")
                win.destroy()
                refresh_users()
            else:
                messagebox.showerror("Błąd", "Nie dodano użytkownika")

        tk.Button(win, text="Dodaj", command=save).pack(pady=10)

    def open_delete_user():
        win = tk.Toplevel(window)
        win.title("Usuń użytkownika")
        win.configure(bg="#EDFFD5")
        center_window(win, 300, 150)

        tk.Label(win, text="USERNAME", bg="#EDFFD5").pack()
        entry = tk.Entry(win)
        entry.pack()

        @safe_call
        def delete():
            username = entry.get()
            user_id = get_user_id(username)

            if delete_user(username):
                cart_path = SHOPPING_LISTS_DIR / f"{user_id}.txt"
                if cart_path.exists():
                    try:
                        cart_path.unlink()
                    except:
                        messagebox.showwarning("Uwaga", "Użytkownik usunięty, ale nie udało się usunąć jego koszyka.")
                messagebox.showinfo("Sukces", "Użytkownik i jego koszyk zostali usunięci.")
                win.destroy()
                refresh_users()
            else:
                messagebox.showerror("Błąd", "Nie usunięto użytkownika")

        tk.Button(win, text="Usuń", command=delete).pack(pady=10)

    tk.Button(user_button_frame, text="Dodaj użytkownika", command=open_add_user).pack(side='left', padx=10)
    tk.Button(user_button_frame, text="Usuń użytkownika", command=open_delete_user).pack(side='left', padx=10)
    tk.Button(user_button_frame, text="Odśwież", command=refresh_users).pack(side='left', padx=10)

    product_frame = tk.Frame(notebook, bg="#EDFFD5")
    notebook.add(product_frame, text="Zarządzanie produktami")

    product_tree = ttk.Treeview(product_frame, columns=("ID", "PRODUCT", "QUANTITY", "PURCHASE DATE"), show='headings')
    for col in product_tree["columns"]:
        product_tree.heading(col, text=col)
        product_tree.column(col, width=150)
    product_tree.pack(fill='both', expand=True, padx=10, pady=10)

    product_button_frame = tk.Frame(product_frame, bg="#EDFFD5")
    product_button_frame.pack(pady=5)

    def refresh_products():
        for row in product_tree.get_children():
            product_tree.delete(row)
        df = load_products()
        for _, row in df.iterrows():
            product_tree.insert("", tk.END, values=(row['ID'], row['PRODUCT'], row['QUANTITY'], row['PURCHASE DATE']))

    def open_add_product():
        win = tk.Toplevel(window)
        win.title("Dodaj produkt")
        win.configure(bg="#EDFFD5")
        center_window(win, 300, 200)

        tk.Label(win, text="Nazwa produktu", bg="#EDFFD5").pack()
        name_entry = tk.Entry(win)
        name_entry.pack()

        tk.Label(win, text="Ilość", bg="#EDFFD5").pack()
        qty_entry = tk.Entry(win)
        qty_entry.pack()

        @safe_call
        def save():
            product_name = name_entry.get()
            try:
                qty = int(qty_entry.get())
            except ValueError:
                messagebox.showerror("Błąd", "Ilość musi być liczbą całkowitą")
                return

            purchase_date = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            if add_product(product_name, qty, purchase_date):
                messagebox.showinfo("Sukces", "Dodano produkt z datą zakupu")
                win.destroy()
                refresh_products()
            else:
                messagebox.showerror("Błąd", "Nie dodano produktu")

        tk.Button(win, text="Dodaj", command=save).pack(pady=10)

    def open_update_product():
        selected = product_tree.selection()
        if not selected:
            messagebox.showwarning("Uwaga", "Zaznacz produkt w tabeli.")
            return

        item = product_tree.item(selected[0])
        product_id, product_name, current_qty, _ = item['values']

        win = tk.Toplevel(window)
        win.title("Aktualizuj ilość produktu")
        win.configure(bg="#EDFFD5")
        center_window(win, 300, 200)

        tk.Label(win, text=f"Produkt: {product_name}", font=("Arial", 12), bg="#EDFFD5").pack(pady=5)
        tk.Label(win, text=f"Aktualna ilość: {current_qty}", bg="#EDFFD5").pack(pady=5)

        tk.Label(win, text="Nowa ilość:", bg="#EDFFD5").pack()
        qty_entry = tk.Entry(win)
        qty_entry.pack()

        @safe_call
        def update():
            new_qty = int(qty_entry.get())
            if update_product_quantity(product_id, new_qty):
                update_date_purchase(product_name)
                messagebox.showinfo("Sukces", "Zaktualizowano ilość.")
                win.destroy()
                refresh_products()
            else:
                messagebox.showerror("Błąd", "Nie udało się zaktualizować.")

        tk.Button(win, text="Zapisz zmiany", command=update).pack(pady=10)

    def open_delete_product():
        win = tk.Toplevel(window)
        win.title("Usuń produkt")
        win.configure(bg="#EDFFD5")
        center_window(win, 300, 150)

        tk.Label(win, text="ID produktu", bg="#EDFFD5").pack()
        id_entry = tk.Entry(win)
        id_entry.pack()

        @safe_call
        def delete():
            if delete_product(int(id_entry.get())):
                messagebox.showinfo("Sukces", "Usunięto produkt")
                win.destroy()
                refresh_products()
            else:
                messagebox.showerror("Błąd", "Nie usunięto produktu")

        tk.Button(win, text="Usuń", command=delete).pack(pady=10)

    tk.Button(product_button_frame, text="Dodaj produkt", command=open_add_product).pack(side='left', padx=10)
    tk.Button(product_button_frame, text="Aktualizuj produkt", command=open_update_product).pack(side='left', padx=10)
    tk.Button(product_button_frame, text="Usuń produkt", command=open_delete_product).pack(side='left', padx=10)
    tk.Button(product_button_frame, text="Odśwież", command=refresh_products).pack(side='left', padx=10)

    def logout():
        open_login(window)

    logout_frame = tk.Frame(window, bg="#EDFFD5")
    logout_frame.pack(pady=10)
    tk.Button(logout_frame, text="Wyloguj się", command=logout).pack()

    refresh_users()
    refresh_products()
    window.mainloop()
