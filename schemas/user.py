from pydantic import BaseModel, Field


class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=30)
    age: int = Field(ge=13, le=120)
    favorite_game: str = Field(min_length=1, max_length=100)


class UserUpdate(BaseModel):
    username: str = Field(min_length=3, max_length=30)
    age: int = Field(ge=13, le=120)
    favorite_game: str = Field(min_length=1, max_length=100)


class UserResponse(BaseModel):
    id: int
    username: str
    age: int
    favorite_game: str