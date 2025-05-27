

# 🐸 FROG – Sklep Online Żabka

**FROG** to aplikacja desktopowa napisana w języku Python z wykorzystaniem biblioteki Tkinter. Umożliwia zarządzanie sklepem online Żabka z podziałem na role administratora i użytkownika. Obsługuje rejestrację klientów, logowanie, zarządzanie produktami, koszykiem zakupowym oraz korzystanie z karty stałego klienta.

---

## 📌 Spis treści

- [🎯 Cel projektu](#-cel-projektu)
- [📁 Struktura projektu](#-struktura-projektu)
- [🚀 Jak uruchomić](#-jak-uruchomić)
- [🧑‍💼 Panel administratora](#-panel-administratora)
- [🛍 Panel użytkownika](#-panel-użytkownika)
- [🧠 Technologie](#-technologie)
- [📜 Dokumentacja funkcji](#-dokumentacja-funkcji)
- [✅ Wymagania projektowe](#-wymagania-projektowe)
- [👨‍💻 Autor](#-autor)

---

## 🎯 Cel projektu

Celem było stworzenie kompletnego pakietu do zarządzania klientami i zasobami sklepu online. Projekt realizuje m.in.:

- paradygmat programowania funkcyjnego,
- obsługę danych (CSV, XLSX),
- bezpieczeństwo operacji (dekoratory, walidacja),
- nowoczesny interfejs graficzny (GUI).

---

## 📁 Struktura projektu

```

frog/
├── main.py
├── requirements.txt
├── README.md
│
├── gui/
│   ├── login\_view\.py
│   ├── register\_view\.py
│   ├── user\_panel.py
│   └── admin\_panel.py
│
├── logic/
│   ├── product\_logic.py
│   ├── user\_logic.py
│   └── common.py
│
├── data/
│   ├── products.xlsx
│   ├── customers.csv
│   └── address.csv
│
├── DATABASE/
│   └── Shopping Lists/
│
└── static/
├── LOGIN.png
├── KOSZYK.png
├── KARTA.png
├── GOOGLE.png
├── FACEBOOK.png
└── KodQR.png

````

---

## 🚀 Jak uruchomić

1. Zainstaluj zależności:

```bash
pip install -r requirements.txt
````

2. Uruchom aplikację:

```bash
python run.py
```

3. Domyślny login administratora:

```
login: admin
hasło: admin
```

Pozostali użytkownicy mogą zarejestrować się samodzielnie.

---

## 🧑‍💼 Panel administratora

* dodawanie i usuwanie użytkowników,
* dodawanie, aktualizacja i usuwanie produktów,
* przegląd danych w zakładkach (notebook),
* aktualizacja dat zakupów przy modyfikacjach,
* pełna kontrola nad bazą klientów i asortymentu.

---

## 🛍 Panel użytkownika

* przegląd dostępnych produktów (nazwa, ilość, data),
* dodawanie produktów do koszyka (z walidacją ilości),
* podgląd i edycja koszyka zakupowego,
* finalizacja zamówienia (zmniejszenie stanu magazynowego),
* karta stałego klienta (obraz QR),
* zapis zakupów w pliku `.txt` (`DATABASE/Shopping Lists/{user_id}.txt`).

---

## 🧠 Technologie

* Python 3.10+
* Tkinter – GUI
* pandas – obsługa plików CSV
* openpyxl – operacje na Excelu
* Pillow – obrazy (PNG, QR)
* pathlib – bezpieczne ścieżki plików

---

## 📜 Dokumentacja funkcji

Projekt zawiera dokumentację w formie komentarzy i docstringów oraz:

* dekorator `@safe_call` do obsługi wyjątków,
* funkcje zagnieżdżone i wyższego rzędu,
* funkcje z wieloma argumentami wejściowymi,
* podział na moduły GUI / logiki,
* zastosowanie podejścia funkcyjnego w logice biznesowej.

---


## 👨‍💻 Autor

Projekt stworzony w ramach zadania **„Projekt 2 – Żabka”**.

Autorzy: Patryk Janecki i Łukasz Kiluk
