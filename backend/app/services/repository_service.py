
from pathlib import Path

from sqlalchemy.orm import Session

from app.database.models import Repository


def save_repository(
    db: Session,
    repository_id: str,
    repository_path: str,
    source: str
):
    path = Path(repository_path)

    repository = Repository(
        name=repository_id,
        path=str(path),
        language=source,
        user_id=None
    )

    db.add(repository)
    db.commit()
    db.refresh(repository)

    return repository
