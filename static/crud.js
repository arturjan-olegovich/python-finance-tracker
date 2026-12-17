const section = document.getElementById("crud-page").dataset.section;
const endpoint = "/api/" + section;

const editor = document.getElementById("editor-form");
const filters = document.getElementById("filters");

let config;
let inputs = {};
let editingId = null;


function field(key, label, type = "text", extra = {}) {
    return {key, label, type, ...extra};
}


function selectField(key, label, items, optional = false, format = null) {
    return field(key, label, "select", {
        optional,
        options: items.map(item => ({
            value: item.id,
            label: format ? format(item) : item.name
        }))
    });
}


function lookup(items, id, key = "name") {
    return items.find(item => item.id === id)?.[key] ?? "—";
}


async function getConfig() {

    if (section === "accounts") {
        const types = await api("/api/account-types");
        const currencies = await api("/api/currencies");

        return {
            fields: [
                field("name", "Название"),

                selectField("account_type_id", "Тип счёта", types),

                selectField(
                    "currency_id",
                    "Валюта",
                    currencies,
                    false,
                    item => item.code + " — " + item.name
                ),

                field("initial_balance", "Начальный остаток", "number", {
                    step: "0.01",
                    default: "0"
                })
            ],

            columns: [
                ["Название", row => row.name],

                ["Тип", row =>
                    lookup(types, row.account_type_id)],

                ["Валюта", row =>
                    lookup(currencies, row.currency_id, "code")],

                ["Начальный остаток", row => row.initial_balance]
            ]
        };
    }


    if (section === "categories") {
        const types = await api("/api/category-types");
        const categories = await api("/api/categories");

        return {
            fields: [
                field("name", "Название"),

                selectField("category_type_id", "Тип", types),

                selectField(
                    "parent_category_id",
                    "Родительская категория",
                    categories,
                    true
                )
            ],

            columns: [
                ["Название", row => row.name],

                ["Тип", row =>
                    lookup(types, row.category_type_id)],

                ["Родительская категория", row =>
                    lookup(categories, row.parent_category_id)]
            ]
        };
    }


    if (section === "tags") {
        return {
            fields: [
                field("name", "Название")
            ],

            columns: [
                ["Название", row => row.name]
            ]
        };
    }


    if (section === "currencies") {
        return {
            fields: [
                field("code", "Код валюты"),
                field("name", "Название"),
                field("symbol", "Символ")
            ],

            columns: [
                ["Код", row => row.code],
                ["Название", row => row.name],
                ["Символ", row => row.symbol]
            ]
        };
    }


    if (section === "account-types") {
        return {
            fields: [
                field("name", "Название"),

                field("description", "Описание", "textarea", {
                    optional: true
                })
            ],

            columns: [
                ["Название", row => row.name],
                ["Описание", row => row.description]
            ]
        };
    }


    if (section === "transactions") {
        const accounts = await api("/api/accounts");
        const categories = await api("/api/categories");
        const types = await api("/api/transaction-types");
        const tags = await api("/api/tags");
        const currencies = await api("/api/currencies");

        const now = new Date(
            Date.now() - new Date().getTimezoneOffset() * 60000
        ).toISOString();

        return {
            fields: [
                selectField(
                    "transaction_type_id",
                    "Тип операции",
                    types
                ),

                selectField("account_id", "Счёт", accounts),

                selectField(
                    "to_account_id",
                    "Счёт получателя",
                    accounts,
                    true
                ),

                selectField(
                    "category_id",
                    "Категория",
                    categories,
                    true
                ),

                field("date", "Дата и время", "datetime-local", {
                    default: now.slice(0, 19),
                    step: "1"
                }),

                field("amount", "Сумма", "number", {
                    step: "0.01",
                    min: "0.01"
                }),

                field("comment", "Комментарий", "textarea", {
                    optional: true
                }),

                {
                    ...selectField(
                        "tag_ids",
                        "Теги (Ctrl для выбора нескольких)",
                        tags,
                        true
                    ),
                    multiple: true
                }
            ],

            columns: [
                ["Дата", row => row.date.replace("T", " ")],

                ["Тип", row => row.transaction_type.name],

                ["Счёт", row => row.to_account
                    ? row.account.name + " → " + row.to_account.name
                    : row.account.name],

                ["Категория", row => row.category?.name],

                ["Сумма", row => row.amount + " " +
                    lookup(currencies, row.account.currency_id, "code")],

                ["Теги", row => row.tags.map(tag => tag.name).join(", ")],

                ["Комментарий", row => row.comment]
            ],

            filterOptions: {
                transaction_type_id: types,
                account_id: accounts,
                category_id: categories,
                tag_id: tags
            }
        };
    }


    if (section === "budgets") {
        const categories = (await api("/api/categories"))
            .filter(item => item.category_type_id === 2);

        const currencies = await api("/api/currencies");

        const now = new Date(
            Date.now() - new Date().getTimezoneOffset() * 60000
        ).toISOString();

        return {
            fields: [
                selectField(
                    "category_id",
                    "Категория расходов",
                    categories
                ),

                selectField(
                    "currency_id",
                    "Валюта",
                    currencies
                ),

                field("month", "Месяц", "month", {
                    default: now.slice(0, 7)
                }),

                field("amount_limit", "Лимит расходов", "number", {
                    step: "0.01",
                    min: "0.01"
                })
            ],

            columns: [
                ["Категория", row => row.category.name],
                ["Валюта", row => row.currency.code],
                ["Месяц", row => row.period_start.slice(0, 7)],
                ["Лимит", row => row.amount_limit],
                ["Потрачено", row => row.spent],
                ["Остаток", row => row.remaining]
            ]
        };
    }

    throw new Error("Неизвестный раздел");
}


