from flask import Flask, render_template
from routes.shop import shop_bp
from dotenv import load_dotenv
import os

env_path = os.path.join(os.path.dirname(__file__), ".env")
load_dotenv(dotenv_path=env_path)

print("Loaded HF_API_KEY =", os.getenv("HF_API_KEY"))

def create_app():
    app = Flask(
        __name__,
        static_folder="static",
        template_folder="templates"
    )

    app.register_blueprint(shop_bp)

    @app.route("/")
    def index():
        return render_template("base.html")

    return app


if __name__ == "__main__":
    app = create_app()
    port = int(os.getenv("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
