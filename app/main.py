# ================================================
# main.py - creates the FastAPI app and connects everything
# Run with:  uvicorn app.main:app --reload
# ================================================

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.config import settings
from app.database import create_tables
from app.routers import (auth, student_api, admin_students, admin_rooms, admin_complaints,
                         admin_content, admin_security, admin_reports, assistant, pages)
from app.security.dependencies import RedirectException
from app.templating import templates, BASE_DIR


@asynccontextmanager
async def lifespan(app):
    create_tables()          # creates the tables if they do not exist yet
    yield


# the interactive API docs (/docs) are switched off in production
docs_url = None if settings.app_env == "production" else "/docs"
redoc_url = None if settings.app_env == "production" else "/redoc"

app = FastAPI(title="HostelHub AI Secure", version="1.0.0",
              lifespan=lifespan, docs_url=docs_url, redoc_url=redoc_url)

app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")

# Content Security Policy: the browser may only load scripts from our own server.
# So even if someone injects <script> into a page, the browser refuses to run it.
CSP = ("default-src 'self'; "
       "script-src 'self'; "
       "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
       "font-src https://fonts.gstatic.com; "
       "img-src 'self' data:; "
       "frame-ancestors 'none'; base-uri 'self'; form-action 'self'")


@app.middleware("http")
async def security_middleware(request: Request, call_next):
    path = request.url.path

    # CSRF protection: changing requests to /api must carry our own header.
    # A page on another website cannot add this header to a request to our site.
    if request.method in ("POST", "PUT", "PATCH", "DELETE") and path.startswith("/api/"):
        if request.headers.get("x-requested-with") != "HostelHub":
            return JSONResponse({"detail": "Missing security header"}, status_code=403)

    response = await call_next(request)

    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "same-origin"
    if not path.startswith(("/docs", "/redoc", "/openapi.json")):
        response.headers["Content-Security-Policy"] = CSP
    if not path.startswith("/static"):
        response.headers["Cache-Control"] = "no-store"       # private pages must not be cached
    if settings.cookie_secure:
        response.headers["Strict-Transport-Security"] = "max-age=31536000"
    return response


@app.exception_handler(RedirectException)
async def redirect_handler(request: Request, exc: RedirectException):
    return RedirectResponse(exc.url, status_code=303)


@app.exception_handler(StarletteHTTPException)
async def http_error_handler(request: Request, exc: StarletteHTTPException):
    # API routes answer with JSON, pages answer with a friendly HTML error page
    if request.url.path.startswith("/api"):
        return JSONResponse({"detail": exc.detail}, status_code=exc.status_code,
                            headers=getattr(exc, "headers", None))
    messages = {403: "You do not have permission to open this page.",
                404: "We could not find that page."}
    return templates.TemplateResponse(
        request, "error.html",
        {"code": exc.status_code, "message": messages.get(exc.status_code, str(exc.detail))},
        status_code=exc.status_code)


app.include_router(pages.router)
app.include_router(auth.router)
app.include_router(student_api.router)
app.include_router(admin_students.router)
app.include_router(admin_rooms.router)
app.include_router(admin_complaints.router)
app.include_router(admin_content.router)
app.include_router(admin_security.router)
app.include_router(admin_reports.router)
app.include_router(assistant.router)
