from pydantic import BaseModel


class RecommendationScoreBreakdown(BaseModel):
    # Kullanıcının genre tercihinden gelen puan
    genre_score: int

    # Aynı geliştiricinin oyunlarına ilgiden gelen bonus
    developer_bonus: int

    # Oyunun çıkış tarihinden gelen yenilik bonusu
    release_bonus: int


class RecommendationResponse(BaseModel):
    id: int
    steam_app_id: int
    name: str
    genre: str
    score: int
    reason: str
    score_breakdown: RecommendationScoreBreakdown