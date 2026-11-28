from datetime import datetime

from sqlmodel import SQLModel


class UserRead(SQLModel):
    id: str
    email: str
    created_at: datetime
