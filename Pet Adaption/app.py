from functools import wraps
import sqlite3
from pathlib import Path

from flask import Flask, jsonify, redirect, render_template, request, session
from werkzeug.security import check_password_hash, generate_password_hash


BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "pet_adoption.db"

app = Flask(__name__)
app.config["SECRET_KEY"] = "pet-adoption-secret-key"

LEGACY_PET_NAMES = {
    "Luna": "Mishti",
    "Bruno": "Sheru",
    "Milo": "Golu Rabbit",
    "Zara": "Badam",
    "Coco": "Mithu",
    "Golu": "Kalu",
    "Peanut": "Chintu",
    "Badal": "Raja",
    "Misty": "Gauri",
}


SEED_PETS = [
    {
        "name": "Mishti",
        "species": "Cat",
        "breed": "Ragdoll House Cat",
        "age": "2 years",
        "location": "Delhi",
        "description": "Mishti is a calm blue-eyed companion who loves sunny window naps, gentle brushing sessions, and quiet evenings with soft music in the background. She adjusts beautifully to indoor homes, enjoys affectionate company without being demanding, and brings a peaceful, elegant presence that makes every room feel warmer.",
        "image": "https://images.unsplash.com/photo-1511044568932-338cba0ad803?auto=format&fit=crop&w=900&q=80",
        "owner_name": "Riya Sharma",
        "owner_phone": "+91 98765 12001",
        "owner_email": "riya.mishti@pawhaven.com",
        "address": "14 Green Park Road, Delhi",
    },
    {
        "name": "Sheru",
        "species": "Dog",
        "breed": "Indian Pariah Mix",
        "age": "3 years",
        "location": "Mumbai",
        "description": "Sheru is playful, loyal, and always ready for long walks, training games, and energetic time outdoors. He is deeply people-oriented, learns household routines quickly, and would thrive with someone who wants a devoted companion with alert instincts, a friendly spirit, and the confidence of a classic Indian street-smart dog.",
        "image": "https://images.unsplash.com/photo-1517849845537-4d257902454a?auto=format&fit=crop&w=900&q=80",
        "owner_name": "Arjun Mehta",
        "owner_phone": "+91 98765 12002",
        "owner_email": "arjun.sheru@pawhaven.com",
        "address": "22 Hill View Lane, Bandra, Mumbai",
    },
    {
        "name": "Golu Rabbit",
        "species": "Rabbit",
        "breed": "Holland Lop Rabbit",
        "age": "1 year",
        "location": "Bengaluru",
        "description": "Golu Rabbit is soft, curious, and happiest with fresh greens, cozy corners, and a calm routine that gives him time to explore safely. He has a gentle temperament, charming floppy ears, and a sweet habit of quietly following trusted humans around once he feels comfortable in his environment.",
        "image": "https://images.unsplash.com/photo-1585110396000-c9ffd4e4b308?auto=format&fit=crop&w=900&q=80",
        "owner_name": "Neha Rao",
        "owner_phone": "+91 98765 12003",
        "owner_email": "neha.golurabbit@pawhaven.com",
        "address": "7 Lake Garden Street, Indiranagar, Bengaluru",
    },
    {
        "name": "Badam",
        "species": "Dog",
        "breed": "Golden Retriever Companion",
        "age": "4 years",
        "location": "Pune",
        "description": "Badam is gentle, family-friendly, and wonderfully affectionate, with the kind of personality that makes visitors feel instantly welcome. She loves children, enjoys routine walks and playtime, and has a patient, sunny temperament that suits families looking for a dependable pet with warmth, grace, and emotional intelligence.",
        "image": "https://images.unsplash.com/photo-1552053831-71594a27632d?auto=format&fit=crop&w=900&q=80",
        "owner_name": "Karan Deshmukh",
        "owner_phone": "+91 98765 12004",
        "owner_email": "karan.badam@pawhaven.com",
        "address": "31 Clover Residency, Koregaon Park, Pune",
    },
    {
        "name": "Mithu",
        "species": "Parrot",
        "breed": "African Grey Parrot",
        "age": "2 years",
        "location": "Jaipur",
        "description": "Mithu is bright, social, and full of chatter, with a lively personality that flourishes when there is daily interaction and mental stimulation. This parrot loves voice mimicry, toy puzzles, and active engagement, making him a wonderful choice for someone who wants an intelligent companion rather than a quiet cage pet.",
        "image": "https://images.unsplash.com/photo-1544923408-75c5cef46f14?auto=format&fit=crop&w=900&q=80",
        "owner_name": "Simran Bedi",
        "owner_phone": "+91 98765 12005",
        "owner_email": "simran.mithu@pawhaven.com",
        "address": "18 Heritage Lane, Jaipur",
    },
    {
        "name": "Kalu",
        "species": "Buffalo",
        "breed": "Murrah Buffalo",
        "age": "5 years",
        "location": "Lucknow",
        "description": "Kalu is gentle, sturdy, and best suited to a calm farm environment with open space, regular care, and experienced handling. He is known for his steady temperament, strong build, and quiet behavior, making him ideal for adopters who understand large domestic animals and can provide a responsible rural setup.",
        "image": "https://images.unsplash.com/photo-1516467508483-a7212febe31a?auto=format&fit=crop&w=900&q=80",
        "owner_name": "Mahesh Yadav",
        "owner_phone": "+91 98765 12006",
        "owner_email": "mahesh.kalu@pawhaven.com",
        "address": "45 Village Road, Malihabad, Lucknow",
    },
    {
        "name": "Chintu",
        "species": "Hamster",
        "breed": "Golden Syrian Hamster",
        "age": "8 months",
        "location": "Chandigarh",
        "description": "Chintu is tiny, curious, and ideal for someone looking for a small cheerful companion with a playful nighttime routine. He enjoys tunnels, chew toys, and nesting corners, and his compact care needs make him a good fit for adopters who want a pet that is adorable, manageable, and full of personality.",
        "image": "https://images.unsplash.com/photo-1425082661705-1834bfd09dca?auto=format&fit=crop&w=900&q=80",
        "owner_name": "Tanya Arora",
        "owner_phone": "+91 98765 12007",
        "owner_email": "tanya.chintu@pawhaven.com",
        "address": "9 Maple Enclave, Chandigarh",
    },
    {
        "name": "Raja",
        "species": "Horse",
        "breed": "Marwari Horse",
        "age": "6 years",
        "location": "Udaipur",
        "description": "Raja is graceful, strong, and dignified, with the striking presence and endurance associated with the Marwari breed. He responds well to experienced caretakers, values consistency, and would thrive in a spacious, well-managed setting where his intelligence, power, and calm bond with humans can truly be appreciated.",
        "image": "https://images.unsplash.com/photo-1500595046743-cd271d694d30?auto=format&fit=crop&w=900&q=80",
        "owner_name": "Dev Singh",
        "owner_phone": "+91 98765 12008",
        "owner_email": "dev.raja@pawhaven.com",
        "address": "27 Aravali Farm Trail, Udaipur",
    },
    {
        "name": "Gauri",
        "species": "Goat",
        "breed": "Jamunapari Goat",
        "age": "3 years",
        "location": "Nashik",
        "description": "Gauri is friendly, energetic, and happiest with outdoor room, regular feeding routines, and attentive care. She is social by nature, alert without being aggressive, and a lovely fit for adopters with a small farm or open property who want a lively animal that is both useful and easy to bond with.",
        "image": "https://images.unsplash.com/photo-1524024973431-2ad916746881?auto=format&fit=crop&w=900&q=80",
        "owner_name": "Priya Kale",
        "owner_phone": "+91 98765 12009",
        "owner_email": "priya.gauri@pawhaven.com",
        "address": "64 Vineyard Road, Nashik",
    },
]

