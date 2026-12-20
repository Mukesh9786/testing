from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from app.auth import create_access_token, get_current_user, require_role, verify_password
from app.cache import auth_cache
from app.chat import chat_reply
from app.config import get_settings
from app.database import connect_db, close_db, get_collection
from app.models import LoginRequest, TokenResponse, ChatRequest, ChatResponse
from app.services import dummy_dashboard, fetch_dashboard, save_dashboard_snapshot


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        await connect_db()
    except Exception:
        app.mongodb_available = False
    else:
        app.mongodb_available = True
    yield
    await close_db()


settings = get_settings()
app = FastAPI(title=settings.app_name, version="1.0.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


DEMO_USERS = {
    "admin": {"password": "admin123", "role": "admin"},
    "operator": {"password": "operator123", "role": "operator"},
    "viewer": {"password": "viewer123", "role": "viewer"},
}


@app.get("/api/health")
async def health():
    return {"status": "ok", "mongodb": getattr(app, "mongodb_available", False)}


@app.post("/api/auth/login", response_model=TokenResponse)
async def login(request: LoginRequest):
    account = DEMO_USERS.get(request.username)
    if account is None or not account["password"] == request.password:
        from fastapi import HTTPException, status
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid username or password")
    token = create_access_token(request.username, account["role"])
    return TokenResponse(access_token=token, role=account["role"])


@app.get("/api/auth/me")
async def me(user: dict = Depends(get_current_user)):
    return user


@app.post("/api/auth/logout")
async def logout(user: dict = Depends(get_current_user)):
    # The browser removes the token; this endpoint confirms authorization for the action.
    return {"status": "logged_out"}


@app.get("/api/dashboard")
async def dashboard(user: dict = Depends(get_current_user)):
    if getattr(app, "mongodb_available", False):
        try:
            return await fetch_dashboard()
        except Exception:
            pass
    return dummy_dashboard()


@app.post("/api/dashboard/snapshot")
async def create_snapshot(user: dict = Depends(require_role("admin", "operator"))):
    snapshot = dummy_dashboard()
    if getattr(app, "mongodb_available", False):
        await save_dashboard_snapshot(snapshot)
        source = "mongodb"
    else:
        source = "dummy"
    return {"status": "saved", "source": source, "snapshot": snapshot}


@app.get("/api/kpis")
async def kpis(category: str | None = None, user: dict = Depends(get_current_user)):
    data = dummy_dashboard()
    if category:
        category_lower = category.lower()
        data["kpi_table"] = [
            kpi for kpi in data["kpi_table"]
            if category_lower in kpi["name"].lower()
        ]
    return data


@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest, user: dict = Depends(get_current_user)):
    reply, source = await chat_reply(request.message)
    return ChatResponse(reply=reply, source=source)
