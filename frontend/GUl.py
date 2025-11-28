import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import sys
import os
import threading
from datetime import datetime

from backend.backend_api import BackendAPI
from backend.converter_core import ImageConverter


class SmartConvertGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("SmartConvert")
        self.root.geometry("750x650")
        self.root.minsize(700, 550)

        # Переменные состояния
        self.current_file = None
        self.is_batch_mode = False
        self.selected_files = []

        self.setup_ui()
        self.setup_styles()

    def setup_styles(self):
        """Настройка стилей интерфейса"""
        style = ttk.Style()
        style.configure("TFrame", background="#f8f9fa")
        style.configure("TLabel", background="#f8f9fa", font=("Arial", 10))
        style.configure("Title.TLabel", font=("Arial", 16, "bold"), foreground="#2c3e50")
        style.configure("TNotebook", background="#f8f9fa")
        style.configure("TNotebook.Tab", font=("Arial", 10, "bold"), padding=[10, 5])

        # Убираем пунктирную обводку для вкладок
        style.configure("TNotebook.Tab", focuscolor=style.configure(".")["background"])
        style.map("TNotebook.Tab", focuscolor=[])

    def setup_ui(self):
        """Создание интерфейса с вкладками"""
        # Основной фрейм
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Заголовок
        title_label = tk.Label(
            main_frame,
            text="SmartConvert",
            font=("Arial", 16, "bold"),
            fg="#2c3e50",
            bg="#f8f9fa"
        )
        title_label.pack(pady=15)

        # Создаем Notebook (вкладки)
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True, pady=10)

        # Вкладка изображений
        self.image_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.image_tab, text="Изображения")

        # Вкладка видео
        self.video_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.video_tab, text="Видео")

        # Вкладка аудио
        self.audio_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.audio_tab, text="Аудио")

        # Настраиваем содержимое вкладок
        self.setup_image_tab()
        self.setup_video_tab()
        self.setup_audio_tab()

    def setup_image_tab(self):
        """Настройка вкладки изображений"""
        # Фрейм выбора файлов
        file_frame = tk.Frame(self.image_tab, bg="#f8f9fa")
        file_frame.pack(pady=10, fill=tk.X)

        # Кнопка выбора файла
        self.select_btn = tk.Button(
            file_frame,
            text="Выбрать файл",
            command=self.select_file,
            bg="#3498db",
            fg="white",
            font=("Arial", 10, "bold"),
            padx=20,
            pady=8,
            cursor="hand2"
        )
        self.select_btn.pack(side=tk.LEFT, padx=5)

        # Кнопка выбора папки
        self.folder_btn = tk.Button(
            file_frame,
            text="Выбрать папку",
            command=self.select_folder,
            bg="#27ae60",
            fg="white",
            font=("Arial", 10, "bold"),
            padx=20,
            pady=8,
            cursor="hand2"
        )
        self.folder_btn.pack(side=tk.LEFT, padx=5)

        # Кнопка очистки
        self.clear_btn = tk.Button(
            file_frame,
            text="Очистить",
            command=self.clear_selection,
            bg="#95a5a6",
            fg="white",
            font=("Arial", 10, "bold"),
            padx=15,
            pady=8,
            cursor="hand2"
        )
        self.clear_btn.pack(side=tk.LEFT, padx=5)

        # Информация о файле
        info_frame = tk.Frame(self.image_tab, bg="#f8f9fa")
        info_frame.pack(pady=5, fill=tk.X)

        self.file_label = tk.Label(
            info_frame,
            text="Файл не выбран",
            font=("Arial", 10),
            wraplength=650,
            bg="#f8f9fa",
            fg="#7f8c8d"
        )
        self.file_label.pack()

        # Настройки конвертации
        self.setup_conversion_settings()

        # Управление конвертацией
        self.setup_conversion_controls()

        # Прогресс и статус
        self.setup_progress_display()

        # Список файлов (для пакетной обработки)
        self.setup_file_list()

        self.on_format_change()

    def setup_conversion_settings(self):
        """Настройки конвертации с переименованием"""
        settings_frame = tk.LabelFrame(
            self.image_tab,
            text="Настройки конвертации",
            font=("Arial", 11, "bold"),
            bg="#f8f9fa",
            fg="#2c3e50"
        )
        settings_frame.pack(pady=15, fill=tk.X)

        # Выбор формата
        self.setup_format_selection(settings_frame)

        # Настройки качества
        self.setup_quality_settings(settings_frame)

        # Настройки размера
        self.setup_size_settings(settings_frame)

        # Настройки переименования
        self.setup_rename_settings(settings_frame)

    def setup_format_selection(self, parent):
        """Выбор формата"""
        format_frame = tk.Frame(parent, bg="#f8f9fa")
        format_frame.pack(pady=10, padx=10, fill=tk.X)

        tk.Label(
            format_frame,
            text="Целевой формат:",
            font=("Arial", 10, "bold"),
            bg="#f8f9fa"
        ).pack(side=tk.LEFT)

        formats = ["JPG", "JPEG", "PNG", "WEBP", "BMP", "GIF"]
        self.format_var = tk.StringVar(value="JPG")
        self.format_combo = ttk.Combobox(
            format_frame,
            values=formats,
            textvariable=self.format_var,
            state="readonly",
            width=12,
            font=("Arial", 10)
        )
        self.format_combo.pack(side=tk.LEFT, padx=10)
        self.format_combo.bind('<<ComboboxSelected>>', self.on_format_change)
        self.format_var.trace('w', self.update_rename_preview)


    def setup_quality_settings(self, parent):
        """Настройки качества"""
        self.quality_frame = tk.Frame(parent, bg="#f8f9fa")

        tk.Label(
            self.quality_frame,
            text="Качество:",
            font=("Arial", 10, "bold"),
            bg="#f8f9fa"
        ).pack(side=tk.LEFT)

        self.quality_var = tk.IntVar(value=85)
        self.quality_scale = tk.Scale(
            self.quality_frame,
            from_=1,
            to=100,
            orient=tk.HORIZONTAL,
            variable=self.quality_var,
            length=200,
            showvalue=False,
            bg="#f8f9fa",
            highlightbackground="#f8f9fa",
            command=self.on_quality_change
        )
        self.quality_scale.pack(side=tk.LEFT, padx=10)

        self.quality_label = tk.Label(
            self.quality_frame,
            text="85%",
            font=("Arial", 9, "bold"),
            bg="#f8f9fa",
            fg="black",
            width=4
        )
        self.quality_label.pack(side=tk.LEFT)

        self.quality_frame.pack_forget()

    def setup_size_settings(self, parent):
        """Настройки размера"""
        size_frame = tk.Frame(parent, bg="#f8f9fa")
        size_frame.pack(pady=10, padx=10, fill=tk.X)

        tk.Label(
            size_frame,
            text="Размер:",
            font=("Arial", 10, "bold"),
            bg="#f8f9fa"
        ).pack(side=tk.LEFT)

        # Ширина
        tk.Label(
            size_frame,
            text="Ширина:",
            font=("Arial", 9),
            bg="#f8f9fa"
        ).pack(side=tk.LEFT, padx=(10, 2))

        self.width_var = tk.StringVar()
        self.width_entry = tk.Entry(
            size_frame,
            textvariable=self.width_var,
            width=6,
            font=("Arial", 9),
            bd=1,
            bg="white"
        )
        self.width_entry.pack(side=tk.LEFT, padx=2)

        # Высота
        tk.Label(
            size_frame,
            text="Высота:",
            font=("Arial", 9),
            bg="#f8f9fa"
        ).pack(side=tk.LEFT, padx=(10, 2))

        self.height_var = tk.StringVar()
        self.height_entry = tk.Entry(
            size_frame,
            textvariable=self.height_var,
            width=6,
            font=("Arial", 9),
            bd=1,
            bg="white"
        )
        self.height_entry.pack(side=tk.LEFT, padx=2)

        tk.Label(
            size_frame,
            text="px",
            font=("Arial", 9),
            bg="#f8f9fa"
        ).pack(side=tk.LEFT, padx=2)

        # Кнопка сброса размера
        reset_size_btn = tk.Button(
            size_frame,
            text="Сбросить",
            command=self.reset_size,
            bg="#95a5a6",
            fg="white",
            font=("Arial", 8, "bold"),
            padx=8,
            pady=2,
            cursor="hand2"
        )
        reset_size_btn.pack(side=tk.LEFT, padx=10)

    def setup_rename_settings(self, parent):
        """Настройки переименования"""
        rename_frame = tk.Frame(parent, bg="#f8f9fa")
        rename_frame.pack(pady=10, padx=10, fill=tk.X)

        tk.Label(
            rename_frame,
            text="Название:",
            font=("Arial", 10, "bold"),
            bg="#f8f9fa"
        ).pack(side=tk.LEFT)


        self.rename_template_var = tk.StringVar(value=f"{self.get_filename_from_label()}")
        self.rename_template_entry = tk.Entry(
            rename_frame,
            textvariable=self.rename_template_var,
            width=25,
            font=("Arial", 9),
            bd=1,
            bg="white"
        )
        self.rename_template_entry.pack(side=tk.LEFT, padx=5)
        self.rename_template_var.trace('w', self.update_rename_preview)


        tk.Label(
            rename_frame,
            text="Пример:",
            font=("Arial", 9),
            bg="#f8f9fa"
        ).pack(side=tk.LEFT)

        self.preview_label = tk.Label(
            rename_frame,
            text="image.jpg",
            font=("Arial", 9, 'bold'),
            bg="#f8f9fa",
            fg="Black"
        )
        self.preview_label.pack(side=tk.LEFT, padx=5)




    def update_rename_preview(self, *args):
        """Обновление предпросмотра нового имени"""
        template = self.rename_template_var.get()
        preview = self.generate_new_filename(f"example.{self.format_var.get().lower()}", template)
        self.preview_label.config(text=preview)

    def setup_conversion_controls(self):
        """Управление конвертацией"""
        control_frame = tk.Frame(self.image_tab, bg="#f8f9fa")
        control_frame.pack(pady=20)

        self.convert_btn = tk.Button(
            control_frame,
            text="Конвертировать",
            command=self.start_conversion,
            bg="#e74c3c",
            fg="white",
            font=("Arial", 12, "bold"),
            padx=25,
            pady=10,
            cursor="hand2",
        )
        self.convert_btn.pack()

    def setup_progress_display(self):
        """Отображение прогресса"""
        progress_frame = tk.Frame(self.image_tab, bg="#f8f9fa")
        progress_frame.pack(fill=tk.X, pady=10)

        self.progress = ttk.Progressbar(
            progress_frame,
            mode='determinate',
            length=650
        )
        self.progress.pack(fill=tk.X, padx=10)

        self.status_label = tk.Label(
            progress_frame,
            text="Готов к работе",
            font=("Arial", 9),
            bg="#f8f9fa",
            fg="#27ae60"
        )
        self.status_label.pack(pady=5)

    def setup_file_list(self):
        """Список файлов для пакетной обработки"""
        self.list_frame = tk.Frame(self.image_tab, bg="#f8f9fa")

        tk.Label(
            self.list_frame,
            text="Выбранные файлы:",
            font=("Arial", 10, "bold"),
            bg="#f8f9fa"
        ).pack(anchor=tk.W)

        list_container = tk.Frame(self.list_frame, bg="#f8f9fa")
        list_container.pack(fill=tk.BOTH, expand=True, pady=5)

        scrollbar = tk.Scrollbar(list_container)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.file_listbox = tk.Listbox(
            list_container,
            yscrollcommand=scrollbar.set,
            font=("Arial", 9),
            selectmode=tk.EXTENDED
        )
        self.file_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        scrollbar.config(command=self.file_listbox.yview)
        self.list_frame.pack_forget()

    def setup_video_tab(self):
        """Вкладка видео"""
        content_frame = tk.Frame(self.video_tab, bg="#f8f9fa")
        content_frame.pack(fill=tk.BOTH, expand=True)

        message_label = tk.Label(
            content_frame,
            text="Пока в разработке\n\nПоявится в будущих версиях",
            font=("Arial", 16),
            bg="#f8f9fa",
            fg="Black",
            justify=tk.CENTER
        )
        message_label.place(relx=0.5, rely=0.3, anchor=tk.CENTER)

    def setup_audio_tab(self):
        """Вкладка аудио"""
        content_frame = tk.Frame(self.audio_tab, bg="#f8f9fa")
        content_frame.pack(fill=tk.BOTH, expand=True)

        message_label = tk.Label(
            content_frame,
            text="Пока в разработке\n\nПоявится в будущих версиях",
            font=("Arial", 16),
            bg="#f8f9fa",
            fg="black",
            justify=tk.CENTER
        )
        message_label.place(relx=0.5, rely=0.3, anchor=tk.CENTER)

    def on_format_change(self, event=None):
        """Обработка изменения формата"""
        selected_format = self.format_var.get()
        if selected_format in ['JPG', 'JPEG', 'WEBP']:
            self.quality_frame.pack(pady=8, padx=10, fill=tk.X)
        else:
            self.quality_frame.pack_forget()

    def on_quality_change(self, value):
        """Обновление отображения качества"""
        self.quality_label.config(text=f"{value}%")

    def reset_size(self):
        """Сброс настроек размера"""
        self.width_var.set("")
        self.height_var.set("")

    def generate_new_filename(self, old_filename, template):
        """Генерация нового имени файла по шаблону"""
        name, ext = os.path.splitext(old_filename)

        new_name = template
        new_name = new_name.replace("{name}", name)

        return new_name + ext

    def select_file(self):
        """Выбор одиночного файла"""
        file_types = [
            ("Изображения", "*.jpg;*.jpeg;*.png;*.webp;*.bmp;*.gif"),
            ("JPEG files", "*.jpeg"),
            ("JPG files", "*.jpg"),
            ("PNG files", "*.png"),
            ("WEBP files", "*.webp"),
            ("Все файлы", "*.*")
        ]

        file_path = filedialog.askopenfilename(
            title="Выберите изображение",
            filetypes=file_types
        )

        if file_path:
            self.is_batch_mode = False
            self.process_file_selection(file_path)
            self.list_frame.pack_forget()

        self.rename_template_var.trace('w', self.update_rename_preview)


    def select_folder(self):
        """Выбор папки для пакетной обработки"""
        folder_path = filedialog.askdirectory(title="Выберите папку с изображениями")
        if folder_path:
            self.is_batch_mode = True
            self.process_folder_selection(folder_path)
            self.list_frame.pack(fill=tk.BOTH, expand=True, pady=5)

    def clear_selection(self):
        """Очистка выбора"""
        self.current_file = None
        self.is_batch_mode = False
        self.selected_files = []
        self.file_label.config(text="Файл не выбран", fg="#7f8c8d")
        self.file_listbox.delete(0, tk.END)
        self.list_frame.pack_forget()
        self.convert_btn.config(state=tk.DISABLED)
        self.status_label.config(text="Готов к работе", fg="#27ae60")
        self.progress['value'] = 0

    def process_file_selection(self, file_path):
        """Обработка выбора файла"""
        self.status_label.config(text="Загрузка файла...", fg="#f39c12")
        self.root.update()

        result = BackendAPI.handle_file_selection(file_path)

        if result["success"]:
            file_size_mb = result['file_size'] / (1024 * 1024)
            file_info = (
                f"Файл: {result['file_name']}\n"
                f"Размер: {file_size_mb:.2f} MB | "
                f"Разрешение: {result.get('width', '?')}x{result.get('height', '?')}px\n"
                f"Формат: {result.get('format', 'Неизвестно')}"
            )
            self.file_label.config(text=file_info, fg="#2c3e50")

            self.rename_template_var.trace('w', self.update_rename_preview)

            self.current_file = file_path
            self.convert_btn.config(state=tk.NORMAL)
            self.status_label.config(text="Файл готов к конвертации", fg="#27ae60")
            self.update_rename_template_with_filename()
        else:
            messagebox.showerror("Ошибка", result["message"])
            self.status_label.config(text="Ошибка загрузки файла", fg="#e74c3c")

    def update_rename_template_with_filename(self):
        """Обновляет шаблон переименования с именем выбранного файла"""
        if self.current_file and not self.is_batch_mode:
            # Получаем имя файла без расширения
            filename = os.path.basename(self.current_file)
            name_without_ext = os.path.splitext(filename)[0]

            # Обновляем шаблон
            new_template = f"{name_without_ext}"
            self.rename_template_var.set(new_template)

    def process_folder_selection(self, folder_path):
        """Обработка выбора папки"""
        self.status_label.config(text="Сканирование папки...", fg="#f39c12")
        self.root.update()

        self.file_listbox.delete(0, tk.END)
        supported_extensions = ['.jpg', '.jpeg', '.png', '.bmp', '.gif', '.webp']
        image_files = []

        for filename in os.listdir(folder_path):
            if any(filename.lower().endswith(ext) for ext in supported_extensions):
                file_path = os.path.join(folder_path, filename)
                image_files.append(file_path)
                self.file_listbox.insert(tk.END, f"{filename}")

        if image_files:
            self.selected_files = image_files
            self.file_label.config(
                text=f"Папка: {os.path.basename(folder_path)} | Файлов: {len(image_files)}",
                fg="#2c3e50"
            )
            self.current_file = folder_path
            self.convert_btn.config(state=tk.NORMAL)
            self.status_label.config(
                text=f"Найдено {len(image_files)} изображений. Готово к конвертации.",
                fg="#27ae60"
            )
        else:
            messagebox.showwarning("Внимание", "В выбранной папке нет поддерживаемых изображений")
            self.status_label.config(text="Изображения не найдены", fg="#e74c3c")

    def get_filename_from_label(self):
        """Получить имя файла из текста метки"""
        label_text = self.file_label.cget("text")
        if "Файл:" in label_text:
            # Извлекаем имя файла из текста метки
            lines = label_text.split('\n')
            if lines:
                file_line = lines[0]
                if "Файл:" in file_line:
                    return file_line.replace("Файл:", "").strip()
        return "image"

    def start_conversion(self):
        """Запуск конвертации в отдельном потоке"""
        if not self.current_file:
            messagebox.showwarning("Внимание", "Сначала выберите файл или папку")
            return

        thread = threading.Thread(target=self.convert_files)
        thread.daemon = True
        thread.start()

    def convert_files(self):
        """Конвертация файлов с возможностью переименования"""
        self.progress['value'] = 0
        self.convert_btn.config(state=tk.DISABLED)
        self.status_label.config(text="Подготовка...", fg="#f39c12")

        try:
            target_format = self.format_var.get()
            quality = self.quality_var.get() if self.format_var.get() in ['JPG', 'JPEG', 'WEBP'] else 100
            template = self.rename_template_var.get()

            resize = None
            if self.width_var.get() and self.height_var.get():
                try:
                    resize = (int(self.width_var.get()), int(self.height_var.get()))
                except ValueError:
                    self.show_error("Некорректный размер. Используйте числа.")
                    return

            if not self.is_batch_mode:
                self.status_label.config(text="Конвертация...", fg="#f39c12")
                self.progress['value'] = 50

                result = BackendAPI.handle_conversion(
                    self.current_file,
                    target_format,
                    quality=quality,
                    resize=resize
                )

                if result["success"]:
                    # Переименовываем сконвертированный файл
                    old_path = result["output_path"]
                    old_filename = os.path.basename(old_path)
                    new_filename = self.generate_new_filename(old_filename, template)
                    new_path = os.path.join(os.path.dirname(old_path), new_filename)

                    try:
                        os.rename(old_path, new_path)
                        result["output_path"] = new_path
                        result["message"] += f" и переименован в {new_filename}"
                    except Exception as e:
                        result["message"] += f" (ошибка переименования: {str(e)})"

                self.progress['value'] = 100

                if result["success"]:
                    self.show_success(f"Конвертация завершена успешно!\n\n"
                                      f"Файл: {result['output_path']}\n"
                                      f"Размер: {result.get('file_size', 0) / 1024:.1f} KB")
                else:
                    self.show_error(f"Ошибка конвертации:\n{result['message']}")

            else:
                self.status_label.config(text="Начало пакетной конвертации...", fg="#f39c12")

                result = BackendAPI.handle_batch_conversion(
                    self.current_file,
                    target_format,
                    quality=quality,
                    resize=resize
                )


                success_count = result["success_count"]
                total_count = result["total_count"]

                if result["success"]:
                    rename_text = "" if True else ""
                    self.show_success(
                        f"Пакетная конвертация{rename_text} завершена!\n\n"
                        f"Результат: {success_count}/{total_count} файлов успешно\n"
                        f"Формат: {target_format}\n"
                        f"Папка: {os.path.basename(self.current_file)}"
                    )
                else:
                    self.show_error(f"Ошибка пакетной конвертации:\n{result['message']}")

        except Exception as e:
            self.show_error(f"Неожиданная ошибка:\n{str(e)}")
        finally:
            self.convert_btn.config(state=tk.NORMAL)

    def show_success(self, message):
        """Показать сообщение об успехе"""
        self.status_label.config(text="Конвертация завершена успешно", fg="#27ae60")
        messagebox.showinfo("Успех", message)
        self.progress['value'] = 100

    def show_error(self, message):
        """Показать сообщение об ошибке"""
        self.status_label.config(text="Ошибка конвертации", fg="#e74c3c")
        messagebox.showerror("Ошибка", message)
        self.progress['value'] = 0

    def run(self):
        """Запуск приложения"""
        self.root.mainloop()


if __name__ == "__main__":
    app = SmartConvertGUI()
    app.run()