PET_PERSONAS = {
    "Mishti": {
        "energy": "low",
        "home": "apartment",
        "experience": "first-time",
        "company": "quiet",
        "vibe": "calm",
    },
    "Sheru": {
        "energy": "high",
        "home": "house",
        "experience": "experienced",
        "company": "family",
        "vibe": "active",
    },
    "Golu Rabbit": {
        "energy": "low",
        "home": "apartment",
        "experience": "first-time",
        "company": "solo",
        "vibe": "gentle",
    },
    "Badam": {
        "energy": "medium",
        "home": "house",
        "experience": "first-time",
        "company": "family",
        "vibe": "calm",
    },
    "Mithu": {
        "energy": "high",
        "home": "apartment",
        "experience": "experienced",
        "company": "family",
        "vibe": "active",
    },
    "Kalu": {
        "energy": "low",
        "home": "house",
        "experience": "experienced",
        "company": "quiet",
        "vibe": "gentle",
    },
    "Chintu": {
        "energy": "medium",
        "home": "apartment",
        "experience": "first-time",
        "company": "solo",
        "vibe": "gentle",
    },
    "Raja": {
        "energy": "high",
        "home": "house",
        "experience": "experienced",
        "company": "solo",
        "vibe": "active",
    },
    "Gauri": {
        "energy": "medium",
        "home": "house",
        "experience": "first-time",
        "company": "family",
        "vibe": "calm",
    },
}


