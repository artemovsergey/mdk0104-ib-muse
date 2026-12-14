---
id: "2-l3"
kind: lecture
number: 6
title: "Классы, наследование, интерфейсы и обработка исключений"
hours: 2
prerequisites: ["1-s1"]
outcomes: ["ПК 1.2", "ОК 1"]
sources: ["ОЛ 1", "ОЛ 2", "ИР 2"]
file: "course/chapter-02/lecture-03.md"
presentation: "course/chapter-02/presentation-03.md"
planned: false
---

# Классы, наследование, интерфейсы и обработка исключений

**Цель лекции:** после занятия вы сможете описать предметную область
модуля собственным классом с состоянием, поведением и конструктором,
строить иерархию наследования с виртуальными и абстрактными методами,
формулировать контракт интерфейсом и обоснованно выбрасывать и
перехватывать исключения вместо проверки каждого вызова вручную.

**Аудитория:** группа ИБ-243, третий курс, пятый семестр. На занятии 5
вы собирали калькулятор: значения жили в отдельных переменных, а разбор
ошибок ввода шёл через `TryParse`. Здесь те же значения переедут внутрь
классов предметной области. Конструкторы, свойства и модификаторы
доступа вы отработаете на практике 3 (занятие 7), иерархии и интерфейсы —
на практике 4 (занятие 8), исключения в объектной модели — на практике 5
(занятие 9).

## План лекции

1. Зачем группировать значения в объект предметной области.
2. Свойства, конструктор и методы: из чего собран класс.
3. Общий предок, вызов конструктора предка и свои свойства наследника.
4. Виртуальный вызов через базовый тип и запрет абстрактного предка.
5. Контракт способности и проверка принадлежности к интерфейсу.
6. Выброс и перехват исключений по типам.
7. Выбор между наследованием, интерфейсом, абстрактным классом
   и исключением под конкретную задачу.

## 1. От отдельных переменных — к объекту предметной области

Калькулятор из самостоятельной работы 1 работал, пока вся программа
помещалась на одном экране. Предметная область склада устроена иначе:
у каждого устройства есть название, цена и остаток, а операции над
ними повторяются для каждого вида техники. Что сломается при таком
устройстве кода? Добавление третьего устройства потребует трёх новых
переменных и копии всех операций, а правило «цена не бывает
отрицательной» придётся повторять в каждом месте, где цену меняют.

Посмотрите на наивную версию учёта двух устройств:

```csharp
string laptopName = "Ноутбук Lenovo";
decimal laptopPrice = 64990m;
int laptopStock = 4;
string printerName = "Принтер HP";
decimal printerPrice = 18990m;
int printerStock = 7;

decimal laptopTotal = laptopPrice * laptopStock;
decimal printerTotal = printerPrice * printerStock;
Console.WriteLine(
    $"{laptopName}: {laptopStock} шт., сумма {laptopTotal} руб.");
Console.WriteLine(
    $"{printerName}: {printerStock} шт., сумма {printerTotal} руб.");
```

```text
$ dotnet run
Ноутбук Lenovo: 4 шт., сумма 259960 руб.
Принтер HP: 7 шт., сумма 132930 руб.
```

Вывод верный, и в этом ловушка примера. Проблема не в выводе, а в том,
что компилятор не знает: имя, цена и остаток ноутбука связаны между
собой. Тип переменной `laptopPrice` — просто `decimal`. Ничто не мешает
присвоить в него остаток, а в `laptopStock` — цену, и программа
соберётся без ошибок, хотя смысл значений разрушен.

**Идея.** Класс (class) — описание типа, который группирует состояние
и поведение одной предметной сущности. Состояние хранится в свойствах
и полях, поведение — в методах, начальные значения задаёт конструктор.
Объект, он же экземпляр (instance), — значение этого типа, созданное
оператором `new`. Объявление класса объект не создаёт: оно только
описывает, какими будут все будущие объекты.

Класс в C# — ссылочный тип, и это вы уже встречали на занятии 1
в разделе о двух семьях типов. Переменная класса хранит ссылку на
объект, а сам объект живёт в управляемой памяти отдельно. Поэтому
присваивание `var same = laptop;` копирует ссылку, а не содержимое:
две переменные начинают смотреть на один объект, и изменение через
одну видно через другую. У каждого объекта своё состояние: два
устройства с одинаковым именем остаются разными объектами.

**Типичная ошибка.** Студент пишет объявление класса и ждёт, что
программа начнёт работать с устройством. Без `new` объекта нет, есть
только описание типа. Симптом простой: в коде нечего передать в
вывод и нечего менять, потому что переменная типа класса ещё не
получила ссылку ни на один объект.

**Проверьте себя.** Чем объявление класса отличается от создания
объекта? Что произойдёт, если присвоить переменную одного объекта
другой переменной и изменить цену через вторую?

Ответ: объявление класса описывает тип, а `new` создаёт экземпляр
с собственным состоянием. Присваивание копирует ссылку на тот же
объект, поэтому изменение через вторую переменную видно и через
первую: объект один, ссылок две.

## 2. Анатомия класса: свойства, конструктор и методы

Сгруппировать значения в класс — полдела. Остаётся вторая опасность:
значение цены теперь лежит в объекте, но любой внешний код может
записать туда отрицательное число одной строкой. Границу ставит
инкапсуляция (encapsulation) — правило «состояние закрыто снаружи,
доступ к нему идёт только через методы класса». Тогда класс сам
гарантирует, что его значения остаются осмысленными.

**Идея.** Свойство (property) — пара операций `get` и `set` за именем
значения: снаружи свойство читается почти как поле, а внутри работает
метод. Конструктор — специальный метод, который отрабатывает при
создании объекта оператором `new` и задаёт начальное состояние.
Модификатор доступа перед членом решает, кто вправе этот член видеть
и менять:

| Модификатор | Кто видит член |
|---|---|
| `public` | Любой код программы |
| `private` | Только члены своего класса |
| `protected` | Свой класс и наследники (раздел 3) |
| `internal` | Код внутри своей сборки |

