USE personal_finance;


INSERT INTO account_types (id, name, description)
VALUES
    (1, 'Наличные', 'Наличные денежные средства'),
    (2, 'Банковская карта', 'Средства на банковской карте'),
    (3, 'Вклад', 'Банковский вклад');


INSERT INTO currencies (id, code, name, symbol)
VALUES
    (1, 'RUB', 'Российский рубль', '₽'),
    (2, 'USD', 'Доллар США', '$'),
    (3, 'EUR', 'Евро', '€');


INSERT INTO category_types (id, name)
VALUES
    (1, 'Доход'),
    (2, 'Расход');


INSERT INTO transaction_types (id, name)
VALUES
    (1, 'Доход'),
    (2, 'Расход'),
    (3, 'Перевод');
