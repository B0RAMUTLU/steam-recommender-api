from recommenders.base_recommender import BaseRecommender
from repositories.game_repository import GameRepository
from repositories.user_game_repository import UserGameRepository

from datetime import date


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

        # Genre -> kullanıcının toplam oynama süresi
        genre_scores: dict[str, int] = {}

        # Developer -> kullanıcının toplam oynama süresi
        developer_scores: dict[str, int] = {}

        for user_game in user_games:
            game = user_game.game
            playtime = user_game.playtime_minutes

            # Hiç oynanmamış oyunlar tercih profiline katkı sağlamasın.
            if playtime <= 0:
                continue

            genre_scores[game.genre] = (
                genre_scores.get(game.genre, 0)
                + playtime
            )

            if game.developer:
                developer_scores[game.developer] = (
                    developer_scores.get(game.developer, 0)
                    + playtime
                )

        # Recommendation için bütün katalog oyunlarını al.
        games = self.game_repository.get_all()

        recommendations = []

        for game in games:
            # Kullanıcının zaten sahip olduğu oyunu önerme.
            if game.id in owned_game_ids:
                continue

            # Kullanıcının bu genre'a olan ilgisi.
            genre_score = genre_scores.get(
                game.genre,
                0,
            )

            # Kullanıcının aynı developer'ın oyunlarına ilgisi.
            developer_score = 0

            if game.developer:
                developer_score = developer_scores.get(
                    game.developer,
                    0,
                )


            developer_bonus = min(
                int(developer_score * 0.10),
                5000,
            )

            # Yeni çıkan oyunlara ek bonus.
            release_bonus = 0

            if game.release_date is not None:
                age_days = max(
                    0,
                    (date.today() - game.release_date).days,
                )

                age_years = age_days / 365.25

                # Oyun eskidikçe bonus yumuşak şekilde azalır.
                # Yeni oyun ≈ 5000 puan,
                # 3 yıllık ≈ 2500,
                # 10 yıllık ≈ 1150 civarı.
                release_bonus = int(
                    5000 / (1 + age_years / 3)
                )

            score = (
                genre_score
                + developer_bonus
                + release_bonus
            )

            if score <= 0:
                continue

            recommendations.append(
                {
                    "id": game.id,
                    "steam_app_id": game.steam_app_id,
                    "name": game.name,
                    "genre": game.genre,
                    "score": score,
                    "reason": (
                        f"{game.genre} türü tercihin, "
                        f"{game.developer or 'geliştirici'} ilgisi "
                        f"ve oyunun çıkış tarihi dikkate alınarak önerildi."
                    ),
                    "score_breakdown": {
                        "genre_score": genre_score,
                        "developer_bonus": developer_bonus,
                        "release_bonus": release_bonus,
                    },
                }
            )

        # En yüksek score önce gelsin.
        recommendations.sort(
            key=lambda recommendation: recommendation["score"],
            reverse=True,
        )

        return recommendations[:limit]