Запись `{ get; private set; }` читается так: читать свойство может
любой, менять — только сам класс. Запись `{ get; }` без `set` разрешает
присвоение только в конструкторе. Поля — просто именованные места
хранения значений; в примерах лекции вместо публичных полей вы будете
встречать свойства, потому что доступ к свойству класс контролирует.

```csharp
var laptop = new Device("Ноутбук Lenovo", 64990m, 4);
var printer = new Device("Принтер HP", 18990m, 7);
Console.WriteLine(laptop.Describe());
laptop.ApplyDiscount(10m);
Console.WriteLine(laptop.Describe());
Console.WriteLine(printer.Describe());

class Device
{
    public string Name { get; }
    public decimal Price { get; private set; }
    public int UnitsInStock { get; }
    public Device(string name, decimal price, int unitsInStock)
    {
        Name = name;
        Price = price;
        UnitsInStock = unitsInStock;
    }
    public string Describe() =>
        $"{Name}: {Price} руб., остаток {UnitsInStock} шт.";
    public void ApplyDiscount(decimal percent) =>
        Price -= Price * percent / 100m;
}
```

```text
$ dotnet run
Ноутбук Lenovo: 64990 руб., остаток 4 шт.
Ноутбук Lenovo: 58491 руб., остаток 4 шт.
Принтер HP: 18990 руб., остаток 7 шт.
```

Разбор показывает три роли членов класса. Конструктор получает три
начальных значения и раскладывает их по свойствам: именно здесь
`Price` получает значение, хотя снаружи у свойства нет открытого
`set`. Метод `ApplyDiscount` меняет цену изнутри класса, поэтому
запись в `Price` ему разрешена. Метод `Describe` только читает
состояние и возвращает строку: печать решает вызывающий код.

Обратите внимание на третью строку вывода. Скидку получил только
ноутбук, цена принтера не изменилась. У объектов одно описание типа,
но состояние у каждого своё: конструктор отработал дважды и создал
два независимых набора значений.

**Типичная ошибка.** Снаружи класса студент выполняет присваивание
`laptop.Price = 58491m;` и надеется поменять цену напрямую. Сборка
останавливается сообщением компилятора:

```text
error CS0272: The property or indexer 'Device.Price' cannot be used
in this context because the set accessor is inaccessible
```

Ответ спрятан в хвосте сообщения: операция записи недоступна в этом
контексте. Исправление — не убирать модификатор `private`, а вызвать
метод класса, который меняет цену по своим правилам.

**Проверьте себя.** Кто может изменить цену устройства после его
создания и через какой механизм? Что случится со вторым объектом,
если первому сделать скидку?

Ответ: цену меняет только метод своего класса, потому что `set` у
свойства `Price` объявлен `private`. Второй объект скидку не получит:
состояние у объектов раздельное, метод вызван на одном экземпляре.

## 3. Наследование: общий предок для родственных устройств

У ноутбука и принтера набор общих свойств совпадает полностью:
имя, серийный номер, цена, зона хранения, остаток. Отличие — по
одному свойству: у ноутбука часы батареи, у принтера скорость
печати. Если завести два отдельных класса, конструктор и все общие
свойства придётся писать дважды. Ошибка в общем правиле тогда
исправляется в двух местах, а о третьей копии вы забудете.

**Идея.** Наследование (inheritance) связывает классы отношением
«вид — род»: ноутбук — это устройство с дополнительным свойством.
Наследник перечисляет базовый класс после двоеточия, получает все
его члены и добавляет собственные поверх них. Термины лекции:
`Device` — базовый класс (base class), `Laptop` и `Printer` —
производные классы (derived classes).

Механика у наследования жёсткая. Конструктор наследника обязан
вызвать конструктор базового класса и передать ему общие значения:
запись `: base(...)` стоит в заголовке конструктора наследника, а
конструктор предка отрабатывает до тела конструктора наследника.
Свои свойства наследник присваивает уже после этого вызова. Есть и
ограничение платформы: у класса в C# ровно один базовый класс,
несколько базовых классов сразу иметь нельзя. Несколько контрактов
раздел 5 решит через интерфейсы.

```mermaid
flowchart TD
    D["Device: имя, серийный номер, цена, зона, остаток"]
    L["Laptop: плюс часы батареи"]
    P["Printer: плюс скорость печати"]
    D --> L
    D --> P
```

*Иерархия устройств: предок хранит общие свойства и конструктор,
наследники добавляют по одному собственному свойству.*

```csharp
var laptop = new Laptop(
    "Ноутбук Lenovo", "LN-1042", 64990m, "A3", 4, 9);
var printer = new Printer(
    "Принтер HP", "PR-2210", 18990m, "B1", 7, 24);
Console.WriteLine(laptop.Describe());
Console.WriteLine($"Батарея ноутбука: {laptop.BatteryLifeHours} ч.");
Console.WriteLine(printer.Describe());
Console.WriteLine($"Скорость печати: {printer.PagesPerMinute} стр/мин.");

class Device
{
    public string Name { get; }
    public string SerialNumber { get; }
    public decimal Price { get; private set; }
    public string StorageZone { get; }
    public int UnitsInStock { get; private set; }
    public Device(
        string name,
        string serialNumber,
        decimal price,
        string storageZone,
        int unitsInStock)
    {
        Name = name;
        SerialNumber = serialNumber;
        Price = price;
        StorageZone = storageZone;
        UnitsInStock = unitsInStock;
    }
    public string Describe() =>
        $"{Name} ({SerialNumber}), зона {StorageZone}: {Price} руб.";
}

class Laptop : Device
{
    public int BatteryLifeHours { get; }
    public Laptop(
        string name,
        string serialNumber,
        decimal price,
        string storageZone,
        int unitsInStock,
        int batteryLifeHours)
        : base(name, serialNumber, price, storageZone, unitsInStock)
    {
        BatteryLifeHours = batteryLifeHours;
    }
}

class Printer : Device
{
    public int PagesPerMinute { get; }
    public Printer(
        string name,
        string serialNumber,
        decimal price,
        string storageZone,
        int unitsInStock,
        int pagesPerMinute)
        : base(name, serialNumber, price, storageZone, unitsInStock)
    {
        PagesPerMinute = pagesPerMinute;
    }
}
```

