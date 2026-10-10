from importlib.metadata import version
import shutil, os
from importlib.resources import files
from rich.console import Console
from rich.panel import Panel


console = Console()

# ==========================================
# get version to pyproject.toml
# ==========================================
def get_version():
    return version("shafikul-cli")


# ==========================================
# .env file create
# ==========================================
def env(file_nm: str):
    current_version = get_version()
    with open(file_nm, "w" ,encoding="utf-8") as f:
            f.write(f"""
APP_VERSION={current_version}
DATABASE_URL="sqlite:///./test.db"  
ALLOW_ORIGIN=http://localhost:3000,http://localhost:8000
ALLOW_METHODS=GET,POST,PUT,DELETE,PATCH,OPTIONS
ALLOW_HEADERS=*
SESSION_SECRET="aa0d-00e09_8032b8c"

# Database Selector ('mysql' OR 'sqlite')
CONNECTOR_TYPE="sqlite"

# SQLite Configuration (if CONNECTOR_TYPE='sqlite')
SQLITE_DB_PATH="./test.db"

# MySQL Configuration (if CONNECTOR_TYPE='mysql')
DB_HOST="localhost"
DB_PORT=4000
DB_USERNAME=""
DB_PASSWORD=""
DB_DATABASE="test"
""")

# ==========================================
# .env.example file create
# ==========================================
def env_example(file_nm: str):
    current_version = get_version()
    with open(file_nm, "w" ,encoding="utf-8") as f:
            f.write(f"""
APP_VERSION={current_version}
DATABASE_URL="sqlite:///./test.db"  
ALLOW_ORIGIN=http://localhost:3000,http://localhost:8000
ALLOW_METHODS=GET,POST,PUT,DELETE,PATCH,OPTIONS
ALLOW_HEADERS=*
SESSION_SECRET=""

# Database Selector ('mysql' OR 'sqlite')
CONNECTOR_TYPE="mysql"

# SQLite Configuration (if CONNECTOR_TYPE='sqlite')
SQLITE_DB_PATH="./test.db"

# MySQL Configuration (if CONNECTOR_TYPE='mysql')
DB_HOST="localhost"
DB_PORT=4000
DB_USERNAME=""
DB_PASSWORD=""
DB_DATABASE="test"
""")


# ==========================================
# gitignore file create
# ==========================================
def gitignore(file_nm: str):
    with open(file_nm, "w" ,encoding="utf-8") as f:
            f.write("""
__pycache__/
.env
dist/
.venv/
alembic/
*.ini
""")
  
# ==========================================
# requirements.txt file create
# ==========================================
def requirements(file_nm: str):
    with open(file_nm, "w" ,encoding="utf-8") as f:
            f.write("""
sqlalchemy
fastapi
jinja2
uvicorn[standard]
python-dotenv
itsdangerous
python-multipart
argon2-cffi
passlib[bcrypt]
alembic
pymysql
""")

# ==========================================
# README.md file create
# ==========================================
def readme(file_nm: str):
    with open(file_nm, "w" ,encoding="utf-8") as f:
            f.write("""
# Shafikul CLI
""")

# ==========================================
# main.py file create
# ==========================================
def mainfile(file_nm: str):
    with open(file_nm, "w" ,encoding="utf-8") as f:
            f.write("""
import uvicorn
from config.app import app, Request, BASE_DIR
from fastapi.responses import FileResponse

# =================================
# Initialize API route 
# =================================
from router.api import register_routers
register_routers(app)

# =================================
# Initialize WEB route 
# =================================
import router.web

# ======================
#  Global Favicon Icon
# ======================
FAVICON_PATH = BASE_DIR / "static" / "images" / "favicon.ico"
@app.get("/favicon.ico", include_in_schema=False)
async def favicon():
    return FileResponse(FAVICON_PATH, media_type="image/x-icon")

# ======================
#  Global Png Icon
# ======================
ICON_PATH = BASE_DIR / "static" / "images" / "icon.png"
@app.get("/icon.png", include_in_schema=False)
async def icon():
    return FileResponse(ICON_PATH, media_type="image/png")

# ======================
#  session or authention debug check
# ======================
# @app.get("/debug")
# async def debug(request: Request):
#     return {
#         "has_session_attr": hasattr(request, "session"),
#         "session": getattr(request, "session", None)
#     }

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
""")

# ==========================================
# config/app.py file create
# ==========================================
def config_app(file_nm: str):
     with open(file_nm, "w" ,encoding="utf-8") as f:
            f.write("""
import os
from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from dotenv import load_dotenv
from pathlib import Path
from starlette.middleware.sessions import SessionMiddleware
from fastapi.middleware.cors import CORSMiddleware

load_dotenv()
app = FastAPI()

# =================================
# If login => block path || ex: '/login'
# =================================
@app.middleware("http")
async def already_loggedIn(request: Request, call_next):
    user = request.session.get("user") 
    blocked_paths = ["/login", "/signup"]

    if request.url.path in blocked_paths and user:
        return RedirectResponse("/dashboard", status_code=302)

    return await call_next(request)

# =================================
# If not login => block path  || ex: '/logout'
# =================================
@app.middleware("http")
async def protect_dashboard(request: Request, call_next):
    user = request.session.get("user")
    protected_paths = ["/dashboard", "/logout"]

    if request.url.path in protected_paths and not user:
        return RedirectResponse("/login", status_code=302)

    return await call_next(request)

# =================================
# Add Middleware Only Web er jonno.
# =================================
app.add_middleware(
    SessionMiddleware,
    secret_key=os.getenv("SESSION_SECRET", "super-secret-key"),
    session_cookie="session",     
    max_age=60 * 60 * 24,          
    # https_only=True,   
)

# =================================
# Add Middleware API ROUTE
# =================================
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("ALLOW_ORIGIN", ["*"]).split(","),
    allow_credentials=True,
    allow_methods=os.getenv("ALLOW_METHODS", ["GET", "POST", "PUT", "DELETE"]).split(","),
    allow_headers=os.getenv("ALLOW_HEADERS", ["*"]).split(",")
)

# =================================
# Template Dir & Static Dir
# =================================
BASE_DIR = Path(__file__).resolve().parent.parent
templates = Jinja2Templates(directory=BASE_DIR / "templates")
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")

""")
 
# ==========================================
# app/database.py file create
# ==========================================
def database(file_nm: str):
    with open(file_nm, "w" ,encoding="utf-8") as f:
            f.write("""
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from dotenv import load_dotenv

load_dotenv()

CONNECTOR_TYPE = os.getenv("CONNECTOR_TYPE", "sqlite").lower()

if CONNECTOR_TYPE == "mysql":
    db_user = os.getenv("DB_USERNAME")
    db_pass = os.getenv("DB_PASSWORD")
    db_host = os.getenv("DB_HOST")
    db_port = os.getenv("DB_PORT", "4000")
    db_name = os.getenv("DB_DATABASE")
    
    DATABASE_URL = f"mysql+pymysql://{db_user}:{db_pass}@{db_host}:{db_port}/{db_name}?ssl_verify_cert=true&ssl_verify_identity=true"
    connect_args = {} # MySQL extra parameters & args, like SSL

else:
    sqlite_path = os.getenv("SQLITE_DB_PATH", "./test.db")
    DATABASE_URL = f"sqlite:///{sqlite_path}"
    connect_args = {"check_same_thread": False} # only SQLite 

# SQLAlchemy Engine 
engine = create_engine(
    DATABASE_URL, 
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True,
    connect_args=connect_args
)

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

Base = declarative_base()

# dependency (FastAPI use)
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
""")

# ==========================================
# app/__init__.py file create
# ==========================================
def models_init(file_nm: str):
    with open(file_nm, "w" ,encoding="utf-8") as f:
            f.write("""
from app.models.users import User

# Add More Models
""")
            
# ==========================================
# app/models/users.py file create
# ==========================================
def models_user(file_nm: str):
    with open(file_nm, "w" ,encoding="utf-8") as f:
            f.write("""
from sqlalchemy import Column,  Integer, String, Boolean, DateTime, Enum
from datetime import datetime
from app.database.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False)
    name = Column(String(200), index=True)
    email = Column(String(255), unique=True, index=True)
    role = Column(Enum('users', 'admin', 'moderator', name='user_role'),nullable=False,server_default='users')
    password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

""")

