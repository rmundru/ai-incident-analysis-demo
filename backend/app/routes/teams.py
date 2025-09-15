from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..database import get_db, Team
from ..models.incident import Team as TeamModel
from typing import List

router = APIRouter(prefix="/api/teams", tags=["teams"])

@router.get("/", response_model=List[TeamModel])
def get_teams(db: Session = Depends(get_db)):
    """Get list of all teams"""
    return db.query(Team).all()