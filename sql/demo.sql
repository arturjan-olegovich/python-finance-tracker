python - <<'PY'
from pathlib import Path
from pwdlib import PasswordHash

hasher = PasswordHash.recommended()

demo_hash = hasher.hash("DemoPass123")
admin_hash = hasher.hash("AdminPass123")

sql = f"""
USE personal_finance;

START TRANSACTION;

INSERT INTO users
(id, login, password_hash, last_name, first_name, middle_name, is_admin)
VALUES
(1, 'demo', '{demo_hash}', 'Иванов', 'Иван', 'Иванович', 0),
(2, 'admin', '{admin_hash}', 'Администратор', 'Системы', NULL, 1);


INSERT INTO accounts
(id, account_type_id, currency_id, user_id, name, initial_balance)
VALUES
(1, 1, 1, 1, 'Наличные', 3000),
(2, 2, 1, 1, 'Банковская карта', 10000),
(3, 2, 2, 1, 'Долларовый счёт', 100),
(4, 1, 1, 2, 'Наличные администратора', 1000);


INSERT INTO categories
(id, category_type_id, parent_category_id, user_id, name)
VALUES
(1, 2, NULL, 1, 'Питание'),
(2, 2, 1, 1, 'Продукты'),
(3, 1, NULL, 1, 'Зарплата'),
(4, 2, NULL, 1, 'Транспорт'),
(5, 1, NULL, 2, 'Доходы'),
(6, 2, NULL, 2, 'Расходы');


INSERT INTO tags (id, user_id, name)
VALUES
(1, 1, 'Обязательные расходы'),
(2, 1, 'Покупки'),
(3, 2, 'Тест');


INSERT INTO transactions
(id, account_id, to_account_id, category_id, user_id,
 transaction_type_id, date, amount, comment)
VALUES
(1, 2, NULL, 3, 1, 1, '2026-12-18 10:00:00', 40000, 'Зарплата'),
(2, 1, NULL, 2, 1, 2, '2026-12-18 12:00:00', 500, 'Продукты'),
(3, 2, 1, NULL, 1, 3, '2026-12-18 14:00:00', 1000, 'Снятие наличных'),
(4, 2, NULL, 3, 1, 1, '2026-11-10 10:00:00', 30000, 'Зарплата'),
(5, 2, NULL, 4, 1, 2, '2026-11-15 12:00:00', 2500, 'Транспорт'),
(6, 3, NULL, 3, 1, 1, '2026-12-17 10:00:00', 50, 'Доход в USD'),
(7, 3, NULL, 2, 1, 2, '2026-12-18 12:00:00', 10, 'Расход в USD'),
(8, 4, NULL, 5, 2, 1, '2026-12-18 10:00:00', 2000, 'Доход'),
(9, 4, NULL, 6, 2, 2, '2026-12-18 12:00:00', 100, 'Расход');


INSERT INTO transaction_tags (transaction_id, tag_id)
VALUES
(2, 1),
(2, 2),
(5, 1),
(7, 2),
(9, 3);


INSERT INTO budgets
(id, category_id, user_id, currency_id,
 period_start, period_end, amount_limit)
VALUES
(1, 2, 1, 1, '2026-12-01', '2026-12-31', 5000),
(2, 2, 1, 2, '2026-12-01', '2026-12-31', 100),
(3, 6, 2, 1, '2026-12-01', '2026-12-31', 1000);

COMMIT;
"""

Path("sql/demo.sql").write_text(sql, encoding="utf-8")

print("Файл sql/demo.sql успешно создан")
PY