# ==========================================
# static/images/favicon.ico file create
# ==========================================
def static_logo(file_nm: str):
    logo_path = files("shafikul_cli.asset").joinpath("favicon.ico")
    shutil.copy(logo_path, file_nm)

# ==========================================
# static/images/icon.png file create
# ==========================================
def static_icon(file_nm: str):
    icon_path = files("shafikul_cli.asset").joinpath("icon.png")
    shutil.copy(icon_path, file_nm)

# ==========================================
# router/api/__init__.py file create
# ==========================================
def api_init(file_nm: str):
    with open(file_nm, "w" ,encoding="utf-8") as f:
            f.write("""
from fastapi import FastAPI
from . import users

def register_routers(app: FastAPI):
    app.include_router(users.router)
""")

# ==========================================
# router/api/users.py file create
# ==========================================
def api_user_route(file_nm: str):
    with open(file_nm, "w" ,encoding="utf-8") as f:
            f.write("""
from fastapi import APIRouter

router = APIRouter(
    prefix="/api/users",
    tags=["users"]
)

@router.get("/")
def index():
    return {"message": "Router working"}

""")
          
# ==========================================
# router/web/__init__.py file create
# ==========================================
def web_init(file_nm: str):
    with open(file_nm, "w" ,encoding="utf-8") as f:
            f.write("""
from . import public, auth, error

__all__ = ["public", "auth", "error"]
""")

# ==========================================
# router/web/auth.py file create
# ==========================================
def web_auth_route(file_nm: str):
    with open(file_nm, "w" ,encoding="utf-8") as f:
            f.write("""
from config.app import app, templates, os, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi import Form,Depends
from sqlalchemy.orm import Session
from app.database.database import get_db
from app.models import User
from utility.helper_function import hash_password, verify_password
import random, uuid

@app.get('/login', response_class=HTMLResponse)
def login(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="pages/auth/login.html",
        context={"request": request, "version": os.getenv("APP_VERSION")}
    )

@app.post('/login')
async def logged_in(
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):
    form_data = {
        "email": email
    }

    # 1) user find by email
    user = db.query(User).filter(User.email == email).first()
    
    if not user:
        return templates.TemplateResponse("pages/auth/login.html", {
            "request": request,
            "error": "Invalid email or password",
            "form_data": form_data
        })

    # 3) password verify (argon2 / passlib)
    if not verify_password(password, user.password):
        return templates.TemplateResponse("pages/auth/login.html", {
            "request": request,
            "error": "Invalid email or password",
            "form_data": form_data
        })

    # 4) session set
    request.session["user"] = {"username": user.username, "name": user.name}

    # 5) redirect
    return RedirectResponse("/dashboard", status_code=302)

@app.get('/signup', response_class=HTMLResponse)
def registater(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="pages/auth/registater.html",
        context={"request": request, "version": os.getenv("APP_VERSION")}
    )

@app.post('/signup')
async def signup(
    request: Request, 
    name:str = Form(...),
    email:str = Form(...),
    password:str = Form(...),
    re_password:str = Form(...),
    db: Session = Depends(get_db)
    ):
    form_data = {
        "name": name,
        "email": email
    }

    # 1) password match
    if password != re_password:
        return templates.TemplateResponse("pages/auth/registater.html", {
            "request": request,
            "error": "Passwords do not match",
            "form_data": form_data
        })

    # 2) email exists
    if db.query(User).filter(User.email == email).first():
        return templates.TemplateResponse("pages/auth/registater.html", {
            "request": request,
            "error": "Email already registered",
            "form_data": form_data
        })

    # username generate
    username = f"{uuid.uuid4()}_{random.randint(33,9999)}"

    # 3) hash password
    hashed = hash_password(password)

    # 4) create user
    user = User(
        username=username,
        name=name,
        email=email,
        password=hashed
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    # 5) session login
    request.session["user"] = {"username": user.username, "name": name}

    return RedirectResponse("/dashboard", status_code=302)

@app.get('/logout')
async def logout(request: Request):
    request.session.clear()
    return RedirectResponse(url="/login", status_code=302)

@app.get('/dashboard', response_class=HTMLResponse)
def dashboard(request: Request,db: Session = Depends(get_db)):
    users = db.query(User).all()

    return templates.TemplateResponse(
        request=request,
        name="pages/authenticated/dashboard.html",
        context={
            "request": request,
            "version": os.getenv("APP_VERSION"),
            "users": users 
        }
    )

""")

# ==========================================
# router/web/error.py file create
# ==========================================
def web_error_route(file_nm: str):
    with open(file_nm, "w" ,encoding="utf-8") as f:
            f.write("""
from config.app import app, templates, Request
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as NotFoundException

@app.exception_handler(NotFoundException)
async def http_exception_handler(request: Request, exc: NotFoundException):
    if exc.status_code == 404:
        return templates.TemplateResponse(
            request=request,
            name = 'pages/error/notfound.html',
            context={'request': request},
            status_code=404
        )
    return JSONResponse(
         status_code=exc.status_code,
        content={"detail": exc.detail},
    )

""")

# ==========================================
# router/web/public.py file create
# ==========================================
def web_public_route(file_nm: str):
    with open(file_nm, "w" ,encoding="utf-8") as f:
            f.write("""
from config.app import app, templates, os, Request
from fastapi.responses import HTMLResponse

@app.get('/', response_class=HTMLResponse)
def index(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="pages/public/index.html",
        context={"request": request, "version": os.getenv("APP_VERSION")}
    )

""")

# ==========================================
# utility/helper_function.py file create
# ==========================================
def helper_function(file_nm: str):
    with open(file_nm, "w" ,encoding="utf-8") as f:
            f.write("""
from passlib.context import CryptContext

# Argon2 use (no length limit)
pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")

def hash_password(password: str) -> str:
    "Password hash  (SHA256 no use)"
    return pwd_context.hash(password)

def verify_password(plain: str, hashed: str) -> bool:
    "Password verify"
    return pwd_context.verify(plain, hashed)

""")

# ==========================================
# templates/pages/public/index.html file create
# ==========================================
def index(file_nm: str):
    with open(file_nm, "w", encoding="utf-8") as f:
            f.write("""
{% extends 'layouts/main.html' %}

{% block title %}v{{ version }}{% endblock %}

{% block main_container %}
<div class="bg-slate-100 dark:bg-slate-950 transition-colors duration-500">

    <div class="fixed inset-0 -z-10 overflow-hidden">
        <div
            class="absolute -top-[10%] -left-[10%] w-[40%] h-[40%] bg-purple-500/30 rounded-full blur-[120px] animate-pulse">
        </div>
        <div class="absolute -bottom-[10%] -right-[10%] w-[40%] h-[40%] bg-blue-500/30 rounded-full blur-[120px]"></div>
    </div>

    <!-- Main Container -->
    <div class="min-h-screen flex flex-col items-center justify-center p-6">

        <!-- Dark Mode Toggle -->
        <button onclick="document.documentElement.classList.toggle('dark')"
            class="absolute top-5 right-5 p-2 bg-white/20 dark:bg-gray-800/30 backdrop-blur-md border border-white/20 dark:border-white/10 rounded-full shadow-lg hover:scale-110 transition-transform">
            <span class="dark:hidden">🌙</span>
            <span class="hidden dark:inline">☀️</span>
        </button>

        <!-- Card -->
        <div class="w-full max-w-md p-8 md:p-10 rounded-3xl
                    bg-white/30 dark:bg-white/5 
                    backdrop-blur-xl backdrop-saturate-150
                    border border-white/40 dark:border-white/10
                    shadow-[0_8px_32px_0_rgba(31,38,135,0.2)]
                    text-center transform transition-all hover:shadow-2xl">

            <!-- Icon And Logo -->
            <div class="inline-flex p-3 rounded-2xl  mb-6">
                <img src="/icon.png" alt="Icon" class="w-[5rem] h-[5rem] rounded-full animate-float">
            </div>

            <h1
                class="text-3xl font-bold bg-gradient-to-r from-indigo-600 to-purple-600 dark:from-indigo-300 dark:to-purple-300 bg-clip-text text-transparent mb-4">
                Shafikul FastAPI
            </h1>

            <p class="text-slate-600 dark:text-slate-300 mb-8 leading-relaxed">
                Build blazing fast APIs with the power of Python and modern UI design. High performance, easy to code,
                ready for production.
            </p>

            <div class="space-y-4">
                <a href="/signup"
                    class="block w-full py-3 px-6 bg-indigo-600 hover:bg-indigo-700 text-white font-semibold rounded-xl shadow-lg shadow-indigo-500/30 transition-all hover:-translate-y-1">
                    Sign Up
                </a>

                <a href="/login"
                    class="block w-full py-3 px-6 bg-white/50 dark:bg-white/10 hover:bg-white/80 dark:hover:bg-white/20 text-slate-800 dark:text-white font-semibold rounded-xl border border-white/20 transition-all">
                    Login
                </a>
            </div>

            <!-- Status -->
            <div class="mt-8 flex justify-center gap-4">
                <div class="flex items-center gap-2 px-3 py-1 bg-green-500/20 rounded-full">
                    <span class="w-2 h-2 bg-green-500 rounded-full animate-ping"></span>
                    <span class="text-xs font-medium text-green-700 dark:text-green-400">API Live</span>
                </div>
                <div
                    class="flex items-center gap-2 px-3 py-1 bg-blue-500/20 rounded-full text-blue-700 dark:text-blue-400">
                    <span class="text-xs font-medium italic underline">v{{ version }}</span>
                </div>
            </div>
        </div>

        <p class="mt-8 text-slate-500 dark:text-slate-500 text-sm">
            © 2024 Shafikul. Made with ❤️
        </p>
    </div>

</div>
{% endblock %}
""")

