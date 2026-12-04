from flask import Blueprint, jsonify, render_template
from routes.auth_routes import admin_required
from services.analytics_service import dashboard_metrics

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.get("/")
@admin_required
def dashboard():
    return render_template("admin_dashboard.html", metrics=dashboard_metrics())


@admin_bp.get("/api/metrics")
@admin_required
def metrics_api():
    return jsonify(dashboard_metrics())
