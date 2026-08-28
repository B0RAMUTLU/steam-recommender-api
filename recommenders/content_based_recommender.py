from recommenders.base_recommender import BaseRecommender
from repositories.game_repository import GameRepository
from repositories.user_game_repository import UserGameRepository


class ContentBasedRecommender(BaseRecommender):
    """
    Kullanıcının oynama sürelerinden genre tercihlerini çıkararak
    sahip olmadığı oyunları puanlar.
    """

    def __init__(
        self,
        game_repository: GameRepository,
        user_game_repository: UserGameRepository,
    ):
        self.game_repository = game_repository
        self.user_game_repository = user_game_repository

    def recommend(
        self,
        user_id: int,
        limit: int = 10,
    ) -> list[dict]:

        # Kullanıcının sahip olduğu oyunları al.
        user_games = self.user_game_repository.get_by_user_id(
            user_id
        )

        # Kullanıcının sahip olduğu oyunların bizim DB ID'leri.
        owned_game_ids = {
            user_game.game_id
            for user_game in user_games
        }

        # Genre -> toplam oynama süresi
        genre_scores: dict[str, int] = {}

        for user_game in user_games:
            # UserGame.game relationship'i üzerinden Game'e ulaşıyoruz.
            genre = user_game.game.genre

            playtime = user_game.playtime_minutes

            # 0 dakika oynanmış oyun recommendation tercihine
            # katkı sağlamasın.
            if playtime <= 0:
                continue

            genre_scores[genre] = (
                genre_scores.get(genre, 0)
                + playtime
            )

        # Recommendation için bütün katalog oyunlarını al.
        games = self.game_repository.get_all()

        recommendations = []

        for game in games:
            # Kullanıcının zaten sahip olduğu oyunu önerme.
            if game.id in owned_game_ids:
                continue

            score = genre_scores.get(
                game.genre,
                0,
            )

            recommendations.append(
                {
                    "id": game.id,
                    "steam_app_id": game.steam_app_id,
                    "name": game.name,
                    "genre": game.genre,
                    "score": score,
                    "reason": (
                        f"{game.genre} türündeki oyunları "
                        f"oynama sürene göre önerildi."
                    ),
                }
            )

        # En yüksek score önce gelsin.
        recommendations.sort(
            key=lambda recommendation: recommendation["score"],
            reverse=True,
        )

        return recommendations[:limit]