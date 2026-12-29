"""JSON API routes. Thin by design: parse request -> service -> respond.

Only POST /api/enquiries is public (clients submitting the form).
Reading or changing enquiries requires a team login (see app/auth.py).

Every response uses one shape, so the frontend has a single code path:
    success: {"success": true,  "data": ..., "message": "..."}
    failure: {"success": false, "message": "...", "errors": {field: msg}}
"""

from flask import Blueprint, jsonify, request

from app import auth

from app.services import enquiry_service as service
from app.services.enquiry_service import NotFoundError, ValidationError

api_bp = Blueprint("api", __name__, url_prefix="/api")


def success(data, message="", status=200):
    return jsonify({"success": True, "data": data, "message": message}), status


def failure(message, status=400, errors=None):
    body = {"success": False, "message": message}
    if errors:
        body["errors"] = errors
    return jsonify(body), status


@api_bp.get("/health")
def health():
    return success({"status": "ok"})


@api_bp.get("/enquiries")
@auth.api_login_required
def list_enquiries():
    """List + summary counts. Query: ?search=&status=All|New|...&service="""
    return success(
        service.list_enquiries(
            search=request.args.get("search", ""),
            status=request.args.get("status", ""),
            service=request.args.get("service", ""),
        )
    )


@api_bp.get("/enquiries/summary")
@auth.api_login_required
def summary():
    """Summary counts only: {"total": n, "by_status": {"New": n, ...}}"""
    return success(service.get_summary())


@api_bp.post("/enquiries")
def create_enquiry():
    try:
        enquiry = service.create_enquiry(request.get_json(silent=True))
    except ValidationError as exc:
        return failure("Please fix the highlighted fields.", 422, exc.errors)
    return success(enquiry, "Thank you! Your enquiry has been saved.", 201)


@api_bp.get("/enquiries/<int:enquiry_id>")
@auth.api_login_required
def get_enquiry(enquiry_id):
    try:
        return success(service.get_enquiry(enquiry_id))
    except NotFoundError as exc:
        return failure(str(exc), 404)


@api_bp.patch("/enquiries/<int:enquiry_id>/status")
@auth.api_login_required
@auth.csrf_protected
def change_status(enquiry_id):
    try:
        result = service.change_status(enquiry_id, request.get_json(silent=True))
    except ValidationError as exc:
        return failure("Please choose a valid status.", 422, exc.errors)
    except NotFoundError as exc:
        return failure(str(exc), 404)
    status = result["enquiry"]["status"]
    return success(result, f"Status changed to {status}.")
