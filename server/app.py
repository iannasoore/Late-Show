from flask import Flask, jsonify, request
from flask_cors import CORS
from flask_migrate import Migrate

try:
    from .config import Config
    from .models import Appearance, Episode, Guest, db
except ImportError:  # running from within the server/ directory
    from config import Config
    from models import Appearance, Episode, Guest, db


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    CORS(app)

    db.init_app(app)
    Migrate(app, db)

    @app.get("/")
    def index():
        return jsonify({"status": "ok"})

    @app.get("/episodes")
    def get_episodes():
        episodes = Episode.query.order_by(Episode.id.asc()).all()
        return jsonify([e.to_dict_basic() for e in episodes])

    @app.get("/episodes/<int:episode_id>")
    def get_episode_by_id(episode_id: int):
        episode = Episode.query.get(episode_id)
        if not episode:
            return jsonify({"error": "Episode not found"}), 404

        payload = episode.to_dict_basic()
        payload["appearances"] = [
            a.to_dict_for_episode_show() for a in episode.appearances
        ]
        return jsonify(payload)

    @app.get("/guests")
    def get_guests():
        guests = Guest.query.order_by(Guest.id.asc()).all()
        return jsonify([g.to_dict_basic() for g in guests])

    @app.post("/appearances")
    def create_appearance():
        data = request.get_json(silent=True) or {}

        try:
            rating = int(data.get("rating"))
            episode_id = int(data.get("episode_id"))
            guest_id = int(data.get("guest_id"))

            episode = Episode.query.get(episode_id)
            guest = Guest.query.get(guest_id)
            if not episode or not guest:
                return jsonify({"errors": ["validation errors"]}), 400

            appearance = Appearance(rating=rating, episode=episode, guest=guest)
            db.session.add(appearance)
            db.session.commit()

            return jsonify(appearance.to_dict_with_episode_guest()), 201
        except Exception as exc:
            db.session.rollback()
            return jsonify({"errors": ["validation errors"]}), 400

    return app


app = create_app()


if __name__ == "__main__":
    app.run(port=5555, debug=True)
