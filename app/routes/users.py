"""User endpoints: create (POST /users) and read (GET /users, GET /users/{id})."""
from fastapi import APIRouter, Depends, HTTPException, Query, status
from passlib.context import CryptContext
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.schemas.user import UserCreate, UserRead

router = APIRouter(prefix="/users", tags=["users"])

# bcrypt via passlib; rounds=12 is a reasonable default for CPU-bound hashing.
_pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto", bcrypt__rounds=12)


@router.post(
    "",
    response_model=UserRead,
    status_code=status.HTTP_201_CREATED,
    responses={
        409: {"description": "A user with this email already exists."},
        422: {"description": "Payload failed validation."},
    },
)
def create_user(payload: UserCreate, db: Session = Depends(get_db)) -> User:
    """Create a new user. Hashes the plaintext password before persistence."""
    hashed_password = _pwd_context.hash(payload.password)

    user = User(email=payload.email, hashed_password=hashed_password)
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A user with this email already exists.",
        ) from None
    db.refresh(user)
    return user


@router.get(
    "",
    response_model=list[UserRead],
    responses={422: {"description": "Query parameters failed validation."}},
)
def list_users(
    skip: int = Query(0, ge=0, description="Number of users to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of users to return"),
    db: Session = Depends(get_db),
) -> list[User]:
    """Return a paginated list of users, ordered by id ascending."""
    return db.query(User).order_by(User.id).offset(skip).limit(limit).all()


@router.get(
    "/{user_id}",
    response_model=UserRead,
    responses={404: {"description": "No user with that id."}},
)
def get_user(user_id: int, db: Session = Depends(get_db)) -> User:
    """Return a single user by id, or 404 if no such user exists."""
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No user with id={user_id}.",
        )
    return user
