import os
import pymysql
from dotenv import load_dotenv
from flask import Flask, render_template, request, redirect, url_for

load_dotenv()
app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "troque-esta-chave")


def get_connection():
    return pymysql.connect(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT", 3306)),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME"),
        cursorclass=pymysql.cursors.DictCursor,
    )


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/sobre")
def sobre():
    return render_template("sobre.html")


@app.route("/contato")
def contato():
    return render_template("contato.html")


@app.route("/cadastro", methods=["GET", "POST"])
def cadastro():
    if request.method == "POST":
        nome = request.form["nome"]
        email = request.form["email"]
        mensagem = request.form.get("mensagem", "")
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO contatos (nome, email, mensagem) VALUES (%s, %s, %s)",
                    (nome, email, mensagem),
                )
            conn.commit()
        finally:
            conn.close()
        return redirect(url_for("listar", ok=1))
    return render_template("cadastro.html")


@app.route("/listar")
def listar():
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT id, nome, email, mensagem FROM contatos ORDER BY id")
            registros = cur.fetchall()
    finally:
        conn.close()
    return render_template("listar.html", registros=registros, ok=request.args.get("ok"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)