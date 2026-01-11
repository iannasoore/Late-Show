from __future__ import annotations

from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import CheckConstraint
from sqlalchemy.orm import validates


db = SQLAlchemy()


class Episode(db.Model):
    __tablename__ = "episodes"

    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.String, nullable=False)
    number = db.Column(db.Integer, nullable=False)

    appearances = db.relationship(
        "Appearance",
        back_populates="episode",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    def to_dict_basic(self) -> dict:
        return {"id": self.id, "date": self.date, "number": self.number}


class Guest(db.Model):
    __tablename__ = "guests"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String, nullable=False)
    occupation = db.Column(db.String, nullable=False)

    appearances = db.relationship(
        "Appearance",
        back_populates="guest",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    def to_dict_basic(self) -> dict:
        return {"id": self.id, "name": self.name, "occupation": self.occupation}


class Appearance(db.Model):
    __tablename__ = "appearances"

    __table_args__ = (
        CheckConstraint("rating >= 1 AND rating <= 5", name="check_rating_range"),
    )

    id = db.Column(db.Integer, primary_key=True)
    rating = db.Column(db.Integer, nullable=False)

    episode_id = db.Column(
        db.Integer,
        db.ForeignKey("episodes.id", ondelete="CASCADE"),
        nullable=False,
    )
    guest_id = db.Column(
        db.Integer,
        db.ForeignKey("guests.id", ondelete="CASCADE"),
        nullable=False,
    )

    episode = db.relationship("Episode", back_populates="appearances")
    guest = db.relationship("Guest", back_populates="appearances")

    @validates("rating")
    def validate_rating(self, _key, value: int):
        if value is None:
            raise ValueError("rating is required")
        if not isinstance(value, int):
            raise ValueError("rating must be an integer")
        if value < 1 or value > 5:
            raise ValueError("rating must be between 1 and 5")
        return value

    def to_dict_with_episode_guest(self) -> dict:
        return {
            "id": self.id,
            "rating": self.rating,
            "guest_id": self.guest_id,
            "episode_id": self.episode_id,
            "episode": self.episode.to_dict_basic() if self.episode else None,
            "guest": self.guest.to_dict_basic() if self.guest else None,
        }

    def to_dict_for_episode_show(self) -> dict:
        return {
            "id": self.id,
            "rating": self.rating,
            "guest_id": self.guest_id,
            "episode_id": self.episode_id,
            "guest": self.guest.to_dict_basic() if self.guest else None,
        }
