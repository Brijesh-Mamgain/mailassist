import pytest
from sqlalchemy import create_engine, event
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import sessionmaker
from datetime import datetime, timezone
from src.database.db_connection import Base
from src.database import repository


@pytest.fixture
def test_db(monkeypatch):
    engine = create_engine("sqlite:///:memory:")
    @event.listens_for(engine, "connect")
    def enable_foreign_keys(connection, connection_record):
        cursor = connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()
    Base.metadata.create_all(engine)

    TestSession = sessionmaker(bind=engine)

    monkeypatch.setattr(repository, "get_session", TestSession)

    yield

    Base.metadata.drop_all(engine)
    engine.dispose()


def test_add_account(test_db):
    account = repository.add_account("gmail", "test@example.com")

    assert account.account_id is not None
    assert account.provider == "gmail"
    assert account.email_address == "test@example.com"


def test_get_account(test_db):
    repository.add_account("gmail", "test@example.com")

    account = repository.get_account("test@example.com")

    assert account is not None
    assert account.email_address == "test@example.com"


def test_duplicate_account(test_db):
    account1 = repository.add_account("gmail", "test@example.com")
    account2 = repository.add_account("gmail", "test@example.com")

    assert account1.account_id == account2.account_id


def test_add_email(test_db):
    account = repository.add_account("gmail", "test@example.com")

    email = repository.add_email(
        account.account_id,
        "msg001",
        "sender@example.com",
        "Test Email",
        datetime.now(timezone.utc)
    )

    assert email.id is not None
    assert email.subject == "Test Email"
    assert email.processing_status == "pending"


def test_email_exists(test_db):
    account = repository.add_account("gmail", "test@example.com")

    repository.add_email(
        account.account_id,
        "msg001",
        "sender@example.com",
        "Test Email",
        datetime.now(timezone.utc)
    )

    assert repository.email_exists(account.account_id, "msg001")
    assert not repository.email_exists(account.account_id, "msg002")


def test_duplicate_email(test_db):
    account = repository.add_account("gmail", "test@example.com")

    email1 = repository.add_email(
        account.account_id,
        "msg001",
        "sender@example.com",
        "Test Email",
        datetime.now(timezone.utc)
    )

    email2 = repository.add_email(
        account.account_id,
        "msg001",
        "sender@example.com",
        "Test Email",
        datetime.now(timezone.utc)
    )

    assert email1.id == email2.id

def test_classification(test_db):
    account = repository.add_account("gmail", "test@example.com")

    email = repository.add_email(
        account.account_id,
        "msg001",
        "sender@example.com",
        "Special Offer",
        datetime.now(timezone.utc)
    )

    result = repository.add_classification(
        email.id,
        "PROMOTIONAL",
        0.95,
        0.20,
        "Contains promotional content",
        "test-model",
        "v1"
    )

    assert result.id is not None
    assert result.category == "PROMOTIONAL"
    assert result.confidence == 0.95

    history = repository.get_classifications(email.id)

    assert len(history) == 1
    assert history[0].id == result.id

def test_mailbox_action(test_db):
    account = repository.add_account("gmail", "test@example.com")

    email = repository.add_email(
        account.account_id,
        "msg001",
        "sender@example.com",
        "Spam Email",
        datetime.now(timezone.utc)
    )

    action = repository.add_action(email.id, "SPAM")

    assert action.action_id is not None
    assert action.action_status == "pending"

    updated = repository.update_action(
        action.action_id, "success"
    )

    assert updated.action_status == "success"
    assert updated.executed_at is not None

def test_invalid_account(test_db):
    with pytest.raises(IntegrityError):
        repository.add_email(
            999,
            "msg001",
            "sender@example.com",
            "Test Email",
            datetime.now(timezone.utc)
        )