# ==========================================
# templates/pages/error/notfound.html file create
# ==========================================
def notfound(file_nm: str):
    with open(file_nm, "w" ,encoding="utf-8") as f:
            f.write("""
{% extends 'layouts/main.html' %}

{% block title %}
Not Found
{% endblock %}

{% block add_head %}
<style>
  :root {
    color-scheme: light dark;
  }

  @media (prefers-color-scheme: dark) {
    body {
      background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 50%, #1f0f47 100%);
    }
  }

  @media (prefers-color-scheme: light) {
    body {
      background: linear-gradient(135deg, #f3f4f6 0%, #ede9fe 50%, #fdf2f8 100%);
    }
  }

  @keyframes blob {

    0%,
    100% {
      transform: translate(0, 0) scale(1);
    }

    33% {
      transform: translate(30px, -50px) scale(1.1);
    }

    66% {
      transform: translate(-20px, 20px) scale(0.9);
    }
  }

  .animate-blob {
    animation: blob 7s infinite;
  }

  .animation-delay-2000 {
    animation-delay: 2s;
  }

  .animation-delay-4000 {
    animation-delay: 4s;
  }

  @keyframes float {

    0%,
    100% {
      transform: translateY(0px) rotate(0deg);
    }

    50% {
      transform: translateY(-20px) rotate(5deg);
    }
  }

  .animate-float {
    animation: float 6s ease-in-out infinite;
  }

  @keyframes pulse-glow {

    0%,
    100% {
      text-shadow: 0 0 20px rgba(168, 85, 247, 0.5);
      filter: drop-shadow(0 0 20px rgba(168, 85, 247, 0.3));
    }

    50% {
      text-shadow: 0 0 40px rgba(168, 85, 247, 0.8);
      filter: drop-shadow(0 0 40px rgba(168, 85, 247, 0.5));
    }
  }

  .animate-pulse-glow {
    animation: pulse-glow 3s ease-in-out infinite;
  }

  @keyframes slide-down {
    from {
      opacity: 0;
      transform: translateY(-30px);
    }

    to {
      opacity: 1;
      transform: translateY(0);
    }
  }

  .animate-slide-down {
    animation: slide-down 0.8s ease-out forwards;
  }

  .delay-1 {
    animation-delay: 0.2s;
  }

  .delay-2 {
    animation-delay: 0.4s;
  }

  .delay-3 {
    animation-delay: 0.6s;
  }

  .delay-4 {
    animation-delay: 0.8s;
  }

  @keyframes rotate-spin {
    from {
      transform: rotate(0deg);
    }

    to {
      transform: rotate(360deg);
    }
  }

  .animate-rotate-slow {
    animation: rotate-spin 20s linear infinite;
  }

  /* Light mode styles */
  @media (prefers-color-scheme: light) {
    .glass-bg {
      background: rgba(255, 255, 255, 0.4);
      border: 1px solid rgba(255, 255, 255, 0.6);
      box-shadow: 0 8px 32px 0 rgba(168, 85, 247, 0.1);
    }

    .text-primary {
      color: #111827;
    }

    .text-secondary {
      color: #6b7280;
    }

    .text-accent {
      color: #9333ea;
    }

    .btn-primary {
      background: linear-gradient(135deg, #a855f7 0%, #ec4899 100%);
      color: white;
    }

    .btn-primary:hover {
      background: linear-gradient(135deg, #9333ea 0%, #db2777 100%);
      box-shadow: 0 20px 40px rgba(168, 85, 247, 0.3);
    }

    .btn-secondary {
      background: rgba(255, 255, 255, 0.3);
      border: 1px solid rgba(255, 255, 255, 0.4);
      color: #111827;
    }

    .btn-secondary:hover {
      background: rgba(255, 255, 255, 0.5);
      border: 1px solid rgba(255, 255, 255, 0.6);
    }

    .badge-bg {
      background: linear-gradient(135deg, rgba(168, 85, 247, 0.1), rgba(236, 72, 153, 0.1));
      border: 1px solid rgba(168, 85, 247, 0.3);
      color: #7c3aed;
    }

    .orb-1 {
      background: rgba(168, 85, 247, 0.4);
    }

    .orb-2 {
      background: rgba(59, 130, 246, 0.4);
    }

    .orb-3 {
      background: rgba(236, 72, 153, 0.4);
    }
  }

  /* Dark mode styles */
  @media (prefers-color-scheme: dark) {
    .glass-bg {
      background: rgba(15, 23, 42, 0.4);
      border: 1px solid rgba(148, 113, 209, 0.3);
      box-shadow: 0 8px 32px 0 rgba(168, 85, 247, 0.15);
    }

    .text-primary {
      color: #f3f4f6;
    }

    .text-secondary {
      color: #d1d5db;
    }

    .text-accent {
      color: #c084fc;
    }

    .btn-primary {
      background: linear-gradient(135deg, #a855f7 0%, #ec4899 100%);
      color: white;
    }

    .btn-primary:hover {
      background: linear-gradient(135deg, #c084fc 0%, #f472b6 100%);
      box-shadow: 0 20px 40px rgba(168, 85, 247, 0.4);
    }

    .btn-secondary {
      background: rgba(31, 41, 55, 0.5);
      border: 1px solid rgba(148, 113, 209, 0.3);
      color: #f3f4f6;
    }

    .btn-secondary:hover {
      background: rgba(31, 41, 55, 0.7);
      border: 1px solid rgba(168, 85, 247, 0.5);
    }

    .badge-bg {
      background: linear-gradient(135deg, rgba(168, 85, 247, 0.2), rgba(236, 72, 153, 0.2));
      border: 1px solid rgba(168, 85, 247, 0.4);
      color: #c084fc;
    }

    .orb-1 {
      background: rgba(168, 85, 247, 0.25);
    }

    .orb-2 {
      background: rgba(59, 130, 246, 0.25);
    }

    .orb-3 {
      background: rgba(236, 72, 153, 0.25);
    }
  }
</style>
{% endblock %}

{% block main_container %}

<div class="min-h-screen overflow-hidden transition-colors duration-500">

  <!-- Animated background orbs -->
  <div class="fixed inset-0 overflow-hidden pointer-events-none">
    <div
      class="absolute top-20 left-20 w-80 h-80 rounded-full mix-blend-multiply filter blur-3xl opacity-40 animate-blob orb-1">
    </div>
    <div
      class="absolute top-40 right-20 w-80 h-80 rounded-full mix-blend-multiply filter blur-3xl opacity-40 animate-blob animation-delay-2000 orb-2">
    </div>
    <div
      class="absolute bottom-20 left-1/2 w-80 h-80 rounded-full mix-blend-multiply filter blur-3xl opacity-40 animate-blob animation-delay-4000 orb-3">
    </div>
  </div>

  <!-- Main Content -->
  <div class="relative z-10 min-h-screen flex items-center justify-center px-4 py-8">
    <div class="w-full max-w-2xl">

      <!-- Decorative elements -->
      <div class="absolute -top-40 right-0 w-96 h-96 opacity-20 animate-rotate-slow pointer-events-none">
        <svg viewBox="0 0 400 400" class="w-full h-full" fill="none" xmlns="http://www.w3.org/2000/svg">
          <circle cx="200" cy="200" r="150" stroke="currentColor" stroke-width="2" />
          <circle cx="200" cy="200" r="100" stroke="currentColor" stroke-width="2" />
          <circle cx="200" cy="200" r="50" stroke="currentColor" stroke-width="2" />
        </svg>
      </div>

      <!-- Main Card -->
      <div class="glass-bg backdrop-blur-xl rounded-3xl border p-8 md:p-12 max-w-2xl mx-auto">

        <!-- 404 Number -->
        <div class="text-center mb-8 animate-slide-down delay-1">
          <div class="relative inline-block">
            <div class="text-8xl md:text-9xl font-black text-accent animate-pulse-glow" style="line-height: 1;">
              404
            </div>
            <div class="absolute inset-0 blur-lg opacity-50 text-accent" style="font-size: 8rem;">
              404
            </div>
          </div>
        </div>

        <!-- Floating Icon -->
        <div class="flex justify-center mb-8 animate-slide-down delay-2">
          <div class="relative w-24 h-24 animate-float">
            <div class="absolute inset-0 bg-gradient-to-r from-purple-500 to-pink-500 rounded-full blur-lg opacity-50">
            </div>
            <div
              class="relative w-full h-full bg-gradient-to-r from-purple-500 to-pink-500 rounded-full flex items-center justify-center">
              <svg class="w-12 h-12 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                  d="M9.172 16.172a4 4 0 015.656 0M9 10h.01M15 10h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
            </div>
          </div>
        </div>

        <!-- Heading -->
        <h1 class="text-3xl md:text-4xl font-bold text-center text-primary mb-4 animate-slide-down delay-2">
          Oops! Page Not Found
        </h1>

        <!-- Description -->
        <p class="text-center text-secondary text-lg md:text-xl mb-4 animate-slide-down delay-3 max-w-xl mx-auto">
          The page you're looking for has wandered off into the digital void. Don't worry, we'll help you find your way
          back.
        </p>

        <!-- Status Badge -->
        <div class="flex justify-center mb-8 animate-slide-down delay-3">
          <div class="badge-bg px-4 py-2 rounded-full text-sm font-semibold backdrop-blur">
            🔍 Error: Resource Not Found
          </div>
        </div>

        <!-- Content Info -->
        <div class="grid grid-cols-1 md:grid-cols-3 gap-4 mb-10 animate-slide-down delay-3">
          <div class="glass-bg backdrop-blur rounded-2xl p-6 text-center border">
            <div class="text-3xl mb-2">🗺️</div>
            <p class="text-sm text-secondary">Lost Route</p>
            <p class="text-accent font-semibold text-lg">/unknown</p>
          </div>
          <div class="glass-bg backdrop-blur rounded-2xl p-6 text-center border">
            <div class="text-3xl mb-2">⏱️</div>
            <p class="text-sm text-secondary">Time Wasted</p>
            <p class="text-accent font-semibold text-lg">0.2s</p>
          </div>
          <div class="glass-bg backdrop-blur rounded-2xl p-6 text-center border">
            <div class="text-3xl mb-2">🚨</div>
            <p class="text-sm text-secondary">Error Code</p>
            <p class="text-accent font-semibold text-lg">404</p>
          </div>
        </div>

        <!-- Action Buttons -->
        <div class="flex flex-col md:flex-row gap-4 justify-center mb-8 animate-slide-down delay-4">
          <a href="/"
            class="btn-primary px-8 py-4 rounded-xl font-semibold text-center transition-all duration-300 transform hover:scale-105 active:scale-95 flex items-center justify-center gap-2 flex-1 md:flex-none">
            <span>🏠</span>
            Go Home
          </a>
          <a href="/contact"
            class="btn-secondary px-8 py-4 rounded-xl font-semibold text-center transition-all duration-300 transform hover:scale-105 active:scale-95 flex items-center justify-center gap-2 flex-1 md:flex-none">
            <span>📧</span>
            Report Issue
          </a>
        </div>

        <!-- Suggestions -->
        <div class="mt-10 pt-8 border-t border-gray-300 dark:border-gray-600 animate-slide-down delay-4">
          <p class="text-center text-secondary text-sm font-semibold mb-4">
            ✨ Try These Instead:
          </p>
          <div class="grid grid-cols-2 md:grid-cols-4 gap-3">
            <a href="/"
              class="glass-bg border rounded-lg p-3 text-center text-sm text-secondary hover:text-accent transition-colors duration-200 hover:border-purple-500/50">
              Homepage
            </a>
            <a href="/about"
              class="glass-bg border rounded-lg p-3 text-center text-sm text-secondary hover:text-accent transition-colors duration-200 hover:border-purple-500/50">
              About Us
            </a>
            <a href="/services"
              class="glass-bg border rounded-lg p-3 text-center text-sm text-secondary hover:text-accent transition-colors duration-200 hover:border-purple-500/50">
              Services
            </a>
            <a href="/contact"
              class="glass-bg border rounded-lg p-3 text-center text-sm text-secondary hover:text-accent transition-colors duration-200 hover:border-purple-500/50">
              Contact
            </a>
          </div>
        </div>

        <!-- Footer Message -->
        <div class="text-center mt-10 pt-8 border-t border-gray-300 dark:border-gray-600 animate-slide-down delay-4">
          <p class="text-sm text-secondary">
            🤖 If you think this is a mistake,
            <a href="/support" class="text-accent font-semibold hover:underline transition-colors">
              contact our support team
            </a>
          </p>
        </div>
      </div>

      <!-- Bottom Decoration -->
      <div class="text-center mt-8 text-secondary text-sm opacity-70 animate-slide-down delay-4">
        <p>Lost in the digital wilderness? We're here to help.</p>
      </div>
    </div>
  </div>
</div>

{% endblock %}
""")

