from dataclasses import dataclass
from flask import Flask, render_template, request, flash, redirect
import logging
import json
import os

app = Flask(__name__)
app.secret_key = "chave-secreta-40k"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%H:%M:%S",
)

logger = logging.getLogger("40k")

werkzeug_log = logging.getLogger("werkzeug")
werkzeug_log.setLevel(logging.INFO)

@app.before_request
def silenciar_werkzeug():
    werkzeug_log.setLevel(logging.WARNING)

DB_PATH = "convocados.json"


def carregar_convocados():
    if not os.path.exists(DB_PATH):
        return {}
    with open(DB_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def salvar_convocados(convocados):
    with open(DB_PATH, "w", encoding="utf-8") as f:
        json.dump(convocados, f, ensure_ascii=False, indent=2)


@app.route("/", methods=["GET", "POST"])
def inicio():
    convocados = carregar_convocados()

    if request.method == "POST":
        codigo     = request.form.get("codigo", "").strip()
        unidade    = request.form.get("unidade", "").strip()
        faccao     = request.form.get("faccao", "Imperium")
        poder_text = request.form.get("poder", "0").strip()

        if not codigo or not unidade or not poder_text:
            flash("Todos os campos devem ser preenchidos.", "erro")
            return redirect("/")

        if codigo in convocados:
            flash("Esse código já está registrado.", "erro")
            return redirect("/")

        convocados[codigo] = {"unidade": unidade, "faccao": faccao, "poder": poder_text}
        salvar_convocados(convocados)

        logger.info(
            "\n"
            "  Nova convocacao registrada\n"
            "  --------------------------\n"
            f"  Codigo  : {codigo}\n"
            f"  Unidade : {unidade}\n"
            f"  Faccao  : {faccao}\n"
            f"  Poder   : {poder_text}\n"
            "  --------------------------"
        )

        flash(f"Unidade '{unidade}' convocada com sucesso!", "sucesso")
        return redirect("/")

    busca = request.args.get("buscar", "").strip()
    if busca:
        termo = busca.casefold()
        convocados_exibidos = {
            cod: dados for cod, dados in convocados.items()
            if termo in cod.casefold()
            or termo in dados["unidade"].casefold()
            or termo in dados["faccao"].casefold()
        }
    else:
        convocados_exibidos = {}

    return render_template(
        "index.html",
        convocados=convocados_exibidos,
        total_convocados=len(convocados),
        busca=busca,
    )


@app.route("/remover/<codigo>", methods=["POST"])
def remover(codigo):
    convocados = carregar_convocados()
    if codigo in convocados:
        unidade = convocados[codigo]["unidade"]
        del convocados[codigo]
        salvar_convocados(convocados)

        logger.info(
            "\n"
            "  Convocacao removida\n"
            "  --------------------------\n"
            f"  Codigo  : {codigo}\n"
            f"  Unidade : {unidade}\n"
            "  --------------------------"
        )

        flash("Unidade removida com sucesso.", "sucesso")
    return redirect("/")


@app.route("/atualizar/<codigo>", methods=["GET", "POST"])
def atualizar(codigo):
    convocados = carregar_convocados()

    if codigo not in convocados:
        flash("Registro não encontrado.", "erro")
        return redirect("/")

    if request.method == "POST":
        unidade    = request.form.get("unidade", "").strip()
        faccao     = request.form.get("faccao", "Imperium")
        poder_text = request.form.get("poder", "0").strip()

        convocados[codigo] = {"unidade": unidade, "faccao": faccao, "poder": poder_text}
        salvar_convocados(convocados)

        logger.info(
            "\n"
            "  Convocacao atualizada\n"
            "  --------------------------\n"
            f"  Codigo  : {codigo}\n"
            f"  Unidade : {unidade}\n"
            f"  Faccao  : {faccao}\n"
            f"  Poder   : {poder_text}\n"
            "  --------------------------"
        )

        flash(f"Unidade '{unidade}' atualizada com sucesso!", "sucesso")
        return redirect("/")

    return render_template("editar.html", codigo=codigo, convocado=convocados[codigo])


if __name__ == "__main__":
    app.run(debug=True)