```text
$ dotnet run
Ноутбук Lenovo (LN-1042), зона A3: 64990 руб.
Батарея ноутбука: 9 ч.
Принтер HP (PR-2210), зона B1: 18990 руб.
Скорость печати: 24 стр/мин.
```

Разбор примера идёт по цепочке создания ноутбука. Сначала
конструктор `Laptop` получает шесть аргументов и передаёт пять
общих в конструктор `Device` через `: base(...)`. Предок заполняет
свои свойства, затем тело конструктора наследника присваивает
`BatteryLifeHours`. Метод `Describe` laptop не объявлял, поэтому
вызывается унаследованная версия из `Device`. Свойство
`BatteryLifeHours` видно только у ноутбука: у принтера такого члена
нет, и обращение к нему компилятор отклонит.

Видимость членов предка для наследника задают модификаторы из
раздела 2. Члены `protected` наследник использует напрямую, члены
`private` ему недоступны вовсе: закрытое состояние предка меняет
только сам предок. Поэтому методы, которые наследник должен иметь
право вызывать, объявляют как минимум `protected`.

**Типичная ошибка.** Конструктор наследника написан без вызова
`: base(...)`, хотя конструктор предка требует аргументы. Компилятор
отвечает ошибкой CS7036: не передан обязательный параметр
конструктора базового класса. Лечится эта ошибка добавлением вызова
предка в заголовок конструктора, а не поиском параметра по всему
коду: компилятор прямо называет недостающий аргумент.

**Проверьте себя.** Какие члены получил `Laptop`, не объявляя их
сам? Почему конструктор наследника не вправе пропустить вызов
`: base(...)` с аргументами предка?

Ответ: наследник получил все доступные члены `Device` — свойства
и метод `Describe`. Конструктор предка задаёт общие свойства, а
свойств без значений у готового объекта быть не должно, поэтому
вызов `base(...)` обязателен и несёт общие аргументы.

## 4. Виртуальные и абстрактные методы: один вызов, разное поведение

Иерархия из раздела 3 печатает у ноутбука общее описание без
упоминания батареи. Попытка дописать батарею прямо в `Describe`
базового класса ломает принтер: у него батареи нет. Нужен вызов,
который в исходном коде один, а поведение за ним различается по
тому, какой объект реально лежит в переменной. Предскажите вывод
примера ниже до запуска: что напечатает цикл для ноутбука, принтера
и обычного устройства из списка?

**Идея.** Полиморфизм (polymorphism) — обращение к объекту через
базовый тип вызывает поведение того конкретного класса, к которому
объект принадлежит на самом деле. В паре «объявленный тип переменной
и тип объекта во время выполнения» (runtime type) второй решает,
какая версия метода выполнится.

Механика состоит из двух ключевых слов. Метод предка помечается
`virtual`, и тогда наследник вправе дать свою версию с ключевым
словом `override`. Если предок метод не объявил виртуальным,
переопределить его нельзя вовсе. Наследник может сначала вызвать
версию предка через `base.Describe()` и дописать свою часть поверх
неё: общий текст не дублируется.

```csharp
List<Device> devices =
[
    new Laptop("Ноутбук Lenovo", "LN-1042", 64990m, "A3", 4, 9),
    new Printer("Принтер HP", "PR-2210", 18990m, "B1", 7, 24),
    new Device("Монитор Samsung", "MN-077", 15990m, "A1", 12),
];

foreach (var device in devices)
{
    Console.WriteLine(device.Describe());
}

class Device
{
    public string Name { get; }
    public string SerialNumber { get; }
    public decimal Price { get; private set; }
    public string StorageZone { get; }
    public int UnitsInStock { get; private set; }
    public Device(
        string name,
        string serialNumber,
        decimal price,
        string storageZone,
        int unitsInStock)
    {
        Name = name;
        SerialNumber = serialNumber;
        Price = price;
        StorageZone = storageZone;
        UnitsInStock = unitsInStock;
    }
    public virtual string Describe() =>
        $"{Name} ({SerialNumber}), зона {StorageZone}: {Price} руб.";
}

class Laptop : Device
{
    public int BatteryLifeHours { get; }
    public Laptop(
        string name,
        string serialNumber,
        decimal price,
        string storageZone,
        int unitsInStock,
        int batteryLifeHours)
        : base(name, serialNumber, price, storageZone, unitsInStock)
    {
        BatteryLifeHours = batteryLifeHours;
    }
    public override string Describe() =>
        base.Describe() + $", батарея {BatteryLifeHours} ч.";
}

class Printer : Device
{
    public int PagesPerMinute { get; }
    public Printer(
        string name,
        string serialNumber,
        decimal price,
        string storageZone,
        int unitsInStock,
        int pagesPerMinute)
        : base(name, serialNumber, price, storageZone, unitsInStock)
    {
        PagesPerMinute = pagesPerMinute;
    }
    public override string Describe() =>
        base.Describe() + $", печать {PagesPerMinute} стр/мин.";
}
```

```text
$ dotnet run
Ноутбук Lenovo (LN-1042), зона A3: 64990 руб., батарея 9 ч.
Принтер HP (PR-2210), зона B1: 18990 руб., печать 24 стр/мин.
Монитор Samsung (MN-077), зона A1: 15990 руб.
```

Список объявлен как `List<Device>`, поэтому все элементы положили
в него по общему базовому типу. Неявное преобразование от
наследника к предку компилятор разрешает без записи приведения.
В цикле переменная `device` имеет объявленный тип `Device`, но
вызывается версия метода того класса, чей объект реально лежит
в элементе списка. Третья строка печатается по базовой версии:
у обычного устройства переопределения нет.

**Типичная ошибка.** Наследник пишет `override` для метода, который
в базовом классе объявлен без `virtual`. Сборка падает с ошибкой
CS0506, и её текст называет обе стороны нарушения:

```text
error CS0506: 'Laptop.Describe()': cannot override inherited member
'Device.Describe()' because it is not marked virtual, abstract,
or override
```

