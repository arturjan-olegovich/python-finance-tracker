from routers.accounts import router as accounts_router
from routers.catalogs import router as catalogs_router
from routers.categories import router as categories_router
from routers.tags import router as tags_router
from routers.transactions import router as transactions_router
from routers.budgets import router as budgets_router
from routers.reports import router as reports_router

import os

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from starlette.middleware.sessions import SessionMiddleware

from routers.auth import router as auth_router


app = FastAPI(title="Учёт личных финансов")

app.add_middleware(
    SessionMiddleware,
    secret_key=os.environ["SESSION_SECRET"],
    session_cookie="finance_session",
    same_site="strict",
    https_only=False,
    max_age=28800
)


@app.middleware("http")
async def check_origin(request: Request, call_next):
    if request.method in ("POST", "PUT", "PATCH", "DELETE"):
        origin = request.headers.get("origin")
        expected_origin = f"{request.url.scheme}://{request.url.netloc}"
        fetch_site = request.headers.get("sec-fetch-site")

        if (origin and origin != expected_origin) or fetch_site in (
            "cross-site", "same-site"
        ):
            return JSONResponse(
                status_code=403,
                content={"detail": "Недопустимый источник запроса"}
            )

    return await call_next(request)


app.include_router(auth_router)
app.include_router(accounts_router)
app.include_router(catalogs_router)
app.include_router(categories_router)
app.include_router(tags_router)
app.include_router(transactions_router)
app.include_router(budgets_router)
app.include_router(reports_router)

@app.get("/")
def index():
    return {"message": "Сервер работает"}
