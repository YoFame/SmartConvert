import os
from backend.converter_core import ImageConverter


class BackendAPI:
    """API для взаимодействия между GUI и ядром конвертации"""

    @staticmethod
    def handle_file_selection(file_path):
        """
        Обработка выбора файла
        Возвращает информацию о файле и поддерживаемые форматы
        """
        try:
            # Получаем базовую информацию о файле
            file_info = ImageConverter.get_file_info(file_path)

            if not file_info["success"]:
                return file_info

            # Если файл является изображением, получаем дополнительную информацию
            if file_info["is_image"]:
                image_info = ImageConverter.validate_image_file(file_path)
                file_info.update(image_info)

                # Добавляем список поддерживаемых форматов
                file_info["supported_formats"] = ImageConverter.get_supported_formats()

                # Форматируем сообщение для пользователя
                if image_info["success"]:
                    file_size_mb = file_info['file_size'] / (1024 * 1024)
                    file_info["message"] = (
                        f"Файл: {file_info['file_name']} ({file_size_mb:.2f} MB) - "
                        f"{file_info.get('width', '?')}x{file_info.get('height', '?')}px"
                    )

            return file_info

        except Exception as e:
            return {
                "success": False,
                "message": f"Ошибка при обработке файла: {str(e)}"
            }

    @staticmethod
    def handle_conversion(file_path, target_format, quality=100, resize=None):
        """
        Обработка конвертации файла
        """
        try:
            # Проверяем существование файла
            if not os.path.exists(file_path):
                return {
                    "success": False,
                    "message": "Файл не найден!"
                }

            # Получаем и проверяем поддерживаемые форматы
            valid_formats = ImageConverter.get_supported_formats()
            target_format_upper = target_format.upper()

            # УБИРАЕМ нормализацию JPG в JPEG - сохраняем исходный формат
            # if target_format_upper == 'JPG':
            #     target_format_upper = 'JPEG'

            if target_format_upper not in [fmt.upper() for fmt in valid_formats]:
                return {
                    "success": False,
                    "message": f"Неподдерживаемый формат: {target_format}"
                }


            # Выполняем конвертацию с ИСХОДНЫМ форматом
            result = ImageConverter.convert_image_advanced(
                file_path,
                target_format.upper(),  # Используем исходный формат
                quality=quality,
                resize=resize
            )

            return result

        except Exception as e:
            return {
                "success": False,
                "message": f"Неожиданная ошибка при конвертации: {str(e)}"
            }

    @staticmethod
    def handle_batch_conversion(folder_path, target_format, quality=85, resize=None):
        """
        Обработка пакетной конвертации
        """
        try:
            # Проверяем существование папки
            if not os.path.exists(folder_path) or not os.path.isdir(folder_path):
                return {
                    "success": False,
                    "message": "Папка не найдена или недоступна"
                }

            # Проверяем поддерживаемый формат
            valid_formats = ImageConverter.get_supported_formats()
            target_format_upper = target_format.upper()

            # УБИРАЕМ нормализацию - сохраняем исходный формат
            # if target_format_upper == 'JPG':
            #     target_format_upper = 'JPEG'

            if target_format_upper not in [fmt.upper() for fmt in valid_formats]:
                return {
                    "success": False,
                    "message": f"Неподдерживаемый формат: {target_format}"
                }

            # Нормализуем качество
            if quality < 1:
                quality = 1
            elif quality > 100:
                quality = 100

            # Выполняем пакетную конвертацию
            results = ImageConverter.batch_convert(
                folder_path,
                target_format.upper(),  # Используем исходный формат
                quality=quality,
                resize=resize
            )

            # Анализируем результаты
            success_count = sum(1 for result in results if result["success"])
            total_count = len(results)

            return {
                "success": True,
                "message": f"Пакетная конвертация завершена. Успешно: {success_count}/{total_count}",
                "results": results,
                "success_count": success_count,
                "total_count": total_count
            }

        except Exception as e:
            return {
                "success": False,
                "message": f"Ошибка при пакетной конвертации: {str(e)}"
            }

    @staticmethod
    def get_supported_formats_info():
        """
        Получение расширенной информации о поддерживаемых форматах
        """
        formats = ImageConverter.get_supported_formats()

        format_info = {
            'JPEG': {'description': 'JPEG изображение', 'supports_quality': True},
            'JPG': {'description': 'JPEG изображение', 'supports_quality': True},
            'PNG': {'description': 'PNG изображение', 'supports_quality': False},
            'WEBP': {'description': 'WebP изображение', 'supports_quality': True},
            'BMP': {'description': 'Bitmap изображение', 'supports_quality': False},
            'GIF': {'description': 'GIF анимация', 'supports_quality': False}
        }

        return {
            "success": True,
            "formats": formats,
            "format_info": format_info
        }


def test_backend_api():
    """
    Тестирование функциональности BackendAPI
    """
    print("=== ТЕСТ BACKEND API ===\n")

    test_file = "test_image.jpg"

    if not os.path.exists(test_file):
        print("Тестовый файл не найден! Создайте test_image.jpg")
        return

    # 1. Тест обработки выбора файла
    print("1. ТЕСТ ВЫБОРА ФАЙЛА:")
    file_selection = BackendAPI.handle_file_selection(test_file)
    print(f"Результат: {file_selection}\n")

    if file_selection["success"]:
        # 2. Тест конвертации в PNG
        print("2. ТЕСТ КОНВЕРТАЦИИ В PNG:")
        conversion_png = BackendAPI.handle_conversion(test_file, "PNG", quality=95)
        print(f"Результат: {conversion_png}\n")

        # 3. Тест конвертации в JPG
        print("3. ТЕСТ КОНВЕРТАЦИИ В JPG:")
        conversion_jpg = BackendAPI.handle_conversion(test_file, "JPG", quality=85)
        print(f"Результат: {conversion_jpg}\n")

        # 4. Тест конвертации с изменением размера
        print("4. ТЕСТ КОНВЕРТАЦИИ С РАЗМЕРОМ:")
        conversion_resize = BackendAPI.handle_conversion(
            test_file, "JPEG", quality=80, resize=(400, 300)
        )
        print(f"Результат: {conversion_resize}\n")

        # 5. Тест информации о форматах
        print("5. ИНФОРМАЦИЯ О ФОРМАТАХ:")
        formats_info = BackendAPI.get_supported_formats_info()
        print(f"Результат: {formats_info}\n")

        # 6. Тест ошибок
        print("6. ТЕСТ ОБРАБОТКИ ОШИБОК:")
        error_test = BackendAPI.handle_conversion("nonexistent.jpg", "PNG")
        print(f"Обработка несуществующего файла: {error_test}\n")

        invalid_format = BackendAPI.handle_conversion(test_file, "INVALID")
        print(f"Обработка неверного формата: {invalid_format}\n")


if __name__ == "__main__":
    test_backend_api()