Исправление в базовом классе: добавить `virtual` методу предка.
Удаление `override` у наследника тоже соберёт код, но превратит
метод в скрытие члена предка с другим поведением вызова — такой
вариант на практике 4 вы разберёте отдельно и смешивать его с
переопределением не будете.

**Абстрактный метод и абстрактный класс.** Иногда базовая версия
метода бессмысленна: у абстрактного устройства нет конкретного
описания, и придумывать его не нужно. Тогда метод объявляют
`abstract` — без тела, только сигнатура, — а класс помечают
`abstract`. Создать объект абстрактного класса запрещено, зато
конструктор и свойства в нём остаются обычными, и каждый конкретный
наследник обязан реализовать абстрактный метод через `override`.
Вариант прошлого примера после двух изменений выглядит так:

```csharp
List<Device> devices =
[
    new Laptop("Ноутбук Lenovo", "LN-1042", 64990m, "A3", 4, 9),
    new Printer("Принтер HP", "PR-2210", 18990m, "B1", 7, 24),
];

foreach (var device in devices)
{
    Console.WriteLine(device.Describe());
}

abstract class Device
{
    public string Name { get; }
    public string SerialNumber { get; }
    public decimal Price { get; private set; }
    public string StorageZone { get; }
    public int UnitsInStock { get; private set; }
    public Device(
        string name,
        string serialNumber,
        decimal price,
        string storageZone,
        int unitsInStock)
    {
        Name = name;
        SerialNumber = serialNumber;
        Price = price;
        StorageZone = storageZone;
        UnitsInStock = unitsInStock;
    }
    public abstract string Describe();
}

class Laptop : Device
{
    public int BatteryLifeHours { get; }
    public Laptop(
        string name,
        string serialNumber,
        decimal price,
        string storageZone,
        int unitsInStock,
        int batteryLifeHours)
        : base(name, serialNumber, price, storageZone, unitsInStock)
    {
        BatteryLifeHours = batteryLifeHours;
    }
    public override string Describe() =>
        $"{Name} ({SerialNumber}), батарея {BatteryLifeHours} ч.";
}

class Printer : Device
{
    public int PagesPerMinute { get; }
    public Printer(
        string name,
        string serialNumber,
        decimal price,
        string storageZone,
        int unitsInStock,
        int pagesPerMinute)
        : base(name, serialNumber, price, storageZone, unitsInStock)
    {
        PagesPerMinute = pagesPerMinute;
    }
    public override string Describe() =>
        $"{Name} ({SerialNumber}), печать {PagesPerMinute} стр/мин.";
}
```

```text
$ dotnet run
Ноутбук Lenovo (LN-1042), батарея 9 ч.
Принтер HP (PR-2210), печать 24 стр/мин.
```

Попытка создать `new Device(...)` в этой версии завершается
ошибкой CS0144: абстрактный тип нельзя создать напрямую. Список
при этом по-прежнему объявлен типом предка, и полиморфный вызов
работает как раньше.

**Проверьте себя.** Чем абстрактный `Describe()` отличается от
виртуального с телом? Переменная объявлена типом `Device`, объект
в ней — `Laptop`. Какая версия метода выполнится и почему?

Ответ: у виртуального метода есть базовая реализация, и наследник
может её унаследовать без изменений. У абстрактного тела нет:
каждый конкретный наследник обязан написать свою версию, а сам
предок объектом не становится. Выполнится версия `Laptop`, потому
что выбор версии определяет тип объекта во время выполнения.

## 5. Интерфейсы: контракт способности без общего предка

Наследование связывает родственные классы, но обслуживание
устроено иначе. Обслуживать требуется и ноутбук, и принтер, причём
с разной периодичностью. Монитор из списка обслуживания не
требует. Если вписать обслуживание в базовый класс `Device`,
монитор получит обязанность, которая ему не нужна. Способность
точнее описывает интерфейс: он обещает контракт, а реализует его
только тот класс, которому способность положена.

**Идея.** Интерфейс (interface) — контракт: перечень методов и
свойств, которые класс обязуется реализовать. По соглашению имя
интерфейса начинается с буквы `I`. Объявление интерфейса не хранит
состояние: полей экземпляра и конструкторов у него нет, а члены
неявно публичны. Класс перечисляет интерфейсы после двоеточия
вслед за базовым классом и может реализовать несколько интерфейсов
сразу — ограничение «один базовый класс» из раздела 3 на интерфейсы
не распространяется.

Механика видна на контракте обслуживания `IServiceable`. В
интерфейсе одна сигнатура `GetServiceLabel(DateOnly today)`.
Ноутбук реализует её с периодичностью шесть месяцев, принтер —
три месяца: сигнатура одинаковая, содержание разное. Вызывающий
код не знает конкретного класса: он проверяет способность
выражением `device is IServiceable serviceable`, которое и
проверяет тип объекта, и сразу даёт ссылку на интерфейс для
вызова. Объекты без интерфейса проверку не проходят и подпись
не получают.

