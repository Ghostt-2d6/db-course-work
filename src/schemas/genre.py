from pydantic import BaseModel, ConfigDict, Field


class GenreBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)


class GenreRead(GenreBase):
    genre_id: int

    model_config = ConfigDict(from_attributes=True)
