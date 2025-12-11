"""
Модуль консольного ввода для кодировщика ARINC 429 BCD

Данный модуль предоставляет функциональность интерактивного консольного ввода.
"""

import sys
import os

# Добавление родительской директории в путь для импортов
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from validator import (
    ValidationError,
    validate_label,
    validate_sdi,
    validate_ssm,
)
from encoder import determine_bcd_params


def get_input_with_validation(prompt: str, validator_func, converter_func=None):
    """
    Получает ввод от пользователя с валидацией.

    Аргументы:
        prompt: Сообщение-приглашение для отображения
        validator_func: Функция для валидации ввода
        converter_func: Опциональная функция для преобразования типа ввода (например, int, float)

    Возвращает:
        Валидированное значение ввода
    """
    while True:
        try:
            user_input = input(prompt)

            # Преобразование типа, если предоставлена функция преобразования
            if converter_func:
                value = converter_func(user_input)
            else:
                value = user_input

            # Валидация
            validator_func(value)

            return value

        except ValidationError as e:
            print(f"Ошибка валидации: {e}")
            print("Пожалуйста, попробуйте снова.\n")
        except ValueError as e:
            print(f"Ошибка ввода: {e}")
            print("Пожалуйста, попробуйте снова.\n")
        except KeyboardInterrupt:
            print("\n\nВвод отменён пользователем.")
            sys.exit(0)


# Разбор ввода LABEL, поддерживающий восьмеричные и десятичные числа
def parse_label_input(label_str: str) -> str:

    label_str = label_str.strip()

    # Если начинается с '0o' или '0O', это явно восьмеричное число
    if label_str.startswith(("0o", "0O")):
        return str(int(label_str, 8))

    # В противном случае, рассматриваем как восьмеричное по умолчанию (соглашение ARINC 429)
    return label_str


# Получение ввода LABEL от пользователя
def get_label_input() -> str:

    print(
        "LABEL (Метка) должна быть восьмеричным числом в диапазоне 000-377 (0-255 в десятичной системе)"
    )

    # Валидирование и получение ввода
    label = get_input_with_validation(
        "1) Введите LABEL: ", validate_label, parse_label_input
    )

    return label


# Получение ввода SDI от пользователя
def get_sdi_input() -> int:
    print("\nSDI (идентификатор источника/приёмника) должен быть 0-3")

    # Получение и валидация ввода SDI
    sdi = get_input_with_validation("2) Введите SDI (0-3): ", validate_sdi, int)

    return sdi


# Получение ввода VALUE от пользователя
def get_value_input() -> float:
    print(
        "\nDATA (числовое значение) для кодирования в формате BCD, может быть целым или дробным."
    )

    while True:
        try:
            value_str = input("3) Введите значение DATA: ")
            value = float(value_str)
            return value
        except ValueError:
            print("Неверный формат числа. Пожалуйста, введите корректное число.")
        except KeyboardInterrupt:
            print("\n\nВвод отменён пользователем.")
            sys.exit(0)


# Получение ввода SSM от пользователя
def get_ssm_input() -> int:

    print("\nЗначения SSM (Sign/Status Matrix):")
    print("  0 (0;0) - Plus, North, East, Right, To, Above")
    print("  1 (0;1) - No Computed Data")
    print("  2 (1;0) - Functional Test")
    print("  3 (1;1) - Minus, South, West, Left, From, Below")

    # Получение и валидация ввода SSM
    ssm = get_input_with_validation("4) Введите SSM (0-3): ", validate_ssm, int)

    return ssm


# Автоопределение количества целых и дробных разрядов BCD
def get_bcd_params_input(value: float) -> tuple:

    # Автоматическое определение количества целых и дробных разрядов
    integer_digits, fractional_digits = determine_bcd_params(value)

    print(
        f"\nПараметры BCD: {integer_digits} целых разрядов, {fractional_digits} дробных разрядов"
    )

    return (integer_digits, fractional_digits)


# Получение параметров одного сообщения из консоли
def get_message_from_console() -> dict:
    print("=" * 60)
    print("Ввод сообщения ARINC 429 BCD")
    print("=" * 60)

    label = get_label_input()
    sdi = get_sdi_input()
    value = get_value_input()
    ssm = get_ssm_input()
    integer_digits, fractional_digits = get_bcd_params_input(value)

    return {
        "label": label,
        "sdi": sdi,
        "value": value,
        "ssm": ssm,
        "integer_digits": integer_digits,
        "fractional_digits": fractional_digits,
    }


def ask_save_output() -> str:
    print("\n" + "=" * 60)
    save = input("Сохранить вывод в файл? (y/n): ").strip().lower()

    if save == "y":
        filename = input("Введите имя файла (по умолчанию: output.txt): ").strip()
        if not filename:
            filename = "output.txt"
        return filename

    return None