def get_db_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL
        )
        """
    )

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS pets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            species TEXT NOT NULL,
            breed TEXT NOT NULL,
            age TEXT NOT NULL,
            location TEXT NOT NULL,
            description TEXT NOT NULL,
            image TEXT NOT NULL,
            owner_name TEXT NOT NULL DEFAULT '',
            owner_phone TEXT NOT NULL DEFAULT '',
            owner_email TEXT NOT NULL DEFAULT '',
            address TEXT NOT NULL DEFAULT ''
        )
        """
    )

    columns = {
        row["name"]
        for row in cursor.execute("PRAGMA table_info(pets)").fetchall()
    }
    if "owner_name" not in columns:
        cursor.execute("ALTER TABLE pets ADD COLUMN owner_name TEXT NOT NULL DEFAULT ''")
    if "owner_phone" not in columns:
        cursor.execute("ALTER TABLE pets ADD COLUMN owner_phone TEXT NOT NULL DEFAULT ''")
    if "owner_email" not in columns:
        cursor.execute("ALTER TABLE pets ADD COLUMN owner_email TEXT NOT NULL DEFAULT ''")
    if "address" not in columns:
        cursor.execute("ALTER TABLE pets ADD COLUMN address TEXT NOT NULL DEFAULT ''")

    cursor.execute("SELECT COUNT(*) AS total FROM pets")
    pet_count = cursor.fetchone()["total"]

    if pet_count == 0:
        cursor.executemany(
            """
            INSERT INTO pets (
                name, species, breed, age, location, description, image,
                owner_name, owner_phone, owner_email, address
            )
            VALUES (
                :name, :species, :breed, :age, :location, :description, :image,
                :owner_name, :owner_phone, :owner_email, :address
            )
            """,
            SEED_PETS,
        )
    else:
        for old_name, new_name in LEGACY_PET_NAMES.items():
            cursor.execute(
                "UPDATE pets SET name = ? WHERE name = ?",
                (new_name, old_name),
            )

        for pet in SEED_PETS:
            cursor.execute(
                """
                UPDATE pets
                SET species = ?,
                    breed = ?,
                    age = ?,
                    location = ?,
                    description = ?,
                    image = ?,
                    owner_name = ?,
                    owner_phone = ?,
                    owner_email = ?,
                    address = ?
                WHERE name = ?
                """,
                (
                    pet["species"],
                    pet["breed"],
                    pet["age"],
                    pet["location"],
                    pet["description"],
                    pet["image"],
                    pet["owner_name"],
                    pet["owner_phone"],
                    pet["owner_email"],
                    pet["address"],
                    pet["name"],
                ),
            )
            cursor.execute(
                """
                INSERT INTO pets (
                    name, species, breed, age, location, description, image,
                    owner_name, owner_phone, owner_email, address
                )
                SELECT ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?
                WHERE NOT EXISTS (
                    SELECT 1 FROM pets WHERE name = ?
                )
                """,
                (
                    pet["name"],
                    pet["species"],
                    pet["breed"],
                    pet["age"],
                    pet["location"],
                    pet["description"],
                    pet["image"],
                    pet["owner_name"],
                    pet["owner_phone"],
                    pet["owner_email"],
                    pet["address"],
                    pet["name"],
                ),
            )

    connection.commit()
    connection.close()


def login_required(route_function):
    @wraps(route_function)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            return redirect("/login")
        return route_function(*args, **kwargs)

    return wrapped


