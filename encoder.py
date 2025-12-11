"""
Модуль кодирования ARINC 429 BCD

Данный модуль предоставляет функции для кодирования данных в формат ARINC 429
с представлением данных в BCD (двоично-десятичный код).
"""


# Реверс порядка битов в значении
def reverse_bits(value: int, num_bits: int = 8) -> int:
    result = 0
    for i in range(num_bits):
        if value & (1 << i):
            result |= 1 << (num_bits - 1 - i)
    return result


# Автоматически определяет количество целых и дробных разрядов для BCD кодирования
def determine_bcd_params(value: float) -> tuple:
    abs_value = abs(value)
    integer_part = int(abs_value)
    fractional_part = abs_value - integer_part

    # Определение количества целых разрядов
    if integer_part == 0:
        integer_digits = 1
    else:
        integer_digits = len(str(integer_part))

    # Определение количества дробных разрядов
    if fractional_part == 0:
        fractional_digits = 0
    else:
        # Преобразование дробной части в строку и считываение значащих цифры
        frac_str = f"{fractional_part:.10f}"[2:]  # убираем "0."
        frac_str = frac_str.rstrip("0")  # убираем trailing zeros
        fractional_digits = len(frac_str)

    return (integer_digits, fractional_digits)


# Кодирование значения DATA в формате BCD
def encode_data_bcd(
    value: float, integer_digits: int = 5, fractional_digits: int = 2
) -> str:
    """
    Кодирует число в ARINC 429 BCD формат:
    - максимальная длина DATA = 19 бит
    - первая цифра (MSC) = 3 бита
    - остальные цифры = 4 бита
    """

    abs_value = abs(value)

    # Целая и дробная части
    integer_part = int(abs_value)
    fractional_part = abs_value - integer_part

    # Формирование строки цифр с ведущими нулями
    integer_str = str(integer_part).zfill(integer_digits)
    fractional_str = ""
    if fractional_digits > 0:
        fractional_value = round(fractional_part * (10**fractional_digits))
        fractional_str = str(fractional_value).zfill(fractional_digits)

    full_number = integer_str + fractional_str

    # Ограничивание количества цифр в 19 бит
    # Первая цифра = 3 бита, остальные = 4 бита → максимум цифр = 1 + (19-3)//4 = 5 цифр
    max_digits = 1 + (19 - 3) // 4
    if len(full_number) > max_digits:
        full_number = full_number[:max_digits]

    bcd = ""

    # Первая цифра — 3 бита
    first_digit = int(full_number[0])
    if first_digit > 7:
        # ARINC: если старшая цифра >7, ставим 0, остальное сдвигаем
        bcd += format(0, "03b")
        # вставка настоящей старшей цифры как следующую 4-битную
        rest_digits = str(first_digit) + full_number[1:]
        for digit in rest_digits:
            bcd += format(int(digit), "04b")
    else:
        bcd += format(first_digit, "03b")
        for digit in full_number[1:]:
            bcd += format(int(digit), "04b")

    # Заполнение нулями до 19 бит
    bcd = bcd.ljust(19, "0")

    return bcd


# Кодирование LABEL с реверсом битов
def encode_label(label_octal: str) -> str:
    # Преобразование восьмеричного в целое
    label_int = int(label_octal, 8)

    # Реверс битов
    reversed_label = reverse_bits(label_int, 8)

    # Возврат в виде 8-битной двоичной строки
    return format(reversed_label, "08b")


# Кодирование SDI (идентификатор источника/приёмника)
def encode_sdi(sdi: int) -> str:
    return format(sdi, "02b")


# Кодирование SSM (матрица знака/статуса)
def encode_ssm(ssm: int) -> str:
    return format(ssm, "02b")


# Вычисление P (бит четности)
def calculate_odd_parity(bits: str) -> str:
    ones_count = bits.count("1")
    # Если количество чётное, бит чётности = 1 для получения нечётного количества
    # Если количество нечётное, бит чётности = 0 для сохранения нечётного количества
    return "1" if ones_count % 2 == 0 else "0"


# Сбор полного 32-битного слова ARINC 429
def assemble_arinc429_word(
    label: str, sdi: str, data: str, ssm: str, parity: str
) -> str:
    # Проверка длины данных
    if len(data) != 19:
        raise ValueError(f"Поле данных должно быть ровно 19 бит, получено {len(data)}")

    # Сборка слова: Label(8) + SDI(2) + Data(19) + SSM(2) + Parity(1)
    word = label + sdi + data + ssm + parity

    if len(word) != 32:
        raise ValueError(f"Недопустимая длина слова: {len(word)} (ожидается 32)")

    return word


# Кодирование полного сообщения ARINC 429 в формате BCD
def encode_message(
    label_octal: str,
    sdi: int,
    value: float,
    ssm: int,
    integer_digits: int = 5,
    fractional_digits: int = 2,
) -> dict:
    # Кодирование каждого поля
    label_bin = encode_label(label_octal)
    sdi_bin = encode_sdi(sdi)
    data_bin_full = encode_data_bcd(value, integer_digits, fractional_digits)

    # Обрезка данных до 19 бит (максимальный размер поля DATA в ARINC 429)
    # Сначала дополнить до 19 бит слева нулями (если короче),
    # затем брать последние 19 бит (если длиннее)
    data_bin = data_bin_full.rjust(19, "0")

    ssm_bin = encode_ssm(ssm)

    # Сборка слова без чётности (31 бит)
    word_without_parity = label_bin + sdi_bin + data_bin + ssm_bin

    # Вычисление чётности
    parity_bin = calculate_odd_parity(word_without_parity)

    # Сборка полного слова
    word_bin = assemble_arinc429_word(label_bin, sdi_bin, data_bin, ssm_bin, parity_bin)

    return {
        "label_bin": label_bin,
        "sdi_bin": sdi_bin,
        "data_bin": data_bin,
        "ssm_bin": ssm_bin,
        "parity_bin": parity_bin,
        "word_bin": word_bin,
        "label_octal": label_octal,
        "sdi": sdi,
        "value": value,
        "ssm": ssm,
    }
