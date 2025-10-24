# Pydantic models (schemas) for data validation and serialization
from pydantic import BaseModel, EmailStr
from typing import List, Optional
from datetime import datetime
from .models import LeadStatus


# --- Contact Email Schemas ---

# Base schema for a contact's email address.
# Contains the core fields for an email.
class ContactEmailBase(BaseModel):
    value: EmailStr  # The email address itself, validated as an email string.
    is_primary: bool = False  # Flag to indicate if this is the primary email for the contact.


# Schema for creating a new contact email.
# Inherits from ContactEmailBase, used for input data when creating an email.
class ContactEmailCreate(ContactEmailBase):
    pass


# Schema for representing a contact email, including database-generated fields.
# Used for output data (e.g., when retrieving a contact).
class ContactEmail(ContactEmailBase):
    id: int  # The unique ID of the email record in the database.
    contact_id: int  # The foreign key linking to the contact.

    class Config:
        orm_mode = True  # Allows the model to be populated from an ORM object.


# --- Contact Schemas ---

# Base schema for a contact.
# Contains the core fields for a contact person.
class ContactBase(BaseModel):
    first_name: str
    last_name: str


# Schema for creating a new contact.
# Can include a list of emails to be created at the same time.
class ContactCreate(ContactBase):
    emails: List[ContactEmailCreate] = []  # A list of new emails for this contact.


# Schema for representing a contact, including database-generated fields and relationships.
# Used for output data.
class Contact(ContactBase):
    id: int  # The unique ID of the contact in the database.
    emails: List[ContactEmail] = []  # The list of associated email objects.

    class Config:
        orm_mode = True  # Allows the model to be populated from an ORM object.


# --- Lead Schemas ---

# Base schema for a lead.
# Contains the core fields for a lead.
class LeadBase(BaseModel):
    name: str  # The name of the lead (e.g., company name).
    domain: Optional[str] = None  # The domain of the lead's company.
    status: LeadStatus = LeadStatus.new  # The current status of the lead.


# Schema for creating a new lead.
# Can include a primary contact to be created at the same time.
class LeadCreate(LeadBase):
    primary_contact: Optional[ContactCreate] = None  # An optional new contact to be set as primary.


# Schema for representing a lead, including database-generated fields and relationships.
# Used for output data.
class Lead(LeadBase):
    id: int  # The unique ID of the lead in the database.
    created_at: datetime  # The timestamp when the lead was created.
    primary_contact: Optional[Contact] = None  # The associated primary contact object.

    class Config:
        orm_mode = True  # Allows the model to be populated from an ORM object.


# Schema for updating just the lead status.
# Used for the specific status update endpoint.
class LeadStatusUpdate(BaseModel):
    status: LeadStatus


# --- Pagination Schema ---

# Schema for a paginated list of leads.
# Used to structure the response when returning a list of leads with pagination info.
class PaginatedLeadList(BaseModel):
    items: List[Lead]  # The list of lead items on the current page.
    total: int  # The total number of leads available.
    limit: int  # The number of items per page.
    offset: int  # The starting offset for the current page.
