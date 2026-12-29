from datetime import datetime, timezone
from .db_connection import get_session
from .models import EmailAccount, EmailMessage , Classification , EmailAction


def add_account(provider, email_address):
    with get_session() as session:
        account = session.query(EmailAccount).filter_by(
            provider=provider,
            email_address=email_address
        ).first()

        if account is not None:
            return account

        account = EmailAccount(
            provider=provider,
            email_address=email_address
        )

        session.add(account)
        session.commit()
        session.refresh(account)

        return account


def get_account(email_address):
    with get_session() as session:
        return session.query(EmailAccount).filter_by(
            email_address=email_address
        ).first()


def add_email(account_id, message_id, sender, subject, received_at):
    with get_session() as session:
        email = session.query(EmailMessage).filter_by(
            account_id=account_id,
            provider_message_id=message_id
        ).first()

        if email is not None:
            return email

        email = EmailMessage(
            account_id=account_id,
            provider_message_id=message_id,
            sender=sender,
            subject=subject,
            received_at=received_at
        )

        session.add(email)
        session.commit()
        session.refresh(email)

        return email


def email_exists(account_id, message_id):
    with get_session() as session:
        email = session.query(EmailMessage).filter_by(
            account_id=account_id,
            provider_message_id=message_id
        ).first()

        return email is not None

def add_classification(email_id, category, confidence,
                       spam_risk, reason, model_name, prompt_version):

    with get_session() as session:
        result = Classification(
            email_id=email_id,
            category=category,
            confidence=confidence,
            spam_risk=spam_risk,
            reason=reason,
            model_name=model_name,
            prompt_version=prompt_version
        )

        session.add(result)
        session.commit()
        session.refresh(result)

        return result


def get_classifications(email_id):
    with get_session() as session:
        return session.query(Classification).filter_by(
            email_id=email_id
        ).order_by(Classification.created_at.desc()).all()


def add_action(email_id, action_type):
    with get_session() as session:
        action = EmailAction(
            email_id=email_id,
            action_type=action_type,
            action_status="pending"
        )

        session.add(action)
        session.commit()
        session.refresh(action)

        return action


def update_action(action_id, status, error_message=None):
    with get_session() as session:
        action = session.get(EmailAction, action_id)

        if action is None:
            return None

        action.action_status = status
        action.error_message = error_message
        action.executed_at = datetime.now(timezone.utc)

        session.commit()
        session.refresh(action)

        return action