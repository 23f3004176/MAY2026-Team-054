"""
Standard success envelope, mirroring the error envelope in app/utils/errors.py.

    {
        "success": true,
        "data": { ... } | [ ... ],
        "meta": { ... optional pagination / count info ... }
    }

Keeping one shape for every endpoint means the frontend (Sprint 2 -
Milestone 4 integration) can write a single response interceptor instead of
per-endpoint parsing.
"""
from flask import jsonify


def ok(data=None, meta=None, status_code=200):
    payload = {"success": True, "data": data}
    if meta is not None:
        payload["meta"] = meta
    return jsonify(payload), status_code


def created(data=None, meta=None):
    return ok(data=data, meta=meta, status_code=201)


def no_content():
    return "", 204


def paginate_query(query, page: int, per_page: int):
    """Apply limit/offset pagination to a SQLAlchemy query and return
    (items, meta_dict). Kept in one place so every list endpoint paginates
    identically."""
    total = query.count()
    items = query.limit(per_page).offset((page - 1) * per_page).all()
    meta = {
        "page": page,
        "per_page": per_page,
        "total": total,
        "total_pages": (total + per_page - 1) // per_page if per_page else 0,
    }
    return items, meta
