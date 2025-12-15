# src/app.py
from flask import Flask, jsonify, request
from flask_migrate import Migrate
from flask_cors import CORS

from models import db, User, People, Planet, Favorite

app = Flask(__name__)
app.url_map.strict_slashes = False

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:////tmp/test.db"  
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)
Migrate(app, db)
CORS(app)


CURRENT_USER_ID = 1

@app.route("/", methods=["GET"])
def home():
    return jsonify({"msg": "API running"}), 200


@app.route("/people", methods=["GET"])
def get_people():
    people = People.query.all()
    return jsonify([p.serialize() for p in people]), 200

@app.route("/people/<int:people_id>", methods=["GET"])
def get_one_people(people_id):
    person = People.query.get(people_id)
    if not person:
        return jsonify({"msg": "People not found"}), 404
    return jsonify(person.serialize()), 200


@app.route("/planets", methods=["GET"])
def get_planets():
    planets = Planet.query.all()
    return jsonify([p.serialize() for p in planets]), 200

@app.route("/planets/<int:planet_id>", methods=["GET"])
def get_one_planet(planet_id):
    planet = Planet.query.get(planet_id)
    if not planet:
        return jsonify({"msg": "Planet not found"}), 404
    return jsonify(planet.serialize()), 200

@app.route("/users", methods=["GET"])
def get_users():
    users = User.query.all()
    return jsonify([u.serialize() for u in users]), 200


@app.route("/users/favorites", methods=["GET"])
def get_user_favorites():
    user = User.query.get(CURRENT_USER_ID)
    if not user:
        return jsonify({"msg": "Current user not found. Create it in admin and set CURRENT_USER_ID."}), 404

    favorites = Favorite.query.filter_by(user_id=CURRENT_USER_ID).all()
    return jsonify([f.serialize() for f in favorites]), 200

@app.route("/favorite/planet/<int:planet_id>", methods=["POST"])
def add_fav_planet(planet_id):
    user = User.query.get(CURRENT_USER_ID)
    if not user:
        return jsonify({"msg": "Current user not found"}), 404

    planet = Planet.query.get(planet_id)
    if not planet:
        return jsonify({"msg": "Planet not found"}), 404

    exists = Favorite.query.filter_by(user_id=CURRENT_USER_ID, planet_id=planet_id).first()
    if exists:
        return jsonify({"msg": "Planet already in favorites"}), 409

    fav = Favorite(user_id=CURRENT_USER_ID, planet_id=planet_id)
    db.session.add(fav)
    db.session.commit()

    return jsonify(fav.serialize()), 201

@app.route("/favorite/people/<int:people_id>", methods=["POST"])
def add_fav_people(people_id):
    user = User.query.get(CURRENT_USER_ID)
    if not user:
        return jsonify({"msg": "Current user not found"}), 404

    person = People.query.get(people_id)
    if not person:
        return jsonify({"msg": "People not found"}), 404

    exists = Favorite.query.filter_by(user_id=CURRENT_USER_ID, people_id=people_id).first()
    if exists:
        return jsonify({"msg": "People already in favorites"}), 409

    fav = Favorite(user_id=CURRENT_USER_ID, people_id=people_id)
    db.session.add(fav)
    db.session.commit()

    return jsonify(fav.serialize()), 201

@app.route("/favorite/planet/<int:planet_id>", methods=["DELETE"])
def delete_fav_planet(planet_id):
    fav = Favorite.query.filter_by(user_id=CURRENT_USER_ID, planet_id=planet_id).first()
    if not fav:
        return jsonify({"msg": "Favorite planet not found"}), 404

    db.session.delete(fav)
    db.session.commit()

    return jsonify({"msg": "Favorite planet deleted"}), 200

@app.route("/favorite/people/<int:people_id>", methods=["DELETE"])
def delete_fav_people(people_id):
    fav = Favorite.query.filter_by(user_id=CURRENT_USER_ID, people_id=people_id).first()
    if not fav:
        return jsonify({"msg": "Favorite people not found"}), 404

    db.session.delete(fav)
    db.session.commit()

    return jsonify({"msg": "Favorite people deleted"}), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=3000, debug=True)