---
id: "4-p11"
kind: practice
number: 17
title: "REST API на ASP.NET Core поверх модели данных"
hours: 2
prerequisites: ["4-p10"]
outcomes: ["ПК 1.2", "ОК 5"]
sources: ["ОЛ 1", "ИР 4"]
file: "course/chapter-04/practice-11.md"
planned: false
---

# Практическая работа 11. REST API на ASP.NET Core поверх модели данных

**Тема:** REST API на ASP.NET Core отдаёт данные модели EF Core по HTTP:
конечная точка описывает запрос LINQ, материализует его и возвращает
DTO (**data transfer object**, объект передачи данных) с кодом состояния
`200`, `201`, `204`, `400` или `404`. Контекст базы данных создаёт
контейнер внедрения зависимостей на каждый запрос, а строка подключения
лежит не в коде, а в `appsettings.json`.
**Аудитория:** группа ИБ-243, третий курс, пятый семестр.
**Время:** 2 академических часа (90 минут).
**Пререквизиты:** практические работы 9 и 10 (проект `EfPractice09`
с моделью, двумя миграциями и запросами фильтрации, сортировки, поиска
и постраничного вывода) и лекция 5, разделы 4–6. Клиентского приложения
здесь нет: запросы вы будете отправлять командами `curl.exe` в терминале.
Комплексная работа «клиент, API и база данных» — следующее занятие.

## Цель работы

Взять модель из работ 9–10 своего варианта и выставить её по HTTP:
создать проект `ApiPractice11` на шаблоне `webapi`, перенести в него
модель и обе миграции, подключить контекст через конфигурацию
и зарегистрировать конечные точки каталога: список категорий, список
товаров, один товар по коду, поиск по части имени, создание, изменение
и удаление товара. К концу занятия командами `curl.exe` вы наполняете
базу двумя категориями и семью товарами своего варианта, проверяете
коды `201`, `204`, `400` и `404` на живых запросах и пересобираете базу
с нуля только миграциями.

## Что должно получиться

- Проект `ApiPractice11`: файлы `Model.cs`, `Dtos.cs`, `Program.cs`,
  пакеты EF Core для SQLite и Design версии 10.0.16, каталог
  `Migrations` с двумя миграциями из работы 9 (`InitialCreate`
  и миграция варианта) и строка подключения `Catalog` в файле
  `appsettings.json` со значением `Data Source=practice11.db`.
- Контекст `PracticeContext` получает параметры конструктора от
  контейнера зависимостей: в классе больше нет метода `OnConfiguring`
  со строкой подключения. Регистрация контекста стоит в `Program.cs`
  до маршрутов.
- Девять конечных точек: `GET` и `POST` на `/api/categories`,
  `GET /api/products`, `GET /api/products/search`,
  `GET /api/products/{id}`, `POST /api/products`,
  `PUT /api/products/{id}` и `DELETE /api/products/{id}`
  (сегменты маршрутов — по своему варианту, см. таблицу вариантов).
  Читающие запросы материлизуются внутри обработчиков и возвращают
  только DTO, сущности с навигациями наружу не выходят.
- База `practice11.db` после шага 4 содержит две категории и семь
  товаров варианта, обращение по несуществующему коду возвращает `404`,
  создание с несуществующей категорией или нулевой ценой — `400`,
  успешное изменение и удаление — `204` с пустым телом.
- Отчёт `report.md` рядом с проектом: номер варианта, вывод шага 3
  на пустой базе, ответы первого `POST` категории и товара из шага 4,
  строки состояния `PUT` и `DELETE` из шагов 5–6, финальный список
  товаров шага 7 и три фразы-вывода.

## Теоретическая часть

Лекция 5 объяснила контекст как сессию работы с базой на одну операцию.
В консольной программе вы создавали её сами оператором `await using`.
В ASP.NET Core контекст создаёт контейнер внедрения зависимостей:
метод `AddDbContext` регистрирует контекст как службу с временем жизни
**scoped** (один экземпляр на HTTP-запрос), и обработчик получает его
параметром, как обычную зависимость. Тело обработчика при этом не
меняется: те же `Where`, `OrderBy` и `ToListAsync`, что в работе 10,
только результат уходит не в `Console.WriteLine`, а в тело ответа.

| Метод и маршрут | Успех | Ошибка | Что возвращает тело |
|---|---|---|---|
| `GET` список | `200` | — | JSON-массив DTO по порядку кода |
| `GET` один по коду | `200` | `404`, если кода нет в базе | DTO или текстовое сообщение |
| `GET search?name=<фрагмент>` | `200` | — | JSON-массив найденных DTO, пустой фрагмент даёт весь список |
| `POST` создать | `201` и заголовок `Location` | `400` при пустом имени, нулевой цене или чужом внешнем ключе | Созданный DTO с присвоенным кодом |
| `PUT` изменить целиком | `204`, тело пустое | `404`, если кода нет; `400` при неверных полях | Только код состояния |
| `DELETE` удалить | `204`, тело пустое | `404` при повторном удалении того же кода | Только код состояния |

Наружу API отдаёт DTO, а не сущность. У товара есть навигация
`Category` с коллекцией товаров в обратную сторону: отправка сущности
JSON-сериализатору даст вложенную категорию и её товары, а клиенту
нужен плоский набор полей с внешним ключом. Поэтому обработчики
проецируют результат оператором `Select` в рекорды из `Dtos.cs`
ещё до материализации: в SQL это те же столбцы, а в ответе — плоский
объект. Входящие данные клиент присылает тоже DTO: сервер сам читает
поля, проверяет имя, цену и существование категории и только потом
строит сущность. Код товара на входе не принимается: его назначает
база при `SaveChangesAsync`.

Строка подключения переезжает из метода `OnConfiguring` в файл
`appsettings.json`, секцию `ConnectionStrings` с именем `Catalog`.
В `Program.cs` её читает метод `GetConnectionString("Catalog")`;
отсутствие строки — исключение при старте приложения, а не тихая
работа с чужой базой. Для SQLite в строке лежит только путь к файлу,
секрета в ней нет, но привычка держать подключение в конфигурации,
а не в коде, понадобится в следующем занятии с клиентским приложением.

Строки ниже показывают строку 1 таблицы вариантов: сущности
`Category` и `Product`, поля `Price` и `Description`. Для своего
варианта имена классов, `DbSet`, числового и nullable-полей берите
из своей строки работ 9–10, сегменты маршрутов и имена полей JSON —
по правилам раздела вариантов.

## Пошаговая реализация

### Шаг 1. Создать проект ApiPractice11 и установить пакеты EF Core

**Зачем:** API — новый проект поверх старой модели. Шаблон `webapi`
даёт готовый веб-хост на минимальных конечных точках, а пакеты
EF Core версии 10.0.16 совпадают с версиями из работ 9–10:
миграции оттуда можно будет перенести без переделки.

**Выполните:**

