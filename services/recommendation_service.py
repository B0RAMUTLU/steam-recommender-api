from recommenders.base_recommender import BaseRecommender


class RecommendationService:
    """
    Recommendation algoritmasını uygulama katmanına bağlar.

    Hangi algoritmanın kullanıldığını bilmek zorunda değildir.
    BaseRecommender contract'ına uyan herhangi bir implementation
    ile çalışabilir.
    """

    def __init__(
        self,
        recommender: BaseRecommender,
    ):
        self.recommender = recommender

    def get_recommendations(
        self,
        user_id: int,
        limit: int = 10,
    ) -> list[dict]:
        return self.recommender.recommend(
            user_id=user_id,
            limit=limit,
        )