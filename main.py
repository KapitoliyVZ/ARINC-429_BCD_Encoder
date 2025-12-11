#!/usr/bin/env python3
"""
Кодировщик ARINC 429 BCD

Использование:
    python main.py                 # Интерактивный консольный ввод
    python main.py <имя_файла>     # Чтение из файла (TXT)
"""

import sys

# Импорт модулей
import encoder
import validator
import output
from input import console_input, file_input


def process_message(msg: dict) -> dict:
    """Обрабатывает одно сообщение."""
    result = encoder.encode_message(
        label_octal=msg["label"],
        sdi=msg["sdi"],
        value=msg["value"],
        ssm=msg["ssm"],
        integer_digits=msg.get("integer_digits", 5),
        fractional_digits=msg.get("fractional_digits", 2),
    )
    return result


# Интерактивный консольный режим
def console_mode():
    output.print_header()
    print("Интерактивный консольный режим\n")

    try:
        # Получение сообщения из консоли
        msg = console_input.get_message_from_console()

        # Кодирование сообщения
        print("\nКодирование сообщения...")
        result = process_message(msg)

        # Отображение результата
        print("\n" + output.format_message_detailed(result))

        # # Запрос на сохранение вывода
        # filename = console_input.ask_save_output()
        # if filename:
        #     formatted_output = output.format_message_detailed(result)
        #     # formatted_output = output.format_message_compact(result)
        #     output.save_to_file(formatted_output, filename)
        #     output.print_success(f"Вывод сохранён в {filename}")

        # # Запрос на сохранение вывода
        # try:
        #     save_filename = input(
        #         "\nСохранить вывод в файл? (Введите имя файла или нажмите Enter для пропуска): "
        #     ).strip()
        #     if save_filename:
        #         formatted_output = output.format_message_detailed(result)
        #         # formatted_output = output.format_message_compact(result)
        #         output.save_to_file(formatted_output, save_filename)
        #         output.print_success(f"Вывод сохранён в {save_filename}")
        # except EOFError:
        #     pass

    except validator.ValidationError as e:
        output.print_error(f"Ошибка валидации: {e}")
        sys.exit(1)
    except Exception as e:
        output.print_error(f"Неожиданная ошибка: {e}")
        sys.exit(1)


# Режим файлового ввода
def file_mode(filename: str):
    """Запуск в режиме файлового ввода."""
    output.print_header()

    print(f"Режим файлового ввода")
    print(f"Чтение из: {filename}\n")

    try:
        # Чтение сообщений из файла
        messages = file_input.read_file(filename)
        print(f"Успешно прочитано {len(messages)} сообщение(й) из файла.\n")

        # Кодирование всех сообщений
        results = []
        for i, msg in enumerate(messages, 1):
            print(f"Кодирование сообщения {i}/{len(messages)}...")
            result = process_message(msg)
            results.append(result)

        print("\nВсе сообщения успешно закодированы!\n")

        # Отображение результатов
        formatted_output = output.format_multiple_messages(results, "detailed")
        print(formatted_output)

        # Запрос на сохранение вывода
        try:
            save_filename = input(
                "\nСохранить вывод в файл? (Введите имя файла или нажмите Enter для пропуска): "
            ).strip()
            if save_filename:
                formatted_output_compact = output.format_multiple_messages(results, "compact")
                formatted_output_detailed = output.format_multiple_messages(results, "detailed")
                output.save_to_file(formatted_output_compact, save_filename + "_compact.txt")
                output.save_to_file(formatted_output_detailed, save_filename + "_detailed.txt")
                output.print_success(f"Вывод сохранён в {save_filename }_compact.txt и {save_filename}_detailed.txt")
        except EOFError:
            pass

    except FileNotFoundError as e:
        output.print_error(f"Ошибка: {e}")
        sys.exit(1)
    except validator.ValidationError as e:
        output.print_error(f"Ошибка валидации: {e}")
        sys.exit(1)
    except Exception as e:
        output.print_error(f"Неожиданная ошибка: {e}")
        sys.exit(1)


def main():
    # Проверка аргументов командной строки
    if len(sys.argv) == 1:
        # Нет аргументов - запуск в консольном режиме
        console_mode()
    elif len(sys.argv) == 2:
        # Один аргумент - имя файла
        filename = sys.argv[1]
        file_mode(filename)
    else:
        # Неверное количество аргументов
        print("Использование:")
        print("  python main.py                 # Интерактивный консольный ввод")
        print("  python main.py <имя_файла>     # Чтение из файла (TXT)")
        sys.exit(1)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nПрограмма прервана пользователем.")
        sys.exit(0)
