# Практическая работа №3

Вариант 8. Конфигурационное управление.

Ассемблер и интерпретатор учебной виртуальной машины (УВМ).
Реализация на Python 3.12, только стандартная библиотека.

## Структура проекта

- `src/isa.py` — коды операций, размеры полей и класс Instruction.
- `src/assembler.py` — разбор CSV, промежуточное представление, сборка.
- `src/machine_code.py` — упаковка и распаковка машинных команд.
- `src/interpreter.py` — аккумулятор, общая память, цикл выполнения и дамп.
- `examples/` — программы для пяти этапов работы.
- `tests/` — автоматические тесты на базе unittest.
- `run.bat`, `run.sh` — запуск на Windows и Linux/macOS.

## Этап 1. Язык ассемблера и промежуточное представление

Одна команда на строку: `МНЕМОНИКА,операнд`. CSV без заголовка,
кодировка UTF-8. Операнд — десятичное целое неотрицательное число.
Регистр мнемоники не важен, пробелы вокруг полей и пустые строки допустимы.

| Команда | A (биты 0–2) | B | Действие |
| --- | --- | --- | --- |
| LOAD | 6 | 0–4294967295 | ACC = B |
| READ | 1 | 0–32767 | ACC = M[ACC + B] |
| STORE | 3 | 0–2047 | M[B] = ACC |
| SQRT | 5 | 0–2047 | M[B] = sqrt(ACC) |

ACC — аккумулятор, M — общая память. SQRT не меняет ACC.
`Instruction(opcode, operand)` хранит поля A и B и проверяет их границы;
`fields()` возвращает строку с этими полями. `parse_row()` разбирает
одну строку; `parse_program()` переводит CSV в список Instruction;
`read_program()` читает исходный файл. Пример `examples/specification.csv`:

```csv
LOAD,237
READ,845
STORE,957
SQRT,880
```

В коммите этапа 1 режим `--test-mode` выводит поля. В итоговой версии
для повторения этого вывода используется `--fields`:

```bash
python -m src.assembler examples/specification.csv build/spec.bin --fields
```

Ожидаемые поля:

```text
A=6, B=237
A=1, B=845
A=3, B=957
A=5, B=880
```

## Этап 2. Машинный код

Все команды занимают 5 байт, порядок байтов little-endian.
A занимает биты 0–2. B начинается с бита 3:
LOAD — биты 3–34, READ — 3–17, STORE и SQRT — 3–13.
Оставшиеся биты равны нулю. Формула: `word = A | (B << 3)`.

`encode()` кодирует команду; `decode()` восстанавливает поля и проверяет
длину, код операции и неиспользуемые биты; `format_bytes()` формирует
шестнадцатеричный вывод. `assemble()` объединяет команды в байты.

```bash
python -m src.assembler examples/specification.csv build/spec.bin --test-mode
```

Результат (20 байт в файле):

```text
Instructions: 4
0x6E, 0x07, 0x00, 0x00, 0x00
0x69, 0x1A, 0x00, 0x00, 0x00
0xEB, 0x1D, 0x00, 0x00, 0x00
0x85, 0x1B, 0x00, 0x00, 0x00
```

Файл specification.csv проверяет кодирование, а не вычислительную задачу.

## Этап 3. Интерпретатор и объединённая память

Общая память команд и данных — словарь ячеек, адресуемых по словам.
Команды загружаются с адреса 0: каждая ячейка содержит 40-битное слово.
Данные и команды используют один словарь. Запись в ячейку будущей команды
может изменить её выполнение. Неинициализированная ячейка равна 0.
Адреса — неотрицательные целые; фиксированный объём памяти в задании
не указан, поэтому используется разреженная память. Для примеров данные
размещаются за областью команд. ACC и PC сначала равны 0.

`address_of()` проверяет адрес; `VirtualMachine.__init__()` загружает
команды; `read()` и `write()` работают с памятью; `fetch()` читает команду
из общей памяти и декодирует её; `execute()` выполняет команду;
`run()` повторяет цикл до конца первоначального диапазона команд.
`dump()` записывает диапазон адресов включительно в CSV address,value.

