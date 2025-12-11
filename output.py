"""
Модуль форматирования вывода для кодировщика ARINC 429 BCD

Данный модуль предоставляет функции для форматирования и отображения
закодированных сообщений ARINC 429.
"""


def format_message_detailed(result: dict) -> str:
    output = []
    output.append("=" * 60)
    output.append("ARINC 429 BCD Encoded Message")
    output.append("=" * 60)
    output.append("")

    # Входные значения
    output.append("Input Values:")
    output.append(f"  Label:      {result['label_octal']}")
    output.append(f"  SDI:        {result['sdi']}")
    output.append(f"  Value:      {result['value']}")
    output.append(f"  SSM:        {result['ssm']}")
    output.append("")

    # Разбор по полям (сверху вниз = от 32 до 1 бита, как в документации)
    output.append("Field Breakdown:")
    output.append(f"  Parity (bit 32):        {result['parity_bin']}")
    output.append("")

    output.append(f"  SSM (bits 31-30):       {result['ssm_bin']}")
    output.append("")

    # Разбивка DATA на группы: 3, 4, 4, 4, 4 бита (всего 19 бит)
    # Порядок от старших к младшим: 29-27, 26-23, 22-19, 18-15, 14-11
    data_bin = result["data_bin"]
    data_parts = []
    if len(data_bin) >= 19:
        data_parts.append(data_bin[0:3])  # биты 29-27 (3 бита)
        data_parts.append(data_bin[3:7])  # биты 26-23 (4 бита)
        data_parts.append(data_bin[7:11])  # биты 22-19 (4 бита)
        data_parts.append(data_bin[11:15])  # биты 18-15 (4 бита)
        data_parts.append(data_bin[15:19])  # биты 14-11 (4 бита)

    # Вывод DATA группами от старших битов к младшим
    bit_ranges = ["29-27", "26-23", "22-19", "18-15", "14-11"]
    output.append(
        f"  Data (bits {bit_ranges[0]}):      {data_parts[0] if len(data_parts) > 0 else ''}"
    )
    for i in range(1, len(data_parts)):
        if i < len(bit_ranges):
            output.append(f"       (bits {bit_ranges[i]}):      {data_parts[i]}")

            
    output.append("")

    output.append(f"  SDI (bits 10-9):        {result['sdi_bin']}")
    output.append("")

    output.append(f"  Label (bits 8-1):       {result['label_bin']}")
    output.append("")

    # Полное 32-битное слово (от бита 32 до бита 1: P-SSM-DATA-SDI-LABEL)
    output.append("32-битное слово ARINC 429 (32-1):")
    # Реверс порядка: вместо LABEL-SDI-DATA-SSM-P -> P-SSM-DATA-SDI-LABEL
    word_reversed = (
        result["parity_bin"]
        + result["ssm_bin"]
        + result["data_bin"]
        + result["sdi_bin"]
        + result["label_bin"]
    )
    output.append(f"  {word_reversed}")
    output.append("")

    # Полное 32-битное слово (от бита 1 до бита 32:  LABEL-SDI-DATA-SSM-P)
    output.append("32-битное слово ARINC 429 (1-32):")
    # Оригинальный порядок: LABEL-SDI-DATA-SSM-P
    word_orig  = word_reversed[::-1]
    output.append(f"  {word_orig}")
    output.append("")

    output.append("=" * 60)

    return "\n".join(output)


# Форматирование сообщения в компактном виде
def format_message_compact(result: dict) -> str:
    output = []
    # Реверс порядка: вместо LABEL-SDI-DATA-SSM-P -> P-SSM-DATA-SDI-LABEL
    word_reversed = (
        result["parity_bin"]
        + result["ssm_bin"]
        + result["data_bin"]
        + result["sdi_bin"]
        + result["label_bin"]
    )
    # Оригинальный порядок: LABEL-SDI-DATA-SSM-P
    word_orig  = word_reversed[::-1]
    output.append(f"  {word_orig}")
    return "\n".join(output)


# Форматирование нескольких сообщений
def format_multiple_messages(
    results: list,  # список словарей из encoder.encode_message()
    format_type: str = "compact",  # 'detailed' или 'compact' (по умолчанию: 'compact')
) -> str:
    output = []

    if format_type == "detailed":
        for i, result in enumerate(results):
            if i > 0:
                output.append("\n")
            output.append(f"Message {i+1}:")
            output.append(format_message_detailed(result))
    else:  # compact
        output.append("Encoded Messages:")
        output.append("=" * 60)
        for i, result in enumerate(results):
            output.append(f"\nMessage {i+1}:")
            output.append(format_message_compact(result))

    return "\n".join(output)


# Сохранение отформатированного вывода в файл.
def save_to_file(
    content: str,  # строковое содержимое для сохранения
    filename: str,  # имя выходного файла
) -> bool:
    # в случае успеха
    try:
        with open(filename, "w", encoding="utf-8") as f:
            f.write(content)
        return True
    # в случае ошибки записи
    except IOError as e:
        raise IOError(f"Cannot write to file '{filename}': {e}")


# Вывод заголовка приложения.
def print_header():
    print("=" * 60)
    print("ARINC 429 BCD Encoder")
    print("=" * 60)
    print()


# Вывод сообщения об ошибке в отформатированном виде.
def print_error(message: str):
    print()
    print("ERROR:", message)
    print()


# Вывод сообщения об успехе в отформатированном виде.
def print_success(message: str):
    print()
    print("SUCCESS:", message)
    print()
