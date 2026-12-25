
from fastapi import FastAPI
from app.database import engine,Base
# from starlette.middleware.sessions import SessionMiddleware
from fastapi.templating import Jinja2Templates
from app.routes import auth, admin, employee
app = FastAPI(
    title="Employee Leave Management System",
    description="A system to manage employee leave applications",
    version="1.0.0"
)

app.include_router(auth.router)
app.include_router(admin.router)
app.include_router(employee.router)



templates=Jinja2Templates(
    directory='templates'
)


# SECRET_KEY = os.getenv("SESSION_SECRET_KEY")

# if not SECRET_KEY:
#     raise RuntimeError("SESSION_SECRET_KEY environment variable is not set")

# app.add_middleware(
#     SessionMiddleware,
#     secret_key=SECRET_KEY,
#     max_age=1800,
#     same_site="lax",
#     https_only=False
# )



Base.metadata.create_all(bind=engine)

@app.get("/")
def home():
    return {
        "message": "Welcome to Employee Leave Management System",
        "status": "Application is running successfully"
    }


@app.get("/db-test")
def database_test():
    try:
        with engine.connect() as connection:
            return {
                "database": "SQLite",
                "status": "Database connected successfully"
            }
    except Exception as e:
        return {
            "status": "Database connection failed",
            "error": str(e)
        }
