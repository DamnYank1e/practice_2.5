import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog

class DrinkApp:
    def __init__(self, root):
        self.root = root
        self.root.title("I love drink")
        self.root.geometry("900x650")
        
        self.conn = sqlite3.connect("drink_shop.db")
        self.c = self.conn.cursor()
        
        self.c.execute('''CREATE TABLE IF NOT EXISTS alcohols 
            (id INTEGER PRIMARY KEY, name TEXT, strength REAL, price REAL, qty INTEGER)''')
        self.c.execute('''CREATE TABLE IF NOT EXISTS ingredients 
            (id INTEGER PRIMARY KEY, name TEXT, qty INTEGER)''')
        self.c.execute('''CREATE TABLE IF NOT EXISTS cocktails 
            (id INTEGER PRIMARY KEY, name TEXT, composition TEXT, price REAL, strength REAL)''')
        
        if not self.c.execute("SELECT * FROM alcohols").fetchone():
            for n,s,p,q in [("Водка",40,300,10),("Ром",40,350,8),("Текила",38,400,5)]:
                self.c.execute("INSERT INTO alcohols (name,strength,price,qty) VALUES (?,?,?,?)",(n,s,p,q))
            for n,q in [("Апельсиновый сок",20),("Тоник",25),("Кола",30)]:
                self.c.execute("INSERT INTO ingredients (name,qty) VALUES (?,?)",(n,q))
            for n,c,p in [("Мохито","Ром,Лайм",400),("Джин-тоник","Джин,Тоник",350)]:
                self.c.execute("INSERT INTO cocktails (name,composition,price,strength) VALUES (?,?,?,0)",(n,c,p))
            self.conn.commit()
        
        self.create_ui()
        self.load_data()
    
    def create_ui(self):
        nb = ttk.Notebook(self.root)
        nb.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        frame1 = ttk.Frame(nb)
        nb.add(frame1, text="Алкоголь")
        self.create_alcohol_tab(frame1)
        
        frame2 = ttk.Frame(nb)
        nb.add(frame2, text="Ингредиенты")
        self.create_ingredient_tab(frame2)
        
        frame3 = ttk.Frame(nb)
        nb.add(frame3, text="Коктейли")
        self.create_cocktail_tab(frame3)
        
        frame4 = ttk.Frame(nb)
        nb.add(frame4, text="Продажи")
        self.create_sales_tab(frame4)
        
        self.status = tk.Label(self.root, text="Готово", relief=tk.SUNKEN)
        self.status.pack(side=tk.BOTTOM, fill=tk.X)
    
    def create_alcohol_tab(self, parent):
        btn_frame = tk.Frame(parent)
        btn_frame.pack(fill=tk.X, padx=5, pady=5)
        
        tk.Button(btn_frame, text="Добавить", command=self.add_alcohol, width=10).pack(side=tk.LEFT, padx=2)
        tk.Button(btn_frame, text="Пополнить", command=self.restock_alcohol, width=10).pack(side=tk.LEFT, padx=2)
        tk.Button(btn_frame, text="Удалить", command=self.delete_alcohol, width=10).pack(side=tk.LEFT, padx=2)
        
        cols = ("ID", "Название", "Крепость", "Цена", "Остаток")
        self.alcohol_tree = ttk.Treeview(parent, columns=cols, show="headings", height=18)
        for col in cols:
            self.alcohol_tree.heading(col, text=col)
            self.alcohol_tree.column(col, width=100)
        self.alcohol_tree.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
    
    def create_ingredient_tab(self, parent):
        btn_frame = tk.Frame(parent)
        btn_frame.pack(fill=tk.X, padx=5, pady=5)
        
        tk.Button(btn_frame, text="Добавить", command=self.add_ingredient, width=10).pack(side=tk.LEFT, padx=2)
        tk.Button(btn_frame, text="Пополнить", command=self.restock_ingredient, width=10).pack(side=tk.LEFT, padx=2)
        tk.Button(btn_frame, text="Удалить", command=self.delete_ingredient, width=10).pack(side=tk.LEFT, padx=2)
        
        cols = ("ID", "Название", "Остаток")
        self.ingredient_tree = ttk.Treeview(parent, columns=cols, show="headings", height=18)
        for col in cols:
            self.ingredient_tree.heading(col, text=col)
            self.ingredient_tree.column(col, width=150)
        self.ingredient_tree.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
    
    def create_cocktail_tab(self, parent):
        btn_frame = tk.Frame(parent)
        btn_frame.pack(fill=tk.X, padx=5, pady=5)
        
        tk.Button(btn_frame, text="Добавить", command=self.add_cocktail, width=10).pack(side=tk.LEFT, padx=2)
        tk.Button(btn_frame, text="Удалить", command=self.delete_cocktail, width=10).pack(side=tk.LEFT, padx=2)
        
        cols = ("ID", "Название", "Крепость", "Цена", "Состав")
        self.cocktail_tree = ttk.Treeview(parent, columns=cols, show="headings", height=18)
        for col in cols:
            self.cocktail_tree.heading(col, text=col)
        self.cocktail_tree.column("ID", width=50)
        self.cocktail_tree.column("Название", width=150)
        self.cocktail_tree.column("Крепость", width=80)
        self.cocktail_tree.column("Цена", width=80)
        self.cocktail_tree.column("Состав", width=300)
        self.cocktail_tree.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
    
    def create_sales_tab(self, parent):
        f1 = tk.LabelFrame(parent, text="Продажа")
        f1.pack(fill=tk.X, padx=10, pady=5)
        
        tk.Label(f1, text="Тип:").grid(row=0, column=0, padx=5, pady=5)
        self.sale_type = ttk.Combobox(f1, values=["Коктейль", "Алкоголь"], width=12)
        self.sale_type.grid(row=0, column=1, padx=5, pady=5)
        self.sale_type.bind("<<ComboboxSelected>>", self.update_sale_combo)
        
        tk.Label(f1, text="Товар:").grid(row=0, column=2, padx=5, pady=5)
        self.sale_item = ttk.Combobox(f1, width=20)
        self.sale_item.grid(row=0, column=3, padx=5, pady=5)
        
        tk.Label(f1, text="Кол-во:").grid(row=0, column=4, padx=5, pady=5)
        self.sale_qty = tk.Entry(f1, width=8)
        self.sale_qty.grid(row=0, column=5, padx=5, pady=5)
        
        tk.Button(f1, text="Продать", command=self.sell, bg="#90EE90").grid(row=0, column=6, padx=10, pady=5)
        
        f2 = tk.LabelFrame(parent, text="Пополнение")
        f2.pack(fill=tk.X, padx=10, pady=5)
        
        tk.Label(f2, text="Тип:").grid(row=0, column=0, padx=5, pady=5)
        self.restock_type = ttk.Combobox(f2, values=["Алкоголь", "Ингредиент"], width=12)
        self.restock_type.grid(row=0, column=1, padx=5, pady=5)
        self.restock_type.bind("<<ComboboxSelected>>", self.update_restock_combo)
        
        tk.Label(f2, text="Товар:").grid(row=0, column=2, padx=5, pady=5)
        self.restock_item = ttk.Combobox(f2, width=20)
        self.restock_item.grid(row=0, column=3, padx=5, pady=5)
        
        tk.Label(f2, text="Кол-во:").grid(row=0, column=4, padx=5, pady=5)
        self.restock_qty = tk.Entry(f2, width=8)
        self.restock_qty.grid(row=0, column=5, padx=5, pady=5)
        
        tk.Button(f2, text="Пополнить", command=self.restock, bg="#FFD700").grid(row=0, column=6, padx=10, pady=5)
        
        self.update_sale_combo()
        self.update_restock_combo()
    
    def load_data(self):
        for row in self.alcohol_tree.get_children():
            self.alcohol_tree.delete(row)
        for row in self.c.execute("SELECT * FROM alcohols").fetchall():
            self.alcohol_tree.insert("", tk.END, values=row)
        
        for row in self.ingredient_tree.get_children():
            self.ingredient_tree.delete(row)
        for row in self.c.execute("SELECT * FROM ingredients").fetchall():
            self.ingredient_tree.insert("", tk.END, values=row)
        
        for row in self.cocktail_tree.get_children():
            self.cocktail_tree.delete(row)
        for row in self.c.execute("SELECT * FROM cocktails").fetchall():
            self.cocktail_tree.insert("", tk.END, values=row)
    
    def add_alcohol(self):
        win = tk.Toplevel(self.root)
        win.title("Добавить алкоголь")
        win.geometry("300x280")
        win.transient(self.root)
        win.grab_set()
        
        tk.Label(win, text="Название:").pack(pady=5)
        name = tk.Entry(win)
        name.pack(pady=5)
        
        tk.Label(win, text="Крепость (%):").pack(pady=5)
        strength = tk.Entry(win)
        strength.pack(pady=5)
        
        tk.Label(win, text="Цена:").pack(pady=5)
        price = tk.Entry(win)
        price.pack(pady=5)
        
        tk.Label(win, text="Количество:").pack(pady=5)
        qty = tk.Entry(win)
        qty.pack(pady=5)
        
        def save():
            try:
                self.c.execute("INSERT INTO alcohols (name,strength,price,qty) VALUES (?,?,?,?)",
                              (name.get(), float(strength.get()), float(price.get()), int(qty.get())))
                self.conn.commit()
                self.load_data()
                win.destroy()
                messagebox.showinfo("", "Добавлено")
            except:
                messagebox.showerror("", "Ошибка")
        
        tk.Button(win, text="СОХРАНИТЬ", command=save, bg="green", fg="white", font=("Arial", 12)).pack(pady=15)
    
    def add_ingredient(self):
        win = tk.Toplevel(self.root)
        win.title("Добавить ингредиент")
        win.geometry("300x250")
        win.transient(self.root)
        win.grab_set()
        
        tk.Label(win, text="Название:").pack(pady=5)
        name = tk.Entry(win)
        name.pack(pady=5)
        
        tk.Label(win, text="Количество:").pack(pady=5)
        qty = tk.Entry(win)
        qty.pack(pady=5)
        
        def save():
            try:
                self.c.execute("INSERT INTO ingredients (name,qty) VALUES (?,?)", (name.get(), int(qty.get())))
                self.conn.commit()
                self.load_data()
                win.destroy()
                messagebox.showinfo("", "Добавлено")
            except:
                messagebox.showerror("", "Ошибка")
        
        tk.Button(win, text="СОХРАНИТЬ", command=save, bg="green", fg="white", font=("Arial", 12)).pack(pady=15)
    
    def add_cocktail(self):
        win = tk.Toplevel(self.root)
        win.title("Добавить коктейль")
        win.geometry("350x300")
        win.transient(self.root)
        win.grab_set()
        
        tk.Label(win, text="Название:").pack(pady=5)
        name = tk.Entry(win, width=30)
        name.pack(pady=5)
        
        tk.Label(win, text="Состав (алкоголь через запятую):").pack(pady=5)
        comp = tk.Entry(win, width=30)
        comp.pack(pady=5)
        
        tk.Label(win, text="Цена:").pack(pady=5)
        price = tk.Entry(win, width=30)
        price.pack(pady=5)
        
        def save():
            try:
                total, cnt = 0, 0
                for alc in comp.get().split(','):
                    alc = alc.strip()
                    res = self.c.execute("SELECT strength FROM alcohols WHERE name=?", (alc,)).fetchone()
                    if res:
                        total += res[0]
                        cnt += 1
                strength = total / cnt if cnt > 0 else 0
                
                self.c.execute("INSERT INTO cocktails (name,composition,price,strength) VALUES (?,?,?,?)",
                              (name.get(), comp.get(), float(price.get()), strength))
                self.conn.commit()
                self.load_data()
                win.destroy()
                messagebox.showinfo("", f"Добавлено! Крепость: {strength:.1f}%")
            except:
                messagebox.showerror("", "Ошибка")
        
        tk.Button(win, text="СОХРАНИТЬ", command=save, bg="green", fg="white", font=("Arial", 12)).pack(pady=15)
    
    def restock_alcohol(self):
        sel = self.alcohol_tree.selection()
        if not sel:
            messagebox.showwarning("", "Выберите напиток")
            return
        name = self.alcohol_tree.item(sel[0])['values'][1]
        qty = simpledialog.askinteger("", f"Сколько добавить к {name}?")
        if qty and qty > 0:
            self.c.execute("UPDATE alcohols SET qty = qty + ? WHERE name=?", (qty, name))
            self.conn.commit()
            self.load_data()
    
    def restock_ingredient(self):
        sel = self.ingredient_tree.selection()
        if not sel:
            messagebox.showwarning("", "Выберите ингредиент")
            return
        name = self.ingredient_tree.item(sel[0])['values'][1]
        qty = simpledialog.askinteger("", f"Сколько добавить к {name}?")
        if qty and qty > 0:
            self.c.execute("UPDATE ingredients SET qty = qty + ? WHERE name=?", (qty, name))
            self.conn.commit()
            self.load_data()
    
    def delete_alcohol(self):
        sel = self.alcohol_tree.selection()
        if sel and messagebox.askyesno("", "Удалить?"):
            id = self.alcohol_tree.item(sel[0])['values'][0]
            self.c.execute("DELETE FROM alcohols WHERE id=?", (id,))
            self.conn.commit()
            self.load_data()
    
    def delete_ingredient(self):
        sel = self.ingredient_tree.selection()
        if sel and messagebox.askyesno("", "Удалить?"):
            id = self.ingredient_tree.item(sel[0])['values'][0]
            self.c.execute("DELETE FROM ingredients WHERE id=?", (id,))
            self.conn.commit()
            self.load_data()
    
    def delete_cocktail(self):
        sel = self.cocktail_tree.selection()
        if sel and messagebox.askyesno("", "Удалить?"):
            id = self.cocktail_tree.item(sel[0])['values'][0]
            self.c.execute("DELETE FROM cocktails WHERE id=?", (id,))
            self.conn.commit()
            self.load_data()
    
    def update_sale_combo(self, event=None):
        t = self.sale_type.get()
        if t == "Коктейль":
            self.sale_item['values'] = [r[0] for r in self.c.execute("SELECT name FROM cocktails").fetchall()]
        else:
            self.sale_item['values'] = [r[0] for r in self.c.execute("SELECT name FROM alcohols").fetchall()]
    
    def update_restock_combo(self, event=None):
        t = self.restock_type.get()
        if t == "Алкоголь":
            self.restock_item['values'] = [r[0] for r in self.c.execute("SELECT name FROM alcohols").fetchall()]
        else:
            self.restock_item['values'] = [r[0] for r in self.c.execute("SELECT name FROM ingredients").fetchall()]
    
    def sell(self):
        t = self.sale_type.get()
        name = self.sale_item.get()
        if not name:
            return
        try:
            qty = int(self.sale_qty.get())
            if t == "Коктейль":
                price = self.c.execute("SELECT price FROM cocktails WHERE name=?", (name,)).fetchone()[0]
                total = price * qty
                messagebox.showinfo("", f"Продано: {name} x{qty} = {total} руб.")
            else:
                current, price = self.c.execute("SELECT qty, price FROM alcohols WHERE name=?", (name,)).fetchone()
                if current < qty:
                    messagebox.showerror("", f"Не хватает. В наличии: {current}")
                    return
                self.c.execute("UPDATE alcohols SET qty = qty - ? WHERE name=?", (qty, name))
                self.conn.commit()
                self.load_data()
                total = price * qty
                messagebox.showinfo("", f"Продано: {name} x{qty} = {total} руб.")
            self.status.config(text=f"Продано: {name} x{qty} на {total} руб.")
        except:
            messagebox.showerror("", "Ошибка")
    
    def restock(self):
        t = self.restock_type.get()
        name = self.restock_item.get()
        try:
            qty = int(self.restock_qty.get())
            if t == "Алкоголь":
                self.c.execute("UPDATE alcohols SET qty = qty + ? WHERE name=?", (qty, name))
            else:
                self.c.execute("UPDATE ingredients SET qty = qty + ? WHERE name=?", (qty, name))
            self.conn.commit()
            self.load_data()
            messagebox.showinfo("", f"Добавлено {qty} шт.")
        except:
            messagebox.showerror("", "Ошибка")

if __name__ == "__main__":
    root = tk.Tk()
    app = DrinkApp(root)
    root.mainloop()