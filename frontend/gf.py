import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import sys
import os
import threading

# Добавляем путь к бэкенду
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from backend.backend_api import BackendAPI
from backend.converter_core import ImageConverter


class SmartConvertGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("SmartConvert - Универсальный конвертер медиафайлов")
        self.root.geometry("750x600")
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

    def setup_ui(self):
        """Создание интерфейса с вкладками"""
        # Основной фрейм
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Заголовок
        title_label = tk.Label(
            main_frame,
            text="SmartConvert - Универсальный конвертер",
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
        self.notebook.add(self.image_tab, text="🖼️ Изображения")

        # Вкладка видео
        self.video_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.video_tab, text="🎥 Видео")

        # Вкладка аудио
        self.audio_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.audio_tab, text="🎵 Аудио")

        # Настраиваем содержимое вкладок
        self.setup_image_tab()
        self.setup_video_tab()
        self.setup_audio_tab()

    def setup_image_tab(self):
        """Настройка вкладки изображений (существующий функционал)"""
        # Фрейм выбора файлов
        file_frame = tk.Frame(self.image_tab, bg="#f8f9fa")
        file_frame.pack(pady=10, fill=tk.X)

        # Кнопка выбора файла
        self.select_btn = tk.Button(
            file_frame,
            text="📁 Выбрать файл",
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
            text="📂 Выбрать папку",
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
            text="🗑️ Очистить",
            command=self.clear_selection,
            bg="#95a5a6",
            fg="white",
            font=("Arial", 10),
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

        # Настройки конвертации изображений
        self.setup_image_conversion_settings()

        # Управление конвертацией
        self.setup_image_conversion_controls()

        # Прогресс и статус
        self.setup_image_progress_display()

        # Список файлов (для пакетной обработки)
        self.setup_image_file_list()

    def setup_image_conversion_settings(self):
        """Настройки конвертации изображений"""
        settings_frame = tk.LabelFrame(
            self.image_tab,
            text="Настройки конвертации изображений",
            font=("Arial", 11, "bold"),
            bg="#f8f9fa",
            fg="#2c3e50"
        )
        settings_frame.pack(pady=15, fill=tk.X)

        # Выбор формата
        format_frame = tk.Frame(settings_frame, bg="#f8f9fa")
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

        # Настройки качества
        self.quality_frame = tk.Frame(settings_frame, bg="#f8f9fa")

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
            fg="#e74c3c",
            width=4
        )
        self.quality_label.pack(side=tk.LEFT)

        # Настройки размера
        size_frame = tk.Frame(settings_frame, bg="#f8f9fa")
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
            font=("Arial", 9)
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
            font=("Arial", 9)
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
            font=("Arial", 8),
            padx=8,
            pady=2
        )
        reset_size_btn.pack(side=tk.LEFT, padx=10)

        # Изначально скрываем качество для форматов без него
        self.quality_frame.pack_forget()

    def setup_image_conversion_controls(self):
        """Управление конвертацией изображений"""
        control_frame = tk.Frame(self.image_tab, bg="#f8f9fa")
        control_frame.pack(pady=20)

        self.convert_btn = tk.Button(
            control_frame,
            text="🔄 Конвертировать изображения",
            command=self.start_conversion,
            bg="#e74c3c",
            fg="white",
            font=("Arial", 12, "bold"),
            padx=25,
            pady=10,
            cursor="hand2",
            state=tk.DISABLED
        )
        self.convert_btn.pack()

    def setup_image_progress_display(self):
        """Отображение прогресса конвертации изображений"""
        progress_frame = tk.Frame(self.image_tab, bg="#f8f9fa")
        progress_frame.pack(fill=tk.X, pady=10)

        # Прогресс-бар
        self.progress = ttk.Progressbar(
            progress_frame,
            mode='determinate',
            length=650
        )
        self.progress.pack(fill=tk.X, padx=10)

        # Статус
        self.status_label = tk.Label(
            progress_frame,
            text="Готов к работе с изображениями",
            font=("Arial", 9),
            bg="#f8f9fa",
            fg="#27ae60"
        )
        self.status_label.pack(pady=5)

    def setup_image_file_list(self):
        """Список файлов для пакетной обработки изображений"""
        list_frame = tk.Frame(self.image_tab, bg="#f8f9fa")

        tk.Label(
            list_frame,
            text="Выбранные изображения:",
            font=("Arial", 10, "bold"),
            bg="#f8f9fa"
        ).pack(anchor=tk.W)

        # Фрейм для списка и скроллбара
        list_container = tk.Frame(list_frame, bg="#f8f9fa")
        list_container.pack(fill=tk.BOTH, expand=True, pady=5)

        # Скроллбар
        scrollbar = tk.Scrollbar(list_container)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Список файлов
        self.file_listbox = tk.Listbox(
            list_container,
            yscrollcommand=scrollbar.set,
            font=("Arial", 9),
            selectmode=tk.EXTENDED
        )
        self.file_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        scrollbar.config(command=self.file_listbox.yview)

        # Изначально скрываем список
        list_frame.pack_forget()
        self.image_file_list_frame = list_frame

    def setup_video_tab(self):
        """Настройка вкладки видео"""
        content_frame = tk.Frame(self.video_tab, bg="#f8f9fa")
        content_frame.pack(fill=tk.BOTH, expand=True)

        # Сообщение о разработке
        message_frame = tk.Frame(content_frame, bg="#f8f9fa")
        message_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

        icon_label = tk.Label(
            message_frame,
            text="🎥",
            font=("Arial", 48),
            bg="#f8f9fa",
            fg="#3498db"
        )
        icon_label.pack(pady=10)

        title_label = tk.Label(
            message_frame,
            text="Конвертер видео",
            font=("Arial", 18, "bold"),
            bg="#f8f9fa",
            fg="#2c3e50"
        )
        title_label.pack(pady=5)

        message_label = tk.Label(
            message_frame,
            text="Функционал конвертации видео появится в будущих версиях\n\n"
                 "Планируемые возможности:\n"
                 "• Конвертация между MP4, AVI, MKV, MOV\n"
                 "• Изменение разрешения и битрейта\n"
                 "• Обрезка и склейка видео\n"
                 "• Извлечение аудиодорожки",
            font=("Arial", 11),
            bg="#f8f9fa",
            fg="#7f8c8d",
            justify=tk.CENTER
        )
        message_label.pack(pady=20)

        progress_label = tk.Label(
            message_frame,
            text="⚡ Запланировано на 2025 год",
            font=("Arial", 10, "bold"),
            bg="#f8f9fa",
            fg="#e67e22"
        )
        progress_label.pack()

    def setup_audio_tab(self):
        """Настройка вкладки аудио"""
        content_frame = tk.Frame(self.audio_tab, bg="#f8f9fa")
        content_frame.pack(fill=tk.BOTH, expand=True)

        # Сообщение о разработке
        message_frame = tk.Frame(content_frame, bg="#f8f9fa")
        message_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

        icon_label = tk.Label(
            message_frame,
            text="🎵",
            font=("Arial", 48),
            bg="#f8f9fa",
            fg="#9b59b6"
        )
        icon_label.pack(pady=10)

        title_label = tk.Label(
            message_frame,
            text="Конвертер аудио",
            font=("Arial", 18, "bold"),
            bg="#f8f9fa",
            fg="#2c3e50"
        )
        title_label.pack(pady=5)

        message_label = tk.Label(
            message_frame,
            text="Функционал конвертации аудио появится в будущих версиях\n\n"
                 "Планируемые возможности:\n"
                 "• Конвертация между MP3, WAV, FLAC, AAC\n"
                 "• Изменение битрейта и частоты дискретизации\n"
                 "• Обрезка и наложение эффектов\n"
                 "• Извлечение аудио из видео",
            font=("Arial", 11),
            bg="#f8f9fa",
            fg="#7f8c8d",
            justify=tk.CENTER
        )
        message_label.pack(pady=20)

        progress_label = tk.Label(
            message_frame,
            text="⚡ Запланировано на 2025 год",
            font=("Arial", 10, "bold"),
            bg="#f8f9fa",
            fg="#e67e22"
        )
        progress_label.pack()

    # Все остальные методы остаются без изменений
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

    def select_file(self):
        """Выбор одиночного файла"""
        file_types = [
            ("Изображения", "*.jpg;*.jpeg;*.png;*.webp;*.bmp;*.gif"),
            ("JPEG files", "*.jpg;*.jpeg"),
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
            # Скрываем список файлов для одиночного выбора
            self.image_file_list_frame.pack_forget()

    def select_folder(self):
        """Выбор папки для пакетной обработки"""
        folder_path = filedialog.askdirectory(title="Выберите папку с изображениями")
        if folder_path:
            self.is_batch_mode = True
            self.process_folder_selection(folder_path)
            # Показываем список файлов
            self.image_file_list_frame.pack(fill=tk.BOTH, expand=True, pady=5)

    def clear_selection(self):
        """Очистка выбора"""
        self.current_file = None
        self.is_batch_mode = False
        self.selected_files = []
        self.file_label.config(text="Файл не выбран", fg="#7f8c8d")
        self.file_listbox.delete(0, tk.END)
        self.image_file_list_frame.pack_forget()
        self.convert_btn.config(state=tk.DISABLED)
        self.status_label.config(text="Готов к работе с изображениями", fg="#27ae60")
        self.progress['value'] = 0

    def process_file_selection(self, file_path):
        """Обработка выбора файла"""
        self.status_label.config(text="Загрузка файла...", fg="#f39c12")
        self.root.update()

        result = BackendAPI.handle_file_selection(file_path)

        if result["success"]:
            file_size_mb = result['file_size'] / (1024 * 1024)
            file_info = (
                f"📄 Файл: {result['file_name']}\n"
                f"📊 Размер: {file_size_mb:.2f} MB | "
                f"📐 Разрешение: {result.get('width', '?')}x{result.get('height', '?')}px\n"
                f"🎯 Формат: {result.get('format', 'Неизвестно')}"
            )
            self.file_label.config(text=file_info, fg="#2c3e50")
            self.current_file = file_path
            self.convert_btn.config(state=tk.NORMAL)
            self.status_label.config(text="Файл готов к конвертации", fg="#27ae60")
        else:
            messagebox.showerror("Ошибка", result["message"])
            self.status_label.config(text="Ошибка загрузки файла", fg="#e74c3c")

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
                self.file_listbox.insert(tk.END, f"📷 {filename}")

        if image_files:
            self.selected_files = image_files
            self.file_label.config(
                text=f"📂 Папка: {os.path.basename(folder_path)} | Файлов: {len(image_files)}",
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

    def start_conversion(self):
        """Запуск конвертации в отдельном потоке"""
        if not self.current_file:
            messagebox.showwarning("Внимание", "Сначала выберите файл или папку")
            return

        thread = threading.Thread(target=self.convert_files)
        thread.daemon = True
        thread.start()

    def convert_files(self):
        """Конвертация файлов (работает в отдельном потоке)"""
        self.progress['value'] = 0
        self.convert_btn.config(state=tk.DISABLED)
        self.status_label.config(text="Подготовка...", fg="#f39c12")

        try:
            # Подготавливаем параметры
            target_format = self.format_var.get()
            quality = self.quality_var.get() if self.format_var.get() in ['JPG', 'JPEG', 'WEBP'] else 100

            # Подготавливаем размер
            resize = None
            if self.width_var.get() and self.height_var.get():
                try:
                    resize = (int(self.width_var.get()), int(self.height_var.get()))
                except ValueError:
                    self.show_error("Некорректный размер. Используйте числа.")
                    return

            if not self.is_batch_mode:
                # ОДИНОЧНАЯ КОНВЕРТАЦИЯ
                self.status_label.config(text="Конвертация...", fg="#f39c12")
                self.progress['value'] = 50

                result = BackendAPI.handle_conversion(
                    self.current_file,
                    target_format,
                    quality=quality,
                    resize=resize
                )

                self.progress['value'] = 100

                if result["success"]:
                    self.show_success(f"✅ Конвертация завершена успешно!\n\n"
                                      f"📁 Файл: {result['output_path']}\n"
                                      f"📊 Размер: {result.get('file_size', 0) / 1024:.1f} KB")
                else:
                    self.show_error(f"❌ Ошибка конвертации:\n{result['message']}")

            else:
                # ПАКЕТНАЯ КОНВЕРТАЦИЯ
                self.status_label.config(text="Начало пакетной конвертации...", fg="#f39c12")

                result = BackendAPI.handle_batch_conversion(
                    self.current_file,
                    target_format,
                    quality=quality,
                    resize=resize
                )

                if result["success"]:
                    success_count = result["success_count"]
                    total_count = result["total_count"]

                    self.show_success(
                        f"✅ Пакетная конвертация завершена!\n\n"
                        f"📊 Результат: {success_count}/{total_count} файлов успешно\n"
                        f"🎯 Формат: {target_format}\n"
                        f"📁 Папка: {os.path.basename(self.current_file)}"
                    )
                else:
                    self.show_error(f"❌ Ошибка пакетной конвертации:\n{result['message']}")

        except Exception as e:
            self.show_error(f"❌ Неожиданная ошибка:\n{str(e)}")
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
        # Применяем настройки формата при старте
        self.on_format_change()
        self.root.mainloop()


if __name__ == "__main__":
    app = SmartConvertGUI()
    app.run()