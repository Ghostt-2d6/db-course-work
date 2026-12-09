from datetime import date

from pydantic import BaseModel, ConfigDict, Field


class PersonBase(BaseModel):
    full_name: str = Field(..., min_length=1, max_length=255)
    birth_date: date | None = None


class PersonRead(PersonBase):
    person_id: int

    model_config = ConfigDict(from_attributes=True)


class MovieActorInput(BaseModel):
    person_id: int = Field(..., ge=1)
    role_name: str | None = Field(default=None, max_length=255)


class MovieActorRead(BaseModel):
    person_id: int
    full_name: str
    role_name: str | None = None

    model_config = ConfigDict(from_attributes=True)