# ==========================================
# templates/layouts/main.html file create
# ==========================================
def main_layout(file_nm: str, project_version):
    with open(file_nm, "w" ,encoding="utf-8") as f:
            f.write("""
<!DOCTYPE html>
<html lang="en" class="dark">

<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Shafikul FastAPI App {% block title %}v""" + project_version + """{% endblock %}</title>
    <meta name="description" content="Generate production-ready boilerplate with user authentication, database models, and a complete folder structure in seconds.">
    <meta name="keywords" content="FastAPI, Python, Web Development">
    <meta name="author" content="Shafikul Islam">
    <meta name="robots" content="index, follow">
    <meta name="language" content="English">
    <meta name="theme-color" content="#0f172a">
    <meta name="color-scheme" content="dark light">
    <meta name="application-name" content="Shafikul FastAPI App">
    <meta name="referrer" content="strict-origin-when-cross-origin">
    <meta name="mobile-web-app-capable" content="yes">
    <meta name="apple-mobile-web-app-capable" content="yes">
    <meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
    <meta name="apple-mobile-web-app-title" content="Shafikul FastAPI App">
    <meta http-equiv="X-Content-Type-Options" content="nosniff">
    <link rel="icon" href="{{ request.base_url }}favicon.ico">
    <link rel="apple-touch-icon" href="{{ request.base_url }}icon.png">
    <link rel="canonical" href="{{ request.base_url }}">
    <meta property="og:type" content="website">
    <meta property="og:title" content="Shafikul FastAPI App — A Modern Web Application">
    <meta property="og:description" content="A modern web application built with FastAPI and Python.">
    <meta property="og:image" content="{{ request.base_url }}icon.png">
    <meta property="og:url" content="{{ request.base_url }}">
    <meta property="og:site_name" content="Shafikul FastAPI App">
    <meta property="og:locale" content="en_US">
    <meta name="twitter:card" content="summary_large_image">
    <meta name="twitter:title" content="Shafikul FastAPI App — A Modern Web Application">
    <meta name="twitter:description" content="A modern web application built with FastAPI and Python.">
    <meta name="twitter:image" content="{{ request.base_url }}icon.png">

    {% block add_head %}{% endblock %}
    <script src="https://cdn.tailwindcss.com"></script>
    <script>
        tailwind.config = {
            darkMode: 'class',
        }
    </script>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;600;700&display=swap');

        body {
            font-family: 'Plus Jakarta Sans', sans-serif;
        }
    </style>
</head>

<body>
    <!-- ADD Navbar -->

    <!-- Main Content Block -->
    <main class="main_container">
        {% block main_container %}
        <!-- Child templates -->
        {% endblock %}
    </main>

    <!-- ADD Footer -->
    <footer>
        {% block add_footer %}{% endblock %}
    </footer>

    {% block add_js %}{% endblock %}
</body>

</html>
""")
            
