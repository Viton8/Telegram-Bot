from typing import Literal, TypedDict


class LessonStep(TypedDict, total=False):
    kind: Literal["text", "photo"]
    text: str
    photo_url: str
    caption: str
    use_timer: bool


class LessonMeta(TypedDict):
    id: str
    title: str
    menu_emoji: str
    steps: list[LessonStep]
    doc_url: str
    doc_label: str


LESSONS: dict[str, LessonMeta] = {
    "db_connect": {
        "id": "db_connect",
        "title": "Подключение к базам данных",
        "menu_emoji": "📡",
        "doc_url": "https://learn.microsoft.com/en-us/dotnet/framework/data/adonet/establishing-connection",
        "doc_label": "ADO.NET: установка соединения",
        "steps": [
            {
                "kind": "text",
                "text": (
                    "<b>Магазин и его данные</b>\n\n"
                    "Приложение «магазин» показывает товары из таблицы <code>products</code> "
                    "(id, name, price).\n\n"
                    "Само приложение — <b>клиент</b>. Строки хранит <b>сервер СУБД</b>.\n\n"
                    "<b>Зачем:</b> экран не держит каталог в коде, а запрашивает его у базы."
                ),
            },
            {
                "kind": "text",
                "text": (
                    "<b>Клиент и сервер</b>\n"
                    "• Сервер принимает SQL, хранит <code>products</code> и ведёт транзакции.\n"
                    "• Клиент отправляет запрос и читает ответ.\n"
                    "• Соединение открывают перед запросом и закрывают после него.\n\n"
                    "<b>Частая ошибка:</b> оставить соединение открытым и исчерпать пул."
                ),
                "use_timer": True,
            },
            {
                "kind": "text",
                "text": (
                    "<b>Драйвер</b>\n\n"
                    "Драйвер говорит с конкретной СУБД на её протоколе.\n\n"
                    "В Python для магазина подойдут:\n"
                    "• <code>sqlite3</code> — файл базы рядом с программой;\n"
                    "• <code>psycopg</code> или <code>asyncpg</code> — если сервер PostgreSQL.\n\n"
                    "<b>Зачем:</b> без драйвера клиент не понимает ответ сервера."
                ),
            },
            {
                "kind": "text",
                "text": (
                    "<b>ODBC</b>\n\n"
                    "ODBC — общий API на языке C. Приложение вызывает одни и те же функции, "
                    "а драйвер ODBC уже знает конкретную СУБД.\n\n"
                    "Так Windows-программа может открыть и PostgreSQL, и SQL Server.\n\n"
                    "<b>Частая ошибка:</b> называть ODBC драйвером Java или компонентом .NET. "
                    "Это отдельный стек."
                ),
            },
            {
                "kind": "text",
                "text": (
                    "<b>Строка подключения</b>\n\n"
                    "В ней адрес, имя базы и способ входа. Пароль берут из окружения, не из кода.\n"
                    "• SQLite: <code>shop.db</code>\n"
                    "• PostgreSQL: <code>postgresql://user@host:5432/shop</code>\n\n"
                    "<b>JDBC</b> — стек Java: ту же идею передают в "
                    "<code>DriverManager.getConnection</code>. Это не ODBC и не ADO.NET."
                ),
            },
            {
                "kind": "text",
                "text": (
                    "<b>Практика: Python и SQLite</b>\n<pre>"
                    "import sqlite3\n"
                    "with sqlite3.connect('shop.db') as conn:\n"
                    "    conn.execute(\n"
                    "        'SELECT name, price FROM products')"
                    "</pre>"
                    "<code>with</code> сам закроет соединение, даже если запрос завершится ошибкой."
                ),
            },
            {
                "kind": "photo",
                "photo_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/f/f2/Client-server-model.svg/640px-Client-server-model.svg.png",
                "caption": (
                    "Схема «клиент — сервер»: приложение магазина слева, "
                    "сервер с таблицей products справа. Драйвер передаёт запрос между ними."
                ),
            },
        ],
    },
    "data_ops": {
        "id": "data_ops",
        "title": "Работа с данными",
        "menu_emoji": "💾",
        "doc_url": "https://www.postgresql.org/docs/current/sql.html",
        "doc_label": "Документация SQL (PostgreSQL)",
        "steps": [
            {
                "kind": "text",
                "text": (
                    "<b>Прочитать каталог</b>\n\n"
                    "После соединения магазин выполняет SQL.\n\n"
                    "<code>SELECT id, name, price FROM products</code> "
                    "возвращает строки для экрана.\n\n"
                    "<b>Зачем:</b> список товаров собирается запросом, а не копируется в код."
                ),
            },
            {
                "kind": "text",
                "text": (
                    "<b>Параметры вместо склейки</b>\n\n"
                    "Имя товара подставляют плейсхолдером <code>?</code>, не вклеивают в текст SQL.\n\n"
                    "Так запрос нельзя сломать чужой строкой.\n\n"
                    "<b>Частая ошибка:</b> "
                    "<code>\"... WHERE name = '\" + name + \"'\"</code> — это риск SQL-инъекции."
                ),
                "use_timer": True,
            },
            {
                "kind": "text",
                "text": (
                    "<b>CRUD и цена товара</b>\n"
                    "• INSERT — новый товар\n"
                    "• SELECT — показать каталог\n"
                    "• UPDATE — изменить price\n"
                    "• DELETE — убрать товар\n\n"
                    "Смену цены держат в транзакции: COMMIT, если всё верно, иначе ROLLBACK."
                ),
            },
            {
                "kind": "text",
                "text": (
                    "<b>Пул соединений</b>\n\n"
                    "Каждый клик «каталог» не должен открывать новое соединение с нуля.\n\n"
                    "Пул выдаёт уже открытое соединение и забирает его обратно.\n\n"
                    "<b>Зачем:</b> у сервера есть лимит одновременных подключений."
                ),
            },
            {
                "kind": "text",
                "text": (
                    "<b>Практика: добавить товар</b>\n<pre>"
                    "conn.execute(\n"
                    "    'INSERT INTO products (name, price) VALUES (?, ?)',\n"
                    "    (name, price),\n"
                    ")\n"
                    "conn.commit()"
                    "</pre>"
                    "В Java ту же идею делают через JDBC: <code>PreparedStatement</code> "
                    "и параметры, без склейки SQL."
                ),
            },
            {
                "kind": "photo",
                "photo_url": "https://upload.wikimedia.org/wikipedia/commons/2/29/Process_of_SQL_optimization.png",
                "caption": (
                    "Упрощённый путь запроса внутри СУБД: разбор SQL, план и выполнение. "
                    "Так сервер обрабатывает SELECT по таблице products."
                ),
            },
        ],
    },
    "visualization": {
        "id": "visualization",
        "title": "Визуализация данных",
        "menu_emoji": "📊",
        "doc_url": "https://learn.microsoft.com/en-us/dotnet/framework/data/adonet/dataset-datatable-dataview",
        "doc_label": "DataSet, DataTable (.NET)",
        "steps": [
            {
                "kind": "text",
                "text": (
                    "<b>Что видит покупатель</b>\n\n"
                    "Каталог — таблица: название и цена.\n"
                    "Сводка — диаграмма: доля товаров по категориям.\n\n"
                    "Цифры по-прежнему приходят из <code>products</code>. "
                    "Экран только показывает их."
                ),
            },
            {
                "kind": "text",
                "text": (
                    "<b>Компоненты ADO.NET</b>\n"
                    "Только стек .NET (WinForms / WPF):\n"
                    "• <b>DataReader</b> — читать строки по одной\n"
                    "• <b>DataAdapter</b> — перенести результат в память\n"
                    "• <b>DataSet / DataTable</b> — таблица в памяти\n"
                    "• <b>DataGrid</b> — показать таблицу на форме\n\n"
                    "Это не ODBC и не JDBC."
                ),
                "use_timer": True,
            },
            {
                "kind": "text",
                "text": (
                    "<b>Таблица и диаграмма</b>\n\n"
                    "DataGrid привязывают к DataTable: строки сами появляются в сетке.\n\n"
                    "Диаграмму строят из агрегата, например числа товаров по категориям.\n\n"
                    "В вебе ту же роль играют HTML-таблица и Chart.js — другими компонентами."
                ),
            },
            {
                "kind": "text",
                "text": (
                    "<b>Практика: сетка товаров</b>\n"
                    "1. SELECT name, price FROM products.\n"
                    "2. DataAdapter заполняет DataTable.\n"
                    "3. <code>DataGridView.DataSource = dataTable</code>.\n\n"
                    "<b>Зачем:</b> форма не собирает ячейки вручную, источник данных один."
                ),
            },
            {
                "kind": "photo",
                "photo_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/b/bd/Pie_chart.jpg/640px-Pie_chart.jpg",
                "caption": (
                    "Круговая диаграмма: так можно показать доли категорий товаров. "
                    "Сами числа берут из запроса GROUP BY, а не из рисунка."
                ),
            },
        ],
    },
    "integration": {
        "id": "integration",
        "title": "Управление компонентами",
        "menu_emoji": "⚙️",
        "doc_url": "https://refactoring.guru/design-patterns/repository",
        "doc_label": "Паттерн Repository (справочно)",
        "steps": [
            {
                "kind": "text",
                "text": (
                    "<b>Кнопка «Показать товары»</b>\n\n"
                    "Нажатие не ходит в базу напрямую.\n\n"
                    "Экран зовёт сервис, сервис — слой доступа к данным, "
                    "и только тот открывает соединение.\n\n"
                    "<b>Зачем:</b> сменить SQLite на PostgreSQL можно в одном слое."
                ),
            },
            {
                "kind": "text",
                "text": (
                    "<b>Путь одного запроса</b>\n"
                    "1. Пользователь открывает каталог.\n"
                    "2. Сервис просит список товаров.\n"
                    "3. Слой данных открывает соединение.\n"
                    "4. СУБД выполняет SELECT.\n"
                    "5. На экран уходят название и цена, без соединения."
                ),
                "use_timer": True,
            },
            {
                "kind": "text",
                "text": (
                    "<b>Что передавать между слоями</b>\n\n"
                    "Между слоями ходят обычные данные: name и price.\n\n"
                    "Открытое соединение остаётся в слое доступа к данным.\n\n"
                    "<b>Частая ошибка:</b> вернуть в интерфейс объект connection "
                    "и читать из него на форме."
                ),
            },
            {
                "kind": "text",
                "text": (
                    "<b>Магазин целиком</b>\n"
                    "• Подключение — клиент, драйвер, строка к <code>shop.db</code>\n"
                    "• Данные — SELECT и INSERT в <code>products</code>\n"
                    "• Экран — таблица цен и диаграмма категорий\n"
                    "• Слои — кнопка, сервис, доступ к данным, СУБД\n\n"
                    "Итог лекции: каждый шаг делает один компонент."
                ),
            },
            {
                "kind": "photo",
                "photo_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/e/e0/MVC-Process.svg/640px-MVC-Process.svg.png",
                "caption": (
                    "MVC: экран, логика и данные разделены. "
                    "Для магазина это форма каталога, сервис и таблица products."
                ),
            },
        ],
    },
}

LESSON_ORDER = ["db_connect", "data_ops", "visualization", "integration"]


def lesson_menu_label(lesson_id: str) -> str:
    meta = LESSONS[lesson_id]
    return f"{meta['menu_emoji']} {meta['title']}"
