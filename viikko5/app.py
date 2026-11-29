import os
import uuid
import pymysql
import requests
from flask import Flask, jsonify, make_response, render_template, request

app = Flask(__name__, template_folder="templates")

DB_HOST = os.environ.get("DB_HOST", "127.0.0.1")
DB_NAME = os.environ.get("DB_NAME", "week5_chat")
DB_USER = os.environ.get("DB_USER", "week5_user")
DB_PASSWORD = os.environ.get("DB_PASSWORD", "")
OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434")
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "qwen2.5:0.5b")
APP_SHA = os.environ.get("APP_SHA", "dev")
SESSION_COOKIE = "week5_session_id"


def get_db_connection():
    return pymysql.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME,
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=True,
    )


def get_or_create_session_id():
    session_id = request.cookies.get(SESSION_COOKIE)
    if not session_id:
        session_id = str(uuid.uuid4())
    return session_id


def ask_ollama(prompt: str) -> str:
    resp = requests.post(
        f"{OLLAMA_URL.rstrip('/')}/api/generate",
        json={"model": OLLAMA_MODEL, "prompt": prompt, "stream": False},
        timeout=120,
    )
    resp.raise_for_status()
    data = resp.json()
    return data.get("response", "").strip()


@app.route("/viikko5/health")
@app.route("/health")
def health():
    return jsonify({"status": "ok", "commit": APP_SHA})


@app.route("/viikko5/", methods=["GET"])
@app.route("/", methods=["GET"])
def index():
    session_id = get_or_create_session_id()
    messages = []
    try:
        conn = get_db_connection()
        with conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT role, content FROM messages WHERE session_id = %s ORDER BY id ASC",
                    (session_id,),
                )
                messages = cur.fetchall()
    except Exception:
        messages = []

    resp = make_response(render_template("index.html", messages=messages, sha=APP_SHA))
    resp.set_cookie(SESSION_COOKIE, session_id, httponly=True, samesite="Lax", path="/viikko5/")
    return resp


@app.route("/viikko5/api/chat", methods=["POST"])
@app.route("/api/chat", methods=["POST"])
def chat():
    payload = request.get_json(silent=True) or {}
    user_message = (payload.get("message") or "").strip()
    if not user_message:
        return jsonify({"error": "Message is required"}), 400

    session_id = get_or_create_session_id()

    try:
        reply = ask_ollama(user_message)
    except Exception as exc:
        return jsonify({"error": f"Model request failed: {exc}"}), 502

    try:
        conn = get_db_connection()
        with conn:
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO messages (session_id, role, content) VALUES (%s, %s, %s)",
                    (session_id, "user", user_message),
                )
                cur.execute(
                    "INSERT INTO messages (session_id, role, content) VALUES (%s, %s, %s)",
                    (session_id, "assistant", reply),
                )
    except Exception as exc:
        return jsonify({"error": f"Database error: {exc}"}), 500

    resp = make_response({"reply": reply})
    resp.set_cookie(SESSION_COOKIE, session_id, httponly=True, samesite="Lax", path="/viikko5/")
    return resp


if __name__ == "__main__":
    host = os.environ.get("APP_HOST", "127.0.0.1")
    port = int(os.environ.get("APP_PORT", "5005"))
    app.run(host=host, port=port)
