import re
import csv
from pprint import pprint

# Проверка наличия файла и чтение данных
import os

# Получаем директорию, где находится скрипт
script_dir = os.path.dirname(os.path.abspath(__file__))
csv_file = os.path.join(script_dir, "phonebook_raw.csv")

if not os.path.exists(csv_file):
    print("Ошибка: Файл phonebook_raw.csv не найден!")
    exit(1)

with open(csv_file, encoding="utf-8") as f:
    rows = csv.reader(f, delimiter=",")
    contacts_list = list(rows)

if not contacts_list:
    print("Ошибка: Файл phonebook_raw.csv пустой или неправильно отформатирован!")
    exit(1)

# Исправленная функция обработки ФИО
def process_fio(contact):
    # Гарантируем, что есть хотя бы 3 поля
    fio_fields = contact[:3] + [""] * (3 - len(contact[:3]))
    fio_parts = " ".join(fio_fields).split()
    # Заполняем поочередно Фамилию, Имя, Отчество (может быть не полная запись)
    for i in range(3):
        contact[i] = fio_parts[i] if i < len(fio_parts) else ""
    return contact

# Исправленная функция обработки телефона
def process_phone(phone):
    if not phone:
        return ""
    phone = phone.strip()
    # Поддержка формата +7 или 8
    pattern = r"(?:\+7|8)\s*\(?(\d{3})\)?[\s-]*(\d{3})[\s-]*(\d{2})[\s-]*(\d{2})"
    match = re.search(pattern, phone)
    if match:
        formatted = f'+7({match.group(1)}){match.group(2)}-{match.group(3)}-{match.group(4)}'
        ext_pattern = r"доб\.?\s*(\d+)"
        ext_match = re.search(ext_pattern, phone)
        if ext_match:
            formatted += f' доб.{ext_match.group(1)}'
        return formatted
    return phone

# Обработка всех контактов с учетом пустых и коротких
processed_contacts = []
header = contacts_list[0]  # заголовок
contacts = contacts_list[1:]  # данные

for contact in contacts:
    contact_extended = contact + [""] * (7 - len(contact))
    contact_fixed = process_fio(contact_extended)
    if len(contact_fixed) > 5 and contact_fixed[5]:
        contact_fixed[5] = process_phone(contact_fixed[5])
    processed_contacts.append(contact_fixed)

# Объединение дубликатов по фамилии и имени
unique = {}
for contact in processed_contacts:
    key = (contact[0], contact[1])
    if key not in unique:
        unique[key] = contact
    else:
        existing = unique[key]
        for i in range(2, 7):
            # Для ФИО - всегда берем первое не пустое, для остальных остальных полей - сливаем информацию если она появилась
            if (not existing[i]) and contact[i]:
                existing[i] = contact[i]

# Добавляем обратно заголовок
final_contacts = [header] + list(unique.values())

# Сортировка по фамилии и имени
final_contacts[1:] = sorted(final_contacts[1:], key=lambda x: (x[0], x[1]))

# Обеспечим ровно 7 полей в каждой строке (исключая header)
for i in range(1, len(final_contacts)):
    row = final_contacts[i]
    if len(row) < 7:
        final_contacts[i] = row + [""] * (7 - len(row))
    elif len(row) > 7:
        final_contacts[i] = row[:7]

# Сохраняем результат
output_file = os.path.join(script_dir, "phonebook.csv")
with open(output_file, "w", encoding="utf-8", newline='') as f:
    writer = csv.writer(f, delimiter=",")
    writer.writerows(final_contacts)

print("Обработка завершена. Результат сохранен в phonebook.csv")
print(f"Обработано записей (без заголовка): {len(final_contacts)-1}")

print("\nПервые 5 записей после заголовка:")
for row in final_contacts[1:6]:
    print(row)

        