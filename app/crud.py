from sqlalchemy.orm import Session
from sqlalchemy import or_, extract, and_
from datetime import date, timedelta
from app import models, schemas


def get_contact(db: Session, contact_id: int):
    return db.query(models.Contact).filter(models.Contact.id == contact_id).first()


def get_contacts(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Contact).offset(skip).limit(limit).all()


def search_contacts(db: Session, query: str, skip: int = 0, limit: int = 100):
    return (
        db.query(models.Contact)
        .filter(
            or_(
                models.Contact.first_name.ilike(f"%{query}%"),
                models.Contact.last_name.ilike(f"%{query}%"),
                models.Contact.email.ilike(f"%{query}%"),
            )
        )
        .offset(skip)
        .limit(limit)
        .all()
    )


def get_upcoming_birthdays(db: Session):
    today = date.today()
    next_week = today + timedelta(days=7)

    if today.year == next_week.year:
        return (
            db.query(models.Contact)
            .filter(
                and_(
                    extract("month", models.Contact.birth_date) >= today.month,
                    extract("month", models.Contact.birth_date) <= next_week.month,
                    extract("day", models.Contact.birth_date) >= today.day,
                    extract("day", models.Contact.birth_date) <= next_week.day,
                )
            )
            .all()
        )
    else:
        return (
            db.query(models.Contact)
            .filter(
                or_(
                    and_(
                        extract("month", models.Contact.birth_date) == today.month,
                        extract("day", models.Contact.birth_date) >= today.day,
                    ),
                    and_(
                        extract("month", models.Contact.birth_date) == next_week.month,
                        extract("day", models.Contact.birth_date) <= next_week.day,
                    ),
                )
            )
            .all()
        )


def create_contact(db: Session, contact: schemas.ContactCreate):
    db_contact = models.Contact(**contact.dict())
    db.add(db_contact)
    db.commit()
    db.refresh(db_contact)
    return db_contact


def update_contact(db: Session, contact_id: int, contact: schemas.ContactUpdate):
    db_contact = (
        db.query(models.Contact).filter(models.Contact.id == contact_id).first()
    )
    if db_contact:
        for key, value in contact.dict().items():
            setattr(db_contact, key, value)
        db.commit()
        db.refresh(db_contact)
    return db_contact


def delete_contact(db: Session, contact_id: int):
    db_contact = (
        db.query(models.Contact).filter(models.Contact.id == contact_id).first()
    )
    if db_contact:
        db.delete(db_contact)
        db.commit()
    return db_contact
