# app/schemas/base.py

from pydantic import BaseModel, ConfigDict


class BaseSchema(BaseModel):
    """
    Base schema for all Pydantic models.

    Enables ORM compatibility via from_attributes=True
    so models can be created from SQLAlchemy objects.
    """

    model_config = ConfigDict(from_attributes=True)