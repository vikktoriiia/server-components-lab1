# Технології розроблення серверних компонентів

> Актуальна реалізація гілки `lab3` описана в розділі
> «Лабораторна робота №3» наприкінці цього документа.
> Матеріали лабораторної роботи №2 збережено для історії розвитку проєкту.

## Загальна інформація

Національний технічний університет України  
«Київський політехнічний інститут імені Ігоря Сікорського»

Дисципліна: Технології розроблення серверних компонентів.

Лабораторна робота №2 — Проєктування базового RESTful API (In-Memory) та використання Bruno collection для його документування/тестування.

Виконала: студентка групи ІО-41 Усенко Вікторія.

## Мета роботи

Спроєктувати та реалізувати RESTful API для системи обліку витрат зі збереженням даних в оперативній пам'яті (In-Memory), налаштувати тестування API за допомогою Bruno OpenCollection та забезпечити збереження колекції запитів у Git-репозиторії.

## Опис роботи

У ході лабораторної роботи я розширила серверний застосунок, створений у лабораторній роботі №1 на Python з використанням Flask.

Реалізувала моделі користувачів, категорій та записів витрат, сховище даних в оперативній пам'яті, RESTful API, валідацію вхідних даних та обробку помилок.

Для документування і тестування API створила колекцію з 14 запитів у Bruno у форматі OpenCollection YAML.

Також оновила Dockerfile, перевірила працездатність застосунку всередині Docker-контейнера та виконала перевірку програмного коду за допомогою Ruff.

## Використані технології

- Python 3.12
- Flask
- In-Memory storage
- RESTful API
- JSON
- Bruno OpenCollection (YAML)
- Docker Desktop
- Docker Compose
- Ruff
- Git та GitHub
- GitHub Actions

## Структура проєкту

- `views.py` — реалізація REST API та Healthcheck API.
- `models.py` — моделі сутностей User, Category та Record.
- `storage.py` — зберігання та обробка даних в оперативній пам'яті.
- `bruno_collection/` — колекція запитів Bruno OpenCollection.
- `bruno_collection/environments/` — налаштування середовищ тестування.
- `requirements.txt` — основні програмні залежності.
- `requirements-dev.txt` — залежності для розробки.
- `Dockerfile` — конфігурація збірки Docker-образу.
- `docker-compose.yaml` — конфігурація запуску контейнера.
- `.dockerignore` — виключення зайвих файлів зі збірки.
- `.gitignore` — виключення службових файлів із Git.
- `pyproject.toml` — налаштування Ruff.
- `.github/workflows/ci.yml` — налаштування GitHub Actions.
- `README.md` — документація проєкту.

## Моделі предметної області

### User

| Поле | Тип | Опис |
|---|---|---|
| id | integer | Унікальний ідентифікатор користувача |
| name | string | Ім'я користувача |

### Category

| Поле | Тип | Опис |
|---|---|---|
| id | integer | Унікальний ідентифікатор категорії |
| name | string | Назва категорії витрат |

### Record

| Поле | Тип | Опис |
|---|---|---|
| id | integer | Унікальний ідентифікатор запису |
| user_id | integer | Ідентифікатор користувача |
| category_id | integer | Ідентифікатор категорії |
| created_at | timestamp | Дата та час створення у форматі ISO 8601 |
| amount | decimal | Сума витрат |

Ідентифікатори сутностей та час створення запису генеруються автоматично.

Для представлення грошових сум використовується тип Decimal.

## Зберігання даних

У лабораторній роботі №2 не використовується база даних.

Усі користувачі, категорії та записи витрат зберігаються в оперативній пам'яті запущеного процесу застосунку.

Після перезапуску застосунку або Docker-контейнера створені дані втрачаються. Така поведінка відповідає вимогам лабораторної роботи.

## REST API

Базовий URL застосунку:

`http://127.0.0.1:8000`

### User API

| Метод | Маршрут | Призначення | Успішний статус |
|---|---|---|---|
| GET | /users | Отримання всіх користувачів | 200 OK |
| GET | /user/{user_id} | Отримання користувача за ID | 200 OK |
| POST | /user | Створення користувача | 201 Created |
| DELETE | /user/{user_id} | Видалення користувача | 204 No Content |

### Category API

| Метод | Маршрут | Призначення | Успішний статус |
|---|---|---|---|
| GET | /category | Отримання всіх категорій | 200 OK |
| POST | /category | Створення категорії | 201 Created |
| DELETE | /category/{category_id} | Видалення категорії | 204 No Content |

### Record API

| Метод | Маршрут | Призначення | Успішний статус |
|---|---|---|---|
| POST | /record | Створення запису витрат | 201 Created |
| GET | /record/{record_id} | Отримання запису за ID | 200 OK |
| DELETE | /record/{record_id} | Видалення запису | 204 No Content |
| GET | /record?user_id=1 | Фільтрація за користувачем | 200 OK |
| GET | /record?category_id=1 | Фільтрація за категорією | 200 OK |
| GET | /record?user_id=1&category_id=1 | Комбінована фільтрація | 200 OK |

## Приклади запитів

### Створення користувача

POST `/user`

Тіло запиту:

```json
{
  "name": "Viktoriia"
}
```

Приклад відповіді (201 Created):

```json
{
  "id": 1,
  "name": "Viktoriia"
}
```

### Створення категорії

POST `/category`

Тіло запиту:

```json
{
  "name": "Food"
}
```

Приклад відповіді (201 Created):

```json
{
  "id": 1,
  "name": "Food"
}
```

### Створення запису витрат

POST `/record`

Тіло запиту:

```json
{
  "user_id": 1,
  "category_id": 1,
  "amount": "250.50"
}
```

Приклад відповіді (201 Created):

```json
{
  "id": 1,
  "user_id": 1,
  "category_id": 1,
  "created_at": "2026-12-14T11:14:06.459707+00:00",
  "amount": "250.50"
}
```

