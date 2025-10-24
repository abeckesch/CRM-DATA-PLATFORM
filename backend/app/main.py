# Import necessary modules from FastAPI, SQLAlchemy, and typing
from fastapi import FastAPI, Depends, HTTPException, status, Query, Body
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List, Optional

# Import internal modules for CRUD operations, models, schemas, and database session/engine
from . import crud, models, schemas
from .database import SessionLocal, engine, get_db

# Create all database tables based on the SQLAlchemy models (if not already present)
models.Base.metadata.create_all(bind=engine)

# Initialize FastAPI application
app = FastAPI()

# Define allowed origins for CORS (Cross-Origin Resource Sharing)
origins = [
    "http://localhost:5173",  # Frontend development server
]

# Add CORS middleware to allow frontend to communicate with backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Endpoint: Create a new lead
# POST /leads
# Expects: LeadCreate schema in request body
# Returns: Created Lead (with ID)
@app.post("/leads", response_model=schemas.Lead, status_code=status.HTTP_201_CREATED)
def create_lead(lead: schemas.LeadCreate, db: Session = Depends(get_db)):
    return crud.create_lead(db=db, lead=lead)


# Endpoint: Get a paginated list of leads, with optional search and status filter
# GET /leads
# Query params: q (search), status, offset, limit
# Returns: PaginatedLeadList (items, total, limit, offset)
@app.get("/leads", response_model=schemas.PaginatedLeadList)
def read_leads(
    q: Optional[str] = Query(None, min_length=1),
    status: Optional[schemas.LeadStatus] = None,
    offset: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    leads, total = crud.get_leads(db, q=q, status=status, offset=offset, limit=limit)
    return {"items": leads, "total": total, "limit": limit, "offset": offset}


# Endpoint: Update the status of a specific lead
# POST /leads/{lead_id}/status
# Expects: LeadStatusUpdate in request body
# Returns: Updated Lead
@app.post("/leads/{lead_id}/status", response_model=schemas.Lead)
def update_lead_status(
    lead_id: int,
    status_update: schemas.LeadStatusUpdate,
    db: Session = Depends(get_db),
):
    db_lead = crud.update_lead_status(db=db, lead_id=lead_id, status=status_update.status)
    if db_lead is None:
        raise HTTPException(status_code=404, detail="Lead not found")
    return db_lead
