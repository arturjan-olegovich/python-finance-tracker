const form = document.getElementById("report-form");
const printButton = document.getElementById("report-print");

const today = new Date(
    Date.now() - new Date().getTimezoneOffset() * 60000
).toISOString().slice(0, 10);

form.elements.date_from.value = today.slice(0, 4) + "-01-01";
form.elements.date_to.value = today;


function syncReportFields() {
    const balances = form.elements.report.value === "balances";

    form.elements.date_from.disabled = balances;
    form.elements.date_to.disabled = balances;
}


function renderTable(headers, rows) {
    const head = document.getElementById("report-head");
    const body = document.getElementById("report-body");

    head.replaceChildren();
    body.replaceChildren();

    const header = document.createElement("tr");

    for (const title of headers) {
        const th = document.createElement("th");

        th.textContent = title;
        header.append(th);
    }

    head.append(header);


    if (rows.length === 0) {
        const row = document.createElement("tr");
        const td = document.createElement("td");

        td.colSpan = headers.length;
        td.textContent = "Нет данных за выбранный период";

        row.append(td);
        body.append(row);
    }


    for (const values of rows) {
        const row = document.createElement("tr");

        for (const value of values) {
            const td = document.createElement("td");

            td.textContent = value ?? "—";
            row.append(td);
        }

        body.append(row);
    }
}


function renderMonthly(data) {
    const months = [...new Set(
        data.map(row => row.month)
    )].sort();

    const currencies = [...new Set(
        data.map(row => row.currency)
    )].sort();

    const rows = [];

    for (const currency of currencies) {
        for (const [key, label] of [
            ["income", "Доходы"],
            ["expense", "Расходы"]
        ]) {
            rows.push([
                label,
                currency,

                ...months.map(month => {
                    const record = data.find(row =>
                        row.currency === currency &&
                        row.month === month
                    );

                    return record ? record[key] : "0.00";
                })
            ]);
        }
    }

    renderTable(
        ["Показатель", "Валюта", ...months],
        rows
    );
}


form.elements.report.onchange = () => {
    syncReportFields();
    printButton.disabled = true;
};


form.addEventListener("submit", async event => {
    event.preventDefault();

    printButton.disabled = true;

    const type = form.elements.report.value;

    const from = form.elements.date_from.value;
    const to = form.elements.date_to.value;

    let url = "/api/reports/" + type;

    if (type !== "balances") {
        url += "?" + new URLSearchParams({
            date_from: from,
            date_to: to
        });
    }

    try {
        const data = await api(url);

        const title = document.getElementById("report-title");
        const period = document.getElementById("report-period");

        period.textContent = type === "balances"
            ? "Все зарегистрированные операции"
            : "Период: " + from + " — " + to;


        if (type === "expenses") {
            title.textContent = "Расходы по категориям за период";

            renderTable(
                ["Категория", "Валюта", "Расходы"],

                data.map(row => [
                    row.category,
                    row.currency,
                    row.total
                ])
            );

        } else if (type === "monthly") {
            title.textContent = "Доходы и расходы по месяцам";

            renderMonthly(data);

        } else {
            title.textContent = "Остатки по счетам";

            renderTable(
                [
                    "Счёт",
                    "Валюта",
                    "Начальный остаток",
                    "Текущий остаток"
                ],

                data.map(row => [
                    row.account,
                    row.currency,
                    row.initial_balance,
                    row.balance
                ])
            );
        }

        printButton.disabled = false;
        setMessage("");

    } catch (error) {
        document.getElementById("report-title").textContent = "";
        document.getElementById("report-period").textContent = "";

        document.getElementById("report-head").replaceChildren();
        document.getElementById("report-body").replaceChildren();

        setMessage(error.message, true);
    }
});


printButton.onclick = () => window.print();

syncReportFields();
form.requestSubmit();