Перед створенням запису необхідно створити користувача та категорію і використати їхні фактичні ідентифікатори.

### Фільтрація записів

GET `/record?user_id=1&category_id=1`

Приклад відповіді (200 OK):

```json
[
  {
    "id": 1,
    "user_id": 1,
    "category_id": 1,
    "created_at": "2026-12-14T11:14:06.459707+00:00",
    "amount": "250.50"
  }
]
```

## Валідація та обробка помилок

Для маршруту GET `/record` необхідно передати щонайменше один query-параметр: `user_id` або `category_id`.

У разі виконання запиту без цих параметрів:

GET `/record`

Сервер повертає HTTP 400 Bad Request:

```json
{
  "error": "invalid_request",
  "message": "At least one query parameter ('user_id' or 'category_id') is required for filtration"
}
```

У разі звернення до неіснуючого ресурсу сервер повертає HTTP 404 Not Found.

Приклад відповіді:

```json
{
  "error": "not_found",
  "message": "Record not found"
}
```

## HTTP status-коди

| Код | Назва | Призначення |
|---|---|---|
| 200 | OK | Успішне отримання даних |
| 201 | Created | Успішне створення ресурсу |
| 204 | No Content | Успішне видалення ресурсу |
| 400 | Bad Request | Некоректні вхідні дані або параметри |
| 404 | Not Found | Ресурс не знайдено |

## Bruno OpenCollection

Для документування та тестування REST API використовується Bruno.

Колекція збережена у форматі OpenCollection YAML у директорії `bruno_collection/` та додана до Git-репозиторію.

Назва колекції: Expense Tracker API.

### Налаштування середовища

1. Встановити та запустити Bruno.
2. Відкрити наявну колекцію з директорії `bruno_collection/`.
3. Вибрати середовище `Local`.
4. Переконатися, що змінна `base_url` має значення `http://127.0.0.1:8000`.
5. Запустити серверний застосунок.
6. Виконати необхідні HTTP-запити.

Використання змінної `{{base_url}}` дозволяє тестувати локальний або віддалений екземпляр застосунку без зміни URL кожного запиту.

### Перелік запитів колекції

| № | Назва запиту | Метод | Очікуваний статус |
|---|---|---|---|
| 1 | Get All Users | GET | 200 |
| 2 | Create User | POST | 201 |
| 3 | Get User by ID | GET | 200 |
| 4 | Delete User | DELETE | 204 |
| 5 | Get All Categories | GET | 200 |
| 6 | Create Category | POST | 201 |
| 7 | Delete Category | DELETE | 204 |
| 8 | Create Record | POST | 201 |
| 9 | Get Record by ID | GET | 200 |
| 10 | Filter Records by User | GET | 200 |
| 11 | Filter Records by Category | GET | 200 |
| 12 | Filter Records by User and Category | GET | 200 |
| 13 | Filter Records Without Parameters | GET | 400 |
| 14 | Delete Record | DELETE | 204 |

Запити протестовано вручну з використанням Bruno.

Оскільки дані зберігаються в оперативній пам'яті, під час повторного тестування необхідно використовувати актуальні ідентифікатори створених сутностей.

Рекомендований порядок тестування: створення користувача, створення категорії, створення запису, отримання та фільтрація записів, перевірка валідації, видалення запису, категорії та користувача.

## Запуск через Docker Compose

Для запуску необхідно встановити та запустити Docker Desktop.

Відкрити термінал у кореневій папці проєкту.

Перевірити конфігурацію:

```bash
docker compose config
```

Зібрати образ та запустити контейнер:

```bash
docker compose up -d --build
```

Перевірити стан контейнера:

```bash
docker compose ps
```

Після успішного запуску контейнер повинен отримати статус `healthy`.

Зовнішній порт — 8000, внутрішній порт контейнера — 8080.

## Перевірка Healthcheck API

Функціональність Healthcheck API з лабораторної роботи №1 збережено.

Перевірка життєздатності застосунку:

```powershell
curl.exe -i http://127.0.0.1:8000/healthz/live
```

Приклад відповіді (200 OK):

```json
{
  "status": "alive",
  "timestamp": "2026-12-14T11:12:08.048740+00:00"
}
```

Перевірка готовності застосунку до обробки запитів:

```powershell
curl.exe -i http://127.0.0.1:8000/healthz/ready
```

Приклад відповіді (200 OK):

```json
{
  "database": "not_connected_yet",
  "status": "ready",
  "timestamp": "2026-12-14T11:12:14.652639+00:00"
}
```

Мітки часу формуються автоматично у форматі ISO 8601 (UTC).

Підключення до бази даних у лабораторній роботі №2 не передбачено.

## Перегляд логів та зупинка контейнера

Перегляд логів:

```bash
docker compose logs app
```

Зупинка контейнера:

```bash
docker compose down
```

## Локальний запуск без Docker

Створення та активація віртуального середовища:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Встановлення залежностей:

```powershell
python -m pip install -r requirements.txt
```

Запуск застосунку:

```powershell
python -m flask --app views run --host 127.0.0.1 --port 8000
```

Локальний сервер та Docker-контейнер не потрібно запускати одночасно, оскільки вони використовують однаковий зовнішній порт.

## Перевірка програмного коду

Встановлення залежностей для розробки:

```powershell
python -m pip install -r requirements-dev.txt
```

Запуск лінтера:

```powershell
ruff check .
```

Результат перевірки:

```text
All checks passed!
```

## GitHub Actions CI

У проєкті збережено CI-пайплайн, налаштований у лабораторній роботі №1.

Він передбачає:

- встановлення Python та програмних залежностей;
- перевірку коду за допомогою Ruff;
- збірку Docker-образу;
- перевірку конфігурації Docker Compose.

## Культура розробки

Розробка лабораторної роботи №2 здійснювалася в окремій Git-гілці `lab2`.

Для кожного основного етапу створювалися окремі осмислені Git-коміти:

