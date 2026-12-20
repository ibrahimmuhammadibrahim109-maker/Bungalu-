import os
from flask import Flask, request, session, redirect
import sqlite3
app = Flask(__name__)
app.secret_key = "bungalu123"
def db():
    conn = sqlite3.connect("users.db")
    conn.execute("CREATE TABLE IF NOT EXISTS users (username TEXT PRIMARY KEY, password TEXT)")
    conn.execute("CREATE TABLE IF NOT EXISTS messages (id INTEGER PRIMARY KEY AUTOINCREMENT, sender TEXT, receiver TEXT, text TEXT)")
    conn.execute("INSERT OR IGNORE INTO users VALUES (?, ?)", ("Musa", "1234"))
    conn.commit()
    return conn
style = """<style>
body{font-family:Arial;background:#0f2027;display:flex;justify-content:center;align-items:center;min-height:100vh;margin:0}
.box{background:white;color:#222;padding:25px;border-radius:15px;width:88%;max-width:400px;text-align:center}
h1{color:#0a7a42;margin:0}
input{width:90%;padding:12px;margin:8px 0;border:1px solid #ccc;border-radius:8px;font-size:16px}
button{width:98%;padding:12px;background:#0a7a42;color:white;border:none;border-radius:8px;font-size:17px}
a{color:#0a7a42;font-weight:bold;text-decoration:none}
.user{display:block;background:#e8f5ee;padding:14px;margin:10px 0;border-radius:10px;font-size:18px}
.msg{text-align:left;background:#e8f5ee;padding:10px;margin:8px 0;border-radius:10px}
.me{text-align:right;background:#d6ecff}
</style>"""
@app.route("/")
def home():
    if "username" in session: return redirect("/dashboard")
    return style + '''<div class="box"><h1>Bungalu</h1><h2>Login</h2>
    <form action="/login" method="post"><input name="username" placeholder="Username">
    <input name="password" type="password" placeholder="Password"><button>Login</button></form>
    <p>Baka da account? <a href="/register">Register</a></p></div>'''
@app.route("/register")
def register_page():
    return style + '''<div class="box"><h1>Bungalu</h1><h2>Register</h2>
    <form action="/register" method="post"><input name="username" placeholder="Sabon Username">
    <input name="password" type="password" placeholder="Sabon Password"><button>Register</button></form>
    <p>Kana da account? <a href="/">Login</a></p></div>'''
@app.route("/register", methods=["POST"])
def register():
    conn = db()
    try:
        conn.execute("INSERT INTO users VALUES (?, ?)", (request.form["username"], request.form["password"]))
        conn.commit()
    except:
        conn.close()
        return style + "<div class='box'><h1>Bungalu</h1><p>Username ya riga ya wanzu!</p><a href='/register'>Sake gwadawa</a></div>"
    conn.close()
    return redirect("/")
@app.route("/login", methods=["POST"])
def login():
    username = request.form["username"]
    conn = db()
    user = conn.execute("SELECT * FROM users WHERE username=? AND password=?", (username, request.form["password"])).fetchone()
    conn.close()
    if user:
        session["username"] = username
        return redirect("/dashboard")
    return style + "<div class='box'><h1>Bungalu</h1><p>Username ko Password ba daidai ba ne!</p><a href='/'>Sake gwadawa</a></div>"
@app.route("/dashboard")
def dashboard():
    if "username" not in session: return redirect("/")
    me = session["username"]
    conn = db()
    users = conn.execute("SELECT username FROM users WHERE username != ?", (me,)).fetchall()
    conn.close()
    links = "".join([f"<a class='user' href='/chat/{u[0]}'>💬 {u[0]}</a>" for u in users])
    if not links: links = "<p>Babu wani user tukuna</p>"
    return style + f"<div class='box'><h1>Bungalu</h1><p>Barka da zuwa <b>{me}</b></p><h3>Zabi wanda za ka yi chat da shi:</h3>{links}<p><a href='/logout'>Logout</a></p></div>"
@app.route("/chat/<other>", methods=["GET", "POST"])
def chat(other):
    if "username" not in session: return redirect("/")
    me = session["username"]
    conn = db()
    if request.method == "POST":
        conn.execute("INSERT INTO messages (sender, receiver, text) VALUES (?, ?, ?)", (me, other, request.form["text"]))
        conn.commit()
    msgs = conn.execute("SELECT sender, text FROM messages WHERE (sender=? AND receiver=?) OR (sender=? AND receiver=?) ORDER BY id", (me, other, other, me)).fetchall()
    conn.close()
    bubbles = "".join([f"<div class='msg {'me' if m[0]==me else ''}'><b>{m[0]}:</b> {m[1]}</div>" for m in msgs])
    if not bubbles: bubbles = "<p>Babu sako tukuna, fara magana!</p>"
    return style + f'''<div class="box"><h1>Bungalu</h1><h3>Chat da {other}</h3>{bubbles}
    <form method="post"><input name="text" placeholder="Rubuta sako..." required><button>Tura</button></form>
    <p><a href="/dashboard">Komawa</a></p></div>'''
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")
conn = db(); conn.close()
app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
