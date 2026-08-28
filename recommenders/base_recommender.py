from abc import ABC, abstractmethod


class BaseRecommender(ABC):
    """
    Recommendation algoritmalarının uyması gereken contract.

    Bugün content-based kullanıyoruz.
    İleride collaborative filtering veya ML modeli
    eklenirse aynı interface üzerinden kullanılabilir.
    """

    @abstractmethod
    def recommend(
        self,
        user_id: int,
        limit: int = 10,
    ) -> list[dict]:
        pass