function syncTransactionFields() {
    if (section !== "transactions") return;

    const transfer = inputs.transaction_type_id.value === "3";

    inputs.to_account_id.disabled = !transfer;
    inputs.to_account_id.required = transfer;

    inputs.category_id.disabled = transfer;
    inputs.category_id.required = !transfer;

    if (!transfer) inputs.to_account_id.value = "";
    if (transfer) inputs.category_id.value = "";
}


function editRecord(record = null) {
    editingId = record ? record.id : null;

    document.getElementById("editor-title").textContent =
        record ? "Редактирование записи" : "Добавить запись";

    document.getElementById("cancel").hidden = !record;

    for (const f of config.fields) {
        const input = inputs[f.key];

        if (f.multiple) {
            const ids = (record?.tags ?? [])
                .map(tag => String(tag.id));

            for (const option of input.options) {
                option.selected = ids.includes(option.value);
            }

        } else if (record && f.key === "month") {
            input.value = record.period_start.slice(0, 7);

        } else if (record && f.type === "datetime-local") {
            input.value = record[f.key].slice(0, 19);

        } else {
            input.value = record
                ? record[f.key] ?? ""
                : f.default ?? "";
        }
    }

    syncTransactionFields();
}


function buildEditor() {
    const container = document.getElementById("editor-fields");

    container.replaceChildren();
    inputs = {};

    for (const f of config.fields) {
        const label = document.createElement("label");
        label.textContent = f.label;

        let input;

        if (f.type === "select") {
            input = document.createElement("select");

            if (f.multiple) {
                input.multiple = true;
                input.size = 4;
            } else {
                input.add(new Option(
                    f.optional ? "Не указано" : "Выберите",
                    ""
                ));
            }

            for (const option of f.options) {
                input.add(
                    new Option(option.label, option.value)
                );
            }

        } else if (f.type === "textarea") {
            input = document.createElement("textarea");

        } else {
            input = document.createElement("input");
            input.type = f.type;

            if (f.step) input.step = f.step;
            if (f.min) input.min = f.min;
        }

        input.required = !f.optional;
        input.name = f.key;

        inputs[f.key] = input;
        label.append(input);
        container.append(label);
    }

    if (section === "transactions") {
        inputs.transaction_type_id.onchange =
            syncTransactionFields;
    }

    editRecord();
}


