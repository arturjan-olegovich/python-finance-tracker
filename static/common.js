async function api(url, method = "GET", body = null) {
    const options = {
        method,
        credentials: "same-origin",
        headers: {
            "Accept": "application/json"
        }
    };

    if (body !== null) {
        options.headers["Content-Type"] = "application/json";
        options.body = JSON.stringify(body);
    }

    const response = await fetch(url, options);
    const data = await response.json().catch(() => null);

    if (!response.ok) {
        if (response.status === 401 &&
            location.pathname !== "/login") {
            location.href = "/login";
        }

        const detail = data?.detail;

        throw new Error(
            Array.isArray(detail)
                ? detail.map(item => item.msg).join("; ")
                : detail || "Ошибка выполнения запроса"
        );
    }

    return data;
}


function setMessage(message, error = false) {
    const element = document.getElementById("message");

    element.textContent = message;
    element.className = error ? "error" : "";
}


document.getElementById("logout")?.addEventListener("click", async () => {
    try {
        await api("/api/auth/logout", "POST");
        location.href = "/login";
    } catch (error) {
        setMessage(error.message, true);
    }
});
