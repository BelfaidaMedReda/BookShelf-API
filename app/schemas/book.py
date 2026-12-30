from pydantic import BaseModel, ConfigDict, Field, field_validator

from .author import AuthorResponse


class BookCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200, examples=["Clean Code"])
    author_id: int = Field(ge=1, examples=[5])
    published: bool = Field(default=True)
    description: str = Field(min_length=1, max_length=500, examples=["An introduction to Machine Learning"])
    year: int = Field(ge=1450, le=2026, examples=[2000])

    model_config = ConfigDict(extra="forbid")

    @field_validator("title", "description")
    @classmethod
    def validate_string(cls, input: str):
        input = input.strip()

        if not input :
            raise ValueError("This field cannot be empty")

        return input

class BookReplace(BaseModel):
    title: str = Field(min_length=1, max_length=200, examples=["Clean Code"])
    author_id: int = Field(ge=1, examples=[5])
    published: bool = Field()
    year: int = Field(ge=1450, le=2026, examples=[2000])
    description: str = Field(min_length=1, max_length=500, examples=["An introduction to Machine Learning"])

    model_config = ConfigDict(extra="forbid")

    @field_validator("title", "description")
    @classmethod
    def validate_string(cls, input: str):
        input = input.strip()

        if not input :
            raise ValueError("This field cannot be empty")

        return input

class BookUpdate(BaseModel):
    title: None | str = Field(default=None, min_length=1, max_length=200, examples=["Clean Code"])
    author_id: None | int = Field(default=None, ge=1, examples=[5])
    published: None | bool = Field(default=None)
    year: None | int = Field(default=None, ge=1450, le=2026, examples=[2000])
    description: None | str = Field(default=None, min_length=1, max_length=500, examples=["An introduction to Machine Learning"])

    model_config = ConfigDict(extra="forbid")

    @field_validator("title", "description")
    @classmethod
    def validate_string(cls, input: str):
        input = input.strip()

        if not input :
            raise ValueError("This field cannot be empty")

        return input

class BookResponse(BaseModel):
    id: int
    title: str
    description: str
    published: bool
    year: int
    author: AuthorResponse

    model_config = ConfigDict(from_attributes=True)