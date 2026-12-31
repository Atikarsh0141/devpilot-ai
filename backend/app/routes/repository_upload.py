
import shutil
import uuid
import zipfile

from pathlib import Path

from fastapi import APIRouter, UploadFile, File, HTTPException

from fastapi import Depends
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.services.repository_service import save_repository


router = APIRouter()

# Project root directory
PROJECT_ROOT = Path(__file__).resolve().parents[3]

# Repository storage directory
REPOSITORY_DIR = PROJECT_ROOT / "workspace" / "repositories"

REPOSITORY_DIR.mkdir(parents=True, exist_ok=True)


@router.post("/upload")
async def upload_repository(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):

    # Check file extension
    if not file.filename or not file.filename.lower().endswith(".zip"):
        raise HTTPException(
            status_code=400,
            detail="Only ZIP files are allowed"
        )

    # Generate unique repository folder
    repository_id = str(uuid.uuid4())

    repository_path = REPOSITORY_DIR / repository_id

    repository_path.mkdir(parents=True, exist_ok=False)

    zip_path = repository_path / "upload.zip"

    try:

        # Save uploaded ZIP file with a size limit
        max_size = 100 * 1024 * 1024
        total_size = 0

        with zip_path.open("wb") as buffer:

            while chunk := await file.read(1024 * 1024):

                total_size += len(chunk)

                if total_size > max_size:
                    raise HTTPException(
                        status_code=413,
                        detail="ZIP file exceeds 100 MB limit"
                    )

                buffer.write(chunk)

        # Extract ZIP safely
        extract_path = repository_path / "project"
        extract_path.mkdir()

        with zipfile.ZipFile(zip_path, "r") as zip_ref:

            for member in zip_ref.infolist():

                target_path = (extract_path / member.filename).resolve()

                if not target_path.is_relative_to(extract_path.resolve()):
                    raise HTTPException(
                        status_code=400,
                        detail="Unsafe ZIP file path detected"
                    )

            zip_ref.extractall(extract_path)

        # Remove original ZIP after extraction
        zip_path.unlink()

        save_repository(
          db,
          repository_id,
          str(extract_path),
          "zip_upload"
        )

        return {
            "message": "Repository uploaded successfully",
            "repository_id": repository_id,
            "repository_path": str(extract_path)
        }

    except zipfile.BadZipFile:
        raise HTTPException(
            status_code=400,
            detail="Invalid ZIP file"
        )

    finally:
        await file.close()
