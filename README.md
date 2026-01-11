# Late Show API

Flask API for Episodes, Guests, and Appearances.

## Requirements

- Python 3.10+ recommended

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r ../requirements.txt
```

## Database (migrations)

```bash
export FLASK_APP=server/app.py
python -m flask db init
python -m flask db migrate -m "initial"
python -m flask db upgrade
```

## Seed

```bash
python server/seed.py
```

## Run

```bash
python -m flask --app server/app.py run -p 5555
```

## Routes

- `GET /episodes`
- `GET /episodes/<id>`
- `GET /guests`
- `POST /appearances`

### POST /appearances body

```json
{
  "rating": 5,
  "episode_id": 2,
  "guest_id": 3
}
```

## Postman

Import the provided Postman collection file `challenge-4-lateshow.postman_collection.json` via **Upload Files**.
