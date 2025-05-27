import os
import tkinter as tk
from tkinter import simpledialog, messagebox, ttk
from PIL import Image, ImageTk
from collections import defaultdict
from pathlib import Path

from frog.logic.product_logic import load_products, update_product_stock
from frog.logic.user_logic import get_user_id
from frog.logic.common import (
    open_login,
    update_date_purchase,
    safe_call,
    SHOPPING_LISTS_DIR,
    BASE_DIR
)


def center_window(win, width, height):
    win.update_idletasks()
    screen_width = win.winfo_screenwidth()
    screen_height = win.winfo_screenheight()
    x = int((screen_width / 2) - (width / 2))
    y = int((screen_height / 2) - (height / 2))
    win.geometry(f"{width}x{height}+{x}+{y}")


def show_product_details(product_name, products_df, user_id):
    product_row = products_df[products_df['PRODUCT'] == product_name].iloc[0]
    quantity = product_row['QUANTITY']

    detail_window = tk.Toplevel()
    detail_window.title(f"Szczegóły - {product_name}")
    detail_window.configure(bg="#EDFFD5")
    center_window(detail_window, 300, 200)

    tk.Label(detail_window, text=f"Nazwa: {product_name}", font=("Arial", 14), bg="#EDFFD5").pack(pady=10)
    tk.Label(detail_window, text=f"Dostępna ilość: {quantity} szt.", font=("Arial", 12), bg="#EDFFD5").pack(pady=10)

    @safe_call
    def add_to_cart():
        qty = simpledialog.askinteger("Ilość", f"Podaj ilość do dodania (max {quantity}):", minvalue=1)
        if qty is not None:
            if qty > quantity:
                messagebox.showerror("Błąd", f"Dostępna ilość to tylko {quantity} sztuk.")
                return

            SHOPPING_LISTS_DIR.mkdir(parents=True, exist_ok=True)
            cart_path = SHOPPING_LISTS_DIR / f"{user_id}.txt"

            # ⬇️ Zapis z dokładnym formatem
            line = f"Produkt: {product_name.strip()} | Ilość: {qty}\n"

            with open(cart_path, "a", encoding="utf-8") as f:
                f.write(line)

            print(f"[DEBUG] Zapisano do koszyka ({cart_path}): {line.strip()}")  # ⬅️ do testów

            messagebox.showinfo("Sukces", f"Dodano {qty}x {product_name} do koszyka")
            detail_window.destroy()

    tk.Button(detail_window, text="Dodaj do koszyka", command=add_to_cart).pack(pady=10)


@safe_call
def show_loyalty_card():
    static_path = BASE_DIR / "static"
    qr_window = tk.Toplevel()
    qr_window.title("Karta Stałego Klienta")
    qr_window.configure(bg="#EDFFD5")
    center_window(qr_window, 350, 400)

    tk.Label(qr_window, text="Twoja karta stałego klienta", font=("Arial", 14), bg="#EDFFD5").pack(pady=10)

    img = Image.open(static_path / "KodQR.png").resize((300, 300))
    photo = ImageTk.PhotoImage(img)

    label = tk.Label(qr_window, image=photo, bg="#EDFFD5")
    label.image = photo
    label.pack(pady=10)


