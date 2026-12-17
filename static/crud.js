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
                    "currency_id", "Валюта", currencies,
                    false, item => item.code + " — " + item.name
                ),
                field("initial_balance", "Начальный остаток", "number", {
                    step: "0.01",
                    default: "0"
                })
            ],
            columns: [
                ["Название", row => row.name],
                ["Тип", row => lookup(types, row.account_type_id)],
                ["Валюта", row => lookup(currencies, row.currency_id, "code")],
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
                ["Тип", row => lookup(types, row.category_type_id)],
                ["Родительская категория",
                    row => lookup(categories, row.parent_category_id)]
            ]
        };
    }

    if (section === "tags") {
        return {
            fields: [field("name", "Название")],
            columns: [["Название", row => row.name]]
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
}


function editRecord(record = null) {
    editingId = record ? record.id : null;

    document.getElementById("editor-title").textContent =
        record ? "Редактирование записи" : "Добавить запись";

    document.getElementById("cancel").hidden = !record;

    for (const f of config.fields) {
        inputs[f.key].value = record
            ? record[f.key] ?? ""
            : f.default ?? "";
    }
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

            input.add(new Option(
                f.optional ? "Не указано" : "Выберите",
                ""
            ));

            for (const option of f.options) {
                input.add(new Option(option.label, option.value));
            }
        } else if (f.type === "textarea") {
            input = document.createElement("textarea");
        } else {
            input = document.createElement("input");
            input.type = f.type;

            if (f.step) input.step = f.step;
        }

        input.required = !f.optional;
        input.name = f.key;

        inputs[f.key] = input;
        label.append(input);
        container.append(label);
    }

    editRecord();
}


async function loadRows() {
    const params = new URLSearchParams(new FormData(filters));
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
    await loadRows();
}


editor.addEventListener("submit", async event => {
    event.preventDefault();

    const data = {};

    for (const f of config.fields) {
        const value = inputs[f.key].value;

        if (f.type === "select") {
            data[f.key] = value === "" ? null : Number(value);
        } else {
            data[f.key] = f.optional && value === "" ? null : value;
        }
    }

    try {
        if (editingId !== null) {
            await api(endpoint + "/" + editingId, "PUT", data);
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