```bash
dotnet new webapi -o ApiPractice11
cd ApiPractice11
dotnet add package Microsoft.EntityFrameworkCore.Sqlite --version 10.0.16
dotnet add package Microsoft.EntityFrameworkCore.Design --version 10.0.16
dotnet ef --version
dotnet list package
```

**Ожидаемый вывод:** создание шаблона завершается сообщением
`The template "ASP.NET Core Web API" was created successfully.`,
а последние две команды печатают версию инструмента и пакеты проекта:

```text
Entity Framework Core .NET Command-line Tools
10.0.16
Project 'ApiPractice11' has the following package references
   [net10.0]:
   Top-level Package                           Requested   Resolved
   > Microsoft.AspNetCore.OpenApi              10.0.13     10.0.13
   > Microsoft.EntityFrameworkCore.Design      10.0.16     10.0.16
   > Microsoft.EntityFrameworkCore.Sqlite      10.0.16     10.0.16
```

**Проверка:** в файле проекта `ApiPractice11.csproj` есть две ссылки
на пакеты с версией 10.0.16, команда `dotnet ef --version` печатает
`10.0.16`. Если инструмент уже ставился в работе 9, повторная установка
сообщит, что он уже установлен: версия при этом обязана совпадать.

![Шаг 1: dotnet ef --version печатает 10.0.16, dotnet list package показывает пакеты Sqlite и Design версии 10.0.16](../../assets/screenshots/4-p11/step01-ef-version-list.png)

**Скриншот.** Фактический прогон: команды `dotnet ef --version` и
`dotnet list package --no-restore` после установки пакетов.
На кадре видны версия инструмента `10.0.16`, пакет OpenApi
из шаблона `webapi` и обе ссылки проекта с версией `10.0.16`.

**Если пошло не так:** команда `dotnet ef` не найдена — переустановите
её той же командой с `--version 10.0.16` и откройте новый терминал,
чтобы каталог инструментов попал в `PATH`. Файл `WeatherForecast.cs`
из шаблона программе не мешает, но дальше он не нужен: удалите его
и блок о прогнозе погоды из шаблонного `Program.cs` целиком,
его заменит код шагов 2–3.

### Шаг 2. Перенести модель и миграции, подключить строку из appsettings.json

**Зачем:** модель и история миграций уже построены в работах 9–10.
API не должно менять схему: оно только читает и пишет через тот же
контекст. Поэтому файлы переносятся как есть, а меняются только
пространство имён и способ подключения, о котором веб-приложение
договаривается с контейнером зависимостей.

**Выполните:** проекты лежат рядом в одной учебной папке, поэтому
файлы копируются одной командой (в PowerShell вместо `cp` используйте
`Copy-Item ../EfPractice09/Model.cs .` и
`Copy-Item ../EfPractice09/Migrations -Recurse .`):

```bash
cp ../EfPractice09/Model.cs .
cp -r ../EfPractice09/Migrations .
```

Откройте `Model.cs` и внесите две правки. Первая: пространство имён
`EfPractice09` замените на `ApiPractice11` — это верхняя строка файла.
Вторая: удалите метод `OnConfiguring` целиком и добавьте в класс
контекста конструктор, принимающий параметры. Конфигурация
`OnModelCreating` остаётся без изменений, включая nullable-поле
из второй миграции. У строки 1 класс контекста выглядит так:

```csharp
public class PracticeContext : DbContext
{
    public PracticeContext(DbContextOptions<PracticeContext> options)
        : base(options)
    {
    }

    public DbSet<Category> Categories => Set<Category>();
    public DbSet<Product> Products => Set<Product>();

    protected override void OnModelCreating(ModelBuilder modelBuilder)
    {
        // Конфигурация без изменений по сравнению с работой 9.
    }
}
```

В файлах каталога `Migrations` той же заменой поменяйте пространство
имён `EfPractice09` на `ApiPractice11`: строку `namespace` нужно
исправить в каждом файле, включая снимок модели
`PracticeContextModelSnapshot.cs`. Поиск по проекту обязан вернуть
пустой результат для слова `EfPractice09`.

Затем замените содержимое файла `appsettings.json` целиком:

```json
{
  "ConnectionStrings": {
    "Catalog": "Data Source=practice11.db"
  },
  "Logging": {
    "LogLevel": {
      "Default": "Information",
      "Microsoft.AspNetCore": "Warning"
    }
  },
  "AllowedHosts": "*"
}
```

**Ожидаемый вывод:** проект собирается, и обе миграции применяются
к новой базе `practice11.db`:

```bash
dotnet build
dotnet ef database update
```

```text
Build succeeded.
    0 Warning(s)
    0 Error(s)
Applying migration '<штамп>_InitialCreate'.
Applying migration '<штамп>_<миграция варианта>'.
Done.
```

Служебные строки журнала EF Core при применении миграций опущены;
штампы времени — ваши из работы 9. Рядом с проектом появится файл
`practice11.db` с пустыми таблицами.

**Проверка:** сборка успешна без предупреждений; поиск по файлам
проекта не находит `EfPractice09` и `OnConfiguring`; команда
`dotnet ef migrations list` показывает ровно две миграции варианта
и обе помечены как применённые.

![Шаг 2: dotnet ef database update применяет обе миграции к новой базе practice11.db и завершается строкой Done](../../assets/screenshots/4-p11/step02-database-update.png)

**Скриншот.** Фактический прогон: команда `dotnet ef database
update` на новой базе шага 2. На кадре видны две строки
`Applying migration` — `InitialCreate` и миграция варианта —
и завершающая строка `Done.`; служебный журнал EF Core в кадре
опущен, как в блоке ожидаемого вывода выше.

**Если пошло не так:** ошибка вида «не удалось найти контекст» при
команде миграций означает, что пространства имён в `Model.cs`
и файлах миграций разошлись или конструктор класса контекста
не объявлен `public`. Исправьте имена по поиску и повторите команду.
Ошибка «нет строки подключения Catalog» появится только на шаге 3
при старте приложения: проверьте, что секция записана именно
в `appsettings.json` проекта, а не в `appsettings.Development.json`.

### Шаг 3. Описать DTO и добавить конечные точки чтения

**Зачем:** сначала строится чтение. Список, один товар по коду
и поиск показывают контракт API на пустой базе: пустые массивы,
а не ошибки, и честный `404` вместо NullReferenceException.
Обработчики чтения используют `AsNoTracking()` и проекцию в DTO —
тот же приём, что в работе 10, только результат материализации
возвращается в HTTP-ответ.

**Выполните:** создайте рядом с `Program.cs` файл `Dtos.cs`:

```csharp
namespace ApiPractice11;

public record CategoryDto(int Id, string Name);

public record CreateCategoryDto(string Name);

public record ProductDto(
    int Id,
    string Name,
    decimal Price,
    string? Description,
    int CategoryId);

public record CreateProductDto(
    string Name,
    decimal Price,
    string? Description,
    int CategoryId);

public record UpdateProductDto(
    string Name,
    decimal Price,
    string? Description,
    int CategoryId);
```

