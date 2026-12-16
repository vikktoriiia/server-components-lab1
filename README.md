# Технології розроблення серверних компонентів

> Актуальна реалізація гілки `lab6` описана в розділі
> [«Лабораторна робота №6»](#лабораторна-робота-6)
> наприкінці цього документа.
> Матеріали лабораторних робіт №2–5 збережено для
> історії розвитку проєкту.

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

---

# Лабораторна робота №5

## Мікросервісна архітектура, gRPC, Interceptors та JSON-RPC

Виконала: студентка групи ІО-41 Усенко Вікторія.

Гілка розробки: `lab5`.

## Мета роботи

Виконати декомпозицію монолітного серверного застосунку
Expense Tracker API на незалежні мікросервіси,
забезпечити ізоляцію баз даних, реалізувати синхронну
міжсервісну взаємодію через gRPC із використанням
Protocol Buffers, передавання JWT через Metadata,
рольовий контроль доступу через Interceptors
та підтримку JSON-RPC 2.0 Single і Batch Requests.

## Використані технології

- Python 3.12
- Flask
- PostgreSQL 16
- SQLAlchemy ORM
- Flask-SQLAlchemy
- Flask-Migrate та Alembic
- Marshmallow
- psycopg
- Argon2id
- JWT
- RBAC
- gRPC
- Protocol Buffers
- HTTP/2
- REST API
- JSON-RPC 2.0
- Docker та Docker Compose
- Bruno OpenCollection YAML
- Pytest
- Ruff
- Git та GitHub
- GitHub Actions

## Мікросервісна декомпозиція

Монолітний застосунок лабораторної роботи №4
розділено на два незалежні мікросервіси.

### User Service

Відповідає за:

- реєстрацію користувачів;
- авторизацію та видачу JWT;
- безпечне хешування паролів;
- зберігання профілів користувачів;
- керування ролями;
- керування валютою користувача за замовчуванням;
- перевірку JWT через gRPC;
- надання інформації про користувачів через gRPC.

### Expense Service

Відповідає за:

- керування категоріями витрат;
- керування валютами;
- керування рахунками;
- створення та видалення записів витрат;
- отримання та фільтрацію витрат;
- перевірку користувачів через User Service;
- реалізацію JSON-RPC 2.0;
- обробку одиночних і пакетних RPC-запитів.

## Архітектура системи

```mermaid
flowchart TD
    Client["Client / Bruno"]

    User["User Service"]
    Expense["Expense Service"]

    UserDB[("User PostgreSQL")]
    ExpenseDB[("Expense PostgreSQL")]

    Client -->|REST :8001| User
    Client -->|REST / JSON-RPC :8000| Expense
    Client -->|gRPC :50051| User

    Expense -->|gRPC HTTP/2 + JWT Metadata| User
    User -->|Internal HTTP Currency API| Expense

    User --> UserDB
    Expense --> ExpenseDB
```

Кожен мікросервіс має власну базу даних,
власні ORM-моделі, міграції, Dockerfile
та програмні залежності.

Прямий доступ одного мікросервісу до бази даних
іншого мікросервісу не використовується.

## Актуальна структура проєкту

```text
server-components-lab1/
├── .github/
│   └── workflows/
│       └── ci.yml
├── user_service/
│   ├── migrations/
│   ├── app.py
│   ├── auth.py
│   ├── config.py
│   ├── expense_client.py
│   ├── extensions.py
│   ├── grpc_auth.py
│   ├── grpc_server.py
│   ├── interceptors.py
│   ├── models.py
│   ├── schemas.py
│   ├── views.py
│   ├── Dockerfile
│   ├── entrypoint.sh
│   └── requirements.txt
├── expense_service/
│   ├── migrations/
│   ├── app.py
│   ├── auth.py
│   ├── config.py
│   ├── extensions.py
│   ├── grpc_client.py
│   ├── interceptors.py
│   ├── json_rpc.py
│   ├── models.py
│   ├── schemas.py
│   ├── services.py
│   ├── views.py
│   ├── Dockerfile
│   ├── entrypoint.sh
│   └── requirements.txt
├── proto/
│   ├── __init__.py
│   ├── auth.proto
│   ├── auth_pb2.py
│   └── auth_pb2_grpc.py
├── bruno_collection/
│   ├── environments/
│   ├── proto/
│   ├── opencollection.yml
│   └── Requests (*.yml)
├── integration_tests/
│   ├── conftest.py
│   ├── test_accounts.py
│   ├── test_auth.py
│   ├── test_grpc.py
│   ├── test_health.py
│   ├── test_json_rpc.py
│   ├── test_rbac.py
│   └── test_records.py
├── docker-compose.yaml
├── requirements.txt
├── requirements-dev.txt
├── pyproject.toml
├── .env.example
├── .dockerignore
├── .gitignore
├── .gitattributes
└── README.md
```

Застарілий монолітний код видалено з гілки `lab5`.
Попередня реалізація доступна в гілці `lab4`
та історії Git.

## Ізоляція баз даних

Використовується підхід Database per Service.

| Характеристика | User Service | Expense Service |
|---|---|---|
| PostgreSQL | 16 | 16 |
| Docker-сервіс БД | user-db | expense-db |
| Назва БД | user_service_db | expense_service_db |
| Користувач БД | user_service_user | expense_service_user |
| Зовнішній порт БД | 5434 | 5433 |
| Внутрішній порт БД | 5432 | 5432 |
| Docker Volume | user_postgres_data | expense_postgres_data |

### User Database

Містить таблицю `users`.

| Поле | Призначення |
|---|---|
| id | Ідентифікатор користувача |
| name | Ім'я користувача |
| username | Унікальне ім'я для авторизації |
| password_hash | Хеш пароля |
| role | Роль user, auditor або admin |
| default_currency_id | Ідентифікатор валюти за замовчуванням |

### Expense Database

Містить таблиці:

| Таблиця | Призначення |
|---|---|
| categories | Персональні та глобальні категорії |
| currencies | Валюти та їхні курси |
| accounts | Рахунки користувачів |
| records | Записи витрат |

Між базами даних відсутні Foreign Key constraints.

Поля `user_id`, `owner_id` та `default_currency_id`,
які посилаються на ресурси іншого мікросервісу,
зберігаються як логічні ідентифікатори.

Існування пов'язаних ресурсів перевіряється
через міжсервісні API.

## Docker Compose

У системі працюють чотири контейнери.

| Сервіс | Призначення | Зовнішній порт |
|---|---|---|
| user-service | REST API та gRPC User Service | 8001, 50051 |
| expense-service | REST API та JSON-RPC Expense Service | 8000 |
| user-db | PostgreSQL для користувачів | 5434 |
| expense-db | PostgreSQL для витрат | 5433 |

Використовуються три окремі Docker-мережі:

- `user-db-network`;
- `expense-db-network`;
- `services-network`.

Мережі баз даних відокремлені одна від одної.

Для міжсервісної взаємодії використовується
спільна мережа `services-network`.

## Міграції PostgreSQL

Для кожного мікросервісу створено окрему
історію міграцій Alembic.

| Мікросервіс | Revision ID | Призначення |
|---|---|---|
| User Service | 6d9b55358f5c | Початкова схема користувачів |
| Expense Service | dc2928ca1818 | Початкова схема витрат |
| Expense Service | a5b000000001 | Додавання початкової валюти UAH |

Міграції автоматично застосовуються
під час запуску контейнерів.

Перевірка User Service:

```bash
docker compose exec user-service python -m flask --app app db current
```

```bash
docker compose exec user-service python -m flask --app app db check
```

Перевірка Expense Service:

```bash
docker compose exec expense-service python -m flask --app app db current
```

```bash
docker compose exec expense-service python -m flask --app app db check
```

Обидві бази даних мають актуальні версії міграцій.
Незастосованих змін ORM-схем не виявлено.

## gRPC та Protocol Buffers

Контракт міжсервісної взаємодії збережено у файлі
`proto/auth.proto`.

Реалізовано сервіс `auth.AuthService`.

| RPC-метод | Призначення |
|---|---|
| ValidateToken | Перевірка JWT та отримання ідентифікатора і ролей |
| GetUser | Перевірка існування користувача та отримання його даних |

Обидва методи використовують синхронні Unary RPC.

Для генерації Python-коду з Protobuf-контракту:

```bash
python -m grpc_tools.protoc -I. --python_out=. --grpc_python_out=. proto/auth.proto
```

Згенеровані файли:

- `auth_pb2.py` — класи Protobuf-повідомлень;
- `auth_pb2_grpc.py` — gRPC Stub та серверні класи.

Expense Service використовує синхронний
gRPC-клієнт із таймаутом 5 секунд.

Внутрішня адреса gRPC-сервера:

`user-service:50051`

Адреса для локального тестування:

`127.0.0.1:50051`

## Послідовність створення витрати

```mermaid
sequenceDiagram
    participant C as Client
    participant E as Expense Service
    participant U as User Service
    participant UD as User DB
    participant ED as Expense DB

    C->>E: POST /record + JWT
    E->>U: ValidateToken + Metadata
    U->>UD: Перевірка користувача та ролі
    UD-->>U: Дані користувача
    U-->>E: JWT valid, user_id, roles
    E->>U: GetUser + Metadata
    U->>UD: Отримання даних користувача
    UD-->>U: Дані та валюта
    U-->>E: exists, roles, default_currency_id
    E->>ED: Перевірка ресурсів
    E->>ED: Збереження витрати
    ED-->>E: Створений запис
    E-->>C: HTTP 201 Created
```

Якщо JWT некоректний, користувач не існує
або не має необхідних прав, витрата не створюється.

## Client Interceptor

Реалізовано клас `AuthClientInterceptor`
у файлі `expense_service/interceptors.py`.

Interceptor автоматично додає JWT до Metadata
кожного вихідного Unary RPC-запиту.

Формат Metadata:

```text
authorization: Bearer <access_token>
```

Передавання токена реалізовано централізовано,
без необхідності вручну додавати його
у кожному виклику gRPC-клієнта.

## Server Interceptor

Реалізовано клас `RBACServerInterceptor`
у файлі `user_service/interceptors.py`.

Interceptor виконує:

1. Отримання Metadata.
2. Перевірку формату Bearer Token.
3. Перевірку підпису та терміну дії JWT.
4. Перевірку існування користувача.
5. Отримання актуальної ролі з PostgreSQL.
6. Перевірку дозволених ролей для RPC-методу.
7. Передавання авторизованого контексту обробнику.

Для збереження контексту окремого RPC-виклику
використовується `ContextVar`.

Після завершення обробки контекст очищується.

### Політики доступу gRPC

| RPC-метод | user | auditor | admin |
|---|---|---|---|
| ValidateToken | Дозволено | Дозволено | Дозволено |
| GetUser | Власний профіль | Заборонено | Дозволено |

### gRPC status-коди

| Код | Назва | Призначення |
|---|---|---|
| 0 | OK | Успішне виконання |
| 3 | INVALID_ARGUMENT | Некоректні параметри |
| 7 | PERMISSION_DENIED | Недостатньо прав |
| 14 | UNAVAILABLE | Сервіс недоступний |
| 16 | UNAUTHENTICATED | Відсутній або некоректний JWT |

## JWT та RBAC

Збережено механізми безпеки лабораторної роботи №4:

- хешування паролів Argon2id;
- JWT-аутентифікацію;
- перевірку підпису токена;
- обмежений термін дії JWT;
- рольову модель RBAC;
- перевірку власника ресурсів.

Термін дії Access Token становить 60 хвилин.

### Ролі користувачів

| Можливість | user | auditor | admin |
|---|---|---|---|
| Перегляд власного профілю | Так | Так | Так |
| Перегляд списку користувачів | Ні | Так | Так |
| Перегляд чужих витрат | Ні | Так | Так |
| Створення власних витрат | Так | Ні | Так |
| Створення витрат для інших користувачів | Ні | Ні | Так |
| Керування ролями | Ні | Ні | Так |
| Створення глобальних категорій | Ні | Ні | Так |

Роль `auditor` має доступ до читання даних,
але не може створювати витрати.

## REST API

### User Service

Базова адреса: `http://127.0.0.1:8001`

| Метод | Маршрут | Призначення |
|---|---|---|
| POST | /register | Реєстрація |
| POST | /login | Авторизація |
| GET | /users | Список користувачів |
| POST | /user | Створення користувача адміністратором |
| GET | /user/{id} | Отримання профілю |
| DELETE | /user/{id} | Видалення користувача |
| PATCH | /user/{id}/role | Зміна ролі |
| PATCH | /user/{id}/currency | Зміна валюти за замовчуванням |
| GET | /healthz/live | Liveness |
| GET | /healthz/ready | Readiness |

### Expense Service

Базова адреса: `http://127.0.0.1:8000`

| Метод | Маршрут | Призначення |
|---|---|---|
| GET | /currency | Список валют |
| POST | /currency | Створення валюти |
| GET | /currency/{id} | Отримання валюти |
| GET | /category | Список категорій |
| POST | /category | Створення персональної категорії |
| POST | /category/global | Створення глобальної категорії |
| DELETE | /category/{id} | Видалення категорії |
| GET | /account | Список рахунків |
| POST | /account | Створення рахунку |
| GET | /account/{id} | Отримання рахунку |
| DELETE | /account/{id} | Видалення рахунку |
| POST | /record | Створення витрати |
| GET | /record | Отримання та фільтрація витрат |
| GET | /record/{id} | Отримання витрати |
| DELETE | /record/{id} | Видалення витрати |
| POST | /rpc | JSON-RPC 2.0 |
| GET | /healthz/live | Liveness |
| GET | /healthz/ready | Readiness |

Підтримуються параметри фільтрації витрат:

- `user_id`;
- `category_id`;
- `account_id`.

## Внутрішня взаємодія для Currency

Для отримання інформації про валюту User Service
використовує внутрішній HTTP API Expense Service.

Маршрути:

- `GET /internal/currencies/default`;
- `GET /internal/currencies/{id}`.

Внутрішні запити захищено заголовком
`X-Internal-Service-Token`.

Значення секрету передається через змінну
середовища `INTERNAL_SERVICE_TOKEN`.

## Приклади REST-запитів

Для захищених маршрутів використовується заголовок:

```text
Authorization: Bearer <access_token>
```

### Реєстрація користувача

POST `http://127.0.0.1:8001/register`

```json
{
  "name": "Test User",
  "username": "test_user",
  "password": "<test_password>"
}
```

### Авторизація

POST `http://127.0.0.1:8001/login`

```json
{
  "username": "test_user",
  "password": "<test_password>"
}
```

У відповіді повертається JWT та профіль користувача.

### Створення категорії

POST `http://127.0.0.1:8000/category`

```json
{
  "name": "Food"
}
```

### Створення рахунку

POST `http://127.0.0.1:8000/account`

```json
{
  "name": "My Bank Account",
  "currency_id": 1
}
```

### Створення витрати

POST `http://127.0.0.1:8000/record`

```json
{
  "user_id": 2,
  "category_id": 1,
  "account_id": 1,
  "amount": 250.00
}
```

Очікувана відповідь: HTTP 201 Created.

Ідентифікатори наведено для демонстрації.
Під час тестування потрібно використовувати
фактичні ID створених ресурсів.

## JSON-RPC 2.0

Expense Service підтримує JSON-RPC 2.0
через єдину HTTP-точку входу:

`POST http://127.0.0.1:8000/rpc`

Реалізація міститься у файлі
`expense_service/json_rpc.py`.

### Доступні методи

| Метод | Призначення |
|---|---|
| create_record | Створення витрати |
| get_record | Отримання витрати за ID |
| delete_record | Видалення витрати |

REST API та JSON-RPC використовують спільну
бізнес-логіку створення витрат.

### Single Request

```json
{
  "jsonrpc": "2.0",
  "method": "create_record",
  "params": {
    "user_id": 2,
    "category_id": 1,
    "amount": 150.0
  },
  "id": 1
}
```

Приклад відповіді:

```json
{
  "jsonrpc": "2.0",
  "result": {
    "record_id": 7,
    "status": "created"
  },
  "id": 1
}
```

### Batch Request

```json
[
  {
    "jsonrpc": "2.0",
    "method": "create_record",
    "params": {
      "user_id": 2,
      "category_id": 1,
      "amount": 100.0
    },
    "id": 1
  },
  {
    "jsonrpc": "2.0",
    "method": "create_record",
    "params": {
      "user_id": 2,
      "category_id": 1,
      "amount": 45.5
    },
    "id": 2
  }
]
```

Приклад відповіді:

```json
[
  {
    "jsonrpc": "2.0",
    "result": {
      "record_id": 8,
      "status": "created"
    },
    "id": 1
  },
  {
    "jsonrpc": "2.0",
    "result": {
      "record_id": 9,
      "status": "created"
    },
    "id": 2
  }
]
```

Кожен елемент Batch Request обробляється окремо.

Помилка одного запиту не перешкоджає виконанню
інших коректних запитів із пакета.

### Mixed Batch Request

Під час тестування змішаного пакета виконано:

- створення коректної витрати;
- спробу створення витрати з від'ємною сумою;
- виклик неіснуючого методу.

Отримано один успішний результат і дві помилки.

У PostgreSQL збережено лише коректну витрату.

### JSON-RPC Error Codes

| Код | Призначення |
|---|---|
| -32700 | Parse error |
| -32600 | Invalid Request |
| -32601 | Method not found |
| -32602 | Invalid params |
| -32603 | Internal error |
| -32001 | Unauthorized |
| -32003 | Forbidden |
| -32004 | Resource not found |
| -32005 | Service unavailable |

Також підтримуються notifications — запити без `id`.
Для пакета, що складається лише з notifications,
відповідь не містить JSON-RPC result.

## Запуск проєкту

Для запуску необхідно встановити:

- Git;
- Python 3.12;
- Docker Desktop із Docker Compose;
- Bruno для ручного тестування API.

Перейти до гілки лабораторної роботи:

```powershell
git switch lab5
```

Створити файл локальної конфігурації,
якщо він ще не існує:

```powershell
Copy-Item .env.example .env
```

Відкрити `.env` та встановити унікальні секрети:

- `JWT_SECRET_KEY`;
- `INTERNAL_SERVICE_TOKEN`.

Для генерації випадкового секрету:

```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```

Для кожної змінної потрібно згенерувати окреме значення.

Файл `.env` не додається до Git.

Перевірити конфігурацію:

```powershell
docker compose config --quiet
```

Зібрати та запустити мікросервіси:

```powershell
docker compose up -d --build --wait --wait-timeout 180
```

Перевірити стан контейнерів:

```powershell
docker compose ps
```

Усі чотири контейнери повинні мати статус `healthy`.

## Створення адміністратора

Після запуску обох мікросервісів виконати:

```powershell
docker compose exec user-service python -m flask --app app create-admin
```

Ввести ім'я адміністратора, username,
пароль та підтвердження пароля.

Пароль зберігається у PostgreSQL у вигляді хешу.

Для створення аудитора потрібно зареєструвати
звичайного користувача, авторизуватися адміністратором
і виконати PATCH `/user/{id}/role`:

```json
{
  "role": "auditor"
}
```

Після зміни ролі необхідно отримати актуальний JWT.

## Healthcheck API

User Service:

```powershell
curl.exe -i http://127.0.0.1:8001/healthz/live
```

```powershell
curl.exe -i http://127.0.0.1:8001/healthz/ready
```

Expense Service:

```powershell
curl.exe -i http://127.0.0.1:8000/healthz/live
```

```powershell
curl.exe -i http://127.0.0.1:8000/healthz/ready
```

Усі чотири Healthcheck-маршрути
успішно перевірено автоматизованими тестами.

## Bruno OpenCollection

Колекцію адаптовано до мікросервісної архітектури.

Збережено 42 REST-запити попередньої лабораторної
та додано 3 JSON-RPC і 5 gRPC-запитів.

Загальна кількість запитів: 50.

### Налаштування

1. Запустити Docker Compose.
2. Відкрити директорію `bruno_collection` у Bruno.
3. Вибрати середовище `Local`.
4. Встановити фактичні ідентифікатори ресурсів.
5. Додати паролі через вкладку Secrets.
6. Виконати Login User, Login Admin та Login Auditor.

JWT автоматично зберігаються як runtime-змінні
за допомогою `bru.setVar()`.

Паролі та JWT не зберігаються у Git-репозиторії.

Для gRPC використовується локальний контракт:

`bruno_collection/proto/auth.proto`

Адреса gRPC-сервера:

`127.0.0.1:50051`

### Нові запити Bruno

| Запит | Очікуваний результат |
|---|---|
| JSON-RPC Single Request | Один успішний result |
| JSON-RPC Batch Request | Два успішні results |
| JSON-RPC Mixed Batch Request | Один result і дві errors |
| gRPC Validate Token | 0 OK |
| gRPC Get User | 0 OK |
| gRPC Get User as Admin | 0 OK |
| gRPC Get User as Auditor | 7 PERMISSION_DENIED |
| gRPC Validate Token Without Metadata | 16 UNAUTHENTICATED |

Усі вісім нових запитів успішно протестовано
у графічному застосунку Bruno.

Колекція містить DELETE-запити.
Не слід запускати всю колекцію через Run All
на базі з важливими даними.

## Автоматизоване тестування

Інтеграційні тести розміщено
в директорії `integration_tests`.

Тести виконують реальні REST, JSON-RPC та gRPC-запити
до запущених Docker-мікросервісів.

Вони не використовують mock-заміни
для основної міжсервісної взаємодії.

### Підготовка середовища

```powershell
py -3.12 -m venv .venv
```

```powershell
.\.venv\Scripts\Activate.ps1
```

```powershell
python -m pip install -r requirements-dev.txt
```

Перед запуском тестів необхідно запустити контейнери
та створити тестового адміністратора.

Налаштувати змінні PowerShell:

```powershell
$env:TEST_ADMIN_USERNAME = "admin"
```

```powershell
$env:TEST_ADMIN_PASSWORD = Read-Host "Test administrator password"
```

Запуск тестів:

```powershell
python -m pytest -v
```

### Результати тестування

| Група | Кількість | Результат |
|---|---:|---|
| Healthcheck | 4 | Passed |
| JWT та авторизація | 7 | Passed |
| gRPC та Interceptors | 5 | Passed |
| REST API витрат | 6 | Passed |
| API рахунків | 5 | Passed |
| JSON-RPC | 8 | Passed |
| RBAC | 8 | Passed |
| **Усього** | **43** | **Passed** |

Результат фінального локального запуску:

```text
43 passed in 1.91s
```

Тести створюють окремих користувачів
з випадковими username та власні ресурси.

Частина тестових користувачів може залишатися
у локальній базі після завершення тестування.
У CI використовуються тимчасові бази даних.

## Перевірка програмного коду

```powershell
ruff check user_service expense_service integration_tests proto
```

Результат:

```text
All checks passed!
```

Перевірка залежностей:

```powershell
python -m pip check
```

Результат:

```text
No broken requirements found.
```

## GitHub Actions CI

Workflow збережено у файлі:

`.github/workflows/ci.yml`

Налаштовано такі етапи:

1. Checkout репозиторію.
2. Встановлення Python 3.12.
3. Генерування тимчасових секретів.
4. Встановлення залежностей.
5. Перевірка Python-залежностей.
6. Перевірка Ruff.
7. Валідація Docker Compose.
8. Збірка образів мікросервісів.
9. Запуск двох PostgreSQL та двох мікросервісів.
10. Перевірка Healthcheck.
11. Перевірка міграцій обох баз.
12. Створення тестового адміністратора.
13. Запуск 43 інтеграційних тестів.
14. Формування та публікація JUnit XML.
15. Перегляд логів у разі помилки.
16. Очищення тимчасових контейнерів і баз даних CI.

Конфігурацію підготовлено для автоматичного запуску
під час push та pull request.

Результат виконання workflow на GitHub потрібно
перевірити після публікації гілки.

## Персистентність даних

Для кожної PostgreSQL використовується
власний іменований Docker Volume.

Дані зберігаються під час перебудови
та повторного створення контейнерів.

Перегляд логів:

```powershell
docker compose logs user-service
```

```powershell
docker compose logs expense-service
```

Зупинка системи зі збереженням даних:

```powershell
docker compose down
```

Не слід використовувати параметр `-v`
для звичайної зупинки, оскільки він видаляє бази даних.

## Обмеження навчальної реалізації

- gRPC використовується без TLS у локальному середовищі.
- HTTP API запускається через Flask development server.
- Міжсервісна взаємодія є синхронною.
- Batch Request не є єдиною атомарною транзакцією.
- Старі дані моноліту не мігруються автоматично
  до нових ізольованих баз.
- Видалення користувача не виконує автоматичне
  каскадне видалення його ресурсів в іншій базі даних.
- Повне очищення всіх локальних тестових користувачів
  не автоматизовано.

Для production-середовища необхідно додатково
налаштувати TLS, production WSGI-сервер,
керування секретами та механізми узгодженості
даних між мікросервісами.

## Відповідність критеріям лабораторної роботи

| Критерій | Максимальний бал | Реалізація |
|---|---:|---|
| Мікросервісна декомпозиція та ізоляція БД | 25 | Реалізовано |
| gRPC та Protocol Buffers | 25 | Реалізовано |
| gRPC Interceptors та RBAC | 20 | Реалізовано |
| JSON-RPC Single та Batch | 20 | Реалізовано |
| Bruno OpenCollection YAML | 10 | Реалізовано |
| **Усього** | **100** | |

Таблиця відображає відповідність реалізованих компонентів
критеріям завдання, а не виставлену викладачем оцінку.

## Результат лабораторної роботи №5

У результаті виконання лабораторної роботи
я здійснила декомпозицію монолітного застосунку
Expense Tracker API на User Service та Expense Service.

Для кожного мікросервісу реалізовано власну
ізольовану базу PostgreSQL, окремі ORM-моделі,
міграції та Docker-конфігурацію.

Реалізовано синхронну міжсервісну взаємодію через
gRPC із використанням Protocol Buffers та HTTP/2.

Передавання JWT реалізовано через Client Interceptor,
а централізовану перевірку JWT та прав доступу —
через RBAC Server Interceptor.

Expense Service підтримує REST API та JSON-RPC 2.0,
включаючи одиночні, пакетні та змішані запити.

Колекцію Bruno OpenCollection розширено до 50 запитів.
Перевірено позитивні та негативні сценарії
JSON-RPC і gRPC.

Створено 43 автоматизовані інтеграційні тести,
які успішно пройшли локальну перевірку.

Налаштовано GitHub Actions для автоматизованої
збірки, запуску та тестування мікросервісної системи.

Застарілий монолітний код видалено,
програмні залежності оптимізовано,
перевірки Ruff та Pytest пройдено успішно.

---

# Лабораторна робота №6

## Загальна інформація

Національний технічний університет України
«Київський політехнічний інститут імені Ігоря Сікорського».

Дисципліна: Технології розроблення серверних компонентів.

Тема: Забезпечення спостережуваності (Observability)
мікросервісної архітектури за допомогою OpenTelemetry,
Jaeger, Prometheus та Grafana.

Виконала: студентка групи ІО-41 Усенко Вікторія.

Гілка репозиторію: `lab6`.

## Мета роботи

Реалізувати комплексну систему спостережуваності
мікросервісного застосунку Expense Tracker.

Забезпечити наскрізне трасування HTTP та gRPC-запитів,
збирання технічних і бізнес-метрик, структуроване
логування та автоматизовану візуалізацію телеметрії.

## Використані технології

| Технологія | Призначення |
|---|---|
| Python 3.12 | Мова програмування |
| Flask | HTTP API |
| SQLAlchemy | ORM |
| PostgreSQL 16 | Ізольовані бази даних |
| gRPC | Міжсервісна взаємодія |
| Protocol Buffers | Контракти gRPC |
| OpenTelemetry SDK 1.46.1 | Генерація телеметрії |
| OpenTelemetry Instrumentation 0.67b1 | Інструментація |
| W3C Trace Context | Передавання контексту |
| OTLP | Експорт телеметрії |
| OpenTelemetry Collector 0.123.0 | Маршрутизація телеметрії |
| Jaeger 1.67.0 | Розподілене трасування |
| Prometheus 3.2.1 | Збирання метрик |
| Grafana 11.6.0 | Візуалізація метрик |
| JSON Logging | Структуроване логування |
| Docker Compose | Оркестрація контейнерів |
| Pytest | Інтеграційне тестування |
| Ruff | Статичний аналіз коду |
| GitHub Actions | Continuous Integration |

## Архітектура системи

Збережено мікросервісну архітектуру лабораторної роботи №5.

User Service та Expense Service використовують окремі
бази даних PostgreSQL.

Обидва мікросервіси генерують телеметрію за допомогою
OpenTelemetry SDK.

```mermaid
flowchart LR
    Client["HTTP Client / Bruno"]

    subgraph Application["Application services"]
        User["User Service"]
        Expense["Expense Service"]
        UserDB[("User PostgreSQL")]
        ExpenseDB[("Expense PostgreSQL")]

        User --> UserDB
        Expense --> ExpenseDB
        Expense -->|"gRPC + W3C Trace Context"| User
        User -->|"Internal HTTP Currency API"| Expense
    end

    subgraph Monitoring["Observability stack"]
        Collector["OpenTelemetry Collector"]
        Jaeger["Jaeger"]
        Prometheus["Prometheus"]
        Grafana["Grafana"]

        Collector -->|"OTLP traces"| Jaeger
        Prometheus -->|"Scrape metrics"| Collector
        Grafana -->|"PromQL"| Prometheus
        Grafana -->|"Trace queries"| Jaeger
    end

    Client -->|"REST"| User
    Client -->|"REST / JSON-RPC"| Expense

    User -->|"OTLP traces and metrics"| Collector
    Expense -->|"OTLP traces and metrics"| Collector

    User -->|"JSON logs"| Logs["Docker stdout"]
    Expense -->|"JSON logs"| Logs
```

## Компоненти Docker Compose

| Контейнер | Призначення |
|---|---|
| user-service | Користувачі, JWT, RBAC, gRPC |
| expense-service | Витрати, категорії, рахунки, валюти |
| user-db | База даних User Service |
| expense-db | База даних Expense Service |
| otel-collector | Приймання телеметрії |
| jaeger | Distributed Tracing |
| prometheus | Time-series metrics |
| grafana | Observability Dashboard |

Загалом система складається з восьми контейнерів.

## Порти та інтерфейси

| Компонент | Локальна адреса |
|---|---|
| User Service HTTP | http://127.0.0.1:8001 |
| Expense Service HTTP | http://127.0.0.1:8000 |
| User Service gRPC | 127.0.0.1:50051 |
| User PostgreSQL | 127.0.0.1:5434 |
| Expense PostgreSQL | 127.0.0.1:5433 |
| Collector OTLP gRPC | 127.0.0.1:4317 |
| Collector OTLP HTTP | http://127.0.0.1:4318 |
| Collector metrics | http://127.0.0.1:8889/metrics |
| Collector health | http://127.0.0.1:13133 |
| Jaeger UI | http://127.0.0.1:16686 |
| Prometheus UI | http://127.0.0.1:9090 |
| Grafana UI | http://127.0.0.1:3000 |

## Структура нових компонентів

```text
user_service/
    telemetry.py
    app_metrics.py

expense_service/
    telemetry.py
    app_metrics.py
    business_metrics.py

monitoring/
    otel-collector/
        otel-collector-config.yaml
    prometheus/
        prometheus.yml
    grafana/
        generate_dashboard.py
        dashboards/
            expense_dashboard.json
        provisioning/
            dashboards/
            datasources/

integration_tests/
    test_observability.py

.github/
    workflows/
        ci.yml
```

Файли telemetry.py відповідають за налаштування
OpenTelemetry SDK та структурованого логування.

Файли app_metrics.py реалізують технічні HTTP-метрики.

Файл business_metrics.py реалізує бізнес-метрики.

Каталог monitoring містить конфігурації систем моніторингу.

## 1. Distributed Tracing

Для обох мікросервісів налаштовано:

- TracerProvider;
- MeterProvider;
- Resource;
- BatchSpanProcessor;
- OTLP Span Exporter;
- OTLP Metric Exporter;
- PeriodicExportingMetricReader;
- TraceContextTextMapPropagator.

Ідентифікація мікросервісів здійснюється через service.name.

Автоматично інструментовано Flask, SQLAlchemy та gRPC.
У User Service також інструментовано urllib.

### W3C Trace Context

Для передавання контексту трасування використовується
стандарт W3C Trace Context.

Формат заголовка traceparent:

```text
version-trace_id-parent_span_id-trace_flags
```

Trace ID має довжину 128 біт, Span ID — 64 біти.

OpenTelemetry автоматично передає контекст через gRPC metadata.

JWT використовується для автентифікації та авторизації,
а Trace Context — для кореляції розподілених операцій.

### Наскрізне трасування створення витрати

1. Expense Service отримує POST /record.
2. Expense Service викликає gRPC ValidateToken.
3. User Service перевіряє токен.
4. Expense Service починає бізнес-операцію.
5. Expense Service викликає gRPC GetUser.
6. User Service отримує інформацію з PostgreSQL.
7. Expense Service зберігає витрату у власній БД.
8. Expense Service повертає HTTP-відповідь.

Усі пов'язані Span належать до одного Trace.

Для бізнес-операції створено окремий Span:

`expense.create_record`.

Атрибути:

- expense.currency;
- expense.created.

### Перевірка Jaeger

1. Відкрити http://127.0.0.1:16686.
2. Вибрати Service: expense-service.
3. Вибрати Operation: POST /record.
4. Встановити Lookback: Last Hour.
5. Натиснути Find Traces.
6. Відкрити знайдене трасування.

Під час локальної перевірки отримано наскрізне
трасування з двома мікросервісами та 18 Span.

Підтверджено наявність HTTP, gRPC, SQL та бізнес-операцій
в одному розподіленому трасуванні.

Кількість Span залежить від конкретного запиту.

## 2. OpenTelemetry Collector

Конфігурація:

`monitoring/otel-collector/otel-collector-config.yaml`.

Receivers:

- OTLP gRPC — порт 4317;
- OTLP HTTP — порт 4318.

Processors:

- Batch Processor.

Exporters:

- otlp/jaeger;
- prometheus.

Налаштовано два pipelines:

```text
Traces:
OTLP Receiver -> Batch Processor -> Jaeger

Metrics:
OTLP Receiver -> Batch Processor -> Prometheus Exporter
```

Для перевірки доступності Collector використовується
health_check extension.

## 3. Технічні метрики

| Метрика OpenTelemetry | Тип | Опис |
|---|---|---|
| app_http_requests | Counter | Кількість HTTP-запитів |
| app_http_errors | Counter | Кількість HTTP-відповідей зі статусом від 400 |
| app_http_request_duration | Histogram | Тривалість HTTP-запитів у секундах |

Метрики записуються через Flask before_request
та after_request.

Для вимірювання тривалості використовується perf_counter.

Атрибути:

- service;
- method;
- route;
- status_code.

Використання шаблонів маршрутів зменшує кардинальність
часових рядів.

Healthcheck-запити виключено з кастомних HTTP-метрик.

### Межі Histogram

Для точнішого вимірювання HTTP latency налаштовано
власні межі Histogram у секундах:

```text
0.001, 0.0025, 0.005, 0.01, 0.025,
0.05, 0.075, 0.1, 0.25, 0.5, 0.75,
1.0, 2.5, 5.0, 10.0
```

Межі дозволяють оцінювати затримки коротких
HTTP-запитів та розраховувати P95.

## 4. Бізнес-метрики

| Метрика OpenTelemetry | Тип | Опис |
|---|---|---|
| expense_records_created | Counter | Кількість успішно створених витрат |
| expense_record_amount | Histogram | Розподіл сум створених витрат |

Для бізнес-метрик використовується атрибут currency.

Метрики записуються після успішного збереження
витрати у PostgreSQL.

Підтримуються REST та JSON-RPC.

Counter вимірює кількість успішних операцій створення,
а не поточну кількість записів у базі даних.

Видалення витрати не зменшує накопичувальний Counter.

## 5. Prometheus

Конфігурація:

`monitoring/prometheus/prometheus.yml`.

Інтервал збирання метрик становить 5 секунд.

Налаштовано два scrape targets:

- prometheus:9090;
- otel-collector:8889.

### Метрики Prometheus

| Назва | Тип |
|---|---|
| app_http_requests_total | Counter |
| app_http_errors_total | Counter |
| app_http_request_duration_seconds_bucket | Histogram bucket |
| app_http_request_duration_seconds_count | Histogram count |
| app_http_request_duration_seconds_sum | Histogram sum |
| expense_records_created_total | Counter |
| expense_record_amount_bucket | Histogram bucket |
| expense_record_amount_count | Histogram count |
| expense_record_amount_sum | Histogram sum |

### Приклади PromQL

Кількість HTTP-запитів за сервісами:

```promql
sum by (service) (app_http_requests_total)
```

Кількість HTTP-помилок:

```promql
sum by (service) (app_http_errors_total)
```

Швидкість HTTP-запитів:

```promql
sum by (service) (rate(app_http_requests_total[1m]))
```

Середня тривалість HTTP-запитів:

```promql
sum by (service) (app_http_request_duration_seconds_sum)
/
sum by (service) (app_http_request_duration_seconds_count)
```

95-й перцентиль:

```promql
histogram_quantile(
    0.95,
    sum by (service, le) (
        rate(app_http_request_duration_seconds_bucket[5m])
    )
)
```

Кількість створених витрат за валютами:

```promql
sum by (currency) (expense_records_created_total)
```

Середня сума витрат:

```promql
sum by (currency) (expense_record_amount_sum)
/
sum by (currency) (expense_record_amount_count)
```

Перевірка scrape targets:

http://127.0.0.1:9090/targets

Під час локального тестування обидва targets
мали статус UP.

## 6. Grafana Dashboard

Назва: Expense Tracker - Observability.

UID: expense-observability.

Створено 12 панелей.

| № | Панель | Тип |
|---:|---|---|
| 1 | Monitoring Targets UP | Stat |
| 2 | Total HTTP Requests | Stat |
| 3 | Total HTTP Errors | Stat |
| 4 | Created Expense Records | Stat |
| 5 | HTTP Request Rate | Time series |
| 6 | HTTP Error Rate | Time series |
| 7 | Average HTTP Latency | Time series |
| 8 | P95 HTTP Latency | Time series |
| 9 | Requests by HTTP Status | Bar gauge |
| 10 | Created Records by Currency | Time series |
| 11 | Recorded Expense Amount by Currency | Time series |
| 12 | Average Expense Amount by Currency | Bar gauge |

### Data Sources

| Назва | UID | Внутрішня адреса |
|---|---|---|
| Prometheus | prometheus | http://prometheus:9090 |
| Jaeger | jaeger | http://jaeger:16686 |

### Експорт Dashboard

Початкову конфігурацію створено через generate_dashboard.py.

Після перевірки в Grafana дашборд експортовано
через Export dashboard JSON.

Експортований файл:

`monitoring/grafana/dashboards/expense_dashboard.json`.

Внутрішній числовий ID встановлено в null.

Постійний UID та UID джерел даних збережено.

Повторний запуск генератора може перезаписати
експортований JSON початковою конфігурацією.

### Dashboard Provisioning

Docker Compose монтує конфігурації Data Sources,
Dashboard Provider та каталог із Dashboard JSON
у режимі read-only.

Під час запуску Grafana автоматично налаштовує
джерела даних та імпортує дашборд.

Ручний імпорт не потрібний.

Автоматичний Provisioning підтверджено локально.

Адреса дашборду:

http://127.0.0.1:3000/d/expense-observability

Під час локального тестування підтверджено
працездатність усіх 12 панелей.

## 7. Структуроване JSON-логування

Для обох мікросервісів реалізовано JSON Formatter
та фільтр контексту OpenTelemetry.

| Поле | Призначення |
|---|---|
| timestamp | Час події в UTC |
| level | Рівень логування |
| service | Назва мікросервісу |
| logger | Назва логера |
| message | Повідомлення |
| trace_id | Ідентифікатор Trace |
| span_id | Ідентифікатор Span |

За наявності винятку може додаватися поле exception.

Ілюстративний приклад:

```json
{
  "timestamp": "2026-12-16T14:00:00+00:00",
  "level": "INFO",
  "service": "expense-service",
  "logger": "services",
  "message": "Expense record created",
  "trace_id": "1234567890abcdef1234567890abcdef",
  "span_id": "1234567890abcdef"
}
```

Trace ID та Span ID отримуються з активного Span.

За відсутності активного Span ідентифікатори
мають нульові значення.

JWT, паролі та тіла запитів навмисно не записуються
до прикладних логів.

### Перегляд логів

```powershell
docker compose logs --no-color expense-service
```

```powershell
docker compose logs --no-color user-service
```

Пошук за Trace ID, скопійованим із Jaeger:

```powershell
$traceId = "YOUR_TRACE_ID"
docker compose logs --no-color user-service expense-service |
    Select-String -SimpleMatch $traceId
```

Кореляцію JSON-логів двох мікросервісів
підтверджено практично та автоматизованим тестом.

## 8. Налаштування та запуск

Необхідні Python 3.12, Docker Desktop,
Docker Compose та Git.

Отримання проєкту:

```powershell
git clone -b lab6 https://github.com/vikktoriiia/server-components-lab1.git
```

```powershell
cd server-components-lab1
```

Створення віртуального середовища:

```powershell
python -m venv .venv
```

```powershell
.\.venv\Scripts\Activate.ps1
```

Встановлення залежностей:

```powershell
python -m pip install -r requirements-dev.txt
```

Для локального запуску необхідно налаштувати
JWT_SECRET_KEY та INTERNAL_SERVICE_TOKEN у файлі .env.

Створення секретів для нової інсталяції без перезапису
наявного файлу:

```powershell
python -c "import secrets; from pathlib import Path; p=Path('.env'); p.exists() or p.write_text('JWT_SECRET_KEY='+secrets.token_hex(32)+chr(10)+'INTERNAL_SERVICE_TOKEN='+secrets.token_hex(32)+chr(10),encoding='utf-8')"
```

Файл .env не додається до Git.

Перевірка Docker Compose:

```powershell
docker compose config --quiet
```

Запуск усіх компонентів:

```powershell
docker compose up -d --build --wait --wait-timeout 180
```

Перевірка контейнерів:

```powershell
docker compose ps
```

### Параметри OpenTelemetry

| Змінна | Значення |
|---|---|
| OTEL_ENABLED | true |
| OTEL_SERVICE_NAME | Назва сервісу |
| OTEL_EXPORTER_OTLP_ENDPOINT | http://otel-collector:4317 |
| OTEL_EXPORTER_OTLP_PROTOCOL | grpc |
| OTEL_EXPORTER_OTLP_INSECURE | true |
| OTEL_PROPAGATORS | tracecontext |
| LOG_LEVEL | INFO |

Метрики експортуються з інтервалом 5 секунд.

### Перший вхід у Grafana

Відкрити http://127.0.0.1:3000.

Для нової локальної інсталяції стандартні облікові
дані Grafana — admin/admin.

Після першого входу необхідно змінити пароль.

У меню Dashboards відкрити папку Expense Tracker
та дашборд Expense Tracker - Observability.

## 9. Автоматизоване тестування

Збережено 43 інтеграційні тести лабораторної №5.

Додано 12 тестів Observability.

| Тест | Призначення |
|---|---|
| test_collector_availability | Доступність Collector |
| test_jaeger_availability | Доступність Jaeger |
| test_prometheus_availability | Готовність Prometheus |
| test_grafana_availability | Доступність Grafana |
| test_prometheus_targets | Статус scrape targets |
| test_http_request_counter | Збільшення HTTP Counter |
| test_http_duration_histogram | Наявність HTTP Histogram |
| test_business_counter | Збільшення бізнес-лічильника |
| test_business_histogram | Збирання сум витрат |
| test_distributed_tracing | Спільний Trace ID двох сервісів |
| test_json_log_correlation | Кореляція JSON-логів |
| test_dashboard_configuration | Структура Dashboard JSON |

Тест distributed tracing генерує унікальний Trace ID,
передає його через traceparent та шукає відповідне
трасування через Jaeger API.

Тест кореляції логів перевіряє наявність цього
Trace ID у журналах обох сервісів.

Асинхронний експорт телеметрії враховано
через повторні перевірки із тайм-аутом.

### Підготовка тестового адміністратора

Для чистої інсталяції необхідно створити адміністратора:

```powershell
docker compose exec user-service python -m flask --app app create-admin
```

Налаштувати змінні TEST_ADMIN_USERNAME
та TEST_ADMIN_PASSWORD відповідно до створеного
адміністратора.

Пароль не зберігається в репозиторії.

### Запуск тестів

```powershell
ruff check .
```

```powershell
python -m pytest integration_tests/test_observability.py -v
```

```powershell
python -m pytest -v --tb=short
```

### Результати локального тестування

| Показник | Результат |
|---|---:|
| Попередні інтеграційні тести | 43/43 |
| Observability-тести | 12/12 |
| Загальна кількість тестів | 55 |
| Успішні тести | 55 |
| Провалені тести | 0 |
| Успішність | 100% |
| Час повного тестування | 16.67 с |
| Ruff | All checks passed |

Час тестування залежить від середовища та інтервалів
експорту телеметрії.

## 10. GitHub Actions

Конфігурація:

`.github/workflows/ci.yml`.

Workflow підтримує push та pull request
для гілки lab6.

Основні етапи:

1. Checkout репозиторію.
2. Налаштування Python.
3. Генерація тимчасових секретів.
4. Встановлення та перевірка залежностей.
5. Ruff linting.
6. Валідація Docker Compose.
7. Валідація OpenTelemetry Collector.
8. Валідація Prometheus.
9. Валідація Grafana Dashboard JSON.
10. Збірка Docker-образів.
11. Запуск повного Observability Stack.
12. Перевірка Healthcheck API.
13. Перевірка систем моніторингу.
14. Перевірка Dashboard Provisioning через Grafana API.
15. Перевірка міграцій баз даних.
16. Створення тестового адміністратора.
17. Запуск 55 інтеграційних тестів.
18. Збереження JUnit XML.
19. Виведення логів у разі помилки.
20. Очищення тимчасового CI-середовища.

Локальні перевірки конфігурацій виконано успішно.

Результат віддаленого workflow перевіряється
після публікації гілки на GitHub.

## 11. Демонстрація роботи

Після запуску Docker Compose необхідно
згенерувати телеметрію через інтеграційні тести.

```powershell
python -m pytest -v
```

Перевірити:

- наскрізні трасування у Jaeger;
- два активні scrape targets у Prometheus;
- технічні Counter та Histogram;
- бізнес-метрики створення витрат;
- усі 12 панелей Grafana;
- кореляцію JSON-логів за Trace ID.

Для демонстрації HTTP-помилок можна виконати
локальні запити без JWT.

```powershell
1..10 | ForEach-Object {
    curl.exe -s -o NUL -w "%{http_code}" http://127.0.0.1:8000/record
    Start-Sleep -Seconds 1
}
```

Очікуваний статус — HTTP 401.

Такі запити не створюють витрат,
але збільшують HTTP Error Counter.

## 12. Персистентність даних

Іменовані Docker Volumes використовуються
для PostgreSQL, Prometheus та Grafana.

Jaeger використовує in-memory storage.

Після перезапуску Jaeger історія трасувань
може бути втрачена.

Зупинка зі збереженням даних:

```powershell
docker compose down
```

Параметр -v не використовується для звичайної
локальної зупинки, оскільки видаляє Docker Volumes.

## 13. Обмеження навчальної реалізації

- OTLP та gRPC використовуються без TLS.
- Jaeger використовує in-memory storage.
- JSON-логи доступні через Docker logging.
- Окреме централізоване сховище логів не налаштовано.
- Counter є накопичувальними метриками.
- Перезапуск процесів впливає на значення лічильників.
- Історичні часові ряди можуть залишатися у Prometheus.
- Бізнес-метрики не є поточним бухгалтерським балансом.
- HTTP Error Counter не враховує JSON-RPC помилки,
  які повертаються з HTTP-статусом 200.
- P95 є оцінкою на основі меж Histogram.
- За відсутності спостережень P95 може бути NaN.
- Частина службових логів не має активного Trace Context.
- Реалізація орієнтована на локальне навчальне середовище.

Для production необхідно додатково налаштувати TLS,
контроль доступу, централізоване зберігання логів,
політики зберігання телеметрії та production-сервери.

## 14. Відповідність критеріям оцінювання

| Критерій | Максимальний бал | Реалізація |
|---|---:|---|
| Distributed Tracing: OpenTelemetry та Jaeger | 25 | Реалізовано |
| OpenTelemetry Metrics та Prometheus | 20 | Реалізовано |
| Grafana Dashboard Provisioning | 25 | Реалізовано |
| Структуроване JSON-логування | 20 | Реалізовано |
| Повнота стеку та документація | 10 | Реалізовано |
| **Усього** | **100** | |

Таблиця відображає відповідність реалізації критеріям
завдання, а не фактично виставлену викладачем оцінку.

## Висновок

У ході виконання лабораторної роботи №6 я інтегрувала
OpenTelemetry в мікросервісний застосунок Expense Tracker.

Реалізувала наскрізне трасування HTTP та gRPC
із передаванням W3C Trace Context.

Налаштувала автоматичну інструментацію Flask,
SQLAlchemy та gRPC.

Реалізувала технічні та бізнес-метрики
з використанням Counter і Histogram.

Налаштувала OpenTelemetry Collector, Jaeger,
Prometheus та Grafana.

Створила Grafana Dashboard із 12 панелями,
експортувала його у JSON та забезпечила автоматичне
завантаження через Provisioning.

Реалізувала структуроване JSON-логування
з кореляцією Trace ID та Span ID.

Розширила набір інтеграційних тестів до 55,
усі з яких успішно пройшли локальну перевірку.

Оновила GitHub Actions для автоматизованої
перевірки повного Observability Stack.

Таким чином, реалізовано комплексну систему
спостережуваності, яка дозволяє аналізувати
продуктивність, діагностувати помилки та відстежувати
виконання розподілених запитів.
