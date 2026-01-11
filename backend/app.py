from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import mysql.connector
import bcrypt
from chatbot import get_response

app = Flask(
    __name__,
    template_folder="../templates",
    static_folder="../static"
)
CORS(app)

@app.route("/")
def home():
    return render_template("index.html")

# Database connection
def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="college_chatbot"
    )

# ================= SIGNUP =================
@app.route("/signup", methods=["POST"])
def signup():
    data = request.get_json()
    mobile = data.get("mobile")
    password = data.get("password")

    if not mobile or not password:
        return jsonify({"success": False, "message": "All fields required"})

    db = get_db_connection()
    cursor = db.cursor()

    # Check user already exists
    cursor.execute("SELECT id FROM users WHERE mobile=%s", (mobile,))
    if cursor.fetchone():
        return jsonify({"success": False, "message": "User already exists"})

    hashed_password = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

    cursor.execute(
        "INSERT INTO users (mobile, password) VALUES (%s, %s)",
        (mobile, hashed_password)
    )
    db.commit()

    return jsonify({"success": True})


# ================= LOGIN =================
@app.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    mobile = data.get("mobile")
    password = data.get("password")

    if not mobile or not password:
        return jsonify({"success": False, "message": "All fields required"})

    db = get_db_connection()
    cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT * FROM users WHERE mobile=%s", (mobile,))
    user = cursor.fetchone()

    if not user:
        return jsonify({"success": False, "message": "User not found"})

    if not bcrypt.checkpw(password.encode(), user["password"].encode()):
        return jsonify({"success": False, "message": "Wrong password"})

    return jsonify({"success": True})


# ================= CHAT =================
@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()
    message = data.get("message")

    if not message:
        return jsonify({"reply": "Please ask something."})

    reply = get_response(message)
    return jsonify({"reply": reply})

if __name__ == "__main__":
    app.run(debug=True)