```csharp
var today = new DateOnly(2026, 9, 1);
List<Device> devices =
[
    new Laptop(
        "Ноутбук Lenovo", "LN-1042", 64990m, "A3", 4, 9,
        new DateOnly(2026, 3, 15)),
    new Printer(
        "Принтер HP", "PR-2210", 18990m, "B1", 7, 24,
        new DateOnly(2026, 6, 10)),
    new Device("Монитор Samsung", "MN-077", 15990m, "A1", 12),
];

foreach (var device in devices)
{
    Console.WriteLine(device.Describe());
    if (device is IServiceable serviceable)
    {
        Console.WriteLine(serviceable.GetServiceLabel(today));
    }
}

interface IServiceable
{
    string GetServiceLabel(DateOnly today);
}

class Device
{
    public string Name { get; }
    public string SerialNumber { get; }
    public decimal Price { get; private set; }
    public string StorageZone { get; }
    public int UnitsInStock { get; private set; }
    public Device(
        string name,
        string serialNumber,
        decimal price,
        string storageZone,
        int unitsInStock)
    {
        Name = name;
        SerialNumber = serialNumber;
        Price = price;
        StorageZone = storageZone;
        UnitsInStock = unitsInStock;
    }
    public virtual string Describe() =>
        $"{Name} ({SerialNumber}), зона {StorageZone}: {Price} руб.";
}

class Laptop : Device, IServiceable
{
    public int BatteryLifeHours { get; }
    public DateOnly LastServiced { get; }
    public Laptop(
        string name,
        string serialNumber,
        decimal price,
        string storageZone,
        int unitsInStock,
        int batteryLifeHours,
        DateOnly lastServiced)
        : base(name, serialNumber, price, storageZone, unitsInStock)
    {
        BatteryLifeHours = batteryLifeHours;
        LastServiced = lastServiced;
    }
    public override string Describe() =>
        base.Describe() + $", батарея {BatteryLifeHours} ч.";
    public string GetServiceLabel(DateOnly today)
    {
        DateOnly next = LastServiced.AddMonths(6);
        return $"{Name}: проверка {today:dd.MM.yyyy}, " +
            $"обслуживание до {next:dd.MM.yyyy}.";
    }
}

class Printer : Device, IServiceable
{
    public int PagesPerMinute { get; }
    public DateOnly LastServiced { get; }
    public Printer(
        string name,
        string serialNumber,
        decimal price,
        string storageZone,
        int unitsInStock,
        int pagesPerMinute,
        DateOnly lastServiced)
        : base(name, serialNumber, price, storageZone, unitsInStock)
    {
        PagesPerMinute = pagesPerMinute;
        LastServiced = lastServiced;
    }
    public override string Describe() =>
        base.Describe() + $", печать {PagesPerMinute} стр/мин.";
    public string GetServiceLabel(DateOnly today)
    {
        DateOnly next = LastServiced.AddMonths(3);
        return $"{Name}: проверка {today:dd.MM.yyyy}, " +
            $"обслуживание до {next:dd.MM.yyyy}.";
    }
}
```

```text
$ dotnet run
Ноутбук Lenovo (LN-1042), зона A3: 64990 руб., батарея 9 ч.
Ноутбук Lenovo: проверка 01.09.2026, обслуживание до 15.09.2026.
Принтер HP (PR-2210), зона B1: 18990 руб., печать 24 стр/мин.
Принтер HP: проверка 01.09.2026, обслуживание до 10.09.2026.
Монитор Samsung (MN-077), зона A1: 15990 руб.
```

Вывод читается построчно по циклу. Ноутбук и принтер реализуют
контракт и получают вторую строку, причём даты разные: периодичность
спрятана внутри каждой реализации. Монитор печатает только описание,
потому что класс `Device` интерфейс не реализует и проверку не
проходит. Обратите внимание: дата проверки одна на весь цикл и
передана параметром, а не спрятана внутри реализации. Тот же приём
понадобится на занятиях 15–17, когда подпись обслуживания заменит
запрос к интерфейсу хранилища.

Теперь сопоставьте два контракта из разделов 4 и 5:

| Вопрос | Интерфейс | Абстрактный класс |
|---|---|---|
| Объект напрямую | Создать нельзя | Создать нельзя |
| Состояние: поля и конструктор | Полей экземпляра нет | Общие свойства и конструктор есть |
| Сколько таких предков у класса | Несколько интерфейсов плюс один базовый класс | Один базовый класс |
| Общий код для наследников | Поведение задаёт каждый класс сам | Предок даёт готовые члены |
| Когда выбирать | Способность нужна классам без родства или нескольким контрактам сразу | Есть родство, общий код и запрет голого предка |

**Типичная ошибка.** Класс объявлен с интерфейсом (`: IServiceable`),
но метод из контракта в нём не написан. Компилятор отвечает
ошибкой CS0535 и называет недостающий член:

```text
error CS0535: 'Printer' does not implement interface member
'IServiceable.GetServiceLabel(DateOnly)'
```

Решений два: реализовать метод с точной сигнатурой или убрать
интерфейс из объявления класса. Третьего варианта «интерфейс только
для вида» компилятор не принимает. Реализация при этом объявляется
публичной: неявная реализация члена интерфейса с меньшим доступом
компилятор отклонит.

**Проверьте себя.** Может ли `Laptop` одновременно наследовать
`Device` и реализовывать `IServiceable`? Почему монитор не получил
подпись обслуживания?

Ответ: может, и пример это показывает: один базовый класс плюс
один или несколько интерфейсов. Монитор получил только описание,
потому что его класс `Device` интерфейс не реализует, и проверка
`is IServiceable` для него ложна.

## 6. Исключения: сбой операции как объект

Проверки остатка вручную у вызывающего кода выглядят безобидно,
пока о проверке не забудет один вызов из десяти. Списание десяти
штук при остатке в одну штуку обязано остановиться, а не записать
отрицательный остаток. Решение надёжнее отдать самому объекту:
метод, который не может завершить операцию, сообщает о сбое
исключением, а вызывающий код решает, что делать дальше.

**Идея.** Исключение (exception) — объект о сбое: его тип говорит,
что случилось, свойство `Message` несёт человекочитаемый текст.
Оператор `throw` создаёт исключение и запускает его вверх по стеку
вызовов. Блок `try` оборачивает код, который может сорваться,
блоки `catch` перехватывают исключение по типу, а блок `finally`
выполняется при любом выходе из `try` — и при успехе, и при сбое.

```mermaid
flowchart TD
    E["Exception"]
    A["ArgumentException"]
    AO["ArgumentOutOfRangeException"]
    IO["InvalidOperationException"]
    E --> A --> AO
    E --> IO
```

*Фрагмент иерархии исключений: неверный аргумент происходит от
`ArgumentException`, запрет операции по состоянию объекта —
напрямую от корня `Exception`.*

Для операций склада понадобятся два типа из фрагмента:

| Тип исключения | Смысл для метода `Ship` |
|---|---|
| `ArgumentOutOfRangeException` | Аргумент вне допустимого диапазона: количество ноль или отрицательное |
| `InvalidOperationException` | Состояние объекта не позволяет операцию: списывают больше остатка |