def show_cart(user_id):
    cart_path = SHOPPING_LISTS_DIR / f"{user_id}.txt"

    def refresh_content():
        listbox.delete(0, tk.END)
        total_label.config(text="")
        total_quantity_label.config(text="")

        if cart_path.exists():
            with open(cart_path, "r", encoding="utf-8") as f:
                lines = f.readlines()
                total_qty = 0
                for line in lines:
                    clean = line.strip()
                    if clean:
                        listbox.insert(tk.END, clean)
                        if "| Ilość:" in clean:
                            try:
                                qty = int(clean.split("| Ilość:")[1].strip())
                                total_qty += qty
                            except:
                                pass
                total_label.config(text=f"Liczba pozycji: {len(lines)}")
                total_quantity_label.config(text=f"Suma sztuk: {total_qty}")
        else:
            listbox.insert(tk.END, "Koszyk nie istnieje.")

    @safe_call
    def clear_cart():
        with open(cart_path, "w", encoding="utf-8") as f:
            f.write("")
        refresh_content()
        messagebox.showinfo("Sukces", "Koszyk został wyczyszczony.")

    @safe_call
    def delete_selected():
        selection = listbox.curselection()
        if not selection:
            return
        index = selection[0]
        with open(cart_path, "r", encoding="utf-8") as f:
            lines = f.readlines()
        if index < len(lines):
            del lines[index]
            with open(cart_path, "w", encoding="utf-8") as f:
                f.writelines(lines)
        refresh_content()

    @safe_call
    def finalize_order():
        if not cart_path.exists() or cart_path.stat().st_size == 0:
            messagebox.showinfo("Informacja", "Koszyk jest pusty.")
            return

        products = defaultdict(int)
        with open(cart_path, "r", encoding="utf-8") as f:
            for line in f:
                if "| Ilość:" in line:
                    try:
                        name = line.split("Produkt:")[1].split("|")[0].strip()
                        qty = int(line.split("| Ilość:")[1].strip())
                        products[name] += qty
                    except:
                        pass

        for product, qty in products.items():
            success, msg = update_product_stock(product, qty)
            if not success:
                messagebox.showerror("Błąd", msg)
                return

        for product in products.keys():
            update_date_purchase(product)

     #   with open(cart_path, "w", encoding="utf-8") as f:
      #      f.write("")

        refresh_content()
        messagebox.showinfo("Sukces", "Zamówienie zostało złożone.")

    cart_window = tk.Toplevel()
    cart_window.title("Twój koszyk")
    cart_window.configure(bg="#EDFFD5")
    center_window(cart_window, 500, 500)

    tk.Label(cart_window, text="Zawartość koszyka:", font=("Arial", 14), bg="#EDFFD5").pack(pady=10)

    listbox = tk.Listbox(cart_window, font=("Arial", 12), width=60, height=15)
    listbox.pack(padx=10, pady=10)

    total_label = tk.Label(cart_window, font=("Arial", 12), bg="#EDFFD5")
    total_label.pack()

    total_quantity_label = tk.Label(cart_window, font=("Arial", 12), bg="#EDFFD5")
    total_quantity_label.pack()

    btn_frame = tk.Frame(cart_window, bg="#EDFFD5")
    btn_frame.pack(pady=10)

    tk.Button(btn_frame, text="Zamów", command=finalize_order).pack(side='left', padx=5)
    tk.Button(btn_frame, text="Usuń wybrany", command=delete_selected).pack(side='left', padx=5)
    tk.Button(btn_frame, text="Usuń wszystkie", command=clear_cart).pack(side='left', padx=5)
    tk.Button(btn_frame, text="Odśwież", command=refresh_content).pack(side='left', padx=5)

    refresh_content()


def start_user_window(username):
    window = tk.Tk()
    window.title("Żabka - Produkty")
    window.configure(bg="#EDFFD5")
    center_window(window, 800, 650)

    static_path = BASE_DIR / "static"

    user_id = get_user_id(username)
    if user_id is None:
        messagebox.showerror("Błąd", "Nie znaleziono ID użytkownika")
        window.destroy()
        return

    tk.Label(window, text=f"Witaj, {username} (ID: {user_id})", font=("Arial", 16), bg="#EDFFD5").pack(pady=10)

    top_frame = tk.Frame(window, bg="#EDFFD5")
    top_frame.pack(fill='x', padx=10, pady=(0, 10))

    koszyk_img = Image.open(static_path / "KOSZYK.png").resize((40, 40))
    koszyk_photo = ImageTk.PhotoImage(koszyk_img)

    karta_img = Image.open(static_path / "KARTA.png").resize((40, 40))
    karta_photo = ImageTk.PhotoImage(karta_img)

    tk.Button(top_frame, image=koszyk_photo, command=lambda: show_cart(user_id)).pack(side='left', anchor='nw')
    tk.Button(top_frame, image=karta_photo, command=show_loyalty_card).pack(side='right', anchor='ne')

    products_df = load_products()
    products_df.columns = [col.upper() for col in products_df.columns]

    tree = ttk.Treeview(window, columns=("ID", "PRODUCT", "QUANTITY", "PURCHASE DATE"), show='headings')
    for col in tree["columns"]:
        tree.heading(col, text=col)
        tree.column(col, width=130)
    tree.pack(fill='both', expand=True, padx=10, pady=10)

    for _, row in products_df.iterrows():
        tree.insert("", tk.END, values=(row['ID'], row['PRODUCT'], row['QUANTITY'], row['PURCHASE DATE']))

    def refresh_products():
        for row in tree.get_children():
            tree.delete(row)
        updated_df = load_products()
        updated_df.columns = [col.upper() for col in updated_df.columns]
        for _, row in updated_df.iterrows():
            tree.insert("", tk.END, values=(row['ID'], row['PRODUCT'], row['QUANTITY'], row['PURCHASE DATE']))

    def on_row_select(event):
        selected = tree.selection()
        if selected:
            item = tree.item(selected[0])
            product_name = item['values'][1]
            show_product_details(product_name, products_df, user_id)

    tree.bind("<Double-1>", on_row_select)

    bottom_frame = tk.Frame(window, bg="#EDFFD5")
    bottom_frame.pack(pady=10)

    tk.Button(bottom_frame, text="Odśwież produkty", command=refresh_products).pack(side='left', padx=10)
    tk.Button(bottom_frame, text="Wyloguj się", command=lambda: open_login(window)).pack(side='left', padx=10)

    window.mainloop()
