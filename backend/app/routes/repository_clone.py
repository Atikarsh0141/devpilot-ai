
import uuid
import shutil

from pathlib import Path
from urllib.parse import urlparse

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, HttpUrl
from git import Repo, GitCommandError

from fastapi import Depends
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.services.repository_service import save_repository

router = APIRouter()

PROJECT_ROOT = Path(__file__).resolve().parents[3]

REPOSITORY_DIR = PROJECT_ROOT / "workspace" / "repositories"

REPOSITORY_DIR.mkdir(parents=True, exist_ok=True)


class CloneRequest(BaseModel):
    repository_url: HttpUrl


@router.post("/clone")
def clone_repository(
    request: CloneRequest,
    db: Session = Depends(get_db)
):

    repository_url = str(request.repository_url)

    # Validate GitHub HTTPS URL
    parsed_url = urlparse(repository_url)

    if (
        parsed_url.scheme != "https"
        or parsed_url.hostname != "github.com"
        or parsed_url.username
        or parsed_url.password
        or not parsed_url.path.strip("/")
    ):
        raise HTTPException(
            status_code=400,
            detail="Only valid public GitHub HTTPS URLs are supported"
        )

    repository_id = str(uuid.uuid4())

    repository_path = REPOSITORY_DIR / repository_id / "project"

    repository_path.parent.mkdir(parents=True, exist_ok=False)

    try:

        Repo.clone_from(
            repository_url,
            repository_path,
            depth=1
        )

        save_repository(
            db,
            repository_id,
            str(repository_path),
            "github_clone"
        )

        return {
            "message": "Repository cloned successfully",
            "repository_id": repository_id,
            "repository_path": str(repository_path),
            "repository_url": repository_url
        }

    except GitCommandError:
        shutil.rmtree(repository_path.parent, ignore_errors=True)

        raise HTTPException(
            status_code=400,
            detail="Unable to clone repository. Check the URL and access."
        )

    except Exception:
        shutil.rmtree(repository_path.parent, ignore_errors=True)

        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred while cloning"
        )
