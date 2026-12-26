from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

db_url = "sqlite:///mailassist.db"

engine = create_engine(db_url)

Session = sessionmaker(bind=engine)

Base = declarative_base()

def get_session():
    return Session()

def init_db():
    from . import models

    Base.metadata.create_all(engine)