from flask import Flask, render_template, request, redirect, url_for, flash

app = Flask(__name__)
app.secret_key = "troque-esta-chave"  # necessária para usar flash()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/sobre")
def sobre():
    return render_template("sobre.html")


@app.route("/contato", methods=["GET", "POST"])
def contato():
    if request.method == "POST":
        nome = request.form.get("nome", "").strip()
        flash(f"Obrigado, {nome}! Sua mensagem foi enviada.", "success")
        return redirect(url_for("contato"))
    return render_template("contato.html")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
