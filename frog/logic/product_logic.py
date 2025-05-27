from datetime import datetime
import pandas as pd
from tkinter import messagebox
from pathlib import Path
from frog.logic.common import PRODUCTS_FILE

def load_products(file_path=PRODUCTS_FILE):
    try:
        df = pd.read_excel(file_path)
        if 'ID' not in df.columns:
            df.insert(0, 'ID', range(1, len(df) + 1))
        return df
    except Exception as e:
        messagebox.showerror('Błąd', 'Nie można wczytać pliku produktów: ' + str(e))
        return pd.DataFrame()

def save_products(df, file_path=PRODUCTS_FILE):
    try:
        df.to_excel(file_path, index=False)
    except Exception as e:
        messagebox.showerror('Błąd', 'Nie można zapisać pliku produktów: ' + str(e))

def add_product(product_name, quantity, purchase_date=None, file_path=PRODUCTS_FILE):
    try:
        df = load_products(file_path)
        if purchase_date is None:
            purchase_date = datetime.now().strftime('%Y-%m-%d')
        if df.empty or 'ID' not in df.columns:
            new_id = 1
        else:
            new_id = int(df['ID'].max()) + 1
        new_product = {
            'ID': new_id,
            'PRODUCT': product_name,
            'QUANTITY': quantity,
            'PURCHASE DATE': purchase_date
        }
        df = pd.concat([df, pd.DataFrame([new_product])], ignore_index=True)
        save_products(df, file_path)
        return True
    except Exception as e:
        messagebox.showerror('Błąd', 'Nie można dodać produktu: ' + str(e))
        return False

def update_product_quantity(product_id, new_quantity, file_path=PRODUCTS_FILE):
    try:
        df = load_products(file_path)
        if product_id in df['ID'].values:
            df.loc[df['ID'] == product_id, 'QUANTITY'] = new_quantity
            save_products(df, file_path)
            return True
        else:
            messagebox.showerror('Błąd', 'Produkt o podanym ID nie istnieje')
            return False
    except Exception as e:
        messagebox.showerror('Błąd', 'Nie można zaktualizować ilości: ' + str(e))
        return False

def delete_product(product_id, file_path=PRODUCTS_FILE):
    try:
        df = load_products(file_path)
        if product_id in df['ID'].values:
            df = df[df['ID'] != product_id]
            df = df.reset_index(drop=True)
            df['ID'] = range(1, len(df) + 1)
            save_products(df, file_path)
            return True
        else:
            messagebox.showerror('Błąd', 'Produkt o podanym ID nie istnieje')
            return False
    except Exception as e:
        messagebox.showerror('Błąd', 'Nie można usunąć produktu: ' + str(e))
        return False

def update_product_stock(product_name, quantity_to_subtract, file_path=PRODUCTS_FILE):
    try:
        df = load_products(file_path)
        match = df[df['PRODUCT'] == product_name]

        if match.empty:
            return False, f"Produkt '{product_name}' nie istnieje w bazie."

        index = match.index[0]
        current_qty = match.iloc[0]['QUANTITY']

        if current_qty < quantity_to_subtract:
            return False, f"Brak wystarczającej ilości produktu '{product_name}'. Dostępne: {current_qty}, żądane: {quantity_to_subtract}"

        df.at[index, 'QUANTITY'] = current_qty - quantity_to_subtract
        save_products(df, file_path)
        return True, f"Zaktualizowano '{product_name}': -{quantity_to_subtract}"

    except Exception as e:
        return False, f"Błąd aktualizacji produktu '{product_name}': {e}"
