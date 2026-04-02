import json
import urllib.request
import sqlite3
import os
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog

class CurrencyApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Курсы валют")
        self.root.geometry("800x600")
        
        self.init_db()
        self.create_ui()
        self.load_groups()
    
    def init_db(self):
        self.conn = sqlite3.connect("currency.db")
        self.c = self.conn.cursor()
        self.c.execute('''CREATE TABLE IF NOT EXISTS groups (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE
        )''')
        self.c.execute('''CREATE TABLE IF NOT EXISTS group_currencies (
            group_id INTEGER,
            currency_code TEXT,
            FOREIGN KEY (group_id) REFERENCES groups(id)
        )''')
        self.conn.commit()
    
    def create_ui(self):
        nb = ttk.Notebook(self.root)
        nb.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        frame1 = ttk.Frame(nb)
        nb.add(frame1, text="Все валюты")
        self.create_currency_tab(frame1)
        
        frame2 = ttk.Frame(nb)
        nb.add(frame2, text="Группы")
        self.create_groups_tab(frame2)
        
        self.status = tk.Label(self.root, text="Готово", relief=tk.SUNKEN)
        self.status.pack(side=tk.BOTTOM, fill=tk.X)
    
    def create_currency_tab(self, parent):
        btn_frame = tk.Frame(parent)
        btn_frame.pack(fill=tk.X, padx=5, pady=5)
        
        tk.Button(btn_frame, text="Обновить курсы", command=self.show_all_currencies, width=15).pack(side=tk.LEFT, padx=2)
        tk.Button(btn_frame, text="Поиск валюты", command=self.search_currency, width=15).pack(side=tk.LEFT, padx=2)
        
        cols = ("Код", "Номинал", "Название", "Курс")
        self.currency_tree = ttk.Treeview(parent, columns=cols, show="headings", height=20)
        for col in cols:
            self.currency_tree.heading(col, text=col)
            self.currency_tree.column(col, width=150 if col=="Название" else 100)
        self.currency_tree.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
    
    def create_groups_tab(self, parent):
        left_frame = tk.Frame(parent)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        right_frame = tk.Frame(parent)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        tk.Label(left_frame, text="Мои группы", font=("Arial", 12, "bold")).pack()
        
        btn_frame = tk.Frame(left_frame)
        btn_frame.pack(fill=tk.X, pady=5)
        tk.Button(btn_frame, text="Создать группу", command=self.create_group, width=12).pack(side=tk.LEFT, padx=2)
        tk.Button(btn_frame, text="Удалить группу", command=self.delete_group, width=12).pack(side=tk.LEFT, padx=2)
        
        self.groups_listbox = tk.Listbox(left_frame, height=20)
        self.groups_listbox.pack(fill=tk.BOTH, expand=True)
        self.groups_listbox.bind("<<ListboxSelect>>", self.on_group_select)
        
        tk.Label(right_frame, text="Валюты в группе", font=("Arial", 12, "bold")).pack()
        
        btn_frame2 = tk.Frame(right_frame)
        btn_frame2.pack(fill=tk.X, pady=5)
        tk.Button(btn_frame2, text="Добавить валюту", command=self.add_to_group, width=15).pack(side=tk.LEFT, padx=2)
        tk.Button(btn_frame2, text="Удалить из группы", command=self.remove_from_group, width=15).pack(side=tk.LEFT, padx=2)
        tk.Button(btn_frame2, text="Показать курсы", command=self.show_group_rates, width=15).pack(side=tk.LEFT, padx=2)
        
        self.currencies_listbox = tk.Listbox(right_frame, height=20)
        self.currencies_listbox.pack(fill=tk.BOTH, expand=True)
    
    def get_currency_data(self):
        try:
            url = "https://www.cbr-xml-daily.ru/daily_json.js"
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=10) as r:
                return json.loads(r.read().decode('utf-8'))['Valute']
        except:
            return None
    
    def show_all_currencies(self):
        for row in self.currency_tree.get_children():
            self.currency_tree.delete(row)
        
        data = self.get_currency_data()
        if data:
            for code, info in sorted(data.items()):
                self.currency_tree.insert("", tk.END, values=(
                    code, info['Nominal'], info['Name'], f"{info['Value']:.4f}"
                ))
            self.status.config(text="Курсы обновлены")
        else:
            messagebox.showerror("", "Не удалось загрузить курсы")
    
    def search_currency(self):
        code = simpledialog.askstring("Поиск", "Введите код валюты (USD, EUR):")
        if code:
            code = code.upper()
            data = self.get_currency_data()
            if data and code in data:
                i = data[code]
                msg = f"Код: {code}\nНазвание: {i['Name']}\nНоминал: {i['Nominal']}\nКурс: {i['Value']:.4f} руб."
                messagebox.showinfo("Валюта", msg)
            else:
                messagebox.showerror("", "Валюта не найдена")
    
    def load_groups(self):
        self.groups_listbox.delete(0, tk.END)
        self.c.execute("SELECT name FROM groups")
        for row in self.c.fetchall():
            self.groups_listbox.insert(tk.END, row[0])
    
    def load_group_currencies(self, group_name):
        self.currencies_listbox.delete(0, tk.END)
        self.c.execute("SELECT id FROM groups WHERE name=?", (group_name,))
        row = self.c.fetchone()
        if row:
            self.c.execute("SELECT currency_code FROM group_currencies WHERE group_id=?", (row[0],))
            for r in self.c.fetchall():
                self.currencies_listbox.insert(tk.END, r[0])
    
    def on_group_select(self, event):
        sel = self.groups_listbox.curselection()
        if sel:
            group_name = self.groups_listbox.get(sel[0])
            self.load_group_currencies(group_name)
            self.current_group = group_name
    
    def create_group(self):
        name = simpledialog.askstring("Создать группу", "Название группы:")
        if name:
            try:
                self.c.execute("INSERT INTO groups (name) VALUES (?)", (name,))
                self.conn.commit()
                self.load_groups()
                messagebox.showinfo("", "Группа создана")
            except:
                messagebox.showerror("", "Группа уже существует")
    
    def delete_group(self):
        sel = self.groups_listbox.curselection()
        if not sel:
            messagebox.showwarning("", "Выберите группу")
            return
        if messagebox.askyesno("", "Удалить группу?"):
            group_name = self.groups_listbox.get(sel[0])
            self.c.execute("SELECT id FROM groups WHERE name=?", (group_name,))
            row = self.c.fetchone()
            if row:
                self.c.execute("DELETE FROM group_currencies WHERE group_id=?", (row[0],))
                self.c.execute("DELETE FROM groups WHERE id=?", (row[0],))
                self.conn.commit()
                self.load_groups()
                self.currencies_listbox.delete(0, tk.END)
    
    def add_to_group(self):
        sel = self.groups_listbox.curselection()
        if not sel:
            messagebox.showwarning("", "Выберите группу")
            return
        
        code = simpledialog.askstring("Добавить валюту", "Код валюты (USD, EUR):")
        if code:
            code = code.upper()
            data = self.get_currency_data()
            if not data or code not in data:
                messagebox.showerror("", "Валюта не найдена")
                return
            
            group_name = self.groups_listbox.get(sel[0])
            self.c.execute("SELECT id FROM groups WHERE name=?", (group_name,))
            row = self.c.fetchone()
            if row:
                try:
                    self.c.execute("INSERT INTO group_currencies (group_id, currency_code) VALUES (?, ?)", (row[0], code))
                    self.conn.commit()
                    self.load_group_currencies(group_name)
                    messagebox.showinfo("", "Валюта добавлена")
                except:
                    messagebox.showerror("", "Валюта уже есть в группе")
    
    def remove_from_group(self):
        sel_group = self.groups_listbox.curselection()
        sel_currency = self.currencies_listbox.curselection()
        if not sel_group or not sel_currency:
            messagebox.showwarning("", "Выберите группу и валюту")
            return
        
        group_name = self.groups_listbox.get(sel_group[0])
        currency = self.currencies_listbox.get(sel_currency[0])
        
        if messagebox.askyesno("", f"Удалить {currency} из группы?"):
            self.c.execute("SELECT id FROM groups WHERE name=?", (group_name,))
            row = self.c.fetchone()
            if row:
                self.c.execute("DELETE FROM group_currencies WHERE group_id=? AND currency_code=?", (row[0], currency))
                self.conn.commit()
                self.load_group_currencies(group_name)
    
    def show_group_rates(self):
        sel = self.groups_listbox.curselection()
        if not sel:
            messagebox.showwarning("", "Выберите группу")
            return
        
        group_name = self.groups_listbox.get(sel[0])
        self.c.execute("SELECT id FROM groups WHERE name=?", (group_name,))
        row = self.c.fetchone()
        if not row:
            return
        
        self.c.execute("SELECT currency_code FROM group_currencies WHERE group_id=?", (row[0],))
        currencies = [r[0] for r in self.c.fetchall()]
        
        if not currencies:
            messagebox.showinfo("", "В группе нет валют")
            return
        
        data = self.get_currency_data()
        if not data:
            messagebox.showerror("", "Не удалось загрузить курсы")
            return
        
        msg = f"Группа: {group_name}\n\n"
        for code in currencies:
            if code in data:
                i = data[code]
                msg += f"{code}: {i['Name']} - {i['Value']:.4f} руб.\n"
            else:
                msg += f"{code}: данные не найдены\n"
        
        messagebox.showinfo("Курсы валют в группе", msg)

if __name__ == "__main__":
    root = tk.Tk()
    app = CurrencyApp(root)
    root.mainloop()