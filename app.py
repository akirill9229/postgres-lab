import sqlite3
from datetime import datetime

def get_connection():
    """Создаёт подключение к базе данных"""
    return sqlite3.connect('personal.db')

def init_db():
    """Создаёт таблицу при первом запуске"""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute('''
        CREATE TABLE IF NOT EXISTS personal (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            firstname TEXT,
            lastname TEXT,
            birthday TEXT
        )
    ''')
    conn.commit()
    conn.close()

def print_personal():
    """Показать все записи"""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute('SELECT * FROM personal')
    rows = cur.fetchall()
    conn.close()
    
    if not rows:
        print("Нет записей.")
    else:
        print("\n--- Список Personal ---")
        for row in rows:
            print(f"ID: {row[0]}, Имя: {row[1]}, Фамилия: {row[2]}, Дата рождения: {row[3]}")
        print("------------------------")

def add_personal(firstname, lastname, birthday):
    """Добавить запись"""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute('INSERT INTO personal (firstname, lastname, birthday) VALUES (?, ?, ?)',
                (firstname, lastname, birthday))
    conn.commit()
    conn.close()
    print("Запись успешно добавлена!")

def delete_personal(lastname):
    """Удалить по фамилии"""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute('DELETE FROM personal WHERE lastname = ?', (lastname,))
    conn.commit()
    deleted = cur.rowcount
    conn.close()
    if deleted > 0:
        print(f"Удалено записей: {deleted}")
    else:
        print("Записи с такой фамилией не найдены.")

def change_name(firstname, new_name):
    """Изменить имя"""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute('UPDATE personal SET firstname = ? WHERE firstname = ?', (new_name, firstname))
    conn.commit()
    updated = cur.rowcount
    conn.close()
    if updated > 0:
        print(f"Изменено записей: {updated}")
    else:
        print("Записи с таким именем не найдены.")

def run():
    """Главное меню"""
    init_db()  # Создаём таблицу при запуске
    
    while True:
        print("\n" + "=" * 35)
        print("1. Показать все записи")
        print("2. Добавить запись")
        print("3. Удалить запись")
        print("4. Изменить имя")
        print("5. Выход")
        print("=" * 35)
        
        choice = input("Выберите действие (1-5): ")
        
        if choice == "1":
            print_personal()
        elif choice == "2":
            name = input("Введите имя: ")
            last = input("Введите фамилию: ")
            bday = input("Введите дату рождения (ГГГГ-ММ-ДД): ")
            add_personal(name, last, bday)
        elif choice == "3":
            last = input("Введите фамилию для удаления: ")
            delete_personal(last)
        elif choice == "4":
            old = input("Введите текущее имя: ")
            new = input("Введите новое имя: ")
            change_name(old, new)
        elif choice == "5":
            print("До свидания!")
            break
        else:
            print("Неверный выбор!")

if __name__ == "__main__":
    run()