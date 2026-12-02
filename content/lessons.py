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
                    "<b>Раздел 1. Компоненты подключения к БД</b>\n\n"
                    "Приложение редко хранит все данные само: чаще оно обращается к "
                    "<b>серверу СУБД</b> (PostgreSQL, MySQL, SQL Server и др.). "
                    "Между ними работает <b>клиент</b> — ваш код или промежуточная библиотека."
                ),
            },
            {
                "kind": "text",
                "text": (
                    "<b>Клиент и сервер</b>\n"
                    "• <b>Сервер БД</b> принимает запросы, выполняет SQL, управляет транзакциями.\n"
                    "• <b>Клиент</b> формирует запросы и передаёт их по сети (или локально).\n"
                    "• Соединение нужно открывать осознанно и закрывать, чтобы не исчерпать пул."
                ),
                "use_timer": True,
            },
            {
                "kind": "text",
                "text": (
                    "<b>Драйверы подключения</b>\n"
                    "Драйвер реализует протокол общения с конкретной СУБД.\n\n"
                    "• В Python: <code>psycopg</code>, <code>asyncpg</code>, <code>sqlite3</code>.\n"
                    "• В Java: драйверы через <b>JDBC</b> (<code>Class.forName(...)</code>, "
                    "<code>DriverManager.getConnection(...)</code>).\n"
                    "• В Windows/.NET и ODBC — через менеджер ODBC или нативные провайдеры."
                ),
            },
            {
                "kind": "text",
                "text": (
                    "<b>ODBC</b> (Open Database Connectivity) — стандартный <i>универсальный</i> "
                    "API уровня C для доступа к БД. Часто используется как общий слой "
                    "для разных СУБД через ODBC-драйвер.\n\n"
                    "<b>JDBC</b> — аналогичная идея в экосистеме <b>Java</b>: интерфейсы "
                    "в пакете <code>java.sql</code>, реализация — в JAR драйвера.\n\n"
                    "⚠️ ODBC и JDBC — <b>разные стеки</b>; не смешивайте их с компонентами ADO.NET."
                ),
            },
            {
                "kind": "text",
                "text": (
                    "<b>Строка подключения</b> — набор параметров в одной строке или URL.\n"
                    "Примеры:\n"
                    "• PostgreSQL: <code>postgresql://user:pass@host:5432/dbname</code>\n"
                    "• SQL Server: <code>Server=.;Database=Shop;Trusted_Connection=True;</code>\n"
                    "• SQLite: <code>sqlite:///./app.db</code>\n\n"
                    "Секреты храните в переменных окружения, а не в коде."
                ),
            },
            {
                "kind": "text",
                "text": (
                    "<b>Практика (Python + SQLite)</b>\n<pre>"
                    "import sqlite3\n"
                    "conn = sqlite3.connect('app.db')\n"
                    "try:\n"
                    "    cur = conn.cursor()\n"
                    "    cur.execute('SELECT 1')\n"
                    "finally:\n"
                    "    conn.close()"
                    "</pre>"
                    "Для продакшена предпочтительны контекстные менеджеры и пулы соединений."
                ),
            },
            {
                "kind": "photo",
                "photo_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/f/f2/Client-server-model.svg/640px-Client-server-model.svg.png",
                "caption": (
                    "Модель «клиент — сервер»: приложение (клиент) обращается к серверу, "
                    "где выполняется СУБД. Драйвер передаёт запросы по сети или локально."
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
                    "<b>Раздел 2. Работа с данными</b>\n\n"
                    "После подключения приложение выполняет <b>SQL-запросы</b>: "
                    "чтение (SELECT), изменение (INSERT/UPDATE/DELETE) и управление транзакциями."
                ),
            },
            {
                "kind": "text",
                "text": (
                    "<b>Получение данных</b>\n"
                    "• Параметризованные запросы защищают от SQL-инъекций.\n"
                    "• Курсор/reader возвращает строки по одной или пачками.\n"
                    "• В async-коде (aiogram, FastAPI) используйте async-драйверы."
                ),
                "use_timer": True,
            },
            {
                "kind": "text",
                "text": (
                    "<b>CRUD</b>\n"
                    "• <b>C</b>reate — INSERT\n"
                    "• <b>R</b>ead — SELECT\n"
                    "• <b>U</b>pdate — UPDATE\n"
                    "• <b>D</b>elete — DELETE\n\n"
                    "Группируйте изменения в <b>транзакции</b>: "
                    "<code>BEGIN → ... → COMMIT</code> или откат <code>ROLLBACK</code> при ошибке."
                ),
            },
            {
                "kind": "text",
                "text": (
                    "<b>Управление соединениями</b>\n"
                    "• Не держите соединение открытым дольше, чем нужно.\n"
                    "• Пулы (SQLAlchemy, HikariCP для JDBC) переиспользуют физические conn.\n"
                    "• При высокой нагрузке следите за лимитом одновременных подключений."
                ),
            },
            {
                "kind": "text",
                "text": (
                    "<b>Практика</b>\n<pre>"
                    "cur.execute(\n"
                    "    'INSERT INTO users (name) VALUES (?)',\n"
                    "    (name,),\n"
                    ")\n"
                    "conn.commit()"
                    "</pre>"
                    "В JDBC те же идеи: <code>PreparedStatement</code> + <code>executeQuery()</code>."
                ),
            },
            {
                "kind": "photo",
                "photo_url": "https://upload.wikimedia.org/wikipedia/commons/2/29/Process_of_SQL_optimization.png",
                "caption": "Обработка запроса на стороне СУБД (упрощённая схема).",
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
                    "<b>Раздел 3. Визуализация и представление данных</b>\n\n"
                    "Данные из БД часто показывают в таблицах и на графиках. "
                    "В <b>.NET / WinForms / WPF</b> для этого есть семейство ADO.NET UI-компонентов."
                ),
            },
            {
                "kind": "text",
                "text": (
                    "<b>Ключевые компоненты ADO.NET</b>\n"
                    "• <b>DataReader</b> — быстрое последовательное чтение результата.\n"
                    "• <b>DataAdapter</b> — «мост» между БД и объектами в памяти.\n"
                    "• <b>DataSet / DataTable</b> — табличное представление в памяти (без постоянной связи).\n"
                    "• <b>DataGrid</b> (привязка к DataGridView) — отображение строк в UI.\n\n"
                    "В вебе аналоги: HTML-таблицы, React-таблицы, Chart.js / matplotlib."
                ),
                "use_timer": True,
            },
            {
                "kind": "text",
                "text": (
                    "<b>Таблицы и графики</b>\n"
                    "• Табличные компоненты привязываются к источнику данных (binding).\n"
                    "• Диаграммы строятся из агрегированных SELECT (GROUP BY) или из DataFrame.\n"
                    "• Разделяйте слой данных и слой отображения (MVC/MVVM)."
                ),
            },
            {
                "kind": "text",
                "text": (
                    "<b>Практика (идея)</b>\n"
                    "1. Выполнить SELECT.\n"
                    "2. Заполнить DataTable через DataAdapter.\n"
                    "3. Установить <code>DataGridView.DataSource = dataTable</code>.\n"
                    "4. Для графика — экспортировать столбцы X/Y в компонент диаграммы."
                ),
            },
            {
                "kind": "photo",
                "photo_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/b/bd/Pie_chart.jpg/640px-Pie_chart.jpg",
                "caption": "Пример визуализации: круговая диаграмма по агрегированным данным.",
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
                    "<b>Раздел 4. Управление и взаимодействие компонентов</b>\n\n"
                    "Современное приложение разделяет UI, бизнес-логику и доступ к данным "
                    "(слой DAO/Repository)."
                ),
            },
            {
                "kind": "text",
                "text": (
                    "<b>Последовательность обработки запроса</b>\n"
                    "1. Пользовательское действие в UI.\n"
                    "2. Сервисный слой формирует команду/запрос.\n"
                    "3. Компонент доступа к данным открывает соединение.\n"
                    "4. СУБД выполняет SQL, возвращает результат.\n"
                    "5. Данные маппятся в модели и отображаются или сериализуются (JSON/API)."
                ),
                "use_timer": True,
            },
            {
                "kind": "text",
                "text": (
                    "<b>Передача между компонентами</b>\n"
                    "• DTO/модели не должны «тащить» открытое соединение.\n"
                    "• Ошибки БД переводите в понятные сообщения для UI.\n"
                    "• Логируйте медленные запросы на уровне доступа к данным."
                ),
            },
            {
                "kind": "text",
                "text": (
                    "<b>Принципы интерфейса</b>\n"
                    "• Понятная навигация (главное меню, назад, повтор).\n"
                    "• Неблокирующие операции (async, индикатор загрузки).\n"
                    "• Единые точки входа к разделам — как в этом боте 🙂"
                ),
            },
            {
                "kind": "photo",
                "photo_url": "https://upload.wikimedia.org/wikipedia/commons/thumb/e/e0/MVC-Process.svg/640px-MVC-Process.svg.png",
                "caption": "MVC: разделение интерфейса, логики и данных.",
            },
        ],
    },
}

LESSON_ORDER = ["db_connect", "data_ops", "visualization", "integration"]


def lesson_menu_label(lesson_id: str) -> str:
    meta = LESSONS[lesson_id]
    return f"{meta['menu_emoji']} {meta['title']}"