def build_pet_match(preferences, pets):
    best_pet = None
    best_score = -1
    best_reasons = []

    for pet in pets:
        persona = PET_PERSONAS.get(pet["name"], {})
        score = 0
        reasons = []

        if preferences["energy"] == persona.get("energy"):
            score += 3
            reasons.append("Matches your preferred energy level.")
        elif preferences["energy"] == "medium" and persona.get("energy") in {"low", "high"}:
            score += 1

        if preferences["home"] == persona.get("home"):
            score += 2
            reasons.append("Fits well with your home style.")

        if preferences["experience"] == persona.get("experience"):
            score += 2
            reasons.append("A strong match for your adoption experience.")

        if preferences["company"] == persona.get("company"):
            score += 2
            reasons.append("Good social fit for your household.")

        if preferences["vibe"] == persona.get("vibe"):
            score += 3
            reasons.append("Shares the emotional vibe you are looking for.")

        if score > best_score:
            best_pet = dict(pet)
            best_score = score
            best_reasons = reasons

    return {
        "pet": best_pet,
        "score": best_score,
        "reasons": best_reasons[:3] or ["A balanced overall match for your lifestyle."],
    }


@app.route("/")
def root():
    if "user_id" in session:
        return redirect("/dashboard")
    return redirect("/login")


@app.route("/login")
def login_page():
    return render_template("login.html")


@app.route("/register")
def register_page():
    return render_template("register.html")


@app.route("/dashboard")
@login_required
def dashboard_page():
    return render_template("index.html", user_name=session.get("user_name", "Guest"))


@app.post("/api/register")
def register():
    payload = request.get_json(silent=True) or {}
    name = payload.get("name", "").strip()
    email = payload.get("email", "").strip().lower()
    password = payload.get("password", "").strip()

    if not name or not email or not password:
        return jsonify({"error": "All fields are required."}), 400

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
            (name, email, generate_password_hash(password)),
        )
        connection.commit()
    except sqlite3.IntegrityError:
        connection.close()
        return jsonify({"error": "An account with this email already exists."}), 409

    user_id = cursor.lastrowid
    connection.close()

    session["user_id"] = user_id
    session["user_name"] = name

    return jsonify({"message": "Registration successful.", "redirect": "/dashboard"})


@app.post("/api/login")
def login():
    payload = request.get_json(silent=True) or {}
    email = payload.get("email", "").strip().lower()
    password = payload.get("password", "").strip()

    if not email or not password:
        return jsonify({"error": "Email and password are required."}), 400

    connection = get_db_connection()
    user = connection.execute(
        "SELECT id, name, password_hash FROM users WHERE email = ?",
        (email,),
    ).fetchone()
    connection.close()

    if not user or not check_password_hash(user["password_hash"], password):
        return jsonify({"error": "Invalid email or password."}), 401

    session["user_id"] = user["id"]
    session["user_name"] = user["name"]

    return jsonify({"message": "Login successful.", "redirect": "/dashboard"})


@app.post("/api/logout")
def logout():
    session.clear()
    return jsonify({"redirect": "/login"})


@app.get("/api/pets")
@login_required
def get_pets():
    connection = get_db_connection()
    pets = connection.execute(
        """
        SELECT id, name, species, breed, age, location, description, image,
               owner_name, owner_phone, owner_email, address
        FROM pets
        ORDER BY id
        """
    ).fetchall()
    connection.close()

    return jsonify([dict(pet) for pet in pets])


@app.get("/api/session")
def get_session_state():
    return jsonify(
        {
            "authenticated": "user_id" in session,
            "user_name": session.get("user_name"),
        }
    )


@app.post("/api/match")
@login_required
def match_pet():
    payload = request.get_json(silent=True) or {}
    required_fields = ["energy", "home", "experience", "company", "vibe"]

    if any(not payload.get(field) for field in required_fields):
        return jsonify({"error": "Please answer all match questions."}), 400

    connection = get_db_connection()
    pets = connection.execute(
        """
        SELECT id, name, species, breed, age, location, description, image,
               owner_name, owner_phone, owner_email, address
        FROM pets
        ORDER BY id
        """
    ).fetchall()
    connection.close()

    result = build_pet_match(payload, pets)
    return jsonify(result)


init_db()


if __name__ == "__main__":
    app.run(debug=True)
