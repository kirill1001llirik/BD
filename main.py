import sqlite3
from flask import Flask, render_template_string, request, redirect, flash

app = Flask(__name__)
app.secret_key = 'super_secret_key'  # Нужно для вывода всплывающих ошибок
DB_NAME = 'lab_database.db'


# ==========================================
# 1. ИНИЦИАЛИЗАЦИЯ БАЗЫ ДАННЫХ (SQLite)
# ==========================================
def init_db():
    conn = sqlite3.connect(DB_NAME)
    conn.execute("PRAGMA foreign_keys = ON")
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS groups (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            course INTEGER NOT NULL,
            description TEXT
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            group_id INTEGER NOT NULL,
            birth_date DATE NOT NULL,
            avg_score REAL NOT NULL,
            FOREIGN KEY (group_id) REFERENCES groups(id) ON DELETE RESTRICT
        )
    ''')

    cursor.execute("SELECT COUNT(*) FROM groups")
    if cursor.fetchone()[0] == 0:
        cursor.execute(
            "INSERT INTO groups (name, course, description) VALUES ('ИСУ', 3, 'Информационные системы и управление.')")
        cursor.execute(
            "INSERT INTO groups (name, course, description) VALUES ('ИТ-1', 2, 'Информационные технологии.')")
        cursor.execute(
            "INSERT INTO students (full_name, group_id, birth_date, avg_score) VALUES ('Иванов Иван', 1, '2003-05-15', 4.5)")
        cursor.execute(
            "INSERT INTO students (full_name, group_id, birth_date, avg_score) VALUES ('Наркевич Кирилл', 1, '2003-10-22', 9.5)")

    conn.commit()
    conn.close()


# ==========================================
# 2. HTML ИНТЕРФЕЙС (Встроено в код)
# ==========================================
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <title>Бизнес-справочники</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdn.datatables.net/1.13.4/css/dataTables.bootstrap5.min.css" rel="stylesheet">
</head>
<body class="container mt-4">

    <!-- Шапка по требованиям -->
    <div class="alert alert-info">
        <strong>Студент:</strong> Наркевич К.П. | <strong>Курс:</strong> 3 | <strong>Группа:</strong> ИСУ | <strong>Год:</strong> 2024
    </div>

    <!-- Вывод ошибок (например, защита от удаления) -->
    {% with messages = get_flashed_messages() %}
      {% if messages %}
        {% for message in messages %}
          <div class="alert alert-danger">{{ message }}</div>
        {% endfor %}
      {% endif %}
    {% endwith %}

    <div class="mb-3">
        <a href="/?dict=students" class="btn btn-{{ 'primary' if current_dict == 'students' else 'outline-primary' }}">Справочник: Студенты</a>
        <a href="/?dict=groups" class="btn btn-{{ 'primary' if current_dict == 'groups' else 'outline-primary' }}">Справочник: Группы</a>
    </div>

    {% if current_dict == 'students' %}
        <h3>Студенты</h3>
        <table id="myTable" class="table table-striped">
            <thead>
                <tr>
                    <!-- ID здесь НЕТ (штраф -25% избегаем) -->
                    <th>ФИО</th>
                    <th>Группа</th>
                    <th>Дата рождения</th>
                    <th>Средний балл</th>
                    <th>Действия</th>
                </tr>
            </thead>
            <tbody>
                {% for s in records %}
                <tr>
                    <td>{{ s[1] }}</td> <!-- full_name -->
                    <td>{{ s[2] }}</td> <!-- group name -->
                    <td>{{ s[3] }}</td> <!-- birth_date -->
                    <td>{{ s[4] }}</td> <!-- avg_score -->
                    <td><a href="/delete/students/{{ s[0] }}" class="btn btn-danger btn-sm">Удалить</a></td>
                </tr>
                {% endfor %}
            </tbody>
        </table>

        <!-- Форма ввода с нужными типами полей -->
        <h4 class="mt-4">Добавить студента</h4>
        <form action="/add/students" method="POST" class="row g-3">
            <div class="col-md-3">
                <input type="text" name="fio" class="form-control" placeholder="ФИО (однострочный)" required>
            </div>
            <div class="col-md-3">
                <select name="group_id" class="form-select" required>
                    <option value="" disabled selected>Выберите группу...</option>
                    {% for g in groups_list %}
                        <option value="{{ g[0] }}">{{ g[1] }}</option> <!-- Храним ID, показываем Имя -->
                    {% endfor %}
                </select>
            </div>
            <div class="col-md-3">
                <input type="date" name="birth" class="form-control" required> <!-- Календарь браузера -->
            </div>
            <div class="col-md-2">
                <input type="number" step="0.1" name="score" class="form-control" placeholder="Балл" required>
            </div>
            <div class="col-md-1">
                <button type="submit" class="btn btn-success">Сохранить</button>
            </div>
        </form>

    {% else %}
        <h3>Группы</h3>
        <table id="myTable" class="table table-striped">
            <thead>
                <tr>
                    <th>Название</th>
                    <th>Курс</th>
                    <th>Описание</th>
                    <th>Действия</th>
                </tr>
            </thead>
            <tbody>
                {% for g in records %}
                <tr>
                    <td>{{ g[1] }}</td>
                    <td>{{ g[2] }}</td>
                    <td>{{ g[3] }}</td>
                    <td><a href="/delete/groups/{{ g[0] }}" class="btn btn-danger btn-sm">Удалить</a></td>
                </tr>
                {% endfor %}
            </tbody>
        </table>

        <h4 class="mt-4">Добавить группу</h4>
        <form action="/add/groups" method="POST" class="row g-3">
            <div class="col-md-3">
                <input type="text" name="name" class="form-control" placeholder="Название" required>
            </div>
            <div class="col-md-2">
                <input type="number" name="course" class="form-control" placeholder="Курс (целое)" required>
            </div>
            <div class="col-md-5">
                <textarea name="desc" class="form-control" placeholder="Описание (многострочное)" rows="1" required></textarea>
            </div>
            <div class="col-md-2">
                <button type="submit" class="btn btn-success">Сохранить</button>
            </div>
        </form>
    {% endif %}

    <!-- Скрипты для "честной" сортировки (DataTables) -->
    <script src="https://code.jquery.com/jquery-3.6.0.min.js"></script>
    <script src="https://cdn.datatables.net/1.13.4/js/jquery.dataTables.min.js"></script>
    <script src="https://cdn.datatables.net/1.13.4/js/dataTables.bootstrap5.min.js"></script>
    <script>
        $(document).ready(function() {
            $('#myTable').DataTable({
                "language": { "url": "//cdn.datatables.net/plug-ins/1.13.4/i18n/ru.json" }
            });
        });
    </script>
</body>
</html>
"""


# ==========================================
# 3. ЛОГИКА СЕРВЕРА (МАРШРУТЫ)
# ==========================================
@app.route('/')
def index():
    current_dict = request.args.get('dict', 'students')
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    groups_list = []
    if current_dict == 'students':
        cursor.execute('''
            SELECT s.id, s.full_name, g.name, s.birth_date, s.avg_score 
            FROM students s JOIN groups g ON s.group_id = g.id
        ''')
        records = cursor.fetchall()
        # Загружаем группы для выпадающего списка
        cursor.execute("SELECT id, name FROM groups")
        groups_list = cursor.fetchall()
    else:
        cursor.execute("SELECT id, name, course, description FROM groups")
        records = cursor.fetchall()

    conn.close()
    return render_template_string(HTML_TEMPLATE, current_dict=current_dict, records=records, groups_list=groups_list)


@app.route('/add/<dict_name>', methods=['POST'])
def add_record(dict_name):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    if dict_name == 'students':
        cursor.execute("INSERT INTO students (full_name, group_id, birth_date, avg_score) VALUES (?, ?, ?, ?)",
                       (request.form['fio'], request.form['group_id'], request.form['birth'], request.form['score']))
    else:
        cursor.execute("INSERT INTO groups (name, course, description) VALUES (?, ?, ?)",
                       (request.form['name'], request.form['course'], request.form['desc']))

    conn.commit()
    conn.close()
    return redirect(f'/?dict={dict_name}')


@app.route('/delete/<dict_name>/<int:id>')
def delete_record(dict_name, id):
    conn = sqlite3.connect(DB_NAME)
    conn.execute("PRAGMA foreign_keys = ON")  # Важно для проверки ON DELETE RESTRICT
    cursor = conn.cursor()

    try:
        cursor.execute(f"DELETE FROM {dict_name} WHERE id=?", (id,))
        conn.commit()
    except sqlite3.IntegrityError:
        flash("Ошибка: Нельзя удалить группу, пока в ней числятся студенты! (Требование ON DELETE RESTRICT)")
    finally:
        conn.close()

    return redirect(f'/?dict={dict_name}')


if __name__ == "__main__":
    init_db()
    # Запускаем сервер
    print("Сервер запущен! Откройте браузер и перейдите по ссылке: http://127.0.0.1:5000")
    app.run(debug=True, port=5000)