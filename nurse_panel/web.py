from flask import Flask, jsonify, render_template, request


def create_app(board, simulate: bool = False) -> Flask:
    app = Flask(__name__)

    @app.get("/")
    def panel():
        return render_template("panel.html")

    @app.get("/api/board")
    def state():
        return jsonify(board.snapshot())

    @app.post("/api/beds/<int:bed>/done")
    def done(bed):
        # Requiring JSON stops other websites from posting here through the nurse's browser.
        if not request.is_json:
            return jsonify(error="expected JSON"), 415
        if not board.done(bed):
            return jsonify(error="unknown bed"), 404
        return jsonify(board.snapshot())

    if simulate:  # try the panel without a broker or bedside device
        @app.post("/api/request")
        def fake_request():
            if not board.handle_message(request.get_data()):
                return jsonify(error="bad request"), 400
            return jsonify(board.snapshot())

    return app
