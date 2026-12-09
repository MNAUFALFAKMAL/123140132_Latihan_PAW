from pydantic import BaseModel, Field


class MatkulBase(BaseModel):
    kode: str = Field(pattern=r"^IF\d{2}-\d{5}$")
    nama: str = Field(min_length=3)
    sks: int = Field(ge=1, le=6)
    deskripsi: str | None = None


class MatkulCreate(MatkulBase):
    pass


class MatkulResponse(MatkulBase):
    id: int

    model_config = {"from_attributes": True}
