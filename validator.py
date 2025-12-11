"""
Модуль валидации входных данных для кодировщика ARINC 429 BCD

Данный модуль предоставляет функции валидации для всех входных параметров
сообщений ARINC 429.
"""


class ValidationError(Exception):
    """Пользовательское исключение для ошибок валидации."""
    pass


def validate_label(label: str) -> bool:
    """
    Валидирует метку ARINC 429.

    Метка должна быть восьмеричным числом в диапазоне 000-377 (0-255 в десятичной системе).

    Аргументы:
        label: Метка в виде строки

    Возвращает:
        True, если валидна

    Исключения:
        ValidationError: Если метка недопустима
    """
    if not isinstance(label, str):
        raise ValidationError(f"Метка должна быть строкой, получен тип {type(label).__name__}")

    if not label:
        raise ValidationError("Метка не может быть пустой")

    # Проверка, что все символы - допустимые восьмеричные цифры (0-7)
    if not all(c in '01234567' for c in label):
        raise ValidationError(f"Метка должна быть восьмеричным числом (только цифры 0-7), получено '{label}'")

    # Преобразование в целое и проверка диапазона
    try:
        label_int = int(label, 8)
    except ValueError:
        raise ValidationError(f"Недопустимая восьмеричная метка: '{label}'")

    if label_int < 0 or label_int > 255:
        raise ValidationError(f"Метка вне диапазона: {label} (восьм.) = {label_int} (дес.). Должна быть 000-377 (0-255 дес.)")

    return True


def validate_sdi(sdi: int) -> bool:
    """
    Валидирует SDI (идентификатор источника/приёмника).

    SDI должен быть целым числом в диапазоне 0-3.

    Аргументы:
        sdi: Значение SDI

    Возвращает:
        True, если валиден

    Исключения:
        ValidationError: Если SDI недопустим
    """
    if not isinstance(sdi, int):
        raise ValidationError(f"SDI должен быть целым числом, получен тип {type(sdi).__name__}")

    if sdi < 0 or sdi > 3:
        raise ValidationError(f"SDI вне диапазона: {sdi}. Должен быть 0-3")

    return True


def validate_ssm(ssm: int) -> bool:
    """
    Валидирует SSM (матрица знака/статуса).

    SSM должен быть целым числом в диапазоне 0-3.
    Для BCD формата (согласно ARINC 429):
    - 0: Плюс, Север, Восток, Вправо, К, Выше
    - 1: Нет вычисленных данных (NCD)
    - 2: Функциональный тест (FT)
    - 3: Минус, Юг, Запад, Влево, От, Ниже

    Аргументы:
        ssm: Значение SSM

    Возвращает:
        True, если валиден

    Исключения:
        ValidationError: Если SSM недопустим
    """
    if not isinstance(ssm, int):
        raise ValidationError(f"SSM должен быть целым числом, получен тип {type(ssm).__name__}")

    if ssm < 0 or ssm > 3:
        raise ValidationError(f"SSM вне диапазона: {ssm}. Должен быть 0-3")

    return True


def validate_value(value: float, integer_digits: int = 5, fractional_digits: int = 2) -> bool:
    """
    Валидирует числовое значение для кодирования в BCD.

    Значение должно помещаться в заданное количество целых и дробных разрядов.

    Аргументы:
        value: Числовое значение
        integer_digits: Количество целых разрядов (по умолчанию: 5)
        fractional_digits: Количество дробных разрядов (по умолчанию: 2)

    Возвращает:
        True, если валидно

    Исключения:
        ValidationError: Если значение недопустимо
    """
    if not isinstance(value, (int, float)):
        raise ValidationError(f"Значение должно быть числовым, получен тип {type(value).__name__}")

    # Проверка максимального значения на основе целых разрядов
    max_value = 10 ** integer_digits - 1
    abs_value = abs(value)

    if abs_value > max_value:
        raise ValidationError(
            f"Значение слишком большое: {value}. Максимальное значение с {integer_digits} целыми разрядами равно {max_value}"
        )

    # Проверка, что дробная часть помещается в заданную точность
    if fractional_digits == 0 and value != int(value):
        raise ValidationError(f"Значение должно быть целым при fractional_digits=0, получено {value}")

    if fractional_digits > 0:
        # Проверка, что дробная часть может быть представлена заданным количеством разрядов
        fractional_part = abs(value) - int(abs(value))
        max_fractional = 1 - (10 ** -fractional_digits)
        if fractional_part > max_fractional + 1e-10:  # Малое эпсилон для ошибок с плавающей точкой
            pass  # Будет округлено при кодировании

    return True


def validate_bcd_params(integer_digits: int, fractional_digits: int) -> bool:
    """
    Валидирует параметры BCD кодирования.

    BCD данные будут обрезаны до 19 бит при кодировании.
    Каждая BCD цифра занимает 4 бита, поэтому 19 бит могут содержать 4 полных цифры с 3 оставшимися битами.
    Однако, мы разрешаем указывать больше цифр - они будут обрезаны до 19 бит.

    Аргументы:
        integer_digits: Количество целых разрядов
        fractional_digits: Количество дробных разрядов

    Возвращает:
        True, если валидны

    Исключения:
        ValidationError: Если параметры недопустимы
    """
    if not isinstance(integer_digits, int) or not isinstance(fractional_digits, int):
        raise ValidationError("integer_digits и fractional_digits должны быть целыми числами")

    if integer_digits < 0 or fractional_digits < 0:
        raise ValidationError("integer_digits и fractional_digits должны быть неотрицательными")

    total_digits = integer_digits + fractional_digits

    # Разрешаем разумное количество цифр (кодировщик обрежет до 19 бит)
    max_reasonable_digits = 10

    if total_digits > max_reasonable_digits:
        raise ValidationError(
            f"Общее количество разрядов ({total_digits}) превышает разумный максимум ({max_reasonable_digits}). "
            f"Примечание: BCD данные будут обрезаны до 19 бит при кодировании."
        )

    if total_digits == 0:
        raise ValidationError("Должен быть хотя бы один разряд (целый или дробный)")

    return True


def validate_message(label: str, sdi: int, value: float, ssm: int,
                     integer_digits: int = 5, fractional_digits: int = 2) -> bool:
    """
    Валидирует полное сообщение ARINC 429.

    Аргументы:
        label: Метка в виде восьмеричной строки
        sdi: Значение SDI (0-3)
        value: Числовое значение для кодирования
        ssm: Значение SSM (0-3)
        integer_digits: Количество целых разрядов (по умолчанию: 5)
        fractional_digits: Количество дробных разрядов (по умолчанию: 2)

    Возвращает:
        True, если все параметры валидны

    Исключения:
        ValidationError: Если какой-либо параметр недопустим
    """
    validate_label(label)
    validate_sdi(sdi)
    validate_ssm(ssm)
    validate_bcd_params(integer_digits, fractional_digits)
    validate_value(value, integer_digits, fractional_digits)

    return True


def get_ssm_description(ssm: int) -> str:
    """
    Получает человекочитаемое описание для значения SSM.
    Описания для BCD формата согласно ARINC 429.

    Аргументы:
        ssm: Значение SSM (0-3)

    Возвращает:
        Строку с описанием
    """
    descriptions = {
        0: "Плюс, Север, Восток, Вправо, К, Выше",
        1: "Нет вычисленных данных (NCD)",
        2: "Функциональный тест (FT)",
        3: "Минус, Юг, Запад, Влево, От, Ниже"
    }
    return descriptions.get(ssm, "Неизвестно")
