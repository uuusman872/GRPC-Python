from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy_utils import database_exists, create_database
import settings

Base = declarative_base()

engine = create_engine(settings.DATABASE_URL, echo=True)

SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False
)

if not database_exists(engine.url):
    create_database(engine.url)
    print("Database created.")


from databases.models.users import User
from databases.models.chats import Chats

Base.metadata.create_all(engine)