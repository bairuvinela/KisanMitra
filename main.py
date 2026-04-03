

from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
import sqlite3
import os

# ---------------- GEMINI CONFIG ----------------
import cohere
from dotenv import load_dotenv
import os


load_dotenv(dotenv_path=".env")
co = cohere.Client(os.getenv("COHERE_API_KEY"))


# ---------------- FEATURES ----------------
from feature1.service import run_feature1
from feature2.service import predict_disease
from feature3.service import run_feature3
from feature4.service import get_market_data


app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "fallback_secret")


# ---------------- PASSWORD SECURITY ----------------
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename


# ---------------- Database ----------------
def get_db():
    return sqlite3.connect("users.db")


def init_db():
    with get_db() as con:
        cur = con.cursor()

        cur.execute("""
            CREATE TABLE IF NOT EXISTS users(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE,
                password TEXT
            )
        """)

init_db()


# ---------------- Login / Signup ----------------
@app.route("/", methods=["GET", "POST"])
def index():

    if request.method == "POST":

        action = request.form.get("action")
        username = request.form.get("username")
        password = request.form.get("password")

        with get_db() as con:
            cur = con.cursor()

            # -------- LOGIN --------
            if action == "login":
                cur.execute("SELECT password FROM users WHERE username=?", (username,))
                user = cur.fetchone()

                if user is None:
                    flash("Account does not exist", "login_error")

                elif not check_password_hash(user[0], password):
                    flash("Wrong password", "login_error")

                else:
                    session["user"] = username
                    return redirect(url_for("home"))

            # -------- REGISTER --------
            elif action == "register":
                try:
                    hashed_password = generate_password_hash(password)

                    cur.execute(
                        "INSERT INTO users(username,password) VALUES(?,?)",
                        (username, hashed_password)
                    )
                    con.commit()

                    flash("Account created successfully. Please login.", "signup_success")

                except sqlite3.IntegrityError:
                    flash("Username already exists", "signup_error")

    return render_template("login.html")


# ---------------- Home ----------------
@app.route("/home")
def home():
    if "user" not in session:
        return redirect(url_for("index"))
    return render_template("login.html")


# ---------------- Solutions ----------------
@app.route("/solutions")
def solutions():
    if "user" not in session:
        return redirect(url_for("index"))
    return render_template("solutions.html")


# ---------------- Feature 1 ----------------
@app.route("/run-feature1", methods=["POST"])
def run_feature1_api():

    if "user" not in session:
        return jsonify({"error": "Unauthorized"}), 401

    data = request.get_json()

    try:
        lat = float(data.get("latitude", 0))
        lon = float(data.get("longitude", 0))

        result = run_feature1(lat, lon)
        return jsonify(result)

    except Exception as e:
        return jsonify({"error": str(e)})


# ---------------- Feature 2 ----------------
@app.route("/run-feature2", methods=["POST"])
def run_feature2_api():

    if "user" not in session:
        return jsonify({"error": "Unauthorized"}), 401

    if "image" not in request.files:
        return jsonify({"error": "No image uploaded"})

    file = request.files["image"]

    if file.filename == "":
        return jsonify({"error": "No file selected"})

    upload_dir = os.path.join("feature2", "uploads")
    os.makedirs(upload_dir, exist_ok=True)

    filename = secure_filename(file.filename)
    save_path = os.path.join(upload_dir, filename)
    file.save(save_path)

    try:
        prediction, confidence = predict_disease(save_path)

        return jsonify({
            "prediction": prediction,
            "confidence": confidence
        })

    except Exception as e:
        return jsonify({"error": str(e)})


