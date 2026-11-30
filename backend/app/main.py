import os

from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI  # noqa: E402
from fastapi.middleware.cors import CORSMiddleware  # noqa: E402

from .db import init_db  # noqa: E402
from .routers import admin, api, auth, oauth  # noqa: E402

app = FastAPI(title="jobpick API", version="0.3.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in os.getenv("CORS_ORIGINS", "").split(",") if o.strip()],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth)
app.include_router(oauth)
app.include_router(api)
app.include_router(admin)

init_db([], [])


@app.get("/")
def root():
    return {"service": "jobpick-api", "docs": "/docs", "health": "/api/health"}


# UptimeRobot 등 외부 감시 도구는 HEAD로 확인하는 경우가 많아 GET/HEAD를 모두 허용한다. /health·/healthz·/api/health는 같은 응답의 별칭
@app.api_route("/healthz", methods=["GET", "HEAD"], include_in_schema=False)
@app.api_route("/health", methods=["GET", "HEAD"], include_in_schema=False)
@app.head("/api/health", include_in_schema=False)
@app.get("/api/health")
def health():
    return {"status": "ok", "env": os.getenv("APP_ENV", "local")}
