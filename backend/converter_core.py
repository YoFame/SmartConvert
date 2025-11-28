import os
from PIL import Image


class ImageConverter:
    """Ядро конвертации изображений"""

    @staticmethod
    def get_file_info(file_path):
        """Получение информации о файле"""
        try:
            if not os.path.exists(file_path):
                return {"success": False, "message": "Файл не найден!"}

            file_size = os.path.getsize(file_path)
            file_name = os.path.basename(file_path)
            file_extension = os.path.splitext(file_path)[1].lower()

            # Поддерживаемые форматы изображений
            image_extensions = ('.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp')
            is_image = file_extension in image_extensions

            return {
                "success": True,
                "file_name": file_name,
                "file_path": file_path,
                "file_size": file_size,
                "extension": file_extension,
                "is_image": is_image,
                "message": f"Файл: {file_name} ({file_size} байт)"
            }

        except Exception as e:
            return {"success": False, "message": f"Ошибка: {e}"}

    @staticmethod
    def validate_image_file(file_path):
        """Валидация и получение информации об изображении"""
        try:
            with Image.open(file_path) as img:
                width, height = img.size
                format_name = img.format
                mode = img.mode

                return {
                    "success": True,
                    "width": width,
                    "height": height,
                    "format": format_name,
                    "mode": mode,
                    "message": f"Изображение {width}x{height}, формат {format_name}, режим {mode}"
                }
        except Exception as e:
            return {"success": False, "message": f"Не удалось открыть как изображение: {e}"}

    @staticmethod
    def get_supported_formats():
        """Получение списка поддерживаемых форматов"""
        return ['JPEG', 'JPG', 'PNG', 'WEBP', 'BMP', 'GIF']

    @staticmethod
    def image_convert_simple(file_path, out_format):
        """Простая конвертация без дополнительных настроек"""
        try:
            file_dir = os.path.dirname(file_path)
            file_name = os.path.splitext(os.path.basename(file_path))[0]
            out_path = os.path.join(file_dir, f"{file_name}_simple_converted.{out_format.lower()}")

            with Image.open(file_path) as img:
                # Конвертация RGBA в RGB для JPEG
                if out_format.upper() in ['JPEG', 'JPG'] and img.mode in ('RGBA', 'P'):
                    img = img.convert('RGB')

                img.save(out_path)

            return {
                "success": True,
                "message": f"Файл создан: {out_path}",
                "out_path": out_path
            }

        except Exception as e:
            return {
                "success": False,
                "message": f"Ошибка конвертации: {e}",
                "out_path": None
            }

    @staticmethod
    def convert_image_advanced(input_path, output_format, quality=100, resize=None):
        """Продвинутая конвертация с настройками качества и размера"""
        try:
            file_dir = os.path.dirname(input_path)
            file_name = os.path.splitext(os.path.basename(input_path))[0]

            # ИСПРАВЛЕНО: Используем правильное расширение для JPG
            if output_format.upper() == 'JPG':
                file_extension = 'jpg'
            else:
                file_extension = output_format.lower()

            output_path = os.path.join(file_dir, f"{file_name}_advanced_converted.{file_extension}")

            with Image.open(input_path) as img:
                # Конвертация RGBA/P в RGB для JPEG/JPG
                if output_format.upper() in ['JPEG', 'JPG'] and img.mode in ('RGBA', 'P'):
                    img = img.convert('RGB')

                # Изменение размера если указано
                if resize and len(resize) == 2:
                    img = img.resize(resize, Image.Resampling.LANCZOS)

                # Параметры сохранения
                save_kwargs = {}
                if output_format.upper() in ['JPEG', 'JPG', 'WEBP']:
                    save_kwargs['quality'] = quality
                elif output_format.upper() == 'PNG':
                    save_kwargs['optimize'] = True

                # Сохранение с указанием формата
                # ИСПРАВЛЕНО: Для JPG используем 'JPEG' как внутренний формат, но сохраняем с расширением .jpg
                save_format = 'JPEG' if output_format.upper() == 'JPG' else output_format.upper()
                img.save(output_path, format=save_format, **save_kwargs)

            return {
                "success": True,
                "message": f"Успешно конвертирован в {output_format.upper()}",
                "output_path": output_path,
                "file_size": os.path.getsize(output_path),
                "format": output_format.upper()
            }

        except Exception as e:
            return {
                "success": False,
                "message": f"Ошибка конвертации: {str(e)}",
                "output_path": None
            }

    @staticmethod
    def batch_convert(folder_path, output_format, quality=85, resize=None):
        """Пакетная конвертация изображений в папке"""
        results = []
        supported_extensions = ['.jpg', '.jpeg', '.png', '.bmp', '.gif', '.webp']

        # Получаем список файлов
        image_files = []
        for filename in os.listdir(folder_path):
            if any(filename.lower().endswith(ext) for ext in supported_extensions):
                input_path = os.path.join(folder_path, filename)
                image_files.append(input_path)

        # Конвертируем каждый файл
        for i, input_path in enumerate(image_files):
            result = ImageConverter.convert_image_advanced(
                input_path, output_format, quality, resize
            )
            results.append(result)

        return results


def test_converter():
    """Тестирование функциональности конвертера"""
    print("=== ТЕСТ КОНВЕРТЕРА ===\n")

    test_file = "test_image.jpg"

    if not os.path.exists(test_file):
        print("Тестовый файл не найден! Создайте test_image.jpg")
        return

    # 1. Информация о файле
    info = ImageConverter.get_file_info(test_file)
    print(f"1. ИНФОРМАЦИЯ О ФАЙЛЕ: {info}\n")

    if info["success"]:
        # 2. Валидация изображения
        validation = ImageConverter.validate_image_file(test_file)
        print(f"2. ВАЛИДАЦИЯ: {validation}\n")

        # 3. Простая конвертация
        convert_simple = ImageConverter.image_convert_simple(test_file, "png")
        print(f"3. ПРОСТАЯ КОНВЕРТАЦИЯ: {convert_simple}\n")

        # 4. Продвинутая конвертация
        convert_advanced = ImageConverter.convert_image_advanced(test_file, 'JPEG', quality=80)
        print(f"4. ПРОДВИНУТАЯ КОНВЕРТАЦИЯ: {convert_advanced}\n")

        # 5. Поддерживаемые форматы
        formats = ImageConverter.get_supported_formats()
        print(f"5. ПОДДЕРЖИВАЕМЫЕ ФОРМАТЫ: {formats}\n")

        # 6. Тест конвертации в JPG
        convert_jpg = ImageConverter.convert_image_advanced(test_file, 'JPG', quality=90)
        print(f"6. КОНВЕРТАЦИЯ В JPG: {convert_jpg}\n")

    else:
        print("Ошибка при получении информации о файле")


if __name__ == "__main__":
    test_converter()