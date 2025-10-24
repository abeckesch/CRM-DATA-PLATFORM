
# Import SQLAlchemy session and query helpers
from sqlalchemy.orm import Session
from sqlalchemy import or_
from . import models, schemas
from typing import List, Optional, Tuple

# Create a new lead in the database, including optional primary contact and emails
def create_lead(db: Session, lead: schemas.LeadCreate) -> models.Lead:
    # Create Lead model instance from input schema
    db_lead = models.Lead(
        name=lead.name,
        domain=lead.domain,
        status=lead.status,
    )

    # If a primary contact is provided, create and attach it (with emails)
    if lead.primary_contact:
        contact_data = lead.primary_contact
        db_contact = models.Contact(
            first_name=contact_data.first_name,
            last_name=contact_data.last_name,
        )
        # Add all emails for the contact
        for email_data in contact_data.emails:
            db_email = models.ContactEmail(
                value=email_data.value,
                is_primary=email_data.is_primary,
            )
            db_contact.emails.append(db_email)
        db_lead.primary_contact = db_contact

    # Add lead (and related contact/emails) to the session and commit
    db.add(db_lead)
    db.commit()
    db.refresh(db_lead)  # Refresh to get DB-generated fields (e.g. ID)
    return db_lead


# Retrieve a paginated list of leads, optionally filtered by search query and status
# Returns: (list of leads, total count)
def get_leads(
    db: Session,
    q: Optional[str] = None,
    status: Optional[schemas.LeadStatus] = None,
    offset: int = 0,
    limit: int = 100,
) -> Tuple[List[models.Lead], int]:
    query = db.query(models.Lead)

    # Optional filter by status
    if status:
        query = query.filter(models.Lead.status == status)

    # Optional search by name or domain (case-insensitive, partial match)
    if q:
        query = query.filter(
            or_(
                models.Lead.name.ilike(f"%{q}%"),
                models.Lead.domain.ilike(f"%{q}%"),
            )
        )

    total = query.count()  # Total number of matching leads
    leads = query.offset(offset).limit(limit).all()  # Paginated results
    return leads, total


# Update the status of a lead by ID
# Returns: updated Lead or None if not found
def update_lead_status(db: Session, lead_id: int, status: schemas.LeadStatus) -> Optional[models.Lead]:
    db_lead = db.query(models.Lead).filter(models.Lead.id == lead_id).first()
    if db_lead:
        db_lead.status = status
        db.commit()
        db.refresh(db_lead)
    return db_lead