# ==========================================
# templates/layouts/auth.html file create
# ==========================================
def auth_layout(file_nm: str, project_version):
    with open(file_nm, "w" ,encoding="utf-8") as f:
            f.write("""
<!DOCTYPE html>
<html lang="en" class="dark">

<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Shafikul Auth Page - {% block title %}v""" + project_version + """{% endblock %}</title>
    <meta name="description" content="Generate production-ready boilerplate with user authentication, database models, and a complete folder structure in seconds.">
    <meta name="author" content="Shafikul Islam">
    <meta name="robots" content="nofollow">
    <meta name="language" content="English">
    <meta name="application-name" content="Shafikul FastAPI App Auth Page">
    <meta name="referrer" content="strict-origin-when-cross-origin">
    <meta name="mobile-web-app-capable" content="yes">
    <meta name="apple-mobile-web-app-capable" content="yes">
    <meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
    <meta name="apple-mobile-web-app-title" content="Shafikul FastAPI App">
    <meta http-equiv="X-Content-Type-Options" content="nosniff">
    <link rel="shortcut icon" href="{{ request.base_url }}favicon.ico">

 
    {% block add_head %}{% endblock %}

    <script src="https://cdn.tailwindcss.com"></script>
    <script>
        tailwind.config = {
            darkMode: 'class',
        }
    </script>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;600;700&display=swap');

        body {
            font-family: 'Plus Jakarta Sans', sans-serif;
        }
    </style>
</head>

<body>
    <!-- ADD Navbar -->

    <!-- Main Content Block -->
    <main class="main_container">
        {% block main_container %}
        <!-- Child templates -->
        {% endblock %}
    </main>

    <!-- ADD Footer -->
    <footer>
        {% block add_footer %}{% endblock %}
    </footer>

    {% block add_js %}{% endblock %}
</body>

</html>

""")
            
# ==========================================
# templates/pages/authenticated/dashboard.html file create
# ==========================================
def dashboard(file_nm: str):
    with open(file_nm, "w" ,encoding="utf-8") as f:
            f.write("""{% extends 'layouts/auth.html' %}

{% block title %}
Dashboard
{% endblock %}

{% block add_head %}
<style>
    .dashboard {
        background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 100%);
        min-height: 100vh;
    }

    .glass {
        background: rgba(255, 255, 255, 0.05);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.1);
    }
</style>
{% endblock %}

{% block main_container %}

<div class="text-gray-100 p-4 md:p-8 dashboard">
    <div class="max-w-7xl mx-auto flex flex-col md:flex-row gap-6">

        <!-- Sidebar -->
        <aside class="glass w-full md:w-64 rounded-3xl p-6 flex flex-col gap-8">
            <div class="text-2xl font-bold bg-gradient-to-r from-blue-400 to-purple-500 bg-clip-text text-transparent">
                Shafikul Admin UI v{{version}}
            </div>
            <nav class="flex flex-col gap-4">
                <a href="#" class="flex items-center gap-3 p-3 bg-white/10 rounded-xl border border-white/10">
                    <span>📊</span> Dashboard
                </a>
                <!-- <a href="#" class="flex items-center gap-3 p-3 hover:bg-white/5 rounded-xl transition">
                    <span>💰</span> Analytics
                </a>
                <a href="#" class="flex items-center gap-3 p-3 hover:bg-white/5 rounded-xl transition">
                    <span>⚙️</span> Settings
                </a> -->
                <a href="/logout" class="flex items-center gap-3 p-3 hover:bg-white/5 rounded-xl transition">
                    <span>🔓</span> Logout
                </a>
            </nav>
        </aside>

        <!-- Main Content -->
        <main class="flex-1 flex flex-col gap-6">

            <!-- Header -->
            <header class="glass rounded-3xl p-6 flex justify-between items-center">
                <div>
                    <h1 class="text-2xl font-semibold">Welcome back, {{ request.session.user.name }}</h1>
                    <p class="text-gray-400 text-sm">Here's what's happening today.</p>
                </div>
                <div
                    class="h-12 w-12 rounded-full bg-gradient-to-tr from-pink-500 to-yellow-500 border-2 border-white/20">
                </div>
            </header>

            <!-- 🔝 Header -->
            <div class="flex justify-between items-center">
                <h1 class="text-2xl md:text-3xl font-bold tracking-wide">
                    Dashboard
                </h1>
                <span class="text-sm text-gray-400">
                    v{{ version }}
                </span>
            </div>

            <!-- 👤 Logged user -->
            <div class="glass p-4 rounded-2xl flex justify-between items-center">
                <div>
                    <p class="text-sm text-gray-400">Logged in as</p>
                    <h2 class="text-lg font-semibold">{{ request.session.user.username }}</h2>
                </div>
                <a href="/logout" class="text-sm px-4 py-2 rounded-xl bg-red-500/20 hover:bg-red-500/40 transition">
                    Logout
                </a>
            </div>

            <!-- 📊 Stats Cards -->
            <div class="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-4 gap-4">
                <div class="glass p-5 rounded-2xl">
                    <div class="absolute -top-4 -right-4 h-24 w-24 bg-pink-500/20 rounded-full blur-2xl"></div>
                    <p class="text-gray-400 text-sm">Total Users</p>
                    <h2 class="text-2xl font-bold mt-1">{{ users|length }}</h2>
                </div>

                <div class="glass p-5 rounded-2xl">
                    <div class="absolute -top-4 -right-4 h-24 w-24 bg-blue-500/20 rounded-full blur-2xl"></div>
                    <p class="text-gray-400 text-sm">Active</p>
                    <h2 class="text-2xl font-bold mt-1">
                        {{ users | selectattr("is_active") | list | length }}
                    </h2>
                </div>

                <div class="glass p-5 rounded-2xl">
                    <div class="absolute -top-4 -right-4 h-24 w-24 bg-purple-500/20 rounded-full blur-2xl"></div>
                    <p class="text-gray-400 text-sm">New Users</p>
                    <h2 class="text-2xl font-bold mt-1">+{{ users|length }}</h2>
                </div>

                <div class="glass p-5 rounded-2xl">
                    <div class="absolute -top-4 -right-4 h-24 w-24 bg-pink-500/20 rounded-full blur-2xl"></div>
                    <p class="text-gray-400 text-sm">Status</p>
                    <h2 class="text-green-400 font-semibold mt-1">Online</h2>
                </div>

                <!-- Other Demo Info -->
                <div class="glass p-6 rounded-3xl relative overflow-hidden">
                    <div class="absolute -top-4 -right-4 h-24 w-24 bg-blue-500/20 rounded-full blur-2xl"></div>
                    <p class="text-gray-400">Total Revenue</p>
                    <h2 class="text-3xl font-bold mt-2">$24,500</h2>
                    <span class="text-green-400 text-sm">↑ 12% vs last month</span>
                </div>
                <div class="glass p-6 rounded-3xl relative overflow-hidden">
                    <div class="absolute -top-4 -right-4 h-24 w-24 bg-purple-500/20 rounded-full blur-2xl"></div>
                    <p class="text-gray-400">Active Users</p>
                    <h2 class="text-3xl font-bold mt-2">1,240</h2>
                    <span class="text-blue-400 text-sm">Active now</span>
                </div>
                <div class="glass p-6 rounded-3xl relative overflow-hidden">
                    <div class="absolute -top-4 -right-4 h-24 w-24 bg-pink-500/20 rounded-full blur-2xl"></div>
                    <p class="text-gray-400">Conversion Rate</p>
                    <h2 class="text-3xl font-bold mt-2">3.42%</h2>
                    <span class="text-gray-400 text-sm">Stable</span>
                </div>
            </div>

            <!-- 📈 Chart Section -->
            <section class="glass rounded-3xl p-8 flex flex-col justify-center items-center border border-white/5">
                <p class="text-gray-500 italic">User Activity</p>

                <div class="mt-6 flex gap-3 items-end">
                    {% for u in users[:6] %}
                    <div class="w-8 rounded-t-xl bg-gradient-to-t from-blue-500 to-purple-500 opacity-70 hover:opacity-100 transition"
                        style="height: {{ (loop.index * 20) + 40 }}px">
                    </div>
                    {% endfor %}
                </div>
            </section>

            <!-- 📋 User Table -->
            <section class="glass rounded-3xl p-6 overflow-x-auto">
                <h2 class="text-lg font-semibold mb-4">Users</h2>

                <table class="w-full text-sm">
                    <thead class="text-gray-400 border-b border-white/10">
                        <tr>
                            <th class="text-left py-2">#</th>
                            <th class="text-left py-2">Name</th>
                            <th class="text-left py-2">Email</th>
                            <th class="text-left py-2">Status</th>
                            <th class="text-left py-2">Joined</th>
                        </tr>
                    </thead>

                    <tbody>
                        {% for user in users %}
                        <tr class="border-b border-white/5 hover:bg-white/5 transition">
                            <td class="py-2">{{ user.id }}</td>
                            <td>{{ user.name }}</td>
                            <td class="text-gray-400">{{ user.email }}</td>

                            <td>
                                {% if user.is_active %}
                                <span class="text-green-400">Active</span>
                                {% else %}
                                <span class="text-red-400">Inactive</span>
                                {% endif %}
                            </td>

                            <td class="text-gray-500">
                                {{ user.created_at.strftime('%Y-%m-%d') }}
                            </td>
                        </tr>
                        {% endfor %}
                    </tbody>
                </table>
            </section>
        </main>
    </div>

</div>
{% endblock %}
""")
            
