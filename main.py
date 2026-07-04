"""
main.py
Social Media Post API
PROG315 - Object-Oriented Programming 2 | Final Project
Limkokwing University of Creative Technology, Sierra Leone

A FastAPI-based REST API implementing industry-standard practices:
FastAPI + PostgreSQL/SQLAlchemy + JWT auth + dependency injection + async I/O.

SDG Alignment: SDG 9 - Industry, Innovation and Infrastructure
(provides open, reusable digital infrastructure that Sierra Leonean youth
can extend to build local social/community platforms), and supports
SDG 4 - Quality Education by giving students a free, well-documented
reference implementation of a production-style API.
"""

import asyncio
from typing import List, Optional

from fastapi import FastAPI, Depends, HTTPException, status, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from sqlalchemy import func, text

from . import models, schemas, auth
from .database import engine, get_db, Base

# Create all tables on startup (use Alembic migrations in a real production rollout)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Social Media Post API",
    description=(
        "An industry-standard FastAPI application for managing social media "
        "posts, comments, and likes. Built as the PROG315 OOP2 final project "
        "at Limkokwing University of Creative Technology, Sierra Leone."
    ),
    version="1.0.0",
    contact={"name": "Mohamed Alieu Sesay", "email": "905005684@student.limkokwing.edu.sl"},
)

# CORS - permissive for development; restrict origins in production deployment
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =========================================================
# Root & health check
# =========================================================

@app.get("/", tags=["Root"])
def read_root():
    return {
        "message": "Social Media Post API is running.",
        "docs": "/docs",
        "redoc": "/redoc",
    }


@app.get("/health", tags=["Root"])
async def health_check(db: Session = Depends(get_db)):
    """Async I/O-bound demonstration task: simulates a non-blocking health probe."""
    await asyncio.sleep(0)  # yields control back to the event loop (async/await demo)
    db.execute(text("SELECT 1"))
    return {"status": "ok"}


# =========================================================
# Auth routes
# =========================================================

