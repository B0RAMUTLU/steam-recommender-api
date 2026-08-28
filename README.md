# Steam Game Recommendation API

A FastAPI backend application that integrates with Steam, synchronizes
a user's game library and playtime data, and generates personalized
game recommendations.

## Features

- User registration and authentication with JWT
- Role-based authorization for USER and ADMIN
- PostgreSQL database with SQLAlchemy ORM
- Alembic database migrations
- Game CRUD operations
- Steam Web API integration
- Steam game catalog import
- Steam user library synchronization
- Playtime and last-played tracking
- Duplicate game protection
- Content-based game recommendations
- Genre preference scoring
- Developer preference scoring
- Release-date recency scoring
- Explainable recommendation score breakdown

## Architecture

The project uses a layered architecture:

Router
→ Service
→ Repository
→ PostgreSQL

External Steam data is accessed through a Provider layer:

Steam API
→ SteamGameProvider
→ Service
→ Repository
→ PostgreSQL

The recommendation system uses:

BaseRecommender
→ ContentBasedRecommender
→ RecommendationService
→ API

## Technologies

- Python
- FastAPI
- PostgreSQL
- SQLAlchemy
- Alembic
- Pydantic
- JWT
- Docker
- Steam Web API
- Requests

## Recommendation Logic

The current recommendation algorithm is a content-based weighted
scoring system.

It uses:

- User playtime
- Genre affinity
- Developer affinity
- Game release date / recency

Example:

Final Score =
Genre Score
+ Developer Bonus
+ Release Date Bonus

Already-owned games are excluded from recommendations.

The API also returns a score breakdown to make recommendations
explainable.

## Main Endpoints

- POST `/auth/register`
- POST `/auth/login`
- GET `/auth/me`
- GET `/games`
- POST `/games/steam/import`
- POST `/steam/library/sync`
- GET `/recommendations/me`

## Running the Project

Start PostgreSQL with Docker.

Run migrations:

```bash
alembic upgrade head

Start FastAPI:

python3 -m uvicorn main:app --reload

Swagger Documentation:

http://127.0.0.1:8000/docs

## Environment Variables

Create a `.env` file in the project root and define the required configuration values.

Example:

```env
DATABASE_URL=postgresql+psycopg://USER:PASSWORD@localhost:5433/DATABASE_NAME
SECRET_KEY=your_jwt_secret_key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
STEAM_API_KEY=your_steam_api_key


routers/
    HTTP endpoints and request handling

services/
    Business logic and application workflows

repositories/
    Database access layer

providers/
    External API integrations such as Steam

recommenders/
    Recommendation algorithms and abstractions

models/
    SQLAlchemy database models

schemas/
    Pydantic request and response models

alembic/
    Database migrations

Future Improvements:

multiple genres
collaborative filtering
ML recommender
async API calls
automated tests