import tkinter as tk
from tkinter import ttk, messagebox

from weather_logic import WeatherRecord, WeatherStorage

class WeatherDiaryApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Дневник погоды")
        self.root.geometry("900x550")
        self.root.resizable(True, True)

        self.storage = WeatherStorage()
        self.records = self.storage.load()
        self.filtered_records = self.records.copy()

        self.setup_ui()

        self.refresh_table()

    def setup_ui(self):
        main_panel = ttk.Frame(self.root, padding="10")
        main_panel.pack(fill=tk.BOTH, expand=True)

        left_panel = ttk.LabelFrame(main_panel, text="+ Добавление записи", padding="10")
        left_panel.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))

        ttk.Label(left_panel, text="Дата (Год-Месяц-День):").pack(anchor=tk.W, pady=(0, 5))
        self.date_entry = ttk.Entry(left_panel, width=25)
        self.date_entry.pack(fill=tk.X, pady=(0, 10))
        self.date_entry.insert(0, "2026-04-26")

        ttk.Label(left_panel, text="Температура (Цельсия):").pack(anchor=tk.W, pady=(0, 5))
        self.temp_entry = ttk.Entry(left_panel, width=25)
        self.temp_entry.pack(fill=tk.X, pady=(0, 10))
        self.temp_entry.insert(0, "15.5")

        ttk.Label(left_panel, text="Описание погоды:").pack(anchor=tk.W, pady=(0, 5))
        self.desc_entry = ttk.Entry(left_panel, width=25)
        self.desc_entry.pack(fill=tk.X, pady=(0, 10))
        self.desc_entry.insert(0, "Солнечно, безветренно")

        self.precipitation_var = tk.BooleanVar()
        self.precipitation_check = ttk.Checkbutton(left_panel, text="Были осадки",
                                                   variable=self.precipitation_var)
        self.precipitation_check.pack(anchor=tk.W, pady=(0, 15))

        self.add_button = ttk.Button(left_panel, text="✅ Добавить запись",
                                     command=self.add_record)
        self.add_button.pack(fill=tk.X, pady=(0, 10))

        self.save_button = ttk.Button(left_panel, text="💾 Сохранить в JSON",
                                      command=self.save_to_file)
        self.save_button.pack(fill=tk.X)

        right_panel = ttk.Frame(main_panel)
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        filter_frame = ttk.LabelFrame(right_panel, text="Фильтрация записей", padding="10")
        filter_frame.pack(fill=tk.X, pady=(0, 10))

        date_filter_frame = ttk.Frame(filter_frame)
        date_filter_frame.pack(fill=tk.X, pady=(0, 10))

        #Дата
        ttk.Label(date_filter_frame, text="Дата:").pack(side=tk.LEFT, padx=(0, 5))
        self.filter_date_entry = ttk.Entry(date_filter_frame, width=15)
        self.filter_date_entry.pack(side=tk.LEFT, padx=(0, 10))
        self.filter_date_entry.insert(0, "2026-04-26")

        self.filter_date_button = ttk.Button(date_filter_frame, text="Фильтр по дате",
                                             command=self.filter_by_date)
        self.filter_date_button.pack(fill=tk.X, pady=(0, 10))

        #Температура
        temp_filter_frame = ttk.Frame(filter_frame)
        temp_filter_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(temp_filter_frame, text="Температура выше:").pack(side=tk.LEFT, padx=(0, 5))
        self.filter_temp_entry = ttk.Entry(temp_filter_frame, width=10)
        self.filter_temp_entry.pack(side=tk.LEFT, padx=(0, 10))
        self.filter_temp_entry.insert(0, "10")

        self.filter_temp_button = ttk.Button(temp_filter_frame, text="Фильтр по температуре",
                                             command=self.filter_by_temperature)
        self.filter_temp_button.pack(side=tk.LEFT)

        #Сброс
        self.reset_filter_button = ttk.Button(filter_frame, text="Показать все записи",
                                              command=self.reset_filter)
        self.reset_filter_button.pack(pady=(10, 0))

        #Таблица записей
        table_frame = ttk.LabelFrame(right_panel, text="Список записей", padding="10")
        table_frame.pack(fill=tk.BOTH, expand=True)

        colums = ("date", "temperature", "description", "precipitation")
        self.tree = ttk.Treeview(table_frame, columns=colums, show="headings", height=15)

        self.tree.heading("date", text="Дата")
        self.tree.heading("temperature", text="Температура")
        self.tree.heading("description", text="Описание")
        self.tree.heading("precipitation", text="Осадки")

        self.tree.column("date", width=100)
        self.tree.column("temperature", width=100)
        self.tree.column("description", width=250)
        self.tree.column("precipitation", width=80)

        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        #Удаление
        self.delete_button = ttk.Button(table_frame, text="Удалить выбранную запись",
                                        command=self.delete_record)
        self.delete_button.pack(pady=(10, 0))

    def refresh_table(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        for record in self.filtered_records:
            precipitation_text = "Да" if record.precipitation else "Нет"
            self.tree.insert("", tk.END, values=(
                record.date,
                f"{record.temperature}°C",
                record.description,
                precipitation_text
            ))

    def add_record(self):
        date = self.date_entry.get().strip()
        temperature = self.temp_entry.get().strip()
        description = self.desc_entry.get().strip()
        precipitation = self.precipitation_var.get()

        error = WeatherRecord.validate(date, temperature, description, precipitation)

        if error:
            messagebox.showerror("Ошибка ввода", error)
            return

        temp_float = float(temperature)
        new_record = WeatherRecord(date, temp_float, description, precipitation)

        self.records.append(new_record)
        self.filtered_records = self.records.copy()

        self.refresh_table()

        self.date_entry.delete(0, tk.END)
        self.date_entry.insert(0, "2026-04-26")

        self.temp_entry.delete(0, tk.END)
        self.temp_entry.insert(0, "15.5")

        self.desc_entry.delete(0, tk.END)
        self.desc_entry.insert(0, "Солнечно, безветренно")

        self.precipitation_var.set(False)

        messagebox.showinfo("","Запись добавлена")

    def filter_by_date(self):
        filter_date = self.filter_date_entry.get().strip()

        if not filter_date:
            messagebox.showwarning("Предупреждение", "Введите дату для фильтирации")
            return

        try:
            from datetime import datetime
            datetime.strptime(filter_date, "%Y-%m-%d")
        except ValueError:
            messagebox.showerror("Ошибка", "Неверный фориат даты")
            return

        self.filtered_records = [r for r in self.records if r.date == filter_date]
        self.refresh_table()

        messagebox.showinfo("Фильтр", f"Найдено {len(self.filtered_records)} записей")

    def filter_by_temperature(self):
        temp_str = self.filter_temp_entry.get().strip()

        if not temp_str:
            messagebox.showwarning("Предупреждение", "Введите температуру")
            return

        try:
            min_temp = float(temp_str)
        except ValueError:
            messagebox.showerror("Ошибка", "Температура должна быть числом")
            return

        self.filtered_records = [r for r in self.records if r.temperature > min_temp]
        self.refresh_table()

        messagebox.showinfo("Фильтр", f"Найдено {len(self.filtered_records)} записей с температурой выше {min_temp}°C")

    def reset_filter(self):
        self.filtered_records = self.records.copy()
        self.refresh_table()
        messagebox.showinfo("Фильтр", "Показаны все записи")

    def save_to_file(self):
        try:
            self.storage.save(self.records)
            messagebox.showinfo("Сохранение",
                                f"Успешно сохранено {len(self.records)} записей в файл {self.storage.filename}")
        except Exception as e:
            messagebox.showerror("Ошибка сохранения",
                                 f"Не удалось сохранить данные: {e}")

    def delete_record(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Предупреждение", "Выберите запись для удаления")
            return

        answer = messagebox.askyesno("Подтверждение удаления",
                                     "Вы уверены, что хотите удалить запись?")

        if not answer:
            return

        selected_index = self.tree.index(selected[0])

        if selected_index < len(self.filtered_records):
            record_to_delete = self.filtered_records[selected_index]

            if record_to_delete in self.records:
                self.records.remove(record_to_delete)
            self.filtered_records = self.records.copy()
            self.refresh_table()
            messagebox.showinfo("","Запись удалена")

if __name__ == "__main__":
    root = tk.Tk()
    app = WeatherDiaryApp(root)
    root.mainloop()