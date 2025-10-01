from pydantic import BaseModel, field_validator, ValidationError
from errors import HttpError
from typing import Optional

class BaseUserRequest(BaseModel):
    name: str
    password: str

    @field_validator('password')
    @classmethod
    def secure_password(cls, v:str):
        if len(v) <8:
            raise ValueError('Пароль не валидный!')
        return v        

    
class CreateUserRequest(BaseUserRequest):
    pass


class UpdateUserRequest(BaseUserRequest):
    name: str | None = None
    password: str | None = None

    @field_validator('password')
    @classmethod
    def secure_password(cls, v:str):
        if len(v) <8:
            raise ValueError('Пароль не валидный!')
        return v        

class CreateAdvertisementRequest(BaseModel):
    title: str
    description: str
    owner_id: int

    @field_validator('title')
    @classmethod
    def validate_title(cls, v: str):
        v = v.strip()
        if not v:
            raise ValueError('Заголовок не может быть пустым')
        return v

    @field_validator('description')
    @classmethod
    def validate_description(cls, v: str):
        v = v.strip()
        if not v:
            raise ValueError('Описание не может быть пустым')
        return v


class UpdateAdvertisementRequest(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None

    @field_validator('title')
    @classmethod
    def validate_title(cls, v: Optional[str]):
        if v is not None:
            v = v.strip()
            if not v:
                raise ValueError('Заголовок не может быть пустым')
        return v

    @field_validator('description')
    @classmethod
    def validate_description(cls, v: Optional[str]):
        if v is not None:
            v = v.strip()
            if not v:
                raise ValueError('Описание не может быть пустым')
        return v
    
def validate(
    schema: type[
        CreateUserRequest | 
        UpdateUserRequest | 
        CreateAdvertisementRequest | 
        UpdateAdvertisementRequest
    ], 
    json_data: dict
) -> dict:
    try:
        schema_instance = schema(**json_data)
        return schema_instance.model_dump(exclude_unset=True)
    except ValidationError as e:
        errors = e.errors()
        for error in errors:
            error.pop('ctx', None)
        raise HttpError(status_code=400, message=errors)