- реалізація моделей та In-Memory storage;
- реалізація User API;
- реалізація Category API;
- реалізація Record API та валідації;
- додавання Bruno OpenCollection;
- оновлення Dockerfile.

## Результат роботи

У результаті виконання лабораторної роботи я спроєктувала та реалізувала RESTful API для системи обліку витрат.

Реалізовано всі обов'язкові маршрути для сутностей User, Category та Record, зберігання даних в оперативній пам'яті, фільтрацію записів за query-параметрами, валідацію вхідних даних та обробку HTTP-помилок.

Створено та протестовано колекцію з 14 HTTP-запитів у Bruno у форматі OpenCollection YAML.

Застосунок успішно зібрано та запущено в Docker-контейнері. Перевірено Healthcheck API, створення сутностей, фільтрацію записів та повернення обов'язкової помилки HTTP 400 Bad Request.

Перевірку програмного коду за допомогою Ruff пройдено успішно.

---

# Лабораторна робота №3

## Інтеграція PostgreSQL, ORM, міграцій, валідації та бізнес-логіки

Виконала: студентка групи ІО-41 Усенко Вікторія.

Гілка розробки: `lab3`.

## Мета лабораторної роботи №3

Інтегрувати реляційну базу даних PostgreSQL у серверний
застосунок Expense Tracker API, замінити In-Memory
сховище на ORM, реалізувати версіоновані міграції,
валідацію вхідних даних і проміжних DTO, забезпечити
персистентність даних та реалізувати індивідуальну
бізнес-логіку.

## Індивідуальне завдання

Номер за списком: 21.

Розрахунок варіанта:

```text
Variant = (21 % 3) + 1
Variant = 0 + 1
Variant = 1
```

Обраний варіант №1 — Currency.

Відповідно до індивідуального завдання реалізовано:

- сутність Currency з полями id, code та rate;
- поле default_currency_id у моделі User;
- зв'язок запису витрат із валютою;
- можливість зазначення коду валюти під час створення витрати;
- автоматичне використання валюти користувача за замовчуванням,
  якщо код валюти не передано.

Додатково реалізовано створення та отримання валют,
а також зміну валюти користувача за замовчуванням.

## Використані технології

- Python 3.12
- Flask
- PostgreSQL 16
- SQLAlchemy
- Flask-SQLAlchemy
- psycopg
- Alembic
- Flask-Migrate
- Marshmallow
- Docker та Docker Compose
- Bruno OpenCollection YAML
- Ruff
- Git та GitHub
- GitHub Actions

## Архітектура застосунку

```text
Client / Bruno
      |
      v
Flask REST API
      |
      v
Marshmallow validation
      |
      v
Business logic and DTO validation
      |
      v
SQLAlchemy ORM
      |
      v
PostgreSQL 16
      |
      v
Persistent Docker Volume
```

Для створення Flask-застосунку використовується
патерн Application Factory.

REST API реалізовано за допомогою Flask Blueprint.

## Актуальна структура проєкту

```text
server-components-lab1/
├── .github/
│   └── workflows/
│       └── ci.yml
├── bruno_collection/
│   ├── environments/
│   │   └── Local.yml
│   ├── opencollection.yml
│   └── HTTP requests (*.yml)
├── migrations/
│   ├── versions/
│   │   ├── f604e231a820_initial_database_schema_with_currencies.py
│   │   └── 45c296b6f7c5_seed_default_uah_currency.py
│   ├── alembic.ini
│   ├── env.py
│   ├── README
│   └── script.py.mako
├── app.py
├── config.py
├── extensions.py
├── models.py
├── schemas.py
├── views.py
├── entrypoint.sh
├── Dockerfile
├── docker-compose.yaml
├── requirements.txt
├── requirements-dev.txt
├── pyproject.toml
├── .env.example
├── .dockerignore
├── .gitignore
└── README.md
```

Призначення основних файлів:

| Файл | Призначення |
|---|---|
| app.py | Створення та конфігурація Flask-застосунку |
| config.py | Налаштування підключення до PostgreSQL |
| extensions.py | Ініціалізація SQLAlchemy та Flask-Migrate |
| models.py | ORM-моделі предметної області |
| schemas.py | Валідація JSON, DTO та серіалізація |
| views.py | REST API та бізнес-логіка |
| entrypoint.sh | Автоматичне застосування міграцій і запуск Flask |
| migrations/ | Версіоновані міграції Alembic |
| docker-compose.yaml | Конфігурація сервісів app і db |
| bruno_collection/ | Колекція з 26 HTTP-запитів |

Попереднє In-Memory сховище storage.py видалено.

## PostgreSQL та ORM

У лабораторній роботі №3 використовується PostgreSQL 16.
Взаємодія з базою даних здійснюється через SQLAlchemy ORM.

Реалізовано чотири основні таблиці предметної області.

### Currency

| Поле | Тип | Обмеження |
|---|---|---|
| id | Integer | Primary Key |
| code | String(3) | NOT NULL, UNIQUE |
| rate | Numeric(18,8) | NOT NULL, CHECK rate > 0 |

Код валюти складається з трьох латинських літер.
Курс валюти повинен бути додатним скінченним числом.

### User

| Поле | Тип | Обмеження |
|---|---|---|
| id | Integer | Primary Key |
| name | String(100) | NOT NULL |
| default_currency_id | Integer | Foreign Key, NOT NULL |

Поле default_currency_id посилається на currencies.id.

### Category

| Поле | Тип | Обмеження |
|---|---|---|
| id | Integer | Primary Key |
| name | String(100) | NOT NULL |

### Record

| Поле | Тип | Обмеження |
|---|---|---|
| id | Integer | Primary Key |
| user_id | Integer | Foreign Key, NOT NULL |
| category_id | Integer | Foreign Key, NOT NULL |
| currency_id | Integer | Foreign Key, NOT NULL |
| created_at | DateTime | NOT NULL, timezone-aware |
| amount | Numeric(18,2) | NOT NULL, CHECK amount > 0 |