Имена полей числового и nullable-полей замените по своему варианту:
у строки 2 вместо `Price` и `Description` будут `Price` книги
и её `Genre`. В JSON имена полей записываются с маленькой буквы:
`price`, `description`, `categoryId`.

Содержимое `Program.cs` замените блоком ниже. Обратите внимание
на три вещи: строка подключения читается из конфигурации до
регистрации контекста; `AddDbContext` стоит до построения приложения;
каждый обработчик принимает контекст параметром и создаёт запрос
ровно так же, как в работе 10.

```csharp
using ApiPractice11;
using Microsoft.EntityFrameworkCore;

var builder = WebApplication.CreateBuilder(args);

var connectionString = builder.Configuration.GetConnectionString("Catalog")
    ?? throw new InvalidOperationException(
        "Строка подключения 'Catalog' не найдена.");
builder.Services.AddDbContext<PracticeContext>(options =>
    options.UseSqlite(connectionString));

var app = builder.Build();

app.MapGet("/api/categories", async (PracticeContext db) =>
{
    var categories = await db.Categories
        .AsNoTracking()
        .OrderBy(c => c.Id)
        .Select(c => new CategoryDto(c.Id, c.Name))
        .ToListAsync();
    return Results.Ok(categories);
});

app.MapGet("/api/products", async (PracticeContext db) =>
{
    var products = await db.Products
        .AsNoTracking()
        .OrderBy(p => p.Id)
        .Select(p => new ProductDto(
            p.Id, p.Name, p.Price, p.Description, p.CategoryId))
        .ToListAsync();
    return Results.Ok(products);
});

app.MapGet("/api/products/search", async (
    string? name, PracticeContext db) =>
{
    IQueryable<Product> query = db.Products.AsNoTracking();
    if (!string.IsNullOrWhiteSpace(name))
        query = query.Where(p => p.Name.Contains(name));

    var found = await query
        .OrderBy(p => p.Id)
        .Select(p => new ProductDto(
            p.Id, p.Name, p.Price, p.Description, p.CategoryId))
        .ToListAsync();
    return Results.Ok(found);
});

app.MapGet("/api/products/{id:int}", async (
    int id, PracticeContext db) =>
{
    var product = await db.Products
        .AsNoTracking()
        .Where(p => p.Id == id)
        .Select(p => new ProductDto(
            p.Id, p.Name, p.Price, p.Description, p.CategoryId))
        .FirstOrDefaultAsync();

    return product is null
        ? Results.NotFound($"Товар {id} не найден.")
        : Results.Ok(product);
});

app.Run();
```

Сегмент `search` объявлен до маршрута с кодом, а код принимает
только целые числа из-за ограничения `{id:int}`, поэтому запрос
на поиск не путается с запросом товара. Параметр `name` без
атрибутов обработчик берёт из строки запроса: `/api/products/search?name=SSD`.

Запустите приложение в первом терминале и оставьте его работать
до шага 7. Порт 5180 зафиксирован явно, чтобы команды проверки
были одинаковыми у всей группы:

```bash
dotnet run --urls http://localhost:5180
```

Во втором терминале выполните запросы. В PowerShell используйте
`curl.exe`: слово `curl` там — псевдоним командлета
`Invoke-WebRequest` с другими параметрами. Опция `-w` добавляет
в конец вывода код состояния отдельной строкой, тело при этом
печатается как есть:

```bash
curl.exe -s -w "\nHTTP %{http_code}\n" http://localhost:5180/api/categories
curl.exe -s -w "\nHTTP %{http_code}\n" http://localhost:5180/api/products
curl.exe -s -w "\nHTTP %{http_code}\n" http://localhost:5180/api/products/1
```

**Ожидаемый вывод:**

```text
[]
HTTP 200
[]
HTTP 200
"Товар 1 не найден."
HTTP 404
```

**Проверка:** списки на пустой базе — пустые JSON-массивы с кодом
`200`, а не `404`: коллекция существует, записей в ней пока нет.
Запрос одного товара пока честно отвечает `404` с текстовым телом
в кавычках: так `Results.NotFound` сериализует строку.

![Шаг 3: на пустой базе списки категорий и товаров возвращают пустые массивы с кодом 200, товар с кодом 1 — текстовый ответ с кодом 404](../../assets/screenshots/4-p11/step03-empty-list-404.png)

**Скриншот.** Фактический прогон: три команды `curl`
к работающему API на пустой базе шага 3 (в Windows та же роль
у `curl.exe`). На кадре видны три пары «тело — код состояния»:
пустые массивы с `HTTP 200` у списков и сообщение
«Товар 1 не найден.» с `HTTP 404` у одного товара.

**Если пошло не так:** соединение отклонено — приложение не
запустилось или второй терминал стучится не на тот порт: смотрите
окно первого терминала, там должна быть строка
`Now listening on: http://localhost:5180`. Статус `307` или ошибка
сертификата означает, что приложение запущено без `--urls`
и слушает HTTPS-профиль шаблона: остановите его (`Ctrl+C`)
и запустите командой шага. Статус `404` на самом списке —
сегменты маршрутов не совпадают с командой: у вашего варианта
сегмент может быть не `products`, сверьте его с таблицей вариантов.

### Шаг 4. Добавить POST и наполнить базу через API

**Зачем:** создание — точка, где API впервые пишет в базу.
Обработчик обязан проверить входные данные до сохранения:
пустое имя, нулевую цену и внешний ключ без родителя сервер
отсекает кодом `400`, а не падением с ошибкой базы. Наполнение
через `POST` заодно доказывает, что создание работает восемь раз
подряд на разных данных.

**Выполните:** вставьте перед строкой `app.Run();` обработчики
создания категорий и товаров:

```csharp
app.MapPost("/api/categories", async (
    CreateCategoryDto input, PracticeContext db) =>
{
    if (string.IsNullOrWhiteSpace(input.Name))
        return Results.BadRequest("Название категории обязательно.");

    var category = new Category { Name = input.Name.Trim() };
    db.Categories.Add(category);
    await db.SaveChangesAsync();

    var dto = new CategoryDto(category.Id, category.Name);
    return Results.Created($"/api/categories/{category.Id}", dto);
});

app.MapPost("/api/products", async (
    CreateProductDto input, PracticeContext db) =>
{
    if (string.IsNullOrWhiteSpace(input.Name) || input.Price <= 0)
        return Results.BadRequest(
            "Название обязательно, цена должна быть больше нуля.");

    var categoryExists = await db.Categories
        .AnyAsync(c => c.Id == input.CategoryId);
    if (!categoryExists)
        return Results.BadRequest(
            $"Категории {input.CategoryId} не существует.");

    var product = new Product
    {
        Name = input.Name.Trim(),
        Price = input.Price,
        Description = input.Description,
        CategoryId = input.CategoryId
    };
    db.Products.Add(product);
    await db.SaveChangesAsync();

    var dto = new ProductDto(
        product.Id, product.Name, product.Price,
        product.Description, product.CategoryId);
    return Results.Created($"/api/products/{product.Id}", dto);
});
```

