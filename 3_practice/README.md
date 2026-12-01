# Практическая работа №3

Вариант 8. Ассемблер и интерпретатор УВМ на Python 3.12.

## Этап 1. Промежуточное представление

CSV без заголовка, одна команда на строку: мнемоника,операнд.
Команды LOAD (6), READ (1), STORE (3), SQRT (5).
Поле B — неотрицательное десятичное число: 32, 15, 11 и 11 бит
соответственно. Регистр мнемоники и пробелы несущественны.

Instruction хранит поля A, B; parse_row и parse_program разбирают CSV,
read_program открывает файл. В тестовом режиме fields выводит поля.

Из каталога 3_practice:

    python -m src.assembler examples/specification.csv spec.bin --fields
    python -m unittest discover -s tests -v

Ожидаемый вывод:

    A=6, B=237
    A=1, B=845
    A=3, B=957
    A=5, B=880

Параметры: исходный CSV, путь к выходному файлу и --test-mode.
Для вывода полей этапа 1 в текущей версии используется --fields.
Дополнительные зависимости и сборка не требуются.

## Этап 2. Машинный код

Команда занимает 5 байт, little-endian. Формула A | (B << 3).
encode и decode упаковывают и распаковывают поля.
assemble объединяет команды; format_bytes выводит байты в hex.

    python -m src.assembler examples/specification.csv spec.bin --test-mode

    Instructions: 4
    0x6E, 0x07, 0x00, 0x00, 0x00
    0x69, 0x1A, 0x00, 0x00, 0x00
    0xEB, 0x1D, 0x00, 0x00, 0x00
    0x85, 0x1B, 0x00, 0x00, 0x00

## Этап 3. Интерпретатор

Единый словарь памяти содержит слова команд и данные.
LOAD загружает B в аккумулятор, READ читает M[ACC+B] в ACC,
STORE записывает ACC в M[B]. Команды считываются из общей памяти.
Незаполненные ячейки равны 0. Диапазон CSV-дампа включительный.

    python -m src.assembler examples/copy.csv copy.bin
    python -m src.interpreter copy.bin copy_dump.csv 200 202

Ожидаемый дамп:

    address,value
    200,11
    201,22
    202,33

## Этап 4. SQRT

SQRT вычисляет math.sqrt(ACC) и записывает результат в M[B].
Аккумулятор не меняется, дробная часть сохраняется.

    python -m src.assembler examples/sqrt.csv sqrt.bin
    python -m src.interpreter sqrt.bin sqrt_dump.csv 300 302

    address,value
    300,9.0
    301,1.4142135623730951
    302,2
