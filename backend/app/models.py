# SQLAlchemy imports for table/column definitions and relationships
from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime,
    ForeignKey,
    Boolean,
    Enum as SQLAlchemyEnum,
    event,
)
from sqlalchemy.orm import relationship, declarative_base
from sqlalchemy.schema import UniqueConstraint
from datetime import datetime, timezone
import enum

# Base class for all SQLAlchemy models
Base = declarative_base()

# Enum for possible lead statuses
class LeadStatus(enum.Enum):
    new = "new"
    qualified = "qualified"
    lost = "lost"

# Lead table: represents a lead in the CRM
class Lead(Base):
    __tablename__ = "leads"

    id = Column(Integer, primary_key=True, index=True)  # Primary key
    name = Column(String, index=True)                   # Lead name
    domain = Column(String, index=True)                 # Lead's company/domain
    status = Column(SQLAlchemyEnum(LeadStatus), default=LeadStatus.new)  # Lead status
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))  # Creation timestamp (timezone-aware)
    primary_contact_id = Column(Integer, ForeignKey("contacts.id", ondelete="SET NULL"))  # FK to primary contact

    # Relationship to the primary contact (can be null)
    primary_contact = relationship("Contact", back_populates="leads")

# Contact table: represents a contact person for a lead
class Contact(Base):
    __tablename__ = "contacts"

    id = Column(Integer, primary_key=True, index=True)  # Primary key
    first_name = Column(String)                         # First name of contact
    last_name = Column(String)                          # Last name of contact

    # Relationship to all emails for this contact
    emails = relationship("ContactEmail", back_populates="contact", cascade="all, delete-orphan")
    # Relationship to all leads where this contact is primary
    leads = relationship("Lead", back_populates="primary_contact")

# ContactEmail table: represents an email address for a contact
class ContactEmail(Base):
    __tablename__ = "contact_emails"

    id = Column(Integer, primary_key=True, index=True)  # Primary key
    contact_id = Column(Integer, ForeignKey("contacts.id"), nullable=False)  # FK to contact
    value = Column(String, nullable=False)              # Email address
    is_primary = Column(Boolean, default=False)         # Is this the primary email?

    # Relationship back to the contact
    contact = relationship("Contact", back_populates="emails")

    # Ensure each contact can only have each email address once
    __table_args__ = (UniqueConstraint("contact_id", "value", name="uq_contact_email_value"),)

# Event listener: ensures only one primary email per contact (for SQLite)
@event.listens_for(ContactEmail, "before_insert")
@event.listens_for(ContactEmail, "before_update")
def ensure_single_primary_email(mapper, connection, target):
    # If this email is set as primary, set all others for this contact to non-primary
    if target.is_primary:
        connection.execute(
            ContactEmail.__table__.update()
            .where(ContactEmail.contact_id == target.contact_id)
            .values(is_primary=False)
        )
