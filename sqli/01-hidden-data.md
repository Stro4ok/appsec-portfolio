# SQL Injection: Извлечение скрытых данных через WHERE clause

**Сложность:** Apprentice
**Источник:** PortSwigger Web Security Academy
**Уязвимость:** SQL Injection (In-band / Error-based)

## 🎯 Цель
Приложение имеет фильтр по категориям товаров. Уязвимость позволяет вывести товары, которые не должны отображаться (скрытые/неопубликованные).

## 🔍 Разведка
При выборе категории приложение делает запрос вида:
`SELECT * FROM products WHERE category = 'Accessories' AND released = 1`

Параметр `released = 1` означает, что отображаются только опубликованные товары.
При добавлении одинарной кавычки в параметр URL (`category=Accessories'`) сервер возвращает ошибку `500 Internal Server Error`. Это указывает на то, что ввод попадает в SQL-запрос без экранирования.

## ⚔️ Эксплуатация
Чтобы вывести скрытые товары, нужно обойти условие `released = 1`. 
Мы внедряем логическое условие `OR 1=1`, а остаток оригинального запроса комментируем с помощью `--`.

**Payload:**
`category=Accessories' OR 1=1--`

**Итоговый запрос на сервере:**
`SELECT * FROM products WHERE category = 'Accessories' OR 1=1--' AND released = 1`

Условие `1=1` всегда истинно, поэтому база данных возвращает все товары, игнорируя флаг `released`.

![Решение лаборатории №1](./01-where-bypass-solved.png)

## 🛡️ Как это исправить (Remediation)
Уязвимость возникает из-за конкатенации пользовательского ввода в SQL-запрос. 
**Исправление:** Использовать параметризованные запросы (Prepared Statements), которые разделяют код и данные.

*Пример на Python (sqlite3):*
```python
# УЯЗВИМО:
query = f"SELECT * FROM products WHERE category = '{user_input}' AND released = 1"

# БЕЗОПАСНО:
query = "SELECT * FROM products WHERE category = ? AND released = 1"
cursor.execute(query, (user_input,))
