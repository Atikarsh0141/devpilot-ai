from app.database.connection import SessionLocal
from app.database.models import Repository

db = SessionLocal()

try:
    repositories = db.query(Repository).all()

    for repository in repositories:
        print("ID:", repository.id)
        print("Name:", repository.name)
        print("Path:", repository.path)
        print("Source:", repository.language)
        print("--------------------")

finally:
    db.close()