Метод `Ship` живёт в классе `Device`, поэтому проверка остатка
стоит внутри операции, а не у каждого вызывающего места. До
успешного списания throw стоит раньше строки изменения остатка:
при сбое метод выходит исключением, и остаток сохраняется прежним.

```csharp
var laptop = new Laptop(
    "Ноутбук Lenovo", "LN-1042", 64990m, "A3", 4, 9);

try
{
    laptop.Ship(3);
    Console.WriteLine($"Списано 3 шт., остаток: {laptop.UnitsInStock}");
    laptop.Ship(0);
}
catch (ArgumentOutOfRangeException ex)
{
    Console.WriteLine($"Некорректное количество: {ex.Message}");
}
catch (InvalidOperationException ex)
{
    Console.WriteLine($"Операция отклонена: {ex.Message}");
}
finally
{
    Console.WriteLine($"Итоговый остаток: {laptop.UnitsInStock}");
}

try
{
    laptop.Ship(10);
}
catch (InvalidOperationException ex)
{
    Console.WriteLine($"Операция отклонена: {ex.Message}");
}
finally
{
    Console.WriteLine($"Итоговый остаток: {laptop.UnitsInStock}");
}

class Device
{
    public string Name { get; }
    public string SerialNumber { get; }
    public decimal Price { get; private set; }
    public string StorageZone { get; }
    public int UnitsInStock { get; private set; }
    public Device(
        string name,
        string serialNumber,
        decimal price,
        string storageZone,
        int unitsInStock)
    {
        Name = name;
        SerialNumber = serialNumber;
        Price = price;
        StorageZone = storageZone;
        UnitsInStock = unitsInStock;
    }
    public void Ship(int count)
    {
        if (count <= 0)
        {
            throw new ArgumentOutOfRangeException(
                nameof(count), "Число должно быть положительным.");
        }
        if (count > UnitsInStock)
        {
            throw new InvalidOperationException(
                $"Нельзя списать {count} шт.: на складе {UnitsInStock} шт.");
        }
        UnitsInStock -= count;
    }
}

class Laptop : Device
{
    public int BatteryLifeHours { get; }
    public Laptop(
        string name,
        string serialNumber,
        decimal price,
        string storageZone,
        int unitsInStock,
        int batteryLifeHours)
        : base(name, serialNumber, price, storageZone, unitsInStock)
    {
        BatteryLifeHours = batteryLifeHours;
    }
}
```

```text
$ dotnet run
Списано 3 шт., остаток: 1
Некорректное количество: Число должно быть положительным. (Parameter 'count')
Итоговый остаток: 1
Операция отклонена: Нельзя списать 10 шт.: на складе 1 шт.
Итоговый остаток: 1
```

Разбор по шагам. Вызов `Ship(3)` проходит обе проверки, остаток
уменьшается с четырёх до одной штуки, и программа печатает успех.
Вызов `Ship(0)` выбрасывает `ArgumentOutOfRangeException` ещё до
изменения остатка: среда выполнения ищет подходящий `catch` по
порядку блоков сверху вниз и передаёт объект в первый блок.
Сообщение второго параметра конструктора дополняется именем
параметра `count`, что видно в выводе. Блок `finally` печатает
единицу и при первом сбое, и при успешном пути. Второй блок `try`
показывает второй тип: попытка списать десять штук при остатке
одна завершается объектом `InvalidOperationException`.

Порядок блоков `catch` — часть контракта. Конструкторы из
примера специально выбрасывают разные типы: неверный аргумент и
запрещённое состояние лечатся по-разному, и вызывающий код вправе
реагировать на каждый случай отдельно. Внутри `catch` исключение
можно выбросить повторно: запись `throw;` сохраняет исходную
трассировку стека, а запись `throw ex;` начинает трассировку
заново в месте повторного выброса. Тонкости перевыброса и собственных
типов исключений вы разберёте на практике 5 (занятие 9).

Исключение не заменяет обычную проверку ожидаемых веток. В
калькуляторе самостоятельной работы 1 неверная строка ввода —
нормальный ход работы: `TryParse` возвращает ложь, и программа
просит ввод ещё раз. Исключение же означает: операция не состоялась,
и продолжать обычный ход дальше нельзя. Проверка через исключение
превращает ожидаемый ввод в сбой, а пользователь видит аварию
вместо вопроса.

**Типичная ошибка.** Общий блок `catch (Exception)` поставлен
первым, а специализированные блоки ниже никогда не сработают:
компилятор запрещает такой порядок с ошибкой CS0160. Текст прямо
говорит о причине — предыдущий блок уже перехватывает исключения
этого и более общего типа. Порядок обратный: сначала конкретные
типы, в конце при необходимости общий. Второй симптом той же темы —
пустой блок `catch` без действий: программа молча продолжает работу
с испорченным состоянием, и ошибку находят только по неверным
результатам.

**Проверьте себя.** Выполнится ли `finally` при успешном вызове
`Ship(1)`? Какой блок `catch` сработает для вызова `Ship(0)` и
почему остаток при этом сохранится?

Ответ: `finally` выполнится в любом случае. Для `Ship(0)` сработает
первый блок по типу `ArgumentOutOfRangeException`, а остаток
сохранится, потому что `throw` стоит в методе раньше строки
уменьшения остатка и метод выходит до неё.

## 7. Сборка модуля целиком: как выбрать инструмент под задачу

Четыре инструмента лекции легко перепутать: наследование пытаются
подставить вместо интерфейса, а исключение — вместо обычной
проверки ввода. Цена перепутанного выбора видна не при сборке, а
при первом изменении требований: новый вид устройства требует
правок в десятке мест, хотя меняться должен был один класс.

**Идея.** Выбор инструмента отвечает на вопрос о связи между
типами. Родство и общий код — наследование. Способность без
родства или вторая обязанность у того же класса — интерфейс.
Общий код при запрете голого предка — абстрактный класс. Сбой
операции, после которого обычный ход невозможен, — исключение.