# ==========================================
# templates/pages/auth/login.html file create
# ==========================================
def login(file_nm: str):
    with open(file_nm, "w" ,encoding="utf-8") as f:
            f.write("""
{% extends 'layouts/main.html' %}

{% block title %}
Login
{% endblock %}

{% block add_head %}
<style>
    @keyframes blob {

        0%,
        100% {
            transform: translate(0, 0) scale(1);
        }

        33% {
            transform: translate(30px, -50px) scale(1.1);
        }

        66% {
            transform: translate(-20px, 20px) scale(0.9);
        }
    }

    .animate-blob {
        animation: blob 7s infinite;
    }

    .animation-delay-2000 {
        animation-delay: 2s;
    }

    .animation-delay-4000 {
        animation-delay: 4s;
    }

    @keyframes spin {
        to {
            transform: rotate(360deg);
        }
    }

    .animate-spin {
        animation: spin 1s linear infinite;
    }

    @keyframes slideIn {
        from {
            opacity: 0;
            transform: translateY(20px);
        }

        to {
            opacity: 1;
            transform: translateY(0);
        }
    }

    .animate-slide-in {
        animation: slideIn 0.6s ease-out forwards;
    }

    .delay-1 {
        animation-delay: 0.1s;
    }

    .delay-2 {
        animation-delay: 0.2s;
    }

    .delay-3 {
        animation-delay: 0.3s;
    }
</style>
{% endblock %}

{% block main_container %}
<div class="light-mode">
    <div 
        class="min-h-screen flex items-center justify-center px-4 py-8 transition-colors duration-500 bg-gradient-to-br from-blue-50 via-purple-50 to-pink-50">

        <!-- Animated background orbs -->
        <div class="fixed inset-0 overflow-hidden pointer-events-none">
            <div
                class="absolute top-20 left-20 w-72 h-72 rounded-full mix-blend-multiply filter blur-3xl opacity-30 animate-blob bg-purple-400">
            </div>
            <div
                class="absolute top-40 right-20 w-72 h-72 rounded-full mix-blend-multiply filter blur-3xl opacity-30 animate-blob animation-delay-2000 bg-blue-400">
            </div>
            <div
                class="absolute bottom-20 left-1/2 w-72 h-72 rounded-full mix-blend-multiply filter blur-3xl opacity-30 animate-blob animation-delay-4000 bg-pink-400">
            </div>
        </div>

        <!-- Main container -->
        <div class="relative w-full max-w-md z-10">

            <!-- Dark mode toggle -->
            <div class="absolute top-0 right-0 -mt-16 flex items-center gap-2">
                <button onclick="toggleDarkMode()"
                    class="relative inline-flex h-8 w-14 items-center rounded-full transition-colors bg-gray-300"
                    title="Toggle dark mode">
                    <span
                        class="toggle-circle inline-block h-6 w-6 transform rounded-full bg-white transition-transform translate-x-1"></span>
                </button>
                <span class="toggle-emoji text-sm font-medium text-gray-600">☀️</span>
            </div>

            <!-- Glassmorphism Card -->
            <div
                class="glass-card backdrop-blur-xl rounded-3xl border transition-all duration-500 shadow-2xl bg-white/40 border-white/60 shadow-purple-200/30 p-8 md:p-10">

                <!-- Header -->
                <div class="mb-8 text-center animate-slide-in delay-1">
                    <div
                        class="inline-flex items-center justify-center w-16 h-16 rounded-2xl mb-4 bg-gradient-to-br from-purple-400 to-pink-400">
                        <svg class="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                                d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z" />
                        </svg>
                    </div>

                    <h1 class="text-3xl md:text-4xl font-bold mb-2 text-gray-900">
                        Welcome Back
                    </h1>
                    <p class="text-gray-600">
                        Sign in to your account to continue
                    </p>
                </div>

{% if error %}
    <p style="color:red;">{{ error }}</p>
{% endif %}
                 <!-- onsubmit="handleSubmit(event)" -->
                <form action="/login" method="post" id="loginForm" class="space-y-5">

                    <!-- Email -->
                    <div class="animate-slide-in delay-1">
                        <label class="block text-sm font-semibold mb-2 text-gray-700">
                            Email Address
                        </label>
                        <div class="relative">
                            <svg class="absolute left-4 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-500" fill="none"
                                stroke="currentColor" viewBox="0 0 24 24">
                                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                                    d="M3 8l7.89 5.26a2 2 0 002.22 0L21 8M5 19h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z" />
                            </svg>
                            <input type="email" name="email" placeholder="you@example.com"
                                class="w-full pl-12 pr-4 py-3 rounded-xl backdrop-blur-sm transition-all border bg-white/50 border-white/60 text-gray-900 placeholder-gray-500 focus:bg-white/70 focus:border-purple-400/50 focus:ring-2 focus:ring-purple-400/20 outline-none" value="{{ form_data.email if form_data else '' }}"
                                 />
                        </div>
                        <span class="error-text text-red-500 text-sm mt-1 hidden"></span>
                    </div>

                    <!-- Password -->
                    <div class="animate-slide-in delay-2">
                        <div class="flex items-center justify-between mb-2">
                            <label class="block text-sm font-semibold text-gray-700">
                                Password
                            </label>
                            <a href="/forgot-password"
                                class="text-xs font-medium text-purple-600 hover:text-purple-700 transition-colors">
                                Forgot?
                            </a>
                        </div>
                        <div class="relative">
                            <svg class="absolute left-4 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-500" fill="none"
                                stroke="currentColor" viewBox="0 0 24 24">
                                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                                    d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z" />
                            </svg>
                            <input type="password" name="password" placeholder="••••••••"
                                class="w-full pl-12 pr-12 py-3 rounded-xl backdrop-blur-sm transition-all border bg-white/50 border-white/60 text-gray-900 placeholder-gray-500 focus:bg-white/70 focus:border-purple-400/50 focus:ring-2 focus:ring-purple-400/20 outline-none"
                                required />
                            <button type="button" onclick="togglePasswordVisibility(this)"
                                class="absolute right-4 top-1/2 -translate-y-1/2 transition-colors text-gray-500 hover:text-gray-700 cursor-pointer"
                                title="Toggle password visibility">
                                👁️‍🗨️
                            </button>
                        </div>
                        <span class="error-text text-red-500 text-sm mt-1 hidden"></span>
                    </div>

                    <!-- Remember Me Checkbox -->
                    <div class="flex items-center animate-slide-in delay-2">
                        <input type="checkbox" id="rememberMe" name="rememberMe"
                            class="w-4 h-4 rounded border-gray-300 text-purple-600 focus:ring-purple-500 focus:ring-2 cursor-pointer" />
                        <label for="rememberMe" class="ml-2 text-sm text-gray-700 cursor-pointer">
                            Remember me for 30 days
                        </label>
                    </div>

                    <!-- Submit Button -->
                    <button type="submit" id="submitBtn"
                        class="w-full py-3 px-6 rounded-xl font-semibold text-white transition-all duration-300 transform hover:scale-105 active:scale-95 bg-gradient-to-r from-purple-500 to-pink-500 hover:from-purple-600 hover:to-pink-600 shadow-lg shadow-purple-300/50 disabled:opacity-70 disabled:cursor-not-allowed disabled:hover:scale-100 flex items-center justify-center gap-2 animate-slide-in delay-3">
                        Sign In
                        <span>→</span>
                    </button>

                    <!-- Divider -->
                    <div class="flex items-center gap-3 animate-slide-in delay-3">
                        <div class="flex-1 h-px bg-white/30"></div>
                        <span class="text-sm text-gray-600">or continue with</span>
                        <div class="flex-1 h-px bg-white/30"></div>
                    </div>

                    <!-- Social Buttons -->
                    <div class="grid grid-cols-3 gap-3 animate-slide-in delay-3">
                        <button type="button"
                            class="py-3 px-4 rounded-xl font-medium transition-all border bg-white/30 border-white/40 text-gray-900 hover:bg-white/50 flex items-center justify-center"
                            title="Sign in with Google">
                            <span class="text-xl">🔍</span>
                        </button>
                        <button type="button"
                            class="py-3 px-4 rounded-xl font-medium transition-all border bg-white/30 border-white/40 text-gray-900 hover:bg-white/50 flex items-center justify-center"
                            title="Sign in with GitHub">
                            <span class="text-xl">⚙️</span>
                        </button>
                        <button type="button"
                            class="py-3 px-4 rounded-xl font-medium transition-all border bg-white/30 border-white/40 text-gray-900 hover:bg-white/50 flex items-center justify-center"
                            title="Sign in with Microsoft">
                            <span class="text-xl">🪟</span>
                        </button>
                    </div>
                </form>

                <!-- Footer -->
                <p class="text-center text-sm mt-8 text-gray-600 animate-slide-in delay-3">
                    Don't have an account?
                    <a href="/signup" class="font-semibold text-purple-600 hover:text-purple-700 transition-colors">
                        Sign up here
                    </a>
                </p>

                <!-- Additional Info -->
                <div class="mt-8 pt-6 border-t border-white/20 animate-slide-in delay-3">
                    <p class="text-xs text-gray-500 text-center">
                        🔒 Your login is secure and encrypted
                    </p>
                </div>
            </div>

            <!-- Support Link -->
            <div class="text-center mt-6 animate-slide-in delay-3">
                <a href="/support" class="text-sm text-gray-600 hover:text-gray-900 transition-colors">
                    Need help? Contact support →
                </a>
            </div>
        </div>
    </div>
</div>
<script>
    function togglePasswordVisibility(button) {
        const input = button.previousElementSibling;
        const isPassword = input.type === 'password';
        input.type = isPassword ? 'text' : 'password';
        button.textContent = isPassword ? '👁️' : '👁️‍🗨️';
    }
</script>
{% endblock %}
""")

