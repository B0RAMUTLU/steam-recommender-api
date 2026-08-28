from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from database import get_db
from models.user import User
from recommenders.content_based_recommender import (
    ContentBasedRecommender,
)
from repositories.game_repository import GameRepository
from repositories.user_game_repository import UserGameRepository
from security.dependencies import get_current_user
from services.recommendation_service import RecommendationService

from schemas.recommendation import RecommendationResponse


router = APIRouter(
    prefix="/recommendations",
    tags=["Recommendations"],
)


def get_recommendation_service(
    database_session: Session = Depends(get_db),
) -> RecommendationService:
    """
    Recommendation pipeline dependency'lerini oluşturur.
    """

    game_repository = GameRepository(database_session)

    user_game_repository = UserGameRepository(
        database_session
    )

    recommender = ContentBasedRecommender(
        game_repository=game_repository,
        user_game_repository=user_game_repository,
    )

    return RecommendationService(
        recommender=recommender
    )


@router.get(
    "/me",
    response_model=list[RecommendationResponse],
)
def get_my_recommendations(
    limit: int = Query(
        default=10,
        ge=1,
        le=50,
    ),
    current_user: User = Depends(get_current_user),
    recommendation_service: RecommendationService = Depends(
        get_recommendation_service
    ),
):
    """
    Giriş yapan kullanıcıya oyun önerileri döndürür.
    """

    return recommendation_service.get_recommendations(
        user_id=current_user.id,
        limit=limit,
    )