Программа copy.csv инициализирует массив [11, 22, 33] по адресам
100–102 и копирует его в ячейки 200–202 через LOAD, READ и STORE.

```bash
python -m src.assembler examples/copy.csv build/copy.bin
python -m src.interpreter build/copy.bin build/copy.csv 200 202
```

```csv
address,value
200,11
201,22
202,33
```

## Этап 4. Арифметико-логическое устройство

SQRT вычисляет math.sqrt(ACC) и записывает результат в M[B].
Дробные результаты сохраняются как float. Отрицательный аргумент
вызывает ошибку, аккумулятор при SQRT не изменяется.

```bash
python -m src.assembler examples/sqrt.csv build/sqrt.bin
python -m src.interpreter build/sqrt.bin build/sqrt.csv 300 302
```

```csv
address,value
300,9.0
301,1.4142135623730951
302,2
```

## Этап 5. Вычисление квадратного корня вектора

Три программы vector1.csv, vector2.csv, vector3.csv размещают
пять элементов в ячейках 100–104. Затем каждая тройка команд
LOAD,100 / READ,i / SQRT,100+i (с конкретным числом вместо i)
считывает элемент и перезаписывает его квадратным корнем.
Каждая программа содержит 25 команд (125 байт).

| Пример | Исходный вектор | Результат в ячейках 100–104 |
| --- | --- | --- |
| 1 | 1, 4, 9, 16, 25 | 1, 2, 3, 4, 5 |
| 2 | 0, 36, 49, 64, 100 | 0, 6, 7, 8, 10 |
| 3 | 2, 3, 5, 10, 50 | 1.414214, 1.732051, 2.236068, 3.162278, 7.071068 |

Третий результат в таблице округлён для чтения; CSV содержит float
с исходной точностью Python.

## Запуск и настройки

Из корня репозитория перейти в каталог 3_practice:

```bash
cd 3_practice
mkdir build
```

В Windows PowerShell для повторного запуска можно использовать
New-Item -ItemType Directory -Force build.
Установка зависимостей и отдельная сборка Python-программы не требуются.

Ассемблер (assembler.main()):

```text
python -m src.assembler SOURCE OUTPUT [--test-mode] [--fields]
```

- SOURCE — путь к исходному CSV-файлу.
- OUTPUT — путь к выходному двоичному файлу (каталог должен существовать).
- --test-mode — вывести байты каждой команды.
- --fields — дополнительно вывести поля A и B.

Интерпретатор (interpreter.main()):

```text
python -m src.interpreter PROGRAM DUMP START END
```

- PROGRAM — путь к двоичному файлу.
- DUMP — путь к выходному CSV-файлу.
- START, END — границы диапазона дампа (включительно).

Пример полного запуска в PowerShell:

```powershell
.\run.bat assembler examples/vector1.csv build/vector1.bin --test-mode
.\run.bat interpreter build/vector1.bin build/vector1.csv 100 104
Get-Content build/vector1.csv
```

Для остальных векторов:

```powershell
.\run.bat assembler examples/vector2.csv build/vector2.bin
.\run.bat interpreter build/vector2.bin build/vector2.csv 100 104
Get-Content build/vector2.csv
.\run.bat assembler examples/vector3.csv build/vector3.bin
.\run.bat interpreter build/vector3.bin build/vector3.csv 100 104
Get-Content build/vector3.csv
```

На Linux/macOS можно вызвать sh run.sh assembler ... и
sh run.sh interpreter ... с теми же параметрами.

## Проверка

```bash
python -m unittest discover -s tests -v
```

Тесты проверяют четыре эталонные команды, валидацию CSV и машинного кода,
копирование массива, объединённую память, дамп, SQRT и три вектора
через оба CLI. Каталог build/, бинарные файлы и кэш Python исключены
из git. Все пять этапов представлены отдельными scoped-коммитами.
