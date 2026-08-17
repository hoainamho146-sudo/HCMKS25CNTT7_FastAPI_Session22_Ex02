from pydantic import BaseModel, Field


class MedicalRegister(BaseModel):
    username: str
    password: str
    role: str = Field(pattern="^(doctor|pharmacist)$")


class MedicalLogin(BaseModel):
    username: str
    password: str


class PrescriptionCreate(BaseModel):
    patient_name: str
    medicine: str
    dosage: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    role: str