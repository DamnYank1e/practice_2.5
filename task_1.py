import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog

class StudentApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Студенты")
        self.root.geometry("750x500")
        
        self.init_db()
        self.create_ui()
        self.load_data()
    
    def init_db(self):
        self.conn = sqlite3.connect("students.db")
        self.cursor = self.conn.cursor()
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT, surname TEXT, patronymic TEXT,
                group_name TEXT, grade1 INTEGER, grade2 INTEGER, grade3 INTEGER, grade4 INTEGER
            )
        ''')
        self.conn.commit()
    
    def create_ui(self):
        btn_frame = tk.Frame(self.root)
        btn_frame.pack(fill=tk.X, padx=5, pady=5)
        
        buttons = [
            ("Добавить", self.add_student),
            ("Редактировать", self.edit_student),
            ("Удалить", self.delete_student),
            ("Просмотр", self.view_student),
            ("Ср.балл группы", self.group_avg)
        ]
        for text, cmd in buttons:
            tk.Button(btn_frame, text=text, command=cmd, width=15).pack(side=tk.LEFT, padx=2)
        
        columns = ("ID", "Фамилия", "Имя", "Группа", "Оценки", "Ср.балл")
        self.tree = ttk.Treeview(self.root, columns=columns, show="headings", height=18)
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100 if col != "Оценки" else 150)
        self.tree.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.status = tk.Label(self.root, text="", relief=tk.SUNKEN)
        self.status.pack(side=tk.BOTTOM, fill=tk.X)
    
    def load_data(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        
        self.cursor.execute("SELECT * FROM students")
        for row in self.cursor.fetchall():
            grades = [row[5], row[6], row[7], row[8]]
            avg = sum(grades) / 4
            self.tree.insert("", tk.END, values=(
                row[0], row[2], row[1], row[4], f"{grades[0]},{grades[1]},{grades[2]},{grades[3]}", f"{avg:.2f}"
            ))
        
        self.cursor.execute("SELECT COUNT(*) FROM students")
        self.status.config(text=f"Всего: {self.cursor.fetchone()[0]}")
    
    def get_student_data(self, student=None):
        dialog = tk.Toplevel(self.root)
        dialog.title("Студент")
        dialog.geometry("400x450")
        dialog.resizable(False, False)
        
        tk.Label(dialog, text="Фамилия:", font=("Arial", 10)).grid(row=0, column=0, padx=10, pady=5, sticky="e")
        surname_entry = tk.Entry(dialog, width=25)
        surname_entry.grid(row=0, column=1, padx=10, pady=5)
        
        tk.Label(dialog, text="Имя:", font=("Arial", 10)).grid(row=1, column=0, padx=10, pady=5, sticky="e")
        name_entry = tk.Entry(dialog, width=25)
        name_entry.grid(row=1, column=1, padx=10, pady=5)
        
        tk.Label(dialog, text="Отчество:", font=("Arial", 10)).grid(row=2, column=0, padx=10, pady=5, sticky="e")
        patronymic_entry = tk.Entry(dialog, width=25)
        patronymic_entry.grid(row=2, column=1, padx=10, pady=5)
        
        tk.Label(dialog, text="Группа:", font=("Arial", 10)).grid(row=3, column=0, padx=10, pady=5, sticky="e")
        group_entry = tk.Entry(dialog, width=25)
        group_entry.grid(row=3, column=1, padx=10, pady=5)
        
        tk.Label(dialog, text="Оценки (от 2 до 5):", font=("Arial", 10, "bold")).grid(row=4, column=0, columnspan=2, pady=10)
        
        grade_frame = tk.Frame(dialog)
        grade_frame.grid(row=5, column=0, columnspan=2, pady=5)
        
        grade_entries = []
        for i in range(4):
            frame = tk.Frame(grade_frame)
            frame.pack(side=tk.LEFT, padx=10)
            tk.Label(frame, text=f"Оц.{i+1}", font=("Arial", 9)).pack()
            e = tk.Entry(frame, width=5, justify="center")
            e.pack(pady=2)
            grade_entries.append(e)
        
        if student:
            surname_entry.insert(0, student[2])
            name_entry.insert(0, student[1])
            patronymic_entry.insert(0, student[3] or "")
            group_entry.insert(0, student[4])
            for i, g in enumerate([student[5], student[6], student[7], student[8]]):
                grade_entries[i].insert(0, str(g))
        
        result = None
        def save():
            nonlocal result
            try:
                surname = surname_entry.get().strip()
                name = name_entry.get().strip()
                patronymic = patronymic_entry.get().strip()
                group = group_entry.get().strip()
                
                if not surname or not name or not group:
                    raise ValueError("Заполните фамилию, имя и группу")
                
                grades = []
                for i, e in enumerate(grade_entries):
                    val = e.get().strip()
                    if not val:
                        raise ValueError(f"Оценка {i+1} не заполнена")
                    g = int(val)
                    if g < 2 or g > 5:
                        raise ValueError(f"Оценка {i+1} должна быть от 2 до 5")
                    grades.append(g)
                
                result = (name, surname, patronymic, group, grades)
                dialog.destroy()
            except ValueError as e:
                messagebox.showerror("Ошибка", str(e))
        
        btn_frame = tk.Frame(dialog)
        btn_frame.grid(row=6, column=0, columnspan=2, pady=20)
        tk.Button(btn_frame, text="Сохранить", command=save, bg="#90EE90", width=12).pack(side=tk.LEFT, padx=10)
        tk.Button(btn_frame, text="Отмена", command=dialog.destroy, bg="#FFB6C1", width=12).pack(side=tk.LEFT, padx=10)
        
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.wait_window()
        return result
    
    def add_student(self):
        data = self.get_student_data()
        if data:
            self.cursor.execute('''
                INSERT INTO students (name, surname, patronymic, group_name, grade1, grade2, grade3, grade4)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (data[0], data[1], data[2], data[3], data[4][0], data[4][1], data[4][2], data[4][3]))
            self.conn.commit()
            self.load_data()
            messagebox.showinfo("Успех", "Студент добавлен")
    
    def edit_student(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("", "Выберите студента")
            return
        id = self.tree.item(selected[0])['values'][0]
        self.cursor.execute("SELECT * FROM students WHERE id=?", (id,))
        student = self.cursor.fetchone()
        data = self.get_student_data(student)
        if data:
            self.cursor.execute('''
                UPDATE students SET name=?, surname=?, patronymic=?, group_name=?, grade1=?, grade2=?, grade3=?, grade4=?
                WHERE id=?
            ''', (data[0], data[1], data[2], data[3], data[4][0], data[4][1], data[4][2], data[4][3], id))
            self.conn.commit()
            self.load_data()
            messagebox.showinfo("Успех", "Студент обновлён")
    
    def delete_student(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("", "Выберите студента")
            return
        if messagebox.askyesno("Подтверждение", "Удалить студента?"):
            id = self.tree.item(selected[0])['values'][0]
            self.cursor.execute("DELETE FROM students WHERE id=?", (id,))
            self.conn.commit()
            self.load_data()
            messagebox.showinfo("Успех", "Студент удалён")
    
    def view_student(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("", "Выберите студента")
            return
        id = self.tree.item(selected[0])['values'][0]
        self.cursor.execute("SELECT * FROM students WHERE id=?", (id,))
        s = self.cursor.fetchone()
        grades = [s[5], s[6], s[7], s[8]]
        avg = sum(grades) / 4
        msg = f"Фамилия: {s[2]}\nИмя: {s[1]}\nОтчество: {s[3] or '-'}\nГруппа: {s[4]}\nОценки: {grades[0]}, {grades[1]}, {grades[2]}, {grades[3]}\nСредний балл: {avg:.2f}"
        messagebox.showinfo("Студент", msg)
    
    def group_avg(self):
        group = simpledialog.askstring("Группа", "Введите группу:")
        if group:
            self.cursor.execute("SELECT grade1,grade2,grade3,grade4 FROM students WHERE group_name=?", (group,))
            grades = self.cursor.fetchall()
            if not grades:
                messagebox.showinfo("", "Нет студентов")
                return
            all_grades = [g for student in grades for g in student]
            avg = sum(all_grades) / len(all_grades)
            messagebox.showinfo("Результат", f"Группа: {group}\nСтудентов: {len(grades)}\nСредний балл: {avg:.2f}")

if __name__ == "__main__":
    root = tk.Tk()
    app = StudentApp(root)
    root.mainloop()