Приложение при сохранении файла не перезапускается само:
остановите его (`Ctrl+C`), соберите и запустите снова командой
шага 3, затем выполните в PowerShell или bash. Сначала две
категории варианта, потом первый товар — с заполненным вторым
полем из работы 9. Опция `-i` показывает заголовки ответа,
в них встроена строка `Location`:

```bash
curl.exe -s -i -X POST http://localhost:5180/api/categories \
  -H "Content-Type: application/json" \
  -d "{\"name\":\"Периферия\"}"
```

*(В PowerShell кавычки вокруг JSON можно не экранировать:
`-d '{"name":"Периферия"}'` — одинарные кавычки PowerShell
передают содержимое буквально. Многострочные команды ниже
в PowerShell продолжаются обратным апострофом (`` ` ``)
в конце строки вместо обратного слэша.)*

**Ожидаемый вывод:**

```text
HTTP/1.1 201 Created
Content-Type: application/json; charset=utf-8
Location: /api/categories/1

{"id":1,"name":"Периферия"}
```

Строки `Date`, `Server` и `Transfer-Encoding` опущены. Вторая
категория и первый товар:

```bash
curl.exe -s -X POST http://localhost:5180/api/categories \
  -H "Content-Type: application/json" \
  -d "{\"name\":\"Накопители\"}"
curl.exe -s -X POST http://localhost:5180/api/products \
  -H "Content-Type: application/json" \
  -d "{\"name\":\"Клавиатура\",\"price\":2490," \
  "\"description\":\"Гарантия 12 месяцев\",\"categoryId\":1}"
```

**Ожидаемый вывод:**

```text
{"id":2,"name":"Накопители"}
{"id":1,"name":"Клавиатура","price":2490,
"description":"Гарантия 12 месяцев","categoryId":1}
```

Остальные шесть товаров варианта отправьте по одному отдельными
командами в том же порядке, что в таблице варианта работы 10:
коды товаров фиксирует порядок вставки, поэтому порядок команд
не переставляйте. Для строки 1 оставшиеся команды выглядят так:

```bash
curl.exe -s -X POST http://localhost:5180/api/products \
  -H "Content-Type: application/json" \
  -d "{\"name\":\"Мышь\",\"price\":1490,\"description\":null,\"categoryId\":1}"
curl.exe -s -X POST http://localhost:5180/api/products \
  -H "Content-Type: application/json" \
  -d "{\"name\":\"Монитор\"," \
  "\"price\":12990,\"description\":null,\"categoryId\":1}"
curl.exe -s -X POST http://localhost:5180/api/products \
  -H "Content-Type: application/json" \
  -d "{\"name\":\"SSD 512 ГБ\"," \
  "\"price\":3990,\"description\":null,\"categoryId\":2}"
curl.exe -s -X POST http://localhost:5180/api/products \
  -H "Content-Type: application/json" \
  -d "{\"name\":\"Флеш-накопитель\"," \
  "\"price\":790,\"description\":null,\"categoryId\":2}"
curl.exe -s -X POST http://localhost:5180/api/products \
  -H "Content-Type: application/json" \
  -d "{\"name\":\"Жёсткий диск 1 ТБ\"," \
  "\"price\":5490,\"description\":null,\"categoryId\":2}"
curl.exe -s -X POST http://localhost:5180/api/products \
  -H "Content-Type: application/json" \
  -d "{\"name\":\"Веб-камера\"," \
  "\"price\":2990,\"description\":null,\"categoryId\":1}"
```

Каждая команда печатает созданный DTO с очередным кодом от 2 до 7.
Имена полей JSON и значения берите из своей строки таблицы
вариантов: числовое поле называется как в DTO, у всех товаров,
кроме первого, второе поле равно `null`, а `categoryId` — 1 или 2
по привязке из работы 10.

Затем проверьте список целиком:

```bash
curl.exe -s http://localhost:5180/api/products
```

**Ожидаемый вывод:** один JSON-массив из семи объектов в порядке
кодов. В терминале массив печатается одной строкой; у строки 1
он разбит по объектам для читаемости:

```text
[
  {"id":1,"name":"Клавиатура","price":2490.0,
   "description":"Гарантия 12 месяцев","categoryId":1},
  {"id":2,"name":"Мышь","price":1490.0,
   "description":null,"categoryId":1},
  {"id":3,"name":"Монитор","price":12990.0,
   "description":null,"categoryId":1},
  {"id":4,"name":"SSD 512 ГБ","price":3990.0,
   "description":null,"categoryId":2},
  {"id":5,"name":"Флеш-накопитель","price":790.0,
   "description":null,"categoryId":2},
  {"id":6,"name":"Жёсткий диск 1 ТБ","price":5490.0,
   "description":null,"categoryId":2},
  {"id":7,"name":"Веб-камера","price":2990.0,
   "description":null,"categoryId":1}
]
```

Цены в ответе списка заканчиваются суффиксом `.0`. Это не ошибка:
провайдер SQLite хранит `decimal` текстовым столбцом и читает
значение обратно с десятичной частью, а DTO в ответе `POST` строится
из памяти до перечитывания, поэтому там цена целая.

**Проверка:** каждая команда `POST` вернула код `201` и DTO
с очередным кодом; в списке ровно семь объектов, коды идут от 1
до 7, у первого товара заполнено второе поле варианта. Пересчитайте
список по таблице варианта: имена, цены и привязки к категориям
обязаны совпасть запись в запись.

![Шаг 4: POST категории с опцией -i возвращает статус 201 Created, заголовок Location: /api/categories/1 и тело с созданной категорией](../../assets/screenshots/4-p11/step04-post-category-201.png)

**Скриншот.** Фактический прогон: первый `POST`
категории с опцией `-i` на шаге 4. На кадре видны статус
`201 Created`, заголовок `Location: /api/categories/1`
и тело ответа `{"id":1,"name":"Периферия"}` одной строкой ниже.

**Если пошло не так:** статус `400` с телом про отсутствующую
категорию на корректной записи означает, что категории на шаге ещё
не созданы или порядок команд нарушен: сначала обе категории,
потом товары. Статус `415` — не передан заголовок
`Content-Type: application/json`: без него сервер не читает тело.
Поле `price` не распознано и цена пришла нулём — имя поля JSON
не совпадает с DTO вашего варианта, сверьте регистр и название
числового поля по таблице вариантов.

### Шаг 5. Изменить товар через PUT и проверить отказы POST

**Зачем:** изменение целиком — это `PUT`: клиент присылает все
поля записи, сервер находит сущность обычным отслеживаемым
запросом, а не `AsNoTracking`, присваивает поля и сохраняет.
Здесь же проверяются отказы создания: неверный вход обязан
отсекаться до сохранения, и база при этом не меняется.

**Выполните:** вставьте перед строкой `app.Run();` обработчик
изменения:

```csharp
app.MapPut("/api/products/{id:int}", async (
    int id, UpdateProductDto input, PracticeContext db) =>
{
    if (string.IsNullOrWhiteSpace(input.Name) || input.Price <= 0)
        return Results.BadRequest(
            "Название обязательно, цена должна быть больше нуля.");

    var product = await db.Products.FirstOrDefaultAsync(p => p.Id == id);
    if (product is null)
        return Results.NotFound($"Товар {id} не найден.");

    var categoryExists = await db.Categories
        .AnyAsync(c => c.Id == input.CategoryId);
    if (!categoryExists)
        return Results.BadRequest(
            $"Категории {input.CategoryId} не существует.");

    product.Name = input.Name.Trim();
    product.Price = input.Price;
    product.Description = input.Description;
    product.CategoryId = input.CategoryId;
    await db.SaveChangesAsync();

    return Results.NoContent();
});
```

Перезапустите приложение, затем выполните четыре проверки
подряд. Вторая запись списка у строки 1 — «Мышь» за 1490:
правило варианта — поднять её цену на 100 и заполнить второе
поле значением из работы 9.

```bash
curl.exe -s -w "\nHTTP %{http_code}\n" \
  -X PUT http://localhost:5180/api/products/2 \
  -H "Content-Type: application/json" \
  -d "{\"name\":\"Мышь\",\"price\":1590," \
  "\"description\":\"Гарантия 12 месяцев\",\"categoryId\":1}"
curl.exe -s http://localhost:5180/api/products/2
curl.exe -s -w "\nHTTP %{http_code}\n" \
  -X POST http://localhost:5180/api/products \
  -H "Content-Type: application/json" \
  -d "{\"name\":\"Тест\",\"price\":100,\"description\":null,\"categoryId\":999}"
curl.exe -s -w "\nHTTP %{http_code}\n" \
  -X POST http://localhost:5180/api/products \
  -H "Content-Type: application/json" \
  -d "{\"name\":\"Тест\",\"price\":0,\"description\":null,\"categoryId\":1}"
curl.exe -s -w "\nHTTP %{http_code}\n" \
  -X PUT http://localhost:5180/api/products/999 \
  -H "Content-Type: application/json" \
  -d "{\"name\":\"Тест\",\"price\":100,\"description\":null,\"categoryId\":1}"
```

**Ожидаемый вывод:**

```text
HTTP 204
{"id":2,"name":"Мышь","price":1590.0,
"description":"Гарантия 12 месяцев","categoryId":1}
"Категории 999 не существует."
HTTP 400
"Название обязательно, цена должна быть больше нуля."
HTTP 400
"Товар 999 не найден."
HTTP 404
```

**Проверка:** успешный `PUT` печатает только код `204`, тело
пустое, а следующий `GET` показывает новую цену и заполненное
второе поле. Оба отказа `POST` вернули `400`, `PUT` несуществующего
кода — `404`. Список товаров после шагов 5–6 по-прежнему содержит
семь записей: отказы создания ничего не записали. Проверьте
командой шага 4 и пересчитайте объекты в массиве.

![Шаг 5: PUT товара 2 возвращает код 204, GET показывает цену 1590.0, отказы POST с категорией 999 и ценой 0 возвращают 400, PUT товара 999 — 404](../../assets/screenshots/4-p11/step05-put-204-checks.png)

**Скриншот.** Фактический прогон: команды `PUT` и проверок
отказов шага 5 по порядку. На кадре видны код `204`
успешного `PUT`, обновлённый DTO второй записи с ценой
`1590.0` следом за ним и два ответа `400` с текстовыми
сообщениями об ошибках входа.

**Если пошло не так:** `PUT` вернул `200` или тело DTO — обработчик
возвращает `Results.Ok(product)` вместо `Results.NoContent()`:
контракт занятия требует пустого тела при успешном изменении.
Изменение не сохранилось при коде `204` — сущность получена
запросом с `AsNoTracking()`: контекст изменений не отслеживает
и команду `UPDATE` не строит, это различие из лекции 5, раздел 6.
Отказ `POST` вернул `201` — проверка пропущена: убедитесь, что
условия стоят до `db.Products.Add(...)`, а не после сохранения.

### Шаг 6. Проверить поиск и удалить товар через DELETE

**Зачем:** поиск уже объявлен на шаге 3 как `GET` с параметром
`name`, здесь он проверяется на наполненной базе. Удаление
замыкает жизненный цикл записи: `DELETE` находит сущность,
удаляет её и возвращает `204`, а повторное обращение к тому
же коду дважды даёт `404` — сначала на `GET`, потом на самом
`DELETE`. Именно эта пара ответов отличает «записи нет»
от «запрос не выполнен».

**Выполните:** вставьте перед строкой `app.Run();` обработчик
удаления:

```csharp
app.MapDelete("/api/products/{id:int}", async (
    int id, PracticeContext db) =>
{
    var product = await db.Products.FirstOrDefaultAsync(p => p.Id == id);
    if (product is null)
        return Results.NotFound($"Товар {id} не найден.");

    db.Products.Remove(product);
    await db.SaveChangesAsync();

    return Results.NoContent();
});
```

Перезапустите приложение. Фрагмент поиска берите из своей строки
варианта работы 10, у строки 1 это `SSD`. В запросе с пробелом
фрагмент пишется как есть внутри кавычек всего адреса:

```bash
curl.exe -s "http://localhost:5180/api/products/search?name=SSD"
curl.exe -s "http://localhost:5180/api/products/search?name=Телевизор"
curl.exe -s -w "\nHTTP %{http_code}\n" -X DELETE \
  http://localhost:5180/api/products/7
curl.exe -s -w "\nHTTP %{http_code}\n" http://localhost:5180/api/products/7
curl.exe -s -w "\nHTTP %{http_code}\n" -X DELETE \
  http://localhost:5180/api/products/7
```

**Ожидаемый вывод:**

```text
[{"id":4,"name":"SSD 512 ГБ","price":3990.0,"description":null,"categoryId":2}]
[]
HTTP 204
"Товар 7 не найден."
HTTP 404
"Товар 7 не найден."
HTTP 404
```

**Проверка:** поиск по фрагменту вернул ровно те записи варианта,
чьё имя содержит фрагмент; поиск несуществующего слова — пустой
массив с кодом `200`, а не ошибку. Удаление вернуло `204`,
следующий `GET` к тому же коду — `404`, повторный `DELETE` — тоже
`404`: запись удалена ровно один раз. Список товаров теперь
содержит шесть записей, кодов 1–6.

![Шаг 6: поиск по фрагменту SSD находит один товар, по слову Телевизор — пустой массив, DELETE товара 7 возвращает 204, повторные GET и DELETE — 404](../../assets/screenshots/4-p11/step06-search-delete.png)

**Скриншот.** Фактический прогон: команды поиска и удаления
шага 6 на наполненной базе. На кадре видны массив поиска
по `SSD`, пустой массив по слову «Телевизор», код `204`
удаления товара 7 и оба ответа `404` подряд следом.
В кадре этого прогона (Linux `curl`) фрагмент «Телевизор»
записан в percent-кодировке
`%D0%A2%D0%B5%D0%BB%D0%B5%D0%B2%D0%B8%D0%B7%D0%BE%D1%80`:
Kestrel отклоняет открытую кириллицу в строке запроса
кодом `400` с пустым телом.

**Если пошло не так:** поиск вернул все семь записей — параметр
`name` не дошёл до обработчика: адрес собран без `?name=` или
фрагмент содержит пробел вне кавычек. Поиск с русским
фрагментом в адресе вернул пустой ответ и код `400` —
клиент отправил открытую кириллицу в строке запроса:
запишите фрагмент в percent-кодировке (для слова
«Телевизор» это `%D0%A2%D0%B5%D0%BB%D0%B5%D0%B2%D0%B8%D0%B7%D0%BE%D1%80`)
и повторите запрос. Поиск вернул `404` — сегмент
`search` объявлен после маршрута `{id:int}` в вашем коде, хотя
ограничение типа обязано было развести адреса: порядок объявления
не трогайте, маршруты чтения уже стоят в правильном порядке
на шаге 3. Повторный `DELETE` вернул `204` — проверка
`product is null` потеряна при вставке обработчика.

### Шаг 7. Пересобрать базу с нуля, наполнить заново и оформить отчёт

**Зачем:** последний приём отделяет воспроизводимую схему
от файла базы на конкретной машине. Новая пустая база, те же
две миграции, те же восемь команд `POST` из шага 4 — и каталог
возвращается в исходные семь записей, хотя на шаге 6 одна запись
была удалена, а другая изменена.

**Выполните:** остановите приложение (`Ctrl+C` в первом терминале),
удалите файл базы и примените миграции заново (в PowerShell вместо
`rm` используйте `Remove-Item practice11.db`):

```bash
rm practice11.db
dotnet ef database update
dotnet run --urls http://localhost:5180
```

**Ожидаемый вывод:**

```text
Applying migration '<штамп>_InitialCreate'.
Applying migration '<штамп>_<миграция варианта>'.
Done.
```

Приложение стартует и слушает порт 5180. Во втором терминале
повторите команды создания из шага 4 дословно: сначала две
категории (`POST` вернёт коды 1 и 2), затем семь товаров
в порядке таблицы варианта (`POST` вернёт коды 1–7 и второе поле
первого товара из работы 9). Затем финальная проверка каталога
и одного товара поисковым запросом:

```bash
curl.exe -s http://localhost:5180/api/products
curl.exe -s "http://localhost:5180/api/products/search?name=SSD"
```

**Ожидаемый вывод:** тот же массив из семи объектов, что после
шага 4, и один найденный объект поиска. Цены второго товара после
пересборки снова исходные из таблицы варианта: изменение шага 5
жило только в старой базе и в сборку не входит.

Заполните `report.md` рядом с проектом: номер варианта; вывод
шага 3 на пустой базе; ответ первого `POST` категории со строкой
`Location` и ответ первого `POST` товара; четыре строки состояния
шага 5; ответы шага 6; финальный массив шага 7; три фразы своими
словами о том, чем DTO отличается от сущности в ответе API,
почему успешное изменение возвращает `204` без тела и что
произойдёт, если строку подключения оставить в коде контекста
вместо `appsettings.json`.

**Проверка:** после пересборки `GET /api/products` возвращает
ровно семь объектов с кодами 1–7, поиск по фрагменту варианта
находит те же записи, что на шаге 6. В отчёте лежат выводы
шагов 3, 5, 6 и 7. Приложение остановите; файл базы `practice11.db`
в сдачу не входит.

> **Скриншот отсутствует:** отдельный кадр чистой пересборки
> при подготовке не сохранялся; доказательство — тот же массив
> из семи объектов после удаления файла базы. Свой кадр при
> желании снимается со второго терминала после команды списка.

**Если пошло не так:** после удаления базы приложение падает
на первом запросе с ошибкой о несуществующей таблице — пропущена
команда `dotnet ef database update` на этом шаге: удаление файла
схему само не восстанавливает. Категории при повторном наполнении
получили коды не 1 и 2 — старая база не была удалена или приложение
не было остановлено при удалении файла: остановите сервер,
повторите шаг с начала. В сдаче остался файл `practice11.db` —
уберите его из папки сдачи: проверяющий применит миграции
к своей чистой базе и повторит проверки.

## Варианты заданий

Номер варианта соответствует номеру бригады в журнале. Общий
контракт один для всех строк: классы, `DbSet`, числовое поле,
nullable-поле и вторая миграция берутся из строки того же номера
в работе 9; два родителя, семь детей, их значения, привязки
к родителям и фрагмент поиска — из строки того же номера
в работе 10. Модель и миграции API не меняет. Различия строк
задают только имена и данные:

1. Сегменты маршрутов: `products` в примерах заменяется строкой
   из `DbSet` дочерней сущности в нижнем регистре (`books`,
   `employees`, `students` и так далее), `categories` — строкой
   из `DbSet` родителя. Маршрут товара по коду, поиска, создания,
   изменения и удаления наследует сегмент детей.
2. DTO: имена классов остаются `ProductDto`, `CreateProductDto`
   и `UpdateProductDto`, а свойства `Price` и `Description`
   заменяются числовым и nullable-полями своего варианта.
   В JSON поля читаются в нижнем регистре: `salary`, `genre`,
   `contractPrice` и так далее.
3. Наполнение шага 4: категории создаются в порядке родителей
   из работы 10 и получают коды 1 и 2; товары создаются строго
   в порядке записи таблицы варианта и получают коды 1–7;
   `categoryId` каждого товара равен 1 или 2 по привязке
   в скобках работы 10; второе поле заполнено только у первого
   товара — значением из строки работы 9, у остальных `null`.
4. Проверка шага 5: второй товар изменён по правилу «цена
   исходная плюс 100», имя и привязка прежние, второе поле
   получает значение из работы 9. Проверка шага 6: фрагмент
   поиска и позиция удаляемого товара — из строки варианта:
   по фрагменту поиск обязан найти записи, чьи имена его
   содержат, удаляется товар с кодом 7.

Приёмка у всех вариантов одна по форме: финальный массив шага 7
печатает ровно семь объектов в порядке кодов с именами, ценами
и привязками своего варианта; `POST` с `categoryId` 999 и ценой 0
возвращают `400`; `GET`, `PUT` и `DELETE` несуществующего кода 999
возвращают `404`; поиск по слову «Телевизор» возвращает пустой
массив у всех вариантов.

| № | Маршруты: родители; дети | DTO-поля: числовое; nullable | Первое создание: категория; товар | Поиск: фрагмент |
|---|---|---|---|---|
| 1 | categories; products | Price; Description | Периферия; Клавиатура (`price` 2490, `description` «Гарантия 12 месяцев») | SSD |
| 2 | authors; books | Price; Genre | М. Ю. Лермонтов; Герой нашего времени | Капитан |
| 3 | departments; employees | Salary; Location | Учебный отдел; А. В. Петрова | Сидоров |
| 4 | suppliers; parts | Cost; Description | Поставщик «Вектор»; Кабель HDMI | Кабель |
| 5 | coursecategories; courses | Price; Description | Программирование; Основы C# | данных |
| 6 | studygroups; students | ContractPrice; Note | ИБ-243; Д. И. Соколов | Лебедева |
| 7 | warehouses; devices | PurchasePrice; Placement | Склад 1; Принтер лазерный | Принтер |
| 8 | clients; orders | Total; Comment | Компания «Север»; Заказ № 101 | 103 |
| 9 | librarybranches; readers | AnnualFee; Note | Центральная библиотека; С. А. Миронова | Соколова |
| 10 | roomcategories; rooms | NightPrice; Description | Стандарт; Номер 205 | 205 |
| 11 | studios; films | TicketPrice; Genre | Студия «Луч»; Тихая гавань | Тихая |
| 12 | faculties; disciplines | CoursePrice; Description | Информационные системы; Базы данных | Базы |
| 13 | clinicdepartments; services | AppointmentPrice; Description | Терапия; Приём терапевта | Приём |
| 14 | carcategories; cars | HourPrice; Description | Легковые; Седан эконом | Седан |
| 15 | ticketcategories; tickets | TicketPrice; Description | Взрослый; Билет в музей | Билет |

В строке 8 фрагмент `103` находит только «Заказ № 103»: поиск
идёт по части имени, а не по коду записи. В строке 6 фрагмент
`Лебедева` находит запись второго родителя по фамилии, а не
по группе.

## Эталон для преподавателя

Ниже — строка 1 таблицы вариантов: файлы `Dtos.cs` и `Program.cs`
после шага 6, `Model.cs` — финальная модель работы 9 с конструктором
контекста из шага 2. Для остальных строк меняются только имена
классов, `DbSet`, полей, сегментов маршрутов и значения по правилам
раздела вариантов. Эталон проверен на SDK 10.0.402 с пакетами
EF Core 10.0.16: сборка без предупреждений; на пустой базе списки
возвращают `[]`, запрос товара — `404`; создание категорий
и семи товаров возвращает `201` с заголовком `Location`, список
содержит семь объектов; `PUT` второго товара возвращает `204`
и меняет цену; `POST` с категорией 999 и ценой 0 возвращает `400`;
поиск по фрагменту находит записи варианта, по слову «Телевизор» —
пустой массив; `DELETE` кода 7 возвращает `204`, повторные `GET`
и `DELETE` — `404`; после удаления базы и повторного применения
миграций повторное наполнение даёт те же семь записей.

```csharp
namespace ApiPractice11;

public record CategoryDto(int Id, string Name);

public record CreateCategoryDto(string Name);

public record ProductDto(
    int Id,
    string Name,
    decimal Price,
    string? Description,
    int CategoryId);

public record CreateProductDto(
    string Name,
    decimal Price,
    string? Description,
    int CategoryId);

public record UpdateProductDto(
    string Name,
    decimal Price,
    string? Description,
    int CategoryId);
```

```csharp
using ApiPractice11;
using Microsoft.EntityFrameworkCore;

var builder = WebApplication.CreateBuilder(args);

var connectionString = builder.Configuration.GetConnectionString("Catalog")
    ?? throw new InvalidOperationException(
        "Строка подключения 'Catalog' не найдена.");
builder.Services.AddDbContext<PracticeContext>(options =>
    options.UseSqlite(connectionString));

var app = builder.Build();

app.MapGet("/api/categories", async (PracticeContext db) =>
{
    var categories = await db.Categories
        .AsNoTracking()
        .OrderBy(c => c.Id)
        .Select(c => new CategoryDto(c.Id, c.Name))
        .ToListAsync();
    return Results.Ok(categories);
});

app.MapPost("/api/categories", async (
    CreateCategoryDto input, PracticeContext db) =>
{
    if (string.IsNullOrWhiteSpace(input.Name))
        return Results.BadRequest("Название категории обязательно.");

    var category = new Category { Name = input.Name.Trim() };
    db.Categories.Add(category);
    await db.SaveChangesAsync();

    var dto = new CategoryDto(category.Id, category.Name);
    return Results.Created($"/api/categories/{category.Id}", dto);
});

app.MapGet("/api/products", async (PracticeContext db) =>
{
    var products = await db.Products
        .AsNoTracking()
        .OrderBy(p => p.Id)
        .Select(p => new ProductDto(
            p.Id, p.Name, p.Price, p.Description, p.CategoryId))
        .ToListAsync();
    return Results.Ok(products);
});

app.MapGet("/api/products/search", async (
    string? name, PracticeContext db) =>
{
    IQueryable<Product> query = db.Products.AsNoTracking();
    if (!string.IsNullOrWhiteSpace(name))
        query = query.Where(p => p.Name.Contains(name));

    var found = await query
        .OrderBy(p => p.Id)
        .Select(p => new ProductDto(
            p.Id, p.Name, p.Price, p.Description, p.CategoryId))
        .ToListAsync();
    return Results.Ok(found);
});

app.MapGet("/api/products/{id:int}", async (
    int id, PracticeContext db) =>
{
    var product = await db.Products
        .AsNoTracking()
        .Where(p => p.Id == id)
        .Select(p => new ProductDto(
            p.Id, p.Name, p.Price, p.Description, p.CategoryId))
        .FirstOrDefaultAsync();

    return product is null
        ? Results.NotFound($"Товар {id} не найден.")
        : Results.Ok(product);
});

app.MapPost("/api/products", async (
    CreateProductDto input, PracticeContext db) =>
{
    if (string.IsNullOrWhiteSpace(input.Name) || input.Price <= 0)
        return Results.BadRequest(
            "Название обязательно, цена должна быть больше нуля.");

    var categoryExists = await db.Categories
        .AnyAsync(c => c.Id == input.CategoryId);
    if (!categoryExists)
        return Results.BadRequest(
            $"Категории {input.CategoryId} не существует.");

    var product = new Product
    {
        Name = input.Name.Trim(),
        Price = input.Price,
        Description = input.Description,
        CategoryId = input.CategoryId
    };
    db.Products.Add(product);
    await db.SaveChangesAsync();

    var dto = new ProductDto(
        product.Id, product.Name, product.Price,
        product.Description, product.CategoryId);
    return Results.Created($"/api/products/{product.Id}", dto);
});

app.MapPut("/api/products/{id:int}", async (
    int id, UpdateProductDto input, PracticeContext db) =>
{
    if (string.IsNullOrWhiteSpace(input.Name) || input.Price <= 0)
        return Results.BadRequest(
            "Название обязательно, цена должна быть больше нуля.");

    var product = await db.Products.FirstOrDefaultAsync(p => p.Id == id);
    if (product is null)
        return Results.NotFound($"Товар {id} не найден.");

    var categoryExists = await db.Categories
        .AnyAsync(c => c.Id == input.CategoryId);
    if (!categoryExists)
        return Results.BadRequest(
            $"Категории {input.CategoryId} не существует.");

    product.Name = input.Name.Trim();
    product.Price = input.Price;
    product.Description = input.Description;
    product.CategoryId = input.CategoryId;
    await db.SaveChangesAsync();

    return Results.NoContent();
});

app.MapDelete("/api/products/{id:int}", async (
    int id, PracticeContext db) =>
{
    var product = await db.Products.FirstOrDefaultAsync(p => p.Id == id);
    if (product is null)
        return Results.NotFound($"Товар {id} не найден.");

    db.Products.Remove(product);
    await db.SaveChangesAsync();

    return Results.NoContent();
});

app.Run();
```

## Критерии оценки

| Критерий | Баллы | Как проверить |
|---|---|---|
| Проект `ApiPractice11` создан шаблоном `webapi`, пакеты Sqlite и Design версии 10.0.16, инструмент `dotnet-ef` той же версии, сборка без предупреждений | 10 | `dotnet list package` показывает обе ссылки 10.0.16, `dotnet ef --version` — 10.0.16, `dotnet build` без предупреждений |
| Модель и миграции перенесены из работы 9 без изменения схемы: две миграции применены, контекст получает параметры конструктора, строка `Catalog` лежит в `appsettings.json`, слова `EfPractice09` и `OnConfiguring` в проекте нет | 20 | `dotnet ef migrations list` — ровно две миграции варианта; поиск по проекту не находит старых имён и `Data Source=` в коде `Model.cs` |
| Чтение: `GET` списков, одного товара по коду и поиска работают по контракту, на пустой базе списки пустые с кодом `200`, несуществующий код — `404`, ответы содержат только поля DTO | 15 | Вывод шага 3 в отчёте совпадает с эталоном формы; в ответах нет вложенной категории и коллекции товаров |
| Создание: `POST` категорий и семи товаров варианта возвращают `201` с заголовком `Location` и DTO с кодом, список после наполнения содержит семь объектов в порядке кодов с привязками варианта | 15 | Отчёт хранит заголовок `Location` первого `POST` и финальный массив шага 7; пересчёт по таблице варианта совпадает |
| Изменение и отказы входа: `PUT` второго товара возвращает `204` и меняет цену на исходную плюс 100, повторный `GET` показывает новое значение; `POST` с категорией 999 и ценой 0 возвращает `400`, `PUT` кода 999 — `404`, база при отказах не меняется | 15 | Вывод шага 5 в отчёте содержит `204`, обновлённый DTO и два ответа `400`; число записей в списке не изменилось |
| Поиск и удаление: поиск по фрагменту варианта находит записи с фрагментом в имени, по слову «Телевизор» — пустой массив; `DELETE` кода 7 возвращает `204`, повторные `GET` и `DELETE` того же кода — `404` | 15 | Вывод шага 6 в отчёте содержит массив поиска, код `204` и оба `404` подряд |
| Пересборка с нуля и отчёт: после удаления базы миграции применяются заново, повторное наполнение даёт те же семь записей, `report.md` полон, файл базы в сдачу не включён | 10 | Финальный массив шага 7 совпадает с пересчётом по варианту; в отчёте есть выводы шагов 3, 5, 6, 7 и три фразы; `practice11.db` в сдачу не включён |

## Контрольные вопросы

1. Чем DTO в ответе API отличается от сущности EF Core на примере
   товара с навигацией `Category`? Что лишнего или опасного
   уехало бы клиенту вместе с сущностью?
2. Почему успешное создание возвращает `201` с заголовком
   `Location`, а успешное изменение и удаление — `204` без тела?
   Какой код вернёт повторное удаление того же товара и почему?
3. Как контекст базы данных попадает в обработчик API и чем его
   время жизни отличается от контекста в консольной программе
   работ 9–10? Что сломается, если контекст создать один
   на всё приложение?
4. Почему обработчик изменения читает сущность без
   `AsNoTracking()`, а обработчики чтения — с ним? Какой симптом
   выдаст перепутанный вариант на шаге 5?
5. Где лежит строка подключения в API-проекте и что произойдёт
   при её отсутствии в `appsettings.json`? Почему для SQLite
   строку можно держать в файле конфигурации открыто, а для
   серверной базы так делать нельзя?
6. Запрос `GET /api/products/search?name=SSD` не падает на товаре
   с кодом из адреса, хотя маршрут `{id:int}` объявлен следом.
   Какие два механизма разводят эти адреса и что произойдёт
   с поиском, если убрать оба?

## Требования к репозиторию

Сдаётся папка проекта `ApiPractice11` целиком: `Model.cs`,
`Dtos.cs`, `Program.cs`, файл проекта `ApiPractice11.csproj`,
файл `appsettings.json` и каталог `Migrations` с двумя миграциями
из работы 9. Рядом с папкой проекта лежит `report.md`: номер
варианта, выводы шагов 3, 5, 6 и 7, три фразы-вывода. Файл базы
`practice11.db`, папки `bin` и `obj` в сдачу не включаются:
схему проверяющий применит своими командами к чистой базе
и повторит проверки состояния. Строка подключения одна —
`Data Source=practice11.db` в секции `ConnectionStrings`
с именем `Catalog`, секретов в ней нет; в коде `Model.cs`
строки подключения больше нет, поиск по файлу обязан вернуть
пустой результат.

## Материалы

- ОЛ 1. Белугина С. В. Разработка программных модулей программного
  обеспечения для компьютерных систем. Прикладное программирование. —
  4-е издание, стереотипное. — Санкт-Петербург: Лань, 2023. —
  ISBN 978-5-507-46061-8. Для занятия нужны разделы о разработке
  модулей с доступом к данным: сначала модель предметной области,
  затем программный модуль поверх неё.
- ИР 4. Документация ASP.NET Core (Microsoft Learn).
  https://learn.microsoft.com/ru-ru/aspnet/core/ — использованы
  страницы о минимальных API и маршрутах с обработчиками:
  https://learn.microsoft.com/ru-ru/aspnet/core/fundamentals/minimal-apis
- ИР 3. Документация Entity Framework Core (Microsoft Learn).
  https://learn.microsoft.com/ru-ru/ef/core/ — страница о строках
  подключения в ASP.NET Core и чтении их из конфигурации:
  https://learn.microsoft.com/ru-ru/ef/core/miscellaneous/connection-strings
- Лекция 5 «ORM и Entity Framework Core: Code First, миграции,
  запросы» и практические работы 9–10 в папке `course/chapter-04/`
  этого курса: контекст, миграции и запросы оттуда здесь переносятся
  в веб-проект без изменения схемы.

Домашнее задание: ИР 4 — добавить в API один метод поиска по части
имени родителя: запрос вида `GET /api/products/search-by-parent?parent=<фрагмент>`
возвращает товары, чья категория содержит фрагмент, пустой фрагмент
даёт весь список, отсутствие совпадений — пустой массив с кодом
`200`. Следующее занятие — практическая работа 12: комплексная
практика с клиентским приложением, этим API и базой данных.
