class UserRepository:
    def __init__(self):
        self._users: dict[int, dict] = {}
        self._next_user_id = 1

    def create(self, user_data: dict) -> dict:
        new_user = {
            "id": self._next_user_id,
            **user_data,
        }

        self._users[self._next_user_id] = new_user
        self._next_user_id += 1

        return new_user

    def get_all(self) -> list[dict]:
        return list(self._users.values())

    def get_by_id(self, user_id: int) -> dict | None:
        return self._users.get(user_id)

    def update(self, user_id: int, user_data: dict) -> dict:
        updated_user = {
            "id": user_id,
            **user_data,
        }

        self._users[user_id] = updated_user

        return updated_user

    def delete(self, user_id: int) -> None:
        del self._users[user_id]

    def username_exists(
        self,
        username: str,
        exclude_user_id: int | None = None,
    ) -> bool:
        normalized_username = username.lower()

        return any(
            user["username"].lower() == normalized_username
            and user["id"] != exclude_user_id
            for user in self._users.values()
        )


user_repository = UserRepository()