
from datetime import datetime, timezone

from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship

from app.database.connection import Base


# 1. Users table
class User(Base):

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(100), nullable=False)
    email = Column(String(150), unique=True, nullable=False)

    created_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc)
    )

    repositories = relationship(
        "Repository",
        back_populates="owner"
    )


# 2. Repositories table
class Repository(Base):

    __tablename__ = "repositories"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False)
    path = Column(String(500), nullable=False)
    language = Column(String(50))

    user_id = Column(Integer, ForeignKey("users.id"))

    created_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc)
    )

    owner = relationship(
        "User",
        back_populates="repositories"
    )

    tasks = relationship(
        "Task",
        back_populates="repository"
    )


# 3. Tasks table
class Task(Base):

    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text)
    status = Column(String(50), default="pending")

    repository_id = Column(
        Integer,
        ForeignKey("repositories.id")
    )

    created_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc)
    )

    repository = relationship(
        "Repository",
        back_populates="tasks"
    )

    executions = relationship(
        "Execution",
        back_populates="task"
    )


# 4. Executions table
class Execution(Base):

    __tablename__ = "executions"

    id = Column(Integer, primary_key=True, index=True)
    status = Column(String(50), default="pending")
    output = Column(Text)

    task_id = Column(
        Integer,
        ForeignKey("tasks.id")
    )

    created_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc)
    )

    task = relationship(
        "Task",
        back_populates="executions"
    )