# ==========================================
# templates/pages/auth/registater.html file create
# ==========================================
def registater(file_nm: str):
    with open(file_nm, "w" ,encoding="utf-8") as f:
            f.write("""{% extends 'layouts/main.html' %}

{% block title %}
signup
{% endblock %}

{% block add_head %}
<style>
    @keyframes blob {

        0%,
        100% {
            transform: translate(0, 0) scale(1);
        }

        33% {
            transform: translate(30px, -50px) scale(1.1);
        }

        66% {
            transform: translate(-20px, 20px) scale(0.9);
        }
    }

    .animate-blob {
        animation: blob 7s infinite;
    }

    .animation-delay-2000 {
        animation-delay: 2s;
    }

    .animation-delay-4000 {
        animation-delay: 4s;
    }

    @keyframes spin {
        to {
            transform: rotate(360deg);
        }
    }

    .animate-spin {
        animation: spin 1s linear infinite;
    }
</style>
{% endblock %}

{% block main_container %}
<div class="light-mode">
    <div
        class="min-h-screen flex items-center justify-center px-4 py-8 transition-colors duration-500 bg-gradient-to-br from-blue-50 via-purple-50 to-pink-50">

        <!-- Animated background orbs -->
        <div class="fixed inset-0 overflow-hidden pointer-events-none">
            <div
                class="absolute top-20 left-20 w-72 h-72 rounded-full mix-blend-multiply filter blur-3xl opacity-30 animate-blob bg-purple-400">
            </div>
            <div
                class="absolute top-40 right-20 w-72 h-72 rounded-full mix-blend-multiply filter blur-3xl opacity-30 animate-blob animation-delay-2000 bg-blue-400">
            </div>
            <div
                class="absolute bottom-20 left-1/2 w-72 h-72 rounded-full mix-blend-multiply filter blur-3xl opacity-30 animate-blob animation-delay-4000 bg-pink-400">
            </div>
        </div>

        <!-- Main container -->
        <div class="relative w-full max-w-md z-10">

            <!-- Dark mode toggle -->
            <div class="absolute top-0 right-0 -mt-16 flex items-center gap-2">
                <button onclick="toggleDarkMode()"
                    class="relative inline-flex h-8 w-14 items-center rounded-full transition-colors bg-gray-300">
                    <span
                        class="toggle-circle inline-block h-6 w-6 transform rounded-full bg-white transition-transform translate-x-1"></span>
                </button>
                <span class="toggle-emoji text-sm font-medium text-gray-600">☀️</span>
            </div>

            <!-- Glassmorphism Card -->
            <div
                class="glass-card backdrop-blur-xl rounded-3xl border transition-all duration-500 shadow-2xl bg-white/40 border-white/60 shadow-purple-200/30 p-8 md:p-10">

                <!-- Header -->
                <div class="mb-8 text-center">
                    <div
                        class="inline-flex items-center justify-center w-16 h-16 rounded-2xl mb-4 bg-gradient-to-br from-purple-400 to-pink-400">
                        <svg class="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                                d="M18 9v3m0 0v3m0-3h3m-3 0h-3m-2-5a4 4 0 11-8 0 4 4 0 018 0zM3 20a6 6 0 0112 0v1H3v-1z" />
                        </svg>
                    </div>

                    <h1 class="text-3xl md:text-4xl font-bold mb-2 text-gray-900">
                        Create Account
                    </h1>
                    <p class="text-gray-600">
                        Join us today and unlock amazing features
                    </p>
                </div>
        {% if error %}
            <p style="color:red;">{{ error }}</p>
        {% endif %}
                <!-- Form -->
                <form action="/signup" method="post" id="signupForm" class="space-y-5">

                    <!-- Full Name -->
                    <div>
                        <label class="block text-sm font-semibold mb-2 text-gray-700">
                            Full Name
                        </label>
                        <input type="text" name="name" placeholder="John Doe"
                            class="w-full px-4 py-3 rounded-xl backdrop-blur-sm transition-all border bg-white/50 border-white/60 text-gray-900 placeholder-gray-500 focus:bg-white/70 focus:border-purple-400/50 focus:ring-2 focus:ring-purple-400/20 outline-none" value="{{ form_data.name if form_data else '' }}"
                            required />
                        <span class="error-text text-red-500 text-sm mt-1 hidden flex items-center gap-1"></span>
                    </div>

                    <!-- Email -->
                    <div>
                        <label class="block text-sm font-semibold mb-2 text-gray-700">
                            Email Address
                        </label>
                        <input type="email" name="email" placeholder="you@example.com"
                            class="w-full px-4 py-3 rounded-xl backdrop-blur-sm transition-all border bg-white/50 border-white/60 text-gray-900 placeholder-gray-500 focus:bg-white/70 focus:border-purple-400/50 focus:ring-2 focus:ring-purple-400/20 outline-none" value="{{ form_data.email if form_data else '' }}"
                            required />
                        <span class="error-text text-red-500 text-sm mt-1 hidden flex items-center gap-1"></span>
                    </div>

                    <!-- Password -->
                    <div>
                        <label class="block text-sm font-semibold mb-2 text-gray-700">
                            Password
                        </label>
                        <div class="relative">
                            <input type="password" name="password" placeholder="••••••••"
                                class="w-full px-4 py-3 rounded-xl backdrop-blur-sm transition-all border bg-white/50 border-white/60 text-gray-900 placeholder-gray-500 focus:bg-white/70 focus:border-purple-400/50 focus:ring-2 focus:ring-purple-400/20 outline-none pr-10"
                                required />
                            <button type="button" onclick="togglePasswordVisibility(this)"
                                class="absolute right-3 top-1/2 -translate-y-1/2 transition-colors text-gray-500 hover:text-gray-700 cursor-pointer">
                                👁️‍🗨️
                            </button>
                        </div>
                        <span class="error-text text-red-500 text-sm mt-1 hidden flex items-center gap-1"></span>
                    </div>

                    <!-- Confirm Password -->
                    <div>
                        <label class="block text-sm font-semibold mb-2 text-gray-700">
                            Confirm Password
                        </label>
                        <div class="relative">
                            <input type="password" name="re_password" placeholder="••••••••"
                                class="w-full px-4 py-3 rounded-xl backdrop-blur-sm transition-all border bg-white/50 border-white/60 text-gray-900 placeholder-gray-500 focus:bg-white/70 focus:border-purple-400/50 focus:ring-2 focus:ring-purple-400/20 outline-none pr-10"
                                required />
                            <button type="button" onclick="togglePasswordVisibility(this)"
                                class="absolute right-3 top-1/2 -translate-y-1/2 transition-colors text-gray-500 hover:text-gray-700 cursor-pointer">
                                👁️‍🗨️
                            </button>
                        </div>
                        <span class="error-text text-red-500 text-sm mt-1 hidden flex items-center gap-1"></span>
                    </div>

                    <!-- Submit Button -->
                    <button type="submit" id="submitBtn"
                        class="w-full py-3 px-6 rounded-xl font-semibold text-white transition-all duration-300 transform hover:scale-105 active:scale-95 bg-gradient-to-r from-purple-500 to-pink-500 hover:from-purple-600 hover:to-pink-600 shadow-lg shadow-purple-300/50 disabled:opacity-70 disabled:cursor-not-allowed disabled:hover:scale-100 flex items-center justify-center gap-2">
                        Sign Up
                        <span>→</span>
                    </button>

                    <!-- Divider -->
                    <div class="flex items-center gap-3">
                        <div class="flex-1 h-px bg-white/30"></div>
                        <span class="text-sm text-gray-600">or</span>
                        <div class="flex-1 h-px bg-white/30"></div>
                    </div>

                    <!-- Social Buttons -->
                    <div class="grid grid-cols-2 gap-3">
                        <button type="button"
                            class="py-3 px-4 rounded-xl font-medium transition-all border bg-white/30 border-white/40 text-gray-900 hover:bg-white/50">
                            <span class="text-lg">Google</span>
                        </button>
                        <button type="button"
                            class="py-3 px-4 rounded-xl font-medium transition-all border bg-white/30 border-white/40 text-gray-900 hover:bg-white/50">
                            <span class="text-lg">GitHub</span>
                        </button>
                    </div>
                </form>

                <!-- Footer -->
                <p class="text-center text-sm mt-8 text-gray-600">
                    Already have an account?
                    <a href="/login" class="font-semibold text-purple-600 hover:text-purple-700 transition-colors">
                        Sign In
                    </a>
                </p>
            </div>
        </div>
    </div>
</div>

<script>
    function togglePasswordVisibility(button) {
        const input = button.previousElementSibling;
        const isPassword = input.type === 'password';
        input.type = isPassword ? 'text' : 'password';
        button.textContent = isPassword ? '👁️' : '👁️‍🗨️';
    }
</script>
{% endblock %}
""")