| Ситуация в модуле | Инструмент | Основание выбора |
|---|---|---|
| Общие свойства и конструктор у родственных видов | Наследование | Общий код пишется один раз в предке |
| Разное поведение при одном вызове через предка | `virtual` и `override` либо `abstract` | Версию метода выбирает тип объекта |
| Контракт нужен классам без общего предка | Интерфейс | Базовый класс один, интерфейсов может быть несколько |
| Общий код есть, а голый предок не нужен | Абстрактный класс | Запрещает создание объекта предка |
| Операция не состоялась по аргументу или состоянию | Исключение | Реакцию выбирает вызывающий код, `finally` гарантирует завершение |
| Ожидаемая ошибка ввода пользователя | Проверка и `TryParse` | Это обычная ветка логики из самостоятельной работы 1 |

Итоговая сборка соединяет решения разделов 3–6 в одной программе:
абстрактный предок, полиморфное описание, интерфейс только у
ноутбука и защита списания исключением. Принтер интерфейс здесь не
реализует: в этой сборке обслуживание требуется только ноутбукам,
и подпись получает только он.

```csharp
var today = new DateOnly(2026, 9, 1);
List<Device> devices =
[
    new Laptop(
        "Ноутбук Lenovo", "LN-1042", 64990m, "A3", 4, 9,
        new DateOnly(2026, 3, 15)),
    new Printer("Принтер HP", "PR-2210", 18990m, "B1", 7, 24),
    new Laptop(
        "Ноутбук ASUS", "AS-3301", 52990m, "A3", 0, 7,
        new DateOnly(2026, 5, 20)),
];

foreach (var device in devices)
{
    Console.WriteLine(device.Describe());
    if (device is IServiceable serviceable)
    {
        Console.WriteLine(serviceable.GetServiceLabel(today));
    }
    try
    {
        device.Ship(1);
        Console.WriteLine($"{device.Name}: остаток {device.UnitsInStock}");
    }
    catch (InvalidOperationException ex)
    {
        Console.WriteLine($"{device.Name}: отказ. {ex.Message}");
    }
}

interface IServiceable
{
    string GetServiceLabel(DateOnly today);
}

abstract class Device
{
    public string Name { get; }
    public string SerialNumber { get; }
    public decimal Price { get; private set; }
    public string StorageZone { get; }
    public int UnitsInStock { get; private set; }
    public Device(
        string name,
        string serialNumber,
        decimal price,
        string storageZone,
        int unitsInStock)
    {
        Name = name;
        SerialNumber = serialNumber;
        Price = price;
        StorageZone = storageZone;
        UnitsInStock = unitsInStock;
    }
    public abstract string Describe();
    public void Ship(int count)
    {
        if (count <= 0)
        {
            throw new ArgumentOutOfRangeException(
                nameof(count), "Число должно быть положительным.");
        }
        if (count > UnitsInStock)
        {
            throw new InvalidOperationException(
                $"Нельзя списать {count} шт.: на складе {UnitsInStock} шт.");
        }
        UnitsInStock -= count;
    }
}

class Laptop : Device, IServiceable
{
    public int BatteryLifeHours { get; }
    public DateOnly LastServiced { get; }
    public Laptop(
        string name,
        string serialNumber,
        decimal price,
        string storageZone,
        int unitsInStock,
        int batteryLifeHours,
        DateOnly lastServiced)
        : base(name, serialNumber, price, storageZone, unitsInStock)
    {
        BatteryLifeHours = batteryLifeHours;
        LastServiced = lastServiced;
    }
    public override string Describe() =>
        $"{Name} ({SerialNumber}), зона {StorageZone}: {Price} руб., " +
        $"батарея {BatteryLifeHours} ч.";
    public string GetServiceLabel(DateOnly today)
    {
        DateOnly next = LastServiced.AddMonths(6);
        return $"{Name}: проверка {today:dd.MM.yyyy}, " +
            $"обслуживание до {next:dd.MM.yyyy}.";
    }
}

class Printer : Device
{
    public int PagesPerMinute { get; }
    public Printer(
        string name,
        string serialNumber,
        decimal price,
        string storageZone,
        int unitsInStock,
        int pagesPerMinute)
        : base(name, serialNumber, price, storageZone, unitsInStock)
    {
        PagesPerMinute = pagesPerMinute;
    }
    public override string Describe() =>
        $"{Name} ({SerialNumber}), зона {StorageZone}: {Price} руб., " +
        $"печать {PagesPerMinute} стр/мин.";
}
```

```text
$ dotnet run
Ноутбук Lenovo (LN-1042), зона A3: 64990 руб., батарея 9 ч.
Ноутбук Lenovo: проверка 01.09.2026, обслуживание до 15.09.2026.
Ноутбук Lenovo: остаток 3
Принтер HP (PR-2210), зона B1: 18990 руб., печать 24 стр/мин.
Принтер HP: остаток 6
Ноутбук ASUS (AS-3301), зона A3: 52990 руб., батарея 7 ч.
Ноутбук ASUS: проверка 01.09.2026, обслуживание до 20.11.2026.
Ноутбук ASUS: отказ. Нельзя списать 1 шт.: на складе 0 шт.
```

Разбор вывода показывает работу всех четырёх инструментов подряд в
каждой итерации. Описание печатается по полиморфному вызову через
абстрактный тип. Подпись обслуживания получают только ноутбуки,
потому что интерфейс реализован только у них. Списание выполняет
общий метод предка, а третий элемент с нулевым остатком завершает
операцию исключением: блок `catch` печатает отказ, и цикл идёт
дальше к следующему устройству вместо завершения программы.

**Типичная ошибка.** Вместо вызовов через предок и интерфейс
вызывающий код ветвит по конкретному типу: отдельно обрабатывает
ноутбук, отдельно принтер, отдельно монитор. Программа собирается
и работает, но добавление нового вида техники требует правок во
всех местах такого ветвления. Вызов `Describe()` через базовый тип
и проверка `is IServiceable` переносят различие внутрь классов,
а вызывающий код остаётся неизменным при появлении новых видов.

**Проверьте себя.** Почему отказ списания у ноутбука ASUS не
завершил программу? Каким инструментом вы заставите новый класс
печатать своё описание, не меняя цикл обработки списка?