Ідентифікатори генеруються автоматично.
Час створення витрати зберігається у форматі UTC.

Для грошових сум використовується Decimal та PostgreSQL
Numeric, що забезпечує точне представлення числових значень.

## Зв'язки між таблицями

```text
Currency 1 ───── N User
Currency 1 ───── N Record
User     1 ───── N Record
Category 1 ───── N Record
```

| Foreign Key | Таблиця призначення | ON DELETE |
|---|---|---|
| users.default_currency_id | currencies.id | RESTRICT |
| records.user_id | users.id | CASCADE |
| records.category_id | categories.id | CASCADE |
| records.currency_id | currencies.id | RESTRICT |

Під час видалення користувача або категорії пов'язані
записи витрат автоматично видаляються на рівні PostgreSQL.

Обмеження RESTRICT захищає валюти, на які існують посилання,
від видалення.

## Конфігурація бази даних

Налаштування підключення передаються через змінні середовища.

| Змінна | Значення в Docker за замовчуванням |
|---|---|
| POSTGRES_HOST | db |
| POSTGRES_PORT | 5432 |
| POSTGRES_DB | expense_tracker |
| POSTGRES_USER | expense_user |
| POSTGRES_PASSWORD | expense_password |

Зазначені облікові дані призначені для локального
навчального середовища.

Приклад конфігурації наведено у файлі .env.example.
Файл .env не додається до Git-репозиторію.

PostgreSQL доступний з хост-системи через порт 5433,
а всередині Docker-мережі використовується порт 5432.

## Міграції бази даних

Для керування версіями схеми бази даних використовується
Alembic через Flask-Migrate.

Реалізовано дві послідовні міграції:

| Revision ID | Призначення |
|---|---|
| f604e231a820 | Створення початкової схеми бази даних |
| 45c296b6f7c5 | Додавання початкової валюти UAH |

Під час запуску Docker-контейнера скрипт entrypoint.sh
автоматично виконує:

```bash
python -m flask --app app db upgrade
```

Після успішного застосування міграцій запускається Flask.

У разі помилки міграції запуск застосунку переривається.

Перевірка поточної версії:

```bash
docker compose exec app python -m flask --app app db current
```

Перегляд історії міграцій:

```bash
docker compose exec app python -m flask --app app db history
```

Перевірка відповідності ORM-моделей схемі БД:

```bash
docker compose exec app python -m flask --app app db check
```

Автоматичне застосування обох міграцій перевірено
на окремій порожній базі даних expense_tracker_test.

Без ручного створення таблиць було отримано:

- alembic_version;
- categories;
- currencies;
- records;
- users.

Також автоматично створено валюту UAH з курсом 1.

## Валідація вхідних даних та DTO

Для валідації використовується бібліотека Marshmallow.

### Схеми вхідних даних

| Схема | Призначення |
|---|---|
| UserCreateSchema | Створення користувача |
| CategoryCreateSchema | Створення категорії |
| CurrencyCreateSchema | Створення валюти |
| RecordCreateSchema | Створення витрати |
| RecordFilterSchema | Фільтрація витрат |

### Проміжні DTO

| Схема | Призначення |
|---|---|
| UserDTOSchema | Перевірка даних користувача після визначення валюти |
| RecordDTOSchema | Перевірка запису після визначення currency_id |

Послідовність обробки POST /record:

1. Отримання JSON.
2. Валідація через RecordCreateSchema.
3. Перевірка існування користувача та категорії.
4. Визначення валюти запису.
5. Формування та валідація RecordDTOSchema.
6. Створення ORM-об'єкта Record.
7. Збереження запису в PostgreSQL.
8. Серіалізація відповіді у JSON.

Перевіряються:

- обов'язкові поля;
- типи даних;
- додатні цілі ідентифікатори;
- непорожні назви довжиною до 100 символів;
- додатні скінченні грошові суми;
- додатні скінченні курси валют;
- точність числових полів;
- формат коду валюти;
- відсутність NaN та Infinity;
- коректність JSON-об'єкта.

Некоректні дані повертають HTTP 400 Bad Request
із деталями помилок.

Приклад:

```json
{
  "error": "invalid_request",
  "message": "Validation failed",
  "details": {
    "amount": [
      "Must be a positive finite number."
    ]
  }
}
```

## Бізнес-логіка Currency

Початковою валютою системи обрано UAH з курсом 1.

Якщо під час створення користувача поле
default_currency_id не передано, йому призначається UAH.

Якщо default_currency_id передано, використовується
відповідна наявна валюта.

Під час створення витрати застосовується алгоритм:

```text
Якщо currency_code передано:
    знайти валюту за її кодом
Інакше:
    використати валюту користувача за замовчуванням

Якщо валюту не знайдено:
    повернути HTTP 404

Зберегти currency_id у записі витрат
```

Явно зазначений код валюти має пріоритет над валютою
користувача за замовчуванням.

Зміна валюти користувача впливає лише на нові витрати.
Раніше створені записи зберігають власну валюту.

Сума витрати зберігається в оригінальній валюті.
Автоматична конвертація сум не виконується.

Курси USD, EUR та GBP, використані під час тестування,
є демонстраційними.

## REST API лабораторної роботи №3

Базовий URL:

`http://127.0.0.1:8000`

Збережено всі 11 маршрутів лабораторної роботи №2,
додано чотири маршрути для Currency та збережено два
Healthcheck-маршрути.

### User API

| Метод | Маршрут | Статус |
|---|---|---|
| GET | /users | 200 |
| GET | /user/{user_id} | 200 |
| POST | /user | 201 |
| DELETE | /user/{user_id} | 204 |
| PATCH | /user/{user_id}/currency | 200 |

### Category API

| Метод | Маршрут | Статус |
|---|---|---|
| GET | /category | 200 |
| POST | /category | 201 |
| DELETE | /category/{category_id} | 204 |