# # ==========================================
# # ___ file create
# # ==========================================
# def name(file_nm: str):
#     with open(file_nm, "w" ,encoding="utf-8") as f:
#             f.write("""

# """)











# ------------------------------------------------------------------------------
# ------------------------------------------------------------------------------
# ------------------------------------------------------------------------------

# ==========================================
# change migration/env.py file database url
# ==========================================
def edit_migration_env():
    file_path = os.path.join("migrations", "env.py")

    if not os.path.exists(file_path):
        print(f"Error: {file_path} not found.")
        return

    with open(file_path, "r", encoding="utf-8") as f:
        lines = f.readlines()

    new_lines = []
    import_added = False
    load_dotenv_added = False
    db_url_added = False
    skipping_connectable = False

    for line in lines:
        stripped = line.strip()

        # engine_from_config(...) block-er baki line-gulo skip kora
        if skipping_connectable:
            if stripped == ")":
                skipping_connectable = False
            continue

        # ১. ইম্পোর্ট অ্যাড করা (একবারই হবে)
        if not import_added and ("from alembic import context" in stripped or stripped.startswith("import")):
            new_lines.append("import os\n")
            new_lines.append("from app.database.database import Base, engine, DATABASE_URL\n")
            new_lines.append("import app.models\n")
            new_lines.append("from dotenv import load_dotenv\n\n")
            import_added = True

        # ২. config = context.config লাইনের আগে load_dotenv() অ্যাড করা
        if "config = context.config" in stripped and not load_dotenv_added:
            new_lines.append("load_dotenv()\n\n")
            load_dotenv_added = True

        # ৩. target_metadata = None লাইনটি রিপ্লেস করা
        if "target_metadata = None" in stripped:
            new_lines.append("target_metadata = Base.metadata\n")
            continue  # এটা দিলে নিচের new_lines.append(line) রান হবে না, ফলে পুরনো লাইনটি বাদ যাবে

        # 4. connectable block: original line likhar AGE-i replace kora
        if stripped == "connectable = engine_from_config(":
            indent = line[: len(line) - len(line.lstrip())]
            new_lines.append(f"{indent}# connectable = engine_from_config(\n")
            new_lines.append(f"{indent}#     config.get_section(config.config_ini_section, {{}}),\n")
            new_lines.append(f'{indent}#     prefix="sqlalchemy.",\n')
            new_lines.append(f"{indent}#     poolclass=pool.NullPool,\n")
            new_lines.append(f"{indent}# )\n")
            new_lines.append(f"{indent}connectable = engine\n")
            skipping_connectable = True
            continue

        # মূল লাইনটি অ্যাড করা (যদি উপরের 'continue' হিট না করে)
        new_lines.append(line)

        # ৪. config = context.config লাইনের পরে DATABASE_URL সেট করা
        if "config = context.config" in stripped and not db_url_added:
            new_lines.append('config.set_main_option("sqlalchemy.url", DATABASE_URL)\n\n')
            db_url_added = True

    with open(file_path, "w", encoding="utf-8") as f:
        f.writelines(new_lines)

    console.print(
        Panel(
            "[bold cyan]Configuration updated Successfully.[/]",
            border_style="green"
        )
    )
