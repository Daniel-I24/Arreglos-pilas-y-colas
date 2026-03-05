from flask import Flask, request, jsonify, render_template
from Engine import BankingEngine

app = Flask(__name__)
engine = BankingEngine()  # Instancia global del motor


# ── Cuentas ────────────────────────────────────────────────────

@app.route("/accounts", methods=["GET"])
def get_accounts():
    return jsonify(engine.get_accounts())


@app.route("/accounts", methods=["POST"])
def create_account():
    data    = request.json
    owner   = data.get("owner", "").strip()
    balance = float(data.get("balance", 0))

    if not owner:
        return jsonify({"success": False, "error": "Nombre requerido"}), 400

    account = engine.create_account(owner, balance)
    return jsonify({"success": True, "account": account})


# ── Transacciones ──────────────────────────────────────────────

@app.route("/transactions/submit", methods=["POST"])
def submit():
    data = request.json
    result = engine.submit(
        tx_type     = data.get("type"),
        amount      = float(data.get("amount", 0)),
        source      = data.get("source"),
        destination = data.get("destination"),
        description = data.get("description", ""),
    )
    status = 200 if result["success"] else 400
    return jsonify(result), status


@app.route("/transactions/process", methods=["POST"])
def process_next():
    result = engine.process_next()
    status = 200 if result["success"] else 400
    return jsonify(result), status


@app.route("/transactions/process-all", methods=["POST"])
def process_all():
    results = engine.process_all()
    return jsonify(results)


# ── Consultas ──────────────────────────────────────────────────

@app.route("/queue", methods=["GET"])
def get_queue():
    return jsonify(engine.get_queue())


@app.route("/history", methods=["GET"])
def get_history():
    return jsonify(engine.get_history())


@app.route("/audit", methods=["GET"])
def get_audit():
    return jsonify(engine.get_audit())


# ── Frontend ───────────────────────────────────────────────────

@app.route("/")
def index():
    return render_template("index.html")


if __name__ == "__main__":
    app.run(debug=True)