function buildTransactionFilters() {
    if (section !== "transactions") return;

    for (const [key, items] of Object.entries(config.filterOptions)) {
        const select = filters.elements[key];
        const previous = select.value;

        select.replaceChildren(new Option("Все", ""));

        for (const item of items) {
            select.add(new Option(item.name, item.id));
        }

        select.value = previous;

        if (select.selectedIndex === -1) {
            select.value = "";
        }
    }
}


async function loadRows() {
    const params = new URLSearchParams(new FormData(filters));

    for (const [key, value] of [...params.entries()]) {
        if (value === "") {
            params.delete(key);
        }
    }

    const records = await api(endpoint + "?" + params);

    const head = document.getElementById("table-head");
    const body = document.getElementById("table-body");

    head.replaceChildren();
    body.replaceChildren();

    const header = document.createElement("tr");

    for (const title of [
        "ID",
        ...config.columns.map(column => column[0]),
        "Действия"
    ]) {
        const th = document.createElement("th");
        th.textContent = title;
        header.append(th);
    }

    head.append(header);


    if (records.length === 0) {
        const row = document.createElement("tr");
        const td = document.createElement("td");

        td.colSpan = config.columns.length + 2;
        td.textContent = "Нет записей";

        row.append(td);
        body.append(row);
    }


    for (const record of records) {
        const row = document.createElement("tr");

        const values = [
            record.id,
            ...config.columns.map(column => column[1](record))
        ];

        for (const value of values) {
            const td = document.createElement("td");
            td.textContent = value ?? "—";
            row.append(td);
        }

        const actions = document.createElement("td");
        actions.className = "actions";

        const edit = document.createElement("button");

        edit.textContent = "Изменить";
        edit.type = "button";
        edit.className = "secondary";

        edit.onclick = () => editRecord(record);


        const remove = document.createElement("button");

        remove.textContent = "Удалить";
        remove.type = "button";
        remove.className = "danger";

        remove.onclick = async () => {
            if (!confirm("Удалить запись?")) return;

            try {
                await api(endpoint + "/" + record.id, "DELETE");

                await refresh();
                setMessage("Запись удалена");

            } catch (error) {
                setMessage(error.message, true);
            }
        };

        actions.append(edit, remove);
        row.append(actions);
        body.append(row);
    }
}


async function refresh() {
    config = await getConfig();

    buildEditor();
    buildTransactionFilters();

    await loadRows();
}


editor.addEventListener("submit", async event => {
    event.preventDefault();

    const data = {};

    for (const f of config.fields) {
        const input = inputs[f.key];
        const value = input.value;

        if (f.multiple) {
            data[f.key] = Array.from(input.selectedOptions)
                .map(option => Number(option.value));

        } else if (f.type === "select") {
            data[f.key] = value === "" ? null : Number(value);

        } else {
            data[f.key] = f.optional && value === ""
                ? null
                : value;
        }
    }


    if (section === "budgets") {
        if (!/^\d{4}-(0[1-9]|1[0-2])$/.test(data.month)) {
            setMessage("Укажите месяц в формате ГГГГ-ММ", true);
            return;
        }

        const [year, month] = data.month.split("-").map(Number);
        const lastDay = new Date(year, month, 0).getDate();

        data.period_start = data.month + "-01";

        data.period_end = data.month + "-" +
            String(lastDay).padStart(2, "0");

        delete data.month;
    }


    try {
        if (editingId !== null) {
            await api(
                endpoint + "/" + editingId,
                "PUT",
                data
            );
        } else {
            await api(endpoint, "POST", data);
        }

        await refresh();

        setMessage("Запись сохранена");

    } catch (error) {
        setMessage(error.message, true);
    }
});


document.getElementById("cancel").onclick = () => editRecord();


filters.addEventListener("submit", async event => {
    event.preventDefault();

    try {
        await loadRows();
    } catch (error) {
        setMessage(error.message, true);
    }
});


refresh().catch(error => setMessage(error.message, true));
