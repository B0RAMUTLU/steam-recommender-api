from fastapi import FastAPI, HTTPException, status
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from database import engine

# Authentication endpoint'lerini içeren router
from routers.auth import router as auth_router

# Kullanıcı CRUD endpoint'lerini içeren router
from routers.users import router as users_router

# Game endpoint'lerini içeren router
from routers.games import router as games_router

from routers import steam

from routers import recommendations


app = FastAPI(
    title="Steam Recommendation API",
    description="Steam oyun öneri sistemi backend projesi",
    version="0.2.0",
)
# /auth ile başlayan authentication endpoint'lerini uygulamaya bağlar
app.include_router(auth_router)

# /users ile başlayan kullanıcı endpoint'lerini uygulamaya bağlar
app.include_router(users_router)

# Game endpoint'lerini ana FastAPI uygulamasına bağlar
app.include_router(games_router)

app.include_router(steam.router)

app.include_router(recommendations.router)

@app.get("/")
def home():
    return {
        "message": "Steam Recommendation API çalışıyor",
        "version": "0.2.0",
    }


@app.get("/health/database")
def database_health_check():
    try:
        with engine.connect() as connection:
            result = connection.execute(text("SELECT 1"))
            test_result = result.scalar_one()

        return {
            "status": "healthy",
            "database": "connected",
            "test_result": test_result,
        }

    except SQLAlchemyError as error:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database bağlantısı kurulamadı.",
        ) from error