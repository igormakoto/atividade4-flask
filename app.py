import os
import pymysql
from dotenv import load_dotenv
from flask import Flask, render_template, request, redirect, url_for

load_dotenv()
app = Flask(__name__)

secret_key = os.getenv("SECRET_KEY")
if not secret_key:
    raise RuntimeError("SECRET_KEY não definida no .env")
app.secret_key = secret_key

CAFES = ["Expresso", "Cappuccino", "Latte", "Outro"]
ACUCARES = ["Sem açúcar", "Pouco", "Bastante"]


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


def pagina_cadastro(erro=None):
    return render_template(
        "cadastro.html",
        cafes=CAFES,
        acucares=ACUCARES,
        erro=erro,
    )


@app.route("/cadastro", methods=["GET", "POST"])
def cadastro():
    if request.method == "POST":
        nome = request.form.get("nome", "").strip()
        cafe = request.form.get("cafe", "")
        cafe_outro = request.form.get("cafe_outro", "").strip()[:40]
        acucar = request.form.get("acucar", "")
        opiniao = request.form.get("opiniao", "").strip()[:255]

        if not nome or cafe not in CAFES or acucar not in ACUCARES:
            return pagina_cadastro("Preencha todos os campos obrigatórios.")

        if cafe == "Outro":
            if not cafe_outro:
                return pagina_cadastro("Escreva qual é o seu café.")
            cafe = cafe_outro

        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO opinioes_cafe (nome, cafe_favorito, acucar, opiniao) "
                    "VALUES (%s, %s, %s, %s)",
                    (nome[:100], cafe, acucar, opiniao),
                )
            conn.commit()
        finally:
            conn.close()
        return redirect(url_for("listar", ok=1))
    return pagina_cadastro()


@app.route("/listar")
def listar():
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id, nome, cafe_favorito, acucar, opiniao, criado_em "
                "FROM opinioes_cafe ORDER BY id DESC"
            )
            registros = cur.fetchall()
    finally:
        conn.close()
    return render_template("listar.html", registros=registros, ok=request.args.get("ok"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)