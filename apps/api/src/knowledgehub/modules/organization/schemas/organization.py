import uuid

from pydantic import EmailStr, Field

from knowledgehub.common.schema import CamelModel


class InviteIn(CamelModel):
    email: EmailStr
    role: str = "member"


class RoleIn(CamelModel):
    role: str


class MemberOut(CamelModel):
    user_id: uuid.UUID
    email: str
    full_name: str
    role: str


class InviteOut(CamelModel):
    status: str


class AccountIn(CamelModel):
    email: EmailStr
    full_name: str = Field(max_length=120)
    password: str = Field(max_length=128)
    role: str = "member"


class PasswordIn(CamelModel):
    password: str = Field(max_length=128)


class GrantIn(CamelModel):
    kb_id: uuid.UUID
    role: str


class GrantsIn(CamelModel):
    grants: list[GrantIn] = Field(max_length=500)


class GrantOut(CamelModel):
    kb_id: uuid.UUID
    name: str
    visibility: str
    role: str
