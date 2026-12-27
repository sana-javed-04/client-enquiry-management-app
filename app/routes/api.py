"""JSON API routes used by the frontend JavaScript.

Every response uses the same shape so the frontend stays simple:
    success: {"success": true,  "data": ..., "message": "..."}
    failure: {"success": false, "message": "...", "errors": {...}}
"""

from flask import Blueprint, jsonify, request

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


@api_bp.get("/enquiries")
def list_enquiries():
    result = service.list_enquiries(
        search=request.args.get("search", ""),
        service=request.args.get("service", ""),
        status=request.args.get("status", ""),
    )
    return success(result)


@api_bp.post("/enquiries")
def create_enquiry():
    try:
        enquiry = service.create_enquiry(request.get_json(silent=True))
    except ValidationError as exc:
        return failure("Please fix the highlighted fields.", 422, exc.errors)
    return success(enquiry, "Thank you! Your enquiry has been saved.", 201)


@api_bp.get("/enquiries/<int:enquiry_id>")
def get_enquiry(enquiry_id):
    try:
        return success(service.get_enquiry(enquiry_id))
    except NotFoundError as exc:
        return failure(str(exc), 404)


@api_bp.patch("/enquiries/<int:enquiry_id>/status")
def change_status(enquiry_id):
    try:
        enquiry = service.change_status(enquiry_id, request.get_json(silent=True))
    except ValidationError as exc:
        return failure("Please choose a valid status.", 422, exc.errors)
    except NotFoundError as exc:
        return failure(str(exc), 404)
    return success(enquiry, f"Status changed to {enquiry['status']}.")
