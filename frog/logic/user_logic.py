from datetime import datetime
import pandas as pd
from tkinter import messagebox
from pathlib import Path
from frog.logic.common import CUSTOMER_FILE

def load_users(file_path=CUSTOMER_FILE):
    try:
        df = pd.read_csv(file_path)
        if 'USER_ID' not in df.columns:
            df.insert(0, 'USER_ID', range(1, len(df) + 1))
        return df
    except Exception as e:
        messagebox.showerror('Błąd', f'Nie można wczytać pliku klientów: {e}')
        return pd.DataFrame()

def save_users(df, file_path=CUSTOMER_FILE):
    try:
        df.to_csv(file_path, index=False)
    except Exception as e:
        messagebox.showerror('Błąd', f'Nie można zapisać pliku klientów: {e}')

def add_user(username, password, firstname, lastname, file_path=CUSTOMER_FILE):
    try:
        df = load_users(file_path)
        if 'USERNAME' in df.columns and username in df['USERNAME'].values:
            messagebox.showerror('Błąd', 'Klient o takim loginie już istnieje')
            return False
        new_user = {
            'USERNAME': username,
            'PASSWORD': password,
            'FIRST_NAME': firstname,
            'LAST_NAME': lastname
        }
        df = pd.concat([df, pd.DataFrame([new_user])], ignore_index=True)
        df['USER_ID'] = range(1, len(df) + 1)
        save_users(df, file_path)
        return True
    except Exception as e:
        messagebox.showerror('Błąd', f'Nie można dodać klienta: {e}')
        return False

def delete_user(username, file_path=CUSTOMER_FILE):
    try:
        df = load_users(file_path)
        if 'USERNAME' in df.columns and username in df['USERNAME'].values:
            df = df[df['USERNAME'] != username]
            df = df.reset_index(drop=True)
            df['USER_ID'] = range(1, len(df) + 1)
            save_users(df, file_path)
            return True
        else:
            messagebox.showerror('Błąd', 'Klient o podanym loginie nie istnieje')
            return False
    except Exception as e:
        messagebox.showerror('Błąd', f'Nie można usunąć klienta: {e}')
        return False

def validate_user(username, password, file_path=CUSTOMER_FILE):
    try:
        df = load_users(file_path)
        user_row = df[(df['USERNAME'] == username) & (df['PASSWORD'] == password)]
        return not user_row.empty
    except Exception as e:
        messagebox.showerror('Błąd', f'Nie można zweryfikować klienta: {e}')
        return False

def get_user_id(username, file_path=CUSTOMER_FILE):
    try:
        df = load_users(file_path)
        row = df[df['USERNAME'] == username]
        if not row.empty:
            return int(row.iloc[0]['USER_ID'])
        return None
    except Exception as e:
        messagebox.showerror('Błąd', f'Nie można pobrać ID użytkownika: {e}')
        return None
