from pathlib import Path
from flask import Flask
from config import (ADMIN_PASSWORD, ADMIN_USERNAME, RECEPTIONIST_PASSWORD,
                    RECEPTIONIST_USERNAME, SECRET_KEY)
from database.db import init_db
from database.seed_data import seed_data
from routes.admin_routes import admin_bp
from routes.auth_routes import auth_bp
from routes.patient_routes import patient_bp
from routes.staff_routes import staff_bp
from routes.doctor_routes import doctor_bp

ROOT = Path(__file__).resolve().parent.parent


def create_app(test_config=None):
    app = Flask(__name__, template_folder=str(ROOT / "frontend" / "templates"), static_folder=str(ROOT / "frontend" / "static"))
    app.config.from_mapping(
        SECRET_KEY=SECRET_KEY,
        ADMIN_USERNAME=ADMIN_USERNAME,
        ADMIN_PASSWORD=ADMIN_PASSWORD,
        RECEPTIONIST_USERNAME=RECEPTIONIST_USERNAME,
        RECEPTIONIST_PASSWORD=RECEPTIONIST_PASSWORD,
    )
    if test_config:
        app.config.update(test_config)
    init_db()
    seed_data()
    app.register_blueprint(patient_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(staff_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(doctor_bp)
    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
