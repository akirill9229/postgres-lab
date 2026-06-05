# -*- coding: utf-8 -*-
import wx
import wx.grid
import sqlite3
from datetime import datetime


class DatabaseFrame(wx.Frame):
    """Главное окно приложения для работы с SQLite базой данных"""

    def __init__(self, parent, id):
        wx.Frame.__init__(self, parent, id, 'Работа с БД Personal (SQLite)',
                          size=(700, 500), style=wx.DEFAULT_FRAME_STYLE)

        # ========== Инициализация базы данных ==========
        self.init_database()

        # ========== Создание виджетов ==========
        # Разделительная панель
        self.window1 = wx.SplitterWindow(self, -1, style=wx.NO_BORDER)

        # Верхняя панель (таблица)
        self.panel1 = wx.Panel(self.window1, -1)
        # Нижняя панель (кнопки)
        self.panel2 = wx.Panel(self.window1, -1)

        # Кнопки
        self.download = wx.Button(self.panel2, -1, 'Загрузить данные')
        self.new = wx.Button(self.panel2, -1, 'Добавить запись')
        self.update = wx.Button(self.panel2, -1, 'Сохранить изменения')
        self.delete = wx.Button(self.panel2, -1, 'Удалить запись')

        # Таблица (Grid)
        self.grid = wx.grid.Grid(self.panel1, -1, size=(1, 1))
        self.grid.CreateGrid(50, 4)  # 50 строк, 4 колонки
        self.grid.SetRowLabelSize(40)
        self.grid.SetColLabelSize(40)
        self.grid.SetMinSize((500, 400))

        # Настройка заголовков колонок
        self.grid.SetColLabelValue(0, 'id')
        self.grid.SetColSize(0, 50)
        self.grid.SetColLabelValue(1, 'firstname')
        self.grid.SetColSize(1, 150)
        self.grid.SetColLabelValue(2, 'lastname')
        self.grid.SetColSize(2, 150)
        self.grid.SetColLabelValue(3, 'birthday')
        self.grid.SetColSize(3, 120)

        # Делаем колонку ID только для чтения
        for row in range(50):
            self.grid.SetReadOnly(row, 0, True)

        # ========== Привязка событий ==========
        self.Bind(wx.EVT_BUTTON, self.on_download, self.download)
        self.Bind(wx.EVT_BUTTON, self.on_new, self.new)
        self.Bind(wx.EVT_BUTTON, self.on_update, self.update)
        self.Bind(wx.EVT_BUTTON, self.on_delete, self.delete)
        self.grid.Bind(wx.EVT_KEY_DOWN, self.keydown)

        # ========== Компоновка (Sizers) ==========
        sizer = wx.BoxSizer(wx.VERTICAL)
        sizer1 = wx.BoxSizer(wx.VERTICAL)
        sizer2 = wx.BoxSizer(wx.HORIZONTAL)

        sizer1.Add(self.grid, 1, wx.EXPAND | wx.ALL, 5)

        sizer2.AddMany([
            (self.download, 1, wx.EXPAND | wx.ALL, 5),
            (self.new, 1, wx.EXPAND | wx.ALL, 5),
            (self.update, 1, wx.EXPAND | wx.ALL, 5),
            (self.delete, 1, wx.EXPAND | wx.ALL, 5)
        ])

        self.panel1.SetSizer(sizer1)
        self.panel2.SetSizer(sizer2)

        self.window1.SplitHorizontally(self.panel1, self.panel2)
        self.window1.SetSashGravity(0.85)

        sizer.Add(self.window1, 1, wx.EXPAND | wx.ALL, 5)

        self.SetAutoLayout(True)
        self.SetSizer(sizer)
        self.Layout()
        self.Centre()
        self.SetMinSize((600, 450))

        self.Bind(wx.EVT_CLOSE, self.on_close)

    def init_database(self):
        """Создаёт базу данных SQLite и таблицу Personal (если не существует)"""
        conn = sqlite3.connect('personal.db')
        cur = conn.cursor()

        # Создаём таблицу
        cur.execute('''
            CREATE TABLE IF NOT EXISTS personal (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                firstname TEXT NOT NULL,
                lastname TEXT NOT NULL,
                birthday TEXT
            )
        ''')

        # Создаём "хранимые функции" (в SQLite это обычные функции Python)
        conn.create_function("add_personal", 3, self.sqlite_add_personal)
        conn.create_function("delete_personal", 1, self.sqlite_delete_personal)
        conn.create_function("change_name", 2, self.sqlite_change_name)

        conn.commit()
        conn.close()

    # ========== "Хранимые функции" для SQLite ==========
    @staticmethod
    def sqlite_add_personal(firstname, lastname, birthday):
        """Эмуляция хранимой функции add_personal"""
        conn = sqlite3.connect('personal.db')
        cur = conn.cursor()
        cur.execute(
            'INSERT INTO personal (firstname, lastname, birthday) VALUES (?, ?, ?)',
            (firstname, lastname, birthday)
        )
        conn.commit()
        conn.close()
        return 0

    @staticmethod
    def sqlite_delete_personal(lastname):
        """Эмуляция хранимой функции delete_personal"""
        conn = sqlite3.connect('personal.db')
        cur = conn.cursor()
        cur.execute('DELETE FROM personal WHERE lastname = ?', (lastname,))
        deleted = cur.rowcount
        conn.commit()
        conn.close()
        return deleted

    @staticmethod
    def sqlite_change_name(old_firstname, new_firstname):
        """Эмуляция хранимой функции change_name"""
        conn = sqlite3.connect('personal.db')
        cur = conn.cursor()
        cur.execute('UPDATE personal SET firstname = ? WHERE firstname = ?',
                    (new_firstname, old_firstname))
        updated = cur.rowcount
        conn.commit()
        conn.close()
        return updated

    def get_all_records(self):
        """Получить все записи из таблицы (аналог хранимой функции get_personal)"""
        conn = sqlite3.connect('personal.db')
        cur = conn.cursor()
        cur.execute('SELECT * FROM personal ORDER BY id')
        rows = cur.fetchall()
        conn.close()
        return rows

    def on_close(self, event):
        """Закрытие окна"""
        self.Destroy()

    def on_download(self, event):
        """Загрузить данные из таблицы Personal в Grid"""
        try:
            rows = self.get_all_records()

            # Очищаем Grid
            self.grid.ClearGrid()

            # Проверяем, хватает ли строк
            if len(rows) > self.grid.GetNumberRows():
                self.grid.AppendRows(len(rows) - self.grid.GetNumberRows())

            # Заполняем Grid данными
            for row_idx, row in enumerate(rows):
                for col_idx in range(4):
                    value = str(row[col_idx]) if row[col_idx] is not None else ''
                    self.grid.SetCellValue(row_idx, col_idx, value)
                # ID только для чтения
                self.grid.SetReadOnly(row_idx, 0, True)

            # Удаляем лишние пустые строки
            if len(rows) < self.grid.GetNumberRows():
                self.grid.DeleteRows(len(rows), self.grid.GetNumberRows() - len(rows))

            wx.MessageBox(f"Загружено записей: {len(rows)}", "Информация",
                          wx.OK | wx.ICON_INFORMATION)

        except Exception as e:
            wx.MessageBox(f"Ошибка загрузки данных: {e}", "Ошибка",
                          wx.OK | wx.ICON_ERROR)

    def on_new(self, event):
        """Добавить новую запись"""
        try:
            # Находим первую пустую строку или добавляем в конец
            current_row = self.grid.GetNumberRows()
            self.grid.InsertRows(current_row, 1, False)
            self.grid.SetCellValue(current_row, 1, '')
            self.grid.SetCellValue(current_row, 2, '')
            self.grid.SetCellValue(current_row, 3, '')

            wx.MessageBox("Новая строка добавлена. Заполните данные и нажмите 'Сохранить изменения'",
                          "Подсказка", wx.OK | wx.ICON_INFORMATION)

        except Exception as e:
            wx.MessageBox(f"Ошибка: {e}", "Ошибка", wx.OK | wx.ICON_ERROR)

    def on_update(self, event):
        """Сохранить изменения (добавить/обновить записи)"""
        try:
            conn = sqlite3.connect('personal.db')
            cur = conn.cursor()
            added = 0
            updated = 0

            for row in range(self.grid.GetNumberRows()):
                record_id = self.grid.GetCellValue(row, 0).strip()
                firstname = self.grid.GetCellValue(row, 1).strip()
                lastname = self.grid.GetCellValue(row, 2).strip()
                birthday = self.grid.GetCellValue(row, 3).strip()

                if not firstname or not lastname:
                    continue  # Пропускаем пустые строки

                if record_id:
                    # Обновление существующей записи
                    cur.execute('''
                        UPDATE personal 
                        SET firstname = ?, lastname = ?, birthday = ? 
                        WHERE id = ?
                    ''', (firstname, lastname, birthday, record_id))
                    updated += cur.rowcount
                else:
                    # Вставка новой записи
                    cur.execute('''
                        INSERT INTO personal (firstname, lastname, birthday) 
                        VALUES (?, ?, ?)
                    ''', (firstname, lastname, birthday))
                    added += 1

            conn.commit()
            conn.close()

            wx.MessageBox(
                f"Добавлено новых: {added}\nОбновлено: {updated}",
                "Сохранение завершено",
                wx.OK | wx.ICON_INFORMATION
            )

            # Обновляем отображение
            self.on_download(None)

        except Exception as e:
            wx.MessageBox(f"Ошибка сохранения: {e}", "Ошибка",
                          wx.OK | wx.ICON_ERROR)

    def on_delete(self, event):
        """Удалить выбранную запись"""
        current_row = self.grid.GetGridCursorRow()
        record_id = self.grid.GetCellValue(current_row, 0).strip()
        firstname = self.grid.GetCellValue(current_row, 1).strip()
        lastname = self.grid.GetCellValue(current_row, 2).strip()

        if not record_id:
            wx.MessageBox("Выберите запись для удаления (с существующим ID)",
                          "Ошибка", wx.OK | wx.ICON_WARNING)
            return

        # Подтверждение удаления
        dlg = wx.MessageDialog(
            self,
            f"Удалить запись:\n{firstname} {lastname} (ID={record_id})?",
            "Подтверждение",
            wx.YES_NO | wx.ICON_QUESTION
        )

        if dlg.ShowModal() == wx.ID_YES:
            try:
                conn = sqlite3.connect('personal.db')
                cur = conn.cursor()
                cur.execute('DELETE FROM personal WHERE id = ?', (record_id,))
                conn.commit()
                conn.close()

                wx.MessageBox("Запись успешно удалена!", "Успех",
                              wx.OK | wx.ICON_INFORMATION)
                self.on_download(None)

            except Exception as e:
                wx.MessageBox(f"Ошибка удаления: {e}", "Ошибка",
                              wx.OK | wx.ICON_ERROR)

        dlg.Destroy()

    def keydown(self, event):
        """Обработка нажатий клавиш в таблице"""
        keycode = event.GetKeyCode()
        
        if keycode == wx.WXK_INSERT:
            # Вставка новой строки
            self.on_new(None)
        elif keycode == wx.WXK_DELETE:
            # Удаление строки
            self.on_delete(None)
        elif keycode == wx.WXK_F5:
            # Обновление данных (F5)
            self.on_download(None)
        elif keycode == wx.WXK_F2:
            # Сохранить (F2)
            self.on_update(None)
        else:
            event.Skip()


# ==================== ЗАПУСК ПРИЛОЖЕНИЯ ====================
if __name__ == '__main__':
    app = wx.App(False)
    frame = DatabaseFrame(parent=None, id=-1)
    frame.Show()
    app.MainLoop()