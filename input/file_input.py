"""
Модуль файлового ввода для кодировщика ARINC 429 BCD

Данный модуль предоставляет функциональность для чтения параметров сообщений из файлов
"""

import sys
import os

# Добавление родительской директории в путь для импортов
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from validator import ValidationError, validate_message
from encoder import determine_bcd_params

def read_text_file(filename: str) -> list:
    """
    Читает сообщения из текстового файла.

    Ожидаемый текстовый формат (одно сообщение на строку):
    label,sdi,value,ssm

    Пример:
    310,0,359,3
    205,1,125.5,0

    Параметры BCD (integer_digits, fractional_digits) определяются автоматически
    на основе значения value.

    Аргументы:
        filename: Путь к текстовому файлу

    Возвращает:
        Список словарей с сообщениями

    Исключения:
        FileNotFoundError: Если файл не существует
        ValidationError: Если данные сообщения недопустимы
    """
    try:
        with open(filename, "r", encoding="utf-8") as f:
            lines = f.readlines()
    except FileNotFoundError:
        raise FileNotFoundError(f"Файл не найден: {filename}")

    messages = []

    for line_num, line in enumerate(lines, 1):
        # Пропуск пустых строк и комментариев
        line = line.strip()
        if not line or line.startswith("#"):
            continue

        try:
            parts = line.split(",")

            if len(parts) != 4:
                raise ValidationError(
                    f"Строка {line_num}: Неверный формат. Ожидается: label,sdi,value,ssm"
                )

            # Разбор обязательных полей
            label = parts[0].strip()
            sdi = int(parts[1].strip())
            value = float(parts[2].strip())
            ssm = int(parts[3].strip())

            # Автоматическое определение параметров BCD
            integer_digits, fractional_digits = determine_bcd_params(value)

            # Валидация сообщения
            validate_message(label, sdi, value, ssm, integer_digits, fractional_digits)

            messages.append(
                {
                    "label": label,
                    "sdi": sdi,
                    "value": value,
                    "ssm": ssm,
                    "integer_digits": integer_digits,
                    "fractional_digits": fractional_digits,
                }
            )

        except (ValueError, ValidationError) as e:
            raise ValidationError(f"Ошибка в строке {line_num}: {e}")

    if not messages:
        raise ValidationError("В файле не найдено корректных сообщений")

    return messages


def read_file(filename: str) -> list:
    """
    Читает сообщения из файла (автоопределение формата по расширению).

    Аргументы:
        filename: Путь к входному файлу (.txt)

    Возвращает:
        Список словарей с сообщениями

    Исключения:
        ValueError: Если формат файла не поддерживается
        FileNotFoundError: Если файл не существует
        ValidationError: Если данные сообщения недопустимы
    """
    if filename.endswith(".txt"):
        return read_text_file(filename)
    else:
        raise ValueError(
            f"Неподдерживаемый формат файла: {filename}\n"
            f"Поддерживаемые форматы: .txt"
        )
