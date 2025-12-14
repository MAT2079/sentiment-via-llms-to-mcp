from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from ..config.settings import settings
import os
from urllib.parse import urlparse

# Ensure sqlite folder exists when using a file path
if settings.DATABASE_URL.startswith("sqlite:"):
    # extract path after sqlite:/// or sqlite:///
    path = settings.DATABASE_URL.replace("sqlite:///", "")
    dirp = os.path.dirname(path)
    if dirp and not os.path.exists(dirp):
        os.makedirs(dirp, exist_ok=True)

engine = create_engine(settings.DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()

def init_db():
    from . import models

    Base.metadata.create_all(bind=engine)