@app.post("/auth/register", response_model=schemas.UserOut, status_code=status.HTTP_201_CREATED, tags=["Auth"])
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    existing = db.query(models.User).filter(
        (models.User.username == user.username) | (models.User.email == user.email)
    ).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username or email already registered")

    new_user = models.User(
        username=user.username,
        email=user.email,
        full_name=user.full_name,
        hashed_password=auth.get_password_hash(user.password),
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


@app.post("/auth/login", response_model=schemas.Token, tags=["Auth"])
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    """OAuth2-compatible token login, used by Swagger UI's Authorize button."""
    user = auth.authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = auth.create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer"}


@app.get("/auth/me", response_model=schemas.UserOut, tags=["Auth"])
def read_current_user(current_user: models.User = Depends(auth.get_current_active_user)):
    return current_user


# =========================================================
# User routes
# =========================================================

@app.get("/users", response_model=List[schemas.UserOut], tags=["Users"])
def list_users(
    skip: int = 0,
    limit: int = Query(default=20, le=100),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    return db.query(models.User).offset(skip).limit(limit).all()


@app.get("/users/{user_id}", response_model=schemas.UserOut, tags=["Users"])
def get_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user


@app.put("/users/me", response_model=schemas.UserOut, tags=["Users"])
def update_current_user(
    payload: schemas.UserUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    if payload.full_name is not None:
        current_user.full_name = payload.full_name
    if payload.email is not None:
        current_user.email = payload.email
    db.commit()
    db.refresh(current_user)
    return current_user


@app.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Users"])
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.require_admin),
):
    """Admin-only: delete a user account (role-based access control)."""
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    db.delete(user)
    db.commit()
    return None


# =========================================================
# Post routes (core CRUD)
# =========================================================

@app.post("/posts", response_model=schemas.PostOut, status_code=status.HTTP_201_CREATED, tags=["Posts"])
def create_post(
    post: schemas.PostCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    new_post = models.Post(**post.model_dump(), owner_id=current_user.id)
    db.add(new_post)
    db.commit()
    db.refresh(new_post)
    return new_post


@app.get("/posts", response_model=List[schemas.PostOut], tags=["Posts"])
async def list_posts(
    skip: int = 0,
    limit: int = Query(default=20, le=100),
    owner_id: Optional[int] = None,
    db: Session = Depends(get_db),
):
    """
    Publicly readable feed endpoint (no auth required), demonstrating an
    async I/O-bound route. Supports optional filtering by owner_id.
    """
    await asyncio.sleep(0)
    query = db.query(models.Post)
    if owner_id is not None:
        query = query.filter(models.Post.owner_id == owner_id)
    return query.order_by(models.Post.created_at.desc()).offset(skip).limit(limit).all()


@app.get("/posts/{post_id}", response_model=schemas.PostDetail, tags=["Posts"])
def get_post(post_id: int, db: Session = Depends(get_db)):
    post = db.query(models.Post).filter(models.Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")
    like_count = db.query(func.count(models.Like.id)).filter(models.Like.post_id == post_id).scalar()
    result = schemas.PostDetail.model_validate(post)
    result.like_count = like_count or 0
    return result


@app.put("/posts/{post_id}", response_model=schemas.PostOut, tags=["Posts"])
def update_post(
    post_id: int,
    payload: schemas.PostUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    post = db.query(models.Post).filter(models.Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")
    if post.owner_id != current_user.id and current_user.role != models.RoleEnum.admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to modify this post")

    if payload.content is not None:
        post.content = payload.content
    if payload.image_url is not None:
        post.image_url = payload.image_url
    db.commit()
    db.refresh(post)
    return post


@app.delete("/posts/{post_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Posts"])
def delete_post(
    post_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    post = db.query(models.Post).filter(models.Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")
    if post.owner_id != current_user.id and current_user.role != models.RoleEnum.admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to delete this post")
    db.delete(post)
    db.commit()
    return None


# =========================================================
# Comment routes
# =========================================================

@app.post("/posts/{post_id}/comments", response_model=schemas.CommentOut, status_code=status.HTTP_201_CREATED, tags=["Comments"])
def add_comment(
    post_id: int,
    comment: schemas.CommentCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    post = db.query(models.Post).filter(models.Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")

    new_comment = models.Comment(content=comment.content, post_id=post_id, owner_id=current_user.id)
    db.add(new_comment)
    db.commit()
    db.refresh(new_comment)
    return new_comment


@app.get("/posts/{post_id}/comments", response_model=List[schemas.CommentOut], tags=["Comments"])
def list_comments(post_id: int, db: Session = Depends(get_db)):
    post = db.query(models.Post).filter(models.Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")
    return db.query(models.Comment).filter(models.Comment.post_id == post_id).order_by(models.Comment.created_at).all()


@app.delete("/comments/{comment_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Comments"])
def delete_comment(
    comment_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    comment = db.query(models.Comment).filter(models.Comment.id == comment_id).first()
    if not comment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Comment not found")
    if comment.owner_id != current_user.id and current_user.role != models.RoleEnum.admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to delete this comment")
    db.delete(comment)
    db.commit()
    return None


# =========================================================
# Like routes
# =========================================================

@app.post("/posts/{post_id}/like", response_model=schemas.LikeOut, status_code=status.HTTP_201_CREATED, tags=["Likes"])
def like_post(
    post_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    post = db.query(models.Post).filter(models.Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")

    existing = db.query(models.Like).filter(
        models.Like.post_id == post_id, models.Like.user_id == current_user.id
    ).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Post already liked")

    new_like = models.Like(post_id=post_id, user_id=current_user.id)
    db.add(new_like)
    db.commit()
    db.refresh(new_like)
    return new_like


@app.delete("/posts/{post_id}/like", status_code=status.HTTP_204_NO_CONTENT, tags=["Likes"])
def unlike_post(
    post_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_active_user),
):
    like = db.query(models.Like).filter(
        models.Like.post_id == post_id, models.Like.user_id == current_user.id
    ).first()
    if not like:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Like not found")
    db.delete(like)
    db.commit()
    return None


@app.get("/posts/{post_id}/likes", response_model=schemas.LikeCount, tags=["Likes"])
def get_like_count(post_id: int, db: Session = Depends(get_db)):
    post = db.query(models.Post).filter(models.Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")
    count = db.query(func.count(models.Like.id)).filter(models.Like.post_id == post_id).scalar()
    return {"post_id": post_id, "like_count": count or 0}