### Record API

| Метод | Маршрут | Статус |
|---|---|---|
| POST | /record | 201 |
| GET | /record/{record_id} | 200 |
| DELETE | /record/{record_id} | 204 |
| GET | /record?user_id=1 | 200 |
| GET | /record?category_id=1 | 200 |
| GET | /record?user_id=1&category_id=1 | 200 |

### Currency API

| Метод | Маршрут | Статус |
|---|---|---|
| GET | /currency | 200 |
| POST | /currency | 201 |
| GET | /currency/{currency_id} | 200 |

### Healthcheck API

| Метод | Маршрут | Статус |
|---|---|---|
| GET | /healthz/live | 200 |
| GET | /healthz/ready | 200 або 503 |

## Приклади виконання індивідуального завдання

### Створення валюти

POST /currency

```json
{
  "code": "USD",
  "rate": "42.50"
}
```

Очікуваний статус: 201 Created.

### Створення користувача з валютою за замовчуванням

POST /user

```json
{
  "name": "Anna",
  "default_currency_id": 2
}
```

Очікуваний статус: 201 Created.

### Створення категорії

POST /category

```json
{
  "name": "Food"
}
```

Очікуваний статус: 201 Created.

### Створення витрати з явно зазначеною валютою

POST /record

```json
{
  "user_id": 1,
  "category_id": 1,
  "amount": "150.50",
  "currency_code": "USD"
}
```

Приклад успішної відповіді:

```json
{
  "id": 10,
  "user_id": 1,
  "category_id": 1,
  "currency_id": 2,
  "currency_code": "USD",
  "amount": "150.50",
  "created_at": "2026-12-15T11:21:26.647809+00:00"
}
```

### Створення витрати без зазначення валюти

POST /record

```json
{
  "user_id": 1,
  "category_id": 1,
  "amount": "200.00"
}
```

Якщо валюта користувача за замовчуванням — EUR,
запис автоматично створюється в EUR.

### Зміна валюти користувача

PATCH /user/1/currency

```json
{
  "default_currency_id": 3
}
```

Очікуваний статус: 200 OK.

### Неіснуюча валюта

POST /record

```json
{
  "user_id": 1,
  "category_id": 1,
  "amount": "100.00",
  "currency_code": "ZZZ"
}
```

Очікувана відповідь: HTTP 404 Not Found.

```json
{
  "error": "not_found",
  "message": "Currency not found"
}
```

Ідентифікатори в прикладах відповідають демонстраційним
даним. Під час нового запуску необхідно використовувати
фактичні ідентифікатори створених ресурсів.

## HTTP status-коди

| Код | Призначення |
|---|---|
| 200 OK | Успішне отримання або оновлення ресурсу |
| 201 Created | Успішне створення ресурсу |
| 204 No Content | Успішне видалення |
| 400 Bad Request | Некоректні вхідні дані |
| 404 Not Found | Ресурс не знайдено |
| 503 Service Unavailable | База даних недоступна для readiness |

Збережено обов'язкову помилку лабораторної роботи №2
для GET /record без параметрів фільтрації:

```json
{
  "error": "invalid_request",
  "message": "At least one query parameter ('user_id' or 'category_id') is required for filtration"
}
```

## Запуск застосунку через Docker Compose

Перевірити конфігурацію:

```bash
docker compose config --quiet
```

Зібрати та запустити сервіси:

```bash
docker compose up --build -d --wait
```

Перевірити стан контейнерів:

```bash
docker compose ps
```

Повинні працювати два сервіси:

- app — Flask REST API;
- db — PostgreSQL 16.

Переглянути логи:

```bash
docker compose logs app
```

API доступний за адресою:

`http://127.0.0.1:8000`

## Локальний запуск застосунку

Для локального запуску необхідно мати Python 3.12
та запущений PostgreSQL.

Створити віртуальне середовище:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Встановити залежності:

```powershell
python -m pip install -r requirements.txt
```

Запустити лише базу даних:

```powershell
docker compose up -d db --wait
```

Якщо Docker-сервіс app уже запущено, зупинити його,
щоб звільнити порт 8000:

```powershell
docker compose stop app
```

Для стандартної локальної конфігурації використовується
PostgreSQL на 127.0.0.1:5433.

Застосувати міграції:

```powershell
python -m flask --app app db upgrade
```

Запустити Flask:

```powershell
python -m flask --app app run --host 127.0.0.1 --port 8000
```

Якщо використовуються нестандартні облікові дані,
необхідно передати відповідні змінні середовища.

## Healthcheck API

Liveness перевіряє працездатність Flask-застосунку.

```powershell
curl.exe -i http://127.0.0.1:8000/healthz/live
```

Readiness виконує SQL-запит SELECT 1 до PostgreSQL.

```powershell
curl.exe -i http://127.0.0.1:8000/healthz/ready
```

При доступній базі даних повертається:

```json
{
  "status": "ready",
  "database": "connected",
  "timestamp": "2026-12-15T11:23:05.204701+00:00"
}
```

У разі недоступності PostgreSQL readiness повертає
HTTP 503 Service Unavailable.

## Персистентність даних

Для збереження PostgreSQL використовується іменований
Docker Volume postgres_data.

Дані зберігаються після зупинки та повторного
створення контейнерів.

Перевірку виконано за допомогою команд:

```bash
docker compose down
docker compose up -d --wait
```

Після перезапуску порівняно записи витрат,
їх ідентифікатори, суми, валюти та час створення.

Результат автоматичної перевірки:

```text
PASS: All expense records preserved after restart
```

Для звичайної зупинки застосунку використовується
docker compose down без параметра -v.

Параметр -v видаляє Docker Volume разом із даними
PostgreSQL, тому його не слід використовувати
для звичайного перезапуску.

## Bruno OpenCollection

Колекцію Expense Tracker API розширено до 26 запитів.

Збережено 14 запитів попередньої лабораторної роботи
та додано 12 нових запитів.

