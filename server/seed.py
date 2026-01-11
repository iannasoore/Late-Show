"""Seed script.

Usage:
  cd server
  python seed.py

If `seed.csv` exists in this folder, it will be used.
Otherwise, a small built-in dataset is inserted.
"""

import csv
import os

try:
    from .app import create_app
    from .models import Appearance, Episode, Guest, db
except ImportError:  # running from within the server/ directory
    from app import create_app
    from models import Appearance, Episode, Guest, db


def seed_from_csv(csv_path: str):
    # Expected columns (header row): date,number,name,occupation,rating
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    for row in rows:
        date = (row.get("date") or "").strip()
        number = int(row.get("number") or 0)
        name = (row.get("name") or "").strip()
        occupation = (row.get("occupation") or "").strip()
        rating = int(row.get("rating") or 0)

        if not (date and number and name and occupation and rating):
            continue

        episode = Episode.query.filter_by(date=date, number=number).first()
        if not episode:
            episode = Episode(date=date, number=number)
            db.session.add(episode)

        guest = Guest.query.filter_by(name=name, occupation=occupation).first()
        if not guest:
            guest = Guest(name=name, occupation=occupation)
            db.session.add(guest)

        db.session.flush()
        db.session.add(Appearance(rating=rating, episode=episode, guest=guest))


def seed_fallback():
    e1 = Episode(date="1/11/99", number=1)
    e2 = Episode(date="1/12/99", number=2)

    g1 = Guest(name="Michael J. Fox", occupation="actor")
    g2 = Guest(name="Sandra Bernhard", occupation="Comedian")
    g3 = Guest(name="Tracey Ullman", occupation="television actress")

    db.session.add_all([e1, e2, g1, g2, g3])
    db.session.flush()

    db.session.add_all(
        [
            Appearance(rating=4, episode=e1, guest=g1),
            Appearance(rating=3, episode=e1, guest=g2),
            Appearance(rating=5, episode=e2, guest=g3),
        ]
    )


def main():
    app = create_app()

    with app.app_context():
        # Reset
        Appearance.query.delete()
        Guest.query.delete()
        Episode.query.delete()
        db.session.commit()

        csv_path = os.path.join(os.path.dirname(__file__), "seed.csv")
        if os.path.exists(csv_path):
            seed_from_csv(csv_path)
        else:
            seed_fallback()

        db.session.commit()
        print("Database seeded.")


if __name__ == "__main__":
    main()
