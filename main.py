from fastapi import FastAPI, HTTPException, Depends

from database import medical_users, prescriptions
from schemas import (
    MedicalRegister,
    MedicalLogin,
    PrescriptionCreate,
    TokenResponse
)
from password import hash_password, verify_password
from jwt_handler import create_access_token
from auth import get_current_user, require_doctor


app = FastAPI(
    title="MedCare E-Prescription API",
    version="1.0.0"
)


@app.get("/")
def root():
    return {
        "message": "MedCare E-Prescription API"
    }


@app.post("/api/v1/medical/register")
def register_medical_staff(data: MedicalRegister):
    if data.username in medical_users:
        raise HTTPException(
            status_code=400,
            detail="Tài khoản đã tồn tại"
        )

    medical_users[data.username] = {
        "username": data.username,
        "password": hash_password(data.password),
        "role": data.role
    }

    return {
        "message": "Đăng ký tài khoản thành công",
        "username": data.username,
        "role": data.role
    }


@app.post(
    "/api/v1/medical/login",
    response_model=TokenResponse
)
def login(data: MedicalLogin):
    user = medical_users.get(data.username)

    if not user:
        raise HTTPException(
            status_code=401,
            detail="Thông tin đăng nhập không chính xác"
        )

    if not verify_password(
        data.password,
        user["password"]
    ):
        raise HTTPException(
            status_code=401,
            detail="Thông tin đăng nhập không chính xác"
        )

    access_token = create_access_token(
        username=user["username"],
        role=user["role"]
    )

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "role": user["role"]
    }


@app.post("/api/v1/prescriptions")
def create_prescription(
    data: PrescriptionCreate,
    current_user: dict = Depends(require_doctor)
):
    prescription = {
        "id": len(prescriptions) + 1,
        "doctor": current_user["username"],
        "patient_name": data.patient_name,
        "medicine": data.medicine,
        "dosage": data.dosage
    }

    prescriptions.append(prescription)

    return {
        "message": "Tạo đơn thuốc thành công",
        "prescription": prescription
    }


@app.get("/api/v1/prescriptions/view")
def view_prescriptions(
    current_user: dict = Depends(get_current_user)
):
    return {
        "message": "Xem đơn thuốc thành công",
        "user": current_user["username"],
        "role": current_user["role"],
        "prescriptions": prescriptions
    }