| № | Назва запиту | Метод | Очікуваний статус |
|---|---|---|---|
| 15 | Get Currencies | GET | 200 |
| 16 | Create Currency | POST | 201 |
| 17 | Get Currency by ID | GET | 200 |
| 18 | Create User with Default Currency | POST | 201 |
| 19 | Update User Default Currency | PATCH | 200 |
| 20 | Create Record with Explicit Currency | POST | 201 |
| 21 | Create Record with Default Currency | POST | 201 |
| 22 | Create Record with Unknown Currency | POST | 404 |
| 23 | Create Currency with Invalid Rate | POST | 400 |
| 24 | Create Record with Invalid Amount | POST | 400 |
| 25 | Healthcheck Liveness | GET | 200 |
| 26 | Healthcheck Readiness | GET | 200 |

Усі 12 нових запитів успішно протестовано вручну
в застосунку Bruno.

Для тестування необхідно:

1. Запустити Docker Compose.
2. Відкрити директорію bruno_collection у Bruno.
3. Вибрати середовище Local.
4. Перевірити значення base_url.
5. Створити необхідні валюти, користувачів та категорії.
6. Використовувати актуальні ID у запитах.
7. Виконувати позитивні та негативні сценарії окремо.

Колекція містить DELETE-запити, тому не рекомендується
запускати її повністю на базі з важливими даними.

Повторне створення валюти з наявним кодом повертає
HTTP 400 через вимогу унікальності коду.

## Результати тестування

| Перевірка | Результат |
|---|---|
| Підключення PostgreSQL | Успішно |
| Створення ORM-моделей | Успішно |
| Автоматичне застосування міграцій | Успішно |
| Міграції на порожній БД | Успішно |
| Валідація JSON | Успішно |
| Валідація проміжних DTO | Успішно |
| Створення валют | Успішно |
| Явно зазначена валюта витрати | Успішно |
| Валюта користувача за замовчуванням | Успішно |
| Зміна валюти користувача | Успішно |
| Збереження валют попередніх витрат | Успішно |
| Фільтрація витрат | Успішно |
| Обробка HTTP 400 та 404 | Успішно |
| Каскадне видалення користувача | Успішно |
| Каскадне видалення категорії | Успішно |
| Персистентність після перезапуску | Успішно |
| Healthcheck API при доступній БД | Успішно |
| Bruno — 12 нових запитів | Успішно |
| Ruff | Успішно |

## Перевірка якості коду

```powershell
python -m pip install -r requirements-dev.txt
ruff check .
```

Результат:

```text
All checks passed!
```

## Результат лабораторної роботи №3

У результаті виконання лабораторної роботи інтегровано
PostgreSQL 16, SQLAlchemy ORM, версіоновані міграції
Alembic та валідацію Marshmallow.

In-Memory сховище замінено на реляційну базу даних
із зовнішніми ключами та каскадним видаленням.

Реалізовано індивідуальний варіант №1 Currency,
автоматичне визначення валюти витрат, збереження
даних після перезапуску контейнерів та автоматичне
застосування міграцій під час запуску застосунку.

Колекцію Bruno OpenCollection розширено до 26 запитів.

Працездатність основних функцій підтверджено
практичним тестуванням REST API, PostgreSQL,
Docker Compose та Bruno.

---

# Лабораторна робота №4

## Аутентифікація, авторизація, RBAC та автоматизоване тестування

**Виконала:** Усенко Вікторія

**Група:** ІО-41

**Гілка репозиторію:** lab4

## Мета лабораторної роботи

- Реалізувати безпечне зберігання паролів.
- Реалізувати Stateless JWT-аутентифікацію.
- Забезпечити рольову модель контролю доступу RBAC.
- Обмежити доступ користувачів до чужих ресурсів.
- Реалізувати глобальні та персональні категорії.
- Створити модульні та інтеграційні тести.
- Налаштувати автоматизоване тестування в GitHub Actions.

## Використані технології

| Технологія | Призначення |
|---|---|
| Python 3.12 | Мова програмування |
| Flask | REST API |
| Flask-JWT-Extended | JWT-аутентифікація |
| PyJWT | Генерування та перевірка JWT |
| Argon2-cffi | Хешування паролів |
| PostgreSQL 16 | Реляційна база даних |
| SQLAlchemy | ORM |
| Alembic | Міграції бази даних |
| Marshmallow | Валідація та серіалізація |
| Pytest | Автоматизоване тестування |
| Freezegun | Фіксація часу в тестах |
| pytest-cov | Вимірювання покриття коду |
| Ruff | Статичний аналіз коду |
| Docker Compose | Контейнеризація |
| GitHub Actions | Continuous Integration |
| Bruno | Практичне тестування REST API |

## Архітектура застосунку

```text
HTTP Client
    |
    v
Flask REST API
    |
    v
JWT Authentication
    |
    v
RBAC and Ownership Validation
    |
    v
Marshmallow Validation
    |
    v
SQLAlchemy ORM
    |
    v
PostgreSQL
```

## Структура проєкту

```text
server-components-lab1/
├── .github/
│   └── workflows/
│       └── ci.yml
├── bruno_collection/
├── migrations/
│   └── versions/
├── tests/
│   ├── conftest.py
│   ├── test_auth.py
│   ├── test_auth_api.py
│   ├── test_currency.py
│   ├── test_health.py
│   ├── test_jwt.py
│   ├── test_rbac.py
│   ├── test_records.py
│   └── test_schemas.py
├── app.py
├── auth.py
├── config.py
├── extensions.py
├── models.py
├── schemas.py
├── views.py
├── Dockerfile
├── docker-compose.yaml
├── entrypoint.sh
├── requirements.txt
├── requirements-dev.txt
├── pyproject.toml
├── .env.example
├── .gitignore
└── README.md
```

## Хешування паролів

Для зберігання паролів використовується Argon2id.

Паролі не зберігаються у відкритому вигляді
та не повертаються у відповідях REST API.

| Параметр | Значення |
|---|---|
| Алгоритм | Argon2id |
| Time cost | 3 |
| Memory cost | 65536 KiB |
| Parallelism | 4 |
| Hash length | 32 bytes |
| Salt length | 16 bytes |

Модуль auth.py реалізує:

- hash_password — створення хешу пароля;
- verify_password — перевірку пароля;
- password_needs_rehash — перевірку необхідності оновлення хешу;
- roles_required — перевірку дозволених ролей;
- configure_jwt — конфігурацію JWT та обробників помилок.

Для кожного нового хешу використовується випадкова сіль.

## JWT-аутентифікація

Застосунок використовує Stateless JWT-аутентифікацію
без серверного сховища сесій.

| Параметр | Значення |
|---|---|
| Тип токена | Access Token |
| Алгоритм підпису | HS256 |
| Термін дії | 60 хвилин |
| JWT identity | ID користувача |
| Додатковий claim | roles |
| Передача токена | Authorization: Bearer |
| Секретний ключ | JWT_SECRET_KEY |

Після успішного входу сервер повертає access token.

Для захищених запитів необхідно передавати заголовок:

```http
Authorization: Bearer <access_token>
```

Секретний ключ завантажується зі змінної середовища.
Файл .env виключено з Git.

Актуальна роль та існування облікового запису
перевіряються в PostgreSQL при захищених запитах.

Після зниження ролі попередні привілеї
не зберігаються навіть за наявності старого токена.

## Рольова модель RBAC

Реалізовано три ролі:

| Роль | Права |
|---|---|
| user | Робота з власними даними |
| auditor | Читання даних усіх користувачів |
| admin | Адміністративні операції |

Публічна реєстрація завжди створює користувача
з роллю user.

Призначення ролей auditor та admin
виконується адміністратором.

Перший адміністратор створюється через Flask CLI.

## Матриця контролю доступу

| Операція | User | Auditor | Admin |
|---|---|---|---|
| GET /users | 403 | 200 | 200 |
| GET власного профілю | 200 | 200 | 200 |
| GET чужого профілю | 404 | 200 | 200 |
| DELETE /user/id | 403 | 403 | 204 |
| PATCH /user/id/role | 403 | 403 | 200 |
| POST власної витрати | 201 | 403 | 201 |
| POST чужої витрати | 404 | 403 | 201 |
| GET власної витрати | 200 | 200 | 200 |
| GET чужої витрати | 404 | 200 | 200 |
| DELETE власної витрати | 204 | 403 | 204 |
| DELETE чужої витрати | 404 | 403 | 204 |
| Фільтрація власних витрат | 200 | 200 | 200 |
| Фільтрація чужих витрат | 404 | 200 | 200 |
| POST персональної категорії | 201 | 403 | 201 |
| POST глобальної категорії | 403 | 403 | 201 |
| DELETE глобальної категорії | 403 | 403 | 204 |
| GET /currency | 200 | 200 | 200 |
| POST /currency | 403 | 403 | 201 |

Коди наведено для коректних запитів
та наявних ресурсів із чинним JWT.

Адміністратор не може видалити власний акаунт
або самостійно позбавити себе ролі admin.

Персональна категорія може використовуватися
для витрат її власника.

## Оновлення ORM-моделей

### User

До таблиці users додано:

| Поле | Тип | Призначення |
|---|---|---|
| username | String(100) | Унікальний логін |
| password_hash | String(255) | Хеш пароля |
| role | String(20) | Роль користувача |

Для role створено CHECK-обмеження,
яке дозволяє лише user, auditor та admin.

### Category

До таблиці categories додано:

| Поле | Тип | Призначення |
|---|---|---|
| owner_id | Integer, Foreign Key | Власник категорії |

Якщо owner_id дорівнює NULL, категорія глобальна.

Якщо owner_id містить ID користувача,
категорія персональна.

## Міграції PostgreSQL

Створено нову міграцію Alembic:

4487ac3ad427_add_user_authentication_roles_and_.py

Міграція забезпечує:

- додавання логінів;
- додавання хешів паролів;
- додавання ролей;
- унікальність логінів;
- CHECK-обмеження ролей;
- додавання власників категорій;
- збереження попередніх записів.

Старі користувачі отримують технічні логіни
legacy_ID та роль user.

Старі акаунти без хешів паролів
не можуть пройти аутентифікацію.

Попередні категорії стають глобальними.

## REST API лабораторної роботи №4

### Публічні маршрути

| Метод | Маршрут |
|---|---|
| POST | /register |
| POST | /login |
| GET | /healthz/live |
| GET | /healthz/ready |

### Захищені маршрути

| Метод | Маршрут |
|---|---|
| GET | /users |
| POST | /user |
| GET | /user/id |
| DELETE | /user/id |
| PATCH | /user/id/role |
| PATCH | /user/id/currency |
| GET | /category |
| POST | /category |
| POST | /category/global |
| DELETE | /category/id |
| POST | /record |
| GET | /record/id |
| DELETE | /record/id |
| GET | /record |
| GET | /currency |
| POST | /currency |
| GET | /currency/id |

Загалом реалізовано 21 API-маршрут.

## Приклад реєстрації

POST /register

```json
{
  "name": "Test User",
  "username": "test_user",
  "password": "ExamplePassword123!"
}
```

Сервер повертає HTTP 201 та дані користувача
без пароля і його хешу.

## Приклад входу

POST /login

```json
{
  "username": "test_user",
  "password": "ExamplePassword123!"
}
```

У відповідь сервер повертає JWT Access Token
та інформацію про користувача.

Наведений пароль є лише демонстраційним прикладом.

## HTTP status-коди

| Код | Призначення |
|---|---|
| 200 | Успішний запит |
| 201 | Ресурс створено |
| 204 | Ресурс видалено |
| 400 | Помилка валідації |
| 401 | Відсутній або недійсний JWT, невдалий вхід |
| 403 | Недостатньо прав доступу |
| 404 | Ресурс відсутній або недоступний користувачу |
| 409 | Логін уже існує |
| 503 | База даних недоступна |

## Запуск через Docker Compose

Створити локальний файл .env:

```powershell
Copy-Item .env.example .env
```

Згенерувати секретний ключ:

```powershell
$jwtSecret = python -c "import secrets; print(secrets.token_hex(32))"
```

Записати згенероване значення JWT_SECRET_KEY
у локальний файл .env.

Не публікувати секретний ключ у репозиторії.

Запустити застосунок:

```powershell
docker compose up -d --build --wait --wait-timeout 120
```

Перевірити контейнери:

```powershell
docker compose ps
```

API доступний за адресою:

http://127.0.0.1:8000

## Створення адміністратора

```powershell
docker compose exec app python -m flask --app app create-admin
```

CLI запитує ім'я, логін та пароль.

Пароль вводиться приховано та зберігається
у вигляді Argon2id-хешу.

## Автоматизоване тестування

Для тестування використовується окрема база
expense_tracker_test.

Основна база expense_tracker не очищується
під час виконання тестів.

### Підготовка тестового середовища

```powershell
python -m pip install -r requirements-dev.txt
```

Створення тестової бази виконується один раз:

```powershell
docker compose exec db psql -U expense_user -d postgres -c "CREATE DATABASE expense_tracker_test OWNER expense_user;"
```

Для стандартної локальної конфігурації:

```powershell
$env:TEST_DATABASE_URL = "postgresql+psycopg://expense_user:expense_password@127.0.0.1:5433/expense_tracker_test"
```

### Запуск тестів

```powershell
python -m pytest tests -v
```

### Вимірювання покриття коду

```powershell
python -m pytest tests -v --cov=app --cov=auth --cov=models --cov=schemas --cov=views --cov-report=term-missing
```

## Результати локального тестування

| Група тестів | Кількість |
|---|---:|
| Хешування паролів | 8 |
| Authentication API | 11 |
| Currency API | 10 |
| Healthcheck | 4 |
| JWT | 14 |
| RBAC | 29 |
| Record API | 24 |
| Валідація | 24 |
| **Усього** | **124** |

| Показник | Результат |
|---|---|
| Успішні тести | 124 |
| Провалені тести | 0 |
| Успішність | 100% |
| Час виконання | 17.47 с |
| Загальне покриття | 87% |
| Ruff | All checks passed |
| Конфлікти залежностей | Відсутні |

## Покриття програмного коду

| Файл | Покриття |
|---|---:|
| app.py | 56% |
| auth.py | 94% |
| models.py | 100% |
| schemas.py | 93% |
| views.py | 87% |
| **Загалом** | **87%** |

Попередження Pytest пов'язані із застарілими
функціями сторонніх бібліотек.

Усі автоматизовані тести пройдено успішно.

## Детерміноване тестування часу

Для перевірки Healthcheck використовується Freezegun.

```python
@pytest.mark.freeze_time("2026-10-05 12:00:00")
```

Це дозволяє перевіряти timestamp незалежно
від фактичного часу запуску тестів.

## Bruno OpenCollection

Колекцію розширено до 42 API-запитів.

Додано 16 нових сценаріїв:

- Register User
- Login User
- Login Admin
- Login Auditor
- Get Users Without Token
- Get Users as Regular User
- Get Users as Auditor
- Create Global Category as Admin
- Create Global Category as User
- Update User Role
- Get Own Profile
- Get Foreign Profile as User
- Get Foreign Record as Auditor
- Create Record as Auditor
- Create Own Record
- Get Own Records

Для виконання запитів необхідно отримати JWT
відповідної ролі та встановити його у локальному
середовищі Bruno.

Використовуються змінні:

- access_token;
- admin_token;
- auditor_token.

Реальні паролі та JWT-токени не публікуються в Git.

Необхідно використовувати актуальні ID ресурсів.

Колекцію не слід запускати повністю
на базі з важливими даними через DELETE-запити.

## GitHub Actions CI

Workflow запускається при push та pull request
для відповідних гілок, включаючи lab4.

Конфігурація CI містить:

1. Встановлення Python 3.12.
2. Генерування тимчасового JWT-секрету.
3. Встановлення залежностей.
4. Перевірку Ruff.
5. Збірку Docker-образу.
6. Запуск Flask і PostgreSQL.
7. Перевірку Healthcheck.
8. Перевірку міграцій.
9. Створення тестової бази.
10. Запуск Pytest.
11. Вимірювання покриття коду.
12. Публікацію coverage.xml як CI-артефакту.
13. HTTP smoke tests для JWT та RBAC.
14. Очищення тимчасового середовища CI.

Мінімальний поріг покриття встановлено на рівні 80%.

## Відповідність критеріям лабораторної роботи

| Критерій | Максимальний бал |
|---|---:|
| Безпечне хешування паролів | 20 |
| JWT-аутентифікація та HTTP 401 | 20 |
| RBAC та HTTP 403 | 25 |
| Модульні та End-to-End тести | 20 |
| CI/CD із PostgreSQL | 15 |
| **Усього** | **100** |

## Результат лабораторної роботи №4

У результаті виконання лабораторної роботи
реалізовано JWT-аутентифікацію, хешування паролів
Argon2id та рольову модель RBAC.

Забезпечено ізоляцію ресурсів користувачів,
глобальні та персональні категорії,
адміністративне керування ролями
та доступ аудитора лише для читання.

Розширено ORM-моделі та створено міграцію
PostgreSQL зі збереженням попередніх даних.

Працездатність основного функціоналу підтверджено
практичними HTTP-перевірками
та 124 автоматизованими тестами.

Загальне покриття програмного коду становить 87%.

Колекцію Bruno розширено до 42 запитів.
Налаштовано GitHub Actions для автоматизованої
перевірки застосунку з PostgreSQL.
