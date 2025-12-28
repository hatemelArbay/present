from collections.abc import AsyncGenerator
import os
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    create_async_engine,
    async_sessionmaker,
    AsyncSession,
)
from sqlmodel import SQLModel

from models.sql.async_presentation_generation_status import (
    AsyncPresentationGenerationTaskModel,
)
from models.sql.image_asset import ImageAsset
from models.sql.key_value import KeyValueSqlModel
from models.sql.ollama_pull_status import OllamaPullStatus
from models.sql.presentation import PresentationModel
from models.sql.slide import SlideModel
from models.sql.presentation_layout_code import PresentationLayoutCodeModel
from models.sql.template import TemplateModel
from models.sql.user import User
from models.sql.webhook_subscription import WebhookSubscription
from utils.db_utils import get_database_url_and_connect_args


database_url, connect_args = get_database_url_and_connect_args()

sql_engine: AsyncEngine = create_async_engine(database_url, connect_args=connect_args)
async_session_maker = async_sessionmaker(sql_engine, expire_on_commit=False)


async def get_async_session() -> AsyncGenerator[AsyncSession, None]:
    async with async_session_maker() as session:
        yield session


# Container DB (Lives inside the container)
# Use relative path for local development, absolute path for Docker
container_db_path = os.getenv("CONTAINER_DB_PATH")
if not container_db_path:
    # Default to project root for local development
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
    container_db_path = os.path.join(base_dir, "container.db")
# Normalize path for SQLite (use forward slashes and ensure absolute path)
container_db_path = os.path.abspath(container_db_path).replace("\\", "/")
container_db_url = f"sqlite+aiosqlite:///{container_db_path}"
container_db_engine: AsyncEngine = create_async_engine(
    container_db_url, connect_args={"check_same_thread": False}
)
container_db_async_session_maker = async_sessionmaker(
    container_db_engine, expire_on_commit=False
)


async def get_container_db_async_session() -> AsyncGenerator[AsyncSession, None]:
    async with container_db_async_session_maker() as session:
        yield session


# Migration function to add user_id column if it doesn't exist
async def migrate_add_user_id_to_presentations():
    """Add user_id column to presentations table if it doesn't exist."""
    async with sql_engine.begin() as conn:
        await conn.run_sync(
            lambda sync_conn: _migrate_add_user_id_sync(sync_conn)
        )


def _migrate_add_user_id_sync(sync_conn):
    """Synchronous helper to add user_id column."""
    from sqlalchemy import inspect, text
    
    inspector = inspect(sync_conn)
    tables = inspector.get_table_names()
    
    if "presentations" in tables:
        columns = [col["name"] for col in inspector.get_columns("presentations")]
        if "user_id" not in columns:
            # Add user_id column as nullable TEXT (SQLite stores UUIDs as TEXT)
            # This allows backward compatibility with existing presentations
            sync_conn.execute(
                text("ALTER TABLE presentations ADD COLUMN user_id TEXT")
            )
            # Create index for better query performance
            try:
                sync_conn.execute(
                    text("CREATE INDEX IF NOT EXISTS ix_presentations_user_id ON presentations(user_id)")
                )
            except Exception:
                # Index might already exist, ignore
                pass
            sync_conn.commit()


# Create Database and Tables
async def create_db_and_tables():
    async with sql_engine.begin() as conn:
        await conn.run_sync(
            lambda sync_conn: SQLModel.metadata.create_all(
                sync_conn,
                tables=[
                    User.__table__,
                    PresentationModel.__table__,
                    SlideModel.__table__,
                    KeyValueSqlModel.__table__,
                    ImageAsset.__table__,
                    PresentationLayoutCodeModel.__table__,
                    TemplateModel.__table__,
                    WebhookSubscription.__table__,
                    AsyncPresentationGenerationTaskModel.__table__,
                ],
            )
        )
    
    # Run migration to add user_id column if needed
    await migrate_add_user_id_to_presentations()

    async with container_db_engine.begin() as conn:
        await conn.run_sync(
            lambda sync_conn: SQLModel.metadata.create_all(
                sync_conn,
                tables=[OllamaPullStatus.__table__],
            )
        )
