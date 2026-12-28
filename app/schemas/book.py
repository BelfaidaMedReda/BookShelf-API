from pydantic import BaseModel, ConfigDict, Field, field_validator


class BookCreate(BaseModel):
    title: str = Field(min_length=1, max_length=150, examples=["Clean Code"])
    author: str = Field(min_length=1, max_length=100, examples=["Robert C. Martin"])
    year: int = Field(ge=1450, le=2026, examples=[2000])

    model_config = ConfigDict(extra="forbid")

    @field_validator("title", "author")
    @classmethod
    def validate_string(cls, input: str):
        input = input.strip()

        if not input :
            raise ValueError("This field cannot be empty")

        return input


class BookReplace(BaseModel):
    title: str
    author: str
    year: int

    model_config = ConfigDict(extra="forbid")

class BookUpdate(BaseModel):
    title: str
    author: str
    year: int

    model_config = ConfigDict(extra="forbid")

class BookResponse(BaseModel):
    id: int
    title: str
    author: str
    year: int

    model_config = ConfigDict(from_attributes=True)