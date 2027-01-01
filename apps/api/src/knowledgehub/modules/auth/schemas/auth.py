import uuid

from pydantic import EmailStr, Field

from knowledgehub.common.schema import CamelModel


class EmailCodeIn(CamelModel):
    email: EmailStr


class VerifyCodeIn(CamelModel):
    email: EmailStr
    code: str = Field(max_length=10)
    full_name: str = Field("", max_length=120)


class PasswordLoginIn(CamelModel):
    email: EmailStr
    password: str = Field(max_length=128)


class ChangePasswordIn(CamelModel):
    current: str = Field("", max_length=128)
    new: str = Field(max_length=128)


class GoogleIn(CamelModel):
    credential: str


class UserOut(CamelModel):
    id: uuid.UUID
    email: str
    full_name: str


class SessionOut(CamelModel):
    token: str
    user: UserOut


class OrgOut(CamelModel):
    id: uuid.UUID
    name: str
    role: str


class MeOut(CamelModel):
    user: UserOut
    organizations: list[OrgOut]


class CodeOut(CamelModel):
    dev_code: str | None


class ConfigOut(CamelModel):
    google_client_id: str
    max_upload_mb: int
    llm_model: str
