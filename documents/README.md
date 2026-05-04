# Проєкт: Рефакторинг коду — Система управління замовленнями

## Опис

Простий додаток для обліку замовлень, що демонструє застосування 10 технік рефакторингу. Оригінальний код містить навмисні «запахи коду»; рефакторизована версія усуває всі проблеми, зберігаючи функціональність.

## Структура проєкту

```
project-root/
├── original_code.py       # Оригінальний код з 10+ проблемами
├── refactored_code.py     # Покращена версія
├── tests/
│   └── test_cases.py      # 30 юніт-тестів
├── docs/
│   └── refactoring_report.md  # Детальний звіт
└── README.md
```

## Застосовані техніки рефакторингу

| # | Техніка | Вплив |
|---|---------|-------|
| 1 | Extract Class | Поділ монолітного коду на `Order`, `OrderRepository`, `OrderService`, `CustomerInfo` |
| 2 | Rename Variable | Заміна `n`, `p`, `q`, `e`, `o` на описові назви |
| 3 | Extract Method | Розбиття `calc()` на `calculate_subtotal()`, `calculate_discount()`, `calculate_tax()` |
| 4 | Replace Magic String with Enum | `OrderStatus` enum замість рядкових літералів |
| 5 | Introduce Parameter Object | `CustomerInfo` dataclass для параметрів клієнта |
| 6 | Replace Nested Cond. with Guard Clauses | Плоска структура в `validate_order()` |
| 7 | Remove Dead Code | Видалення зайвих `else`-гілок і дубльованих лічильників |
| 8 | Replace Index Loop | Генераторні вирази замість `range(len(...))` |
| 9 | Encapsulate Field | `@dataclass` замість словника `{}` |
| 10 | Extract Constant | Іменовані константи для всіх числових порогів |

## Запуск

### Встановлення залежностей

```bash
pip install pytest
```

### Запуск тестів

```bash
# З кореневої директорії проєкту:
python -m pytest tests/test_cases.py -v
```

Очікуваний результат: **30 passed**.

### Запуск без pytest

```bash
python tests/test_cases.py
```

## Короткий приклад використання

```python
from refactored_code import OrderService, OrderStatus

svc = OrderService()

# Створення замовлення
order_id = svc.create_order(
    name="Іван Петренко",
    price=299.99,
    quantity=3,
    email="ivan@example.com"
)

# Оновлення статусу
svc.update_status(order_id, OrderStatus.CONFIRMED)

# Отримання підсумку
order = svc.get_order(order_id)
print(f"Замовлення #{order_id}: {order.total_price():.2f} грн")

# Статистика
stats = svc.get_statistics()
print(stats)
```

## Детальна документація

Повний опис кожної техніки з фрагментами коду «до/після» та метриками знаходиться у файлі:

```
docs/refactoring_report.md
```