Ответ: исключение перехвачено блоком `catch` внутри итерации,
поэтому цикл продолжил работу. Новый класс наследует абстрактный
`Describe()` и реализует метод через `override`: полиморфный
вызов сам выберет новую версию.

Ближайшие практики закрепят каждый инструмент по отдельности:
практика 3 (занятие 7) — классы, конструкторы, свойства и доступ,
практика 4 (занятие 8) — иерархии и интерфейсы, практика 5
(занятие 9) — исключения в объектной модели.

## Соответствие результатам освоения

| Результат | Элемент занятия | Где проверяется |
|---|---|---|
| ПК 1.2 — разрабатывать программные модули по техническому заданию | Класс устройства с конструктором и методами, иерархия наследования, контракт интерфейса и защита операций исключением в разделах 2–6 | Примеры разделов и итоговая сборка раздела 7; практические работы 3–5 |
| ОК 1 — выбирать способы решения задач применительно к различным контекстам | Выбор между наследованием, интерфейсом, абстрактным классом и исключением по характеру связи между типами | Таблица выбора в разделе 7 и ответы в блоках «Проверьте себя» |

Компетенция ОК 1 проявляется в обосновании выбора: один и тот же
результат двумя средствами даёт разную цену изменения, и выбор
делается по связи между типами и характеру сбоя, а не по привычке.

Домашнее задание к занятию 7: ОЛ 1, глава 2, и повторение
модификаторов доступа и полиморфизма по ИР 2. Подготовьте вопросы
к примерам разделов 4 и 6, где работают тип объекта во время
выполнения и порядок блоков `catch`.

## Резюме

Класс группирует состояние и поведение предметной сущности:
свойства хранят значения, конструктор задаёт начальное состояние,
методы меняют закрытое снаружи состояние по правилам класса.
Класс — ссылочный тип: переменная хранит ссылку на объект, а
присваивание копирует ссылку, не содержимое.

Наследование даёт родственному классу все доступные члены предка
через единственный базовый класс и обязательный вызов конструктора
предка. Виртуальный метод предка наследник переопределяет через
`override`, и вызов через базовый тип выполняет версию объекта во
время выполнения. Абстрактный метод не имеет тела, а абстрактный
класс нельзя создать напрямую.

Интерфейс фиксирует контракт способности без общего предка:
класс реализует его после двоеточия наряду с базовым классом и
может реализовать несколько интерфейсов сразу. Проверка
`is IServiceable` отделяет классы со способностью от остальных
без ветвления по конкретному типу.

Исключение сообщает о несостоявшейся операции объектом с типом и
сообщением. Метод выбрасывает его до изменения состояния, блоки
`catch` перехватывают по порядку от конкретного типа к общему,
а блок `finally` выполняется при любом выходе из `try`. Ожидаемая
ошибка ввода исключением не оформляется: там работает проверка
возвратом значения.

## Контрольные вопросы

1. Что делает оператор `new` при создании объекта и что именно
   копирует присваивание между переменными ссылочного типа? Где
   это заметно на примере с ноутбуком из раздела 2?
2. Кто может изменить свойство `Price` с записью
   `{ get; private set; }` после создания объекта? Какое сообщение
   выдаст компилятор при попытке записи снаружи класса?
3. Что получает производный класс от базового без объявления?
   Зачем конструктор наследника обязан вызывать конструктор предка
   через `: base(...)` и сколько базовых классов может быть у
   одного класса?
4. Чем виртуальный метод с телом отличается от абстрактного метода
   без тела? Переменная объявлена типом `Device`, объект в ней —
   `Laptop`: какая версия `Describe()` выполнится и почему?
5. Что фиксирует интерфейс и почему его имя начинается с `I`?
   Сколько интерфейсов может реализовать один класс и чем это
   отличается от ограничения на базовые классы?
6. Для каких двух ситуаций вы выберете интерфейс вместо
   абстрактного класса и наоборот? Приведите по одному основанию
   из таблицы раздела 5.
7. Опишите путь исключения из блока `try`: кто ищет подходящий
   `catch`, в каком порядке проверяются блоки и когда выполняется
   `finally`? Чем запись `throw;` лучше записи `throw ex;` при
   повторном выбросе?
8. Когда ошибка оформляется исключением, а когда достаточно
   проверки с возвратом ложного значения, как в `TryParse` из
   самостоятельной работы 1? Приведите по одному примеру из
   разделов 6 и 7 лекции.

## Материалы

- **ОЛ 1.** Белугина С. В. Разработка программных модулей
  программного обеспечения для компьютерных систем. Прикладное
  программирование. Издание 4-е, стереотипное. — Санкт-Петербург:
  Лань, 2023. — 312 с. — ISBN 978-5-507-46061-8. Глава 2 —
  домашнее чтение к занятию 7.
- **ОЛ 2.** Макарова Н. В. Нилова Ю. Н. Зеленина С. Б. Лебедева
  Е. В. Основы программирования: учебник и практикум. — Москва:
  КноРус, 2023. — 452 с. — ISBN 978-5-406-11053-9.
- **ИР 2.** Справочник по языку C# (Microsoft Learn).
  https://learn.microsoft.com/ru-ru/dotnet/csharp/ — использованы
  страницы о классах как ссылочных типах, о полиморфизме и
  виртуальных членах, об интерфейсах и абстрактных классах, об
  операторах обработки исключений:
  https://learn.microsoft.com/ru-ru/dotnet/csharp/fundamentals/types/classes
  https://learn.microsoft.com/ru-ru/dotnet/csharp/fundamentals/object-oriented/polymorphism
  https://learn.microsoft.com/ru-ru/dotnet/csharp/fundamentals/types/interfaces
  https://learn.microsoft.com/ru-ru/dotnet/csharp/language-reference/statements/exception-handling-statements
- Локальный прогон примеров выполнен на .NET SDK 10.0.402:
  выводы блоков `text` совпадают с фактическим запуском
  `dotnet run`, а сообщения ошибок `CS0272`, `CS0506`, `CS0535`,
  `CS0144` и `CS7036`, `CS0160` повторяют текст компилятора для
  приведённых фрагментов.