# ---------------- Feature 3 ----------------
@app.route("/run-feature3", methods=["POST"])
def run_feature3_api():

    if "user" not in session:
        return jsonify({"error": "Unauthorized"}), 401

    data = request.get_json()

    try:
        result = run_feature3(
            float(data.get("n", 0)),
            float(data.get("p", 0)),
            float(data.get("k", 0)),
            float(data.get("temp", 0)),
            float(data.get("hum", 0)),
            float(data.get("ph", 0)),
            float(data.get("rain", 0))
        )

        return jsonify(result)

    except Exception as e:
        return jsonify({"error": str(e)})


# ---------------- Pages ----------------
@app.route("/about")
def about():
    if "user" not in session:
        return redirect(url_for("index"))
    return render_template("about.html")


@app.route("/impact")
def impact():
    if "user" not in session:
        return redirect(url_for("index"))
    return render_template("impact.html")


@app.route("/market")
def market():
    if "user" not in session:
        return redirect(url_for("index"))
    return render_template("market.html")


@app.route("/contact")
def contact():
    if "user" not in session:
        return redirect(url_for("index"))
    return render_template("contact.html")


# ---------------- Simple Recommendation ----------------

# ---------------- AI CHATBOT ----------------
@app.route('/chat', methods=['POST'])
def chat():

    if "user" not in session:
        return jsonify({"reply": "Please login first"}), 401

    user_message = request.json.get("message", "")

    try:
        response = co.chat(
            model="command-r-plus-08-2024",  # ✅ correct working model
            message=user_message,
            preamble="You are KisanMitra, an expert agricultural assistant. Answer clearly and simply for farmers."
        )

        reply = response.text

        return jsonify({"reply": reply})

    except Exception as e:
        return jsonify({"reply": "Error: " + str(e)})
# ---------------- LIVE CROP PRICE (API) ----------------
import requests

   # 🔴 replace with your key
API_KEY = os.getenv("DATA_API_KEY")
def fetch_crop_data(crop):
    url = f"https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070?api-key={API_KEY}&format=json&filters[commodity]={crop}&limit=20"
    
    response = requests.get(url)
    data = response.json()
    
    return data.get("records", [])


def process_prices(records):
    min_prices = []
    max_prices = []
    modal_prices = []

    for r in records:
        try:
            min_prices.append(float(r['min_price']))
            max_prices.append(float(r['max_price']))
            modal_prices.append(float(r['modal_price']))
        except:
            continue

    return {
        "min": min(min_prices) if min_prices else 0,
        "max": max(max_prices) if max_prices else 0,
        "modal": sum(modal_prices)/len(modal_prices) if modal_prices else 0
    }


def calculate_trend(records):
    if len(records) < 2:
        return "SAME"

    try:
        latest = float(records[0]['modal_price'])
        previous = float(records[1]['modal_price'])

        if latest > previous:
            return "UP"
        elif latest < previous:
            return "DOWN"
        else:
            return "SAME"
    except:
        return "SAME"


@app.route('/live_crop_price')
def live_crop_price():
    crop = request.args.get('crop')

    records = fetch_crop_data(crop)

    prices = process_prices(records)
    trend = calculate_trend(records)

    return jsonify({
        "min": round(prices["min"], 2),
        "max": round(prices["max"], 2),
        "modal": round(prices["modal"], 2),
        "trend": trend
    })

# ---------------- NEWS API (NewsAPI) ----------------
@app.route('/get_news')
def get_news():
    import requests
    NEWS_API_KEY = os.getenv("NEWS_API_KEY")
    url = f"https://newsapi.org/v2/everything?q=agriculture india farming&sortBy=publishedAt&pageSize=6&apiKey={NEWS_API_KEY}"
    try:
        response = requests.get(url)
        data = response.json()
        return jsonify(data)
    except Exception as e:
        return jsonify({"error": str(e)})
    # ---------------- DISTRICT BASED MANDI FINDER ----------------
# ---------------- DISTRICT BASED MANDI FINDER (NO GOOGLE) ----------------

# ---------------- Logout ----------------
@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect(url_for("index"))


# ---------------- Run ----------------
if __name__ == "__main__":
    app.run(debug=True)