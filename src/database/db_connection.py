from sqlalchemy import create_engine, event
from sqlalchemy.orm import declarative_base, sessionmaker

db_url = "sqlite:///mailassist.db"
engine = create_engine(db_url)

@event.listens_for(engine, "connect")
def enable_foreign_keys(connection, connection_record):
    cursor = connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


Session = sessionmaker(bind=engine)
Base = declarative_base()

def get_session():
    return Session()

def init_db():
    from . import models
    Base.metadata.create_all(engine)