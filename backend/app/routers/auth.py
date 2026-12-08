from typing import Optional
from app.schemas.user import UserLogin
from pathlib import Path
from uuid import uuid4

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status,
    UploadFile,
    File,
    Form,
)
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.core.security import hash_password, verify_password
from app.core.token import create_access_token

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register_user(
    name: str = Form(...),
    email: str = Form(...),
    phone: Optional[str] = Form(None),
    role: str = Form(...),
    age: Optional[int] = Form(None),
    password: str = Form(...),
    vehicle_number: Optional[str] = Form(None),
    file: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
):
    name = name.strip()
    email = email.strip().lower()
    role = role.strip().lower()

    if role not in ["rider", "driver"]:
        raise HTTPException(400, detail="Invalid role")

    if role == "driver" and not vehicle_number:
        raise HTTPException(400, detail="Vehicle number is required")

    if role == "driver" and not file:
        raise HTTPException(
            status_code=400,
            detail="Address proof document is required for drivers"
        )

    vehicle_number = (
        vehicle_number.strip().upper()
        if vehicle_number else None
    )

    existing_user = db.query(User).filter(
        User.email == email
    ).first()

    if existing_user:
        raise HTTPException(409, detail="Email already registered")

    if phone:
        phone = phone.strip()
        existing_phone = db.query(User).filter(
            User.phone == phone
        ).first()

        if existing_phone:
            raise HTTPException(409, detail="Phone number already registered")

    if vehicle_number:
        existing_vehicle = db.query(User).filter(
            User.vehicle_number == vehicle_number
        ).first()

        if existing_vehicle:
            raise HTTPException(409, detail="Vehicle number already registered")

    filename = None

    if file:
        allowed_extensions = {
            ".pdf": "application/pdf",
            ".jpg": "image/jpeg",
            ".jpeg": "image/jpeg",
            ".png": "image/png",
        }

        extension = Path(file.filename or "").suffix.lower()

        if extension not in allowed_extensions:
            raise HTTPException(
                400,
                detail="Only PDF, JPG and PNG files are allowed"
            )

        content = await file.read(5 * 1024 * 1024 + 1)

        if len(content) > 5 * 1024 * 1024:
            raise HTTPException(
                413,
                detail="File size must not exceed 5 MB"
            )

        valid_file = (
            (extension == ".pdf" and content.startswith(b"%PDF-"))
            or (
                extension in [".jpg", ".jpeg"]
                and content.startswith(b"\xff\xd8\xff")
            )
            or (
                extension == ".png"
                and content.startswith(b"\x89PNG\r\n\x1a\n")
            )
        )

        if not valid_file:
            raise HTTPException(
                400,
                detail="File content does not match its extension"
            )

        upload_dir = (
            Path(__file__).resolve().parents[2]
            / "private_uploads"
            / "address_proofs"
        )

        upload_dir.mkdir(parents=True, exist_ok=True)

        filename = f"{uuid4().hex}{extension}"

        try:
            (upload_dir / filename).write_bytes(content)
        except Exception:
            raise HTTPException(
                500,
                detail="Failed to save address proof"
            )

    db_user = User(
        name=name,
        email=email,
        phone=phone,
        role=role,
        age=age,
        vehicle_number=vehicle_number,
        password=hash_password(password),
        address_proof_document=filename,
        address_proof_status="pending" if role == "driver" else "pending",
    )

    try:
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
    except Exception:
        db.rollback()

        if filename:
            file_path = upload_dir / filename
            if file_path.exists():
                file_path.unlink()

        raise HTTPException(
            500,
            detail="Registration failed"
        )

    return {
        "message": "User registered successfully",
        "user_id": db_user.id,
        "vehicle_number": db_user.vehicle_number,
        "address_proof_status": db_user.address_proof_status,
    }


@router.post("/login")
def login_user(
    user: UserLogin,
    db: Session = Depends(get_db)
):
    db_user = db.query(User).filter(
        User.email == user.email
    ).first()

    if not db_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    if not db_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Your account has been deactivated. Please contact admin."
    )

    if not db_user.password or not verify_password(
        user.password,
        db_user.password
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    access_token = create_access_token(
        data={
            "sub": str(db_user.id),
            "role": db_user.role
        }
    )

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "role": db_user.role
    }
