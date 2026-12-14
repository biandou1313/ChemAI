"""ROLE_PERMISSIONS matrix + Teacher.role overlays."""

from __future__ import annotations

from app.domain.identity.models import (
    ROLE_ADMIN,
    ROLE_PARENT,
    ROLE_STUDENT,
    ROLE_TEACHER,
    TEACHER_SUB_ACADEMIC,
    TEACHER_SUB_SUBJECT_LEAD,
    TEACHER_SUB_TEACHER,
)

# resource -> action -> allowed top-level roles (base)
ROLE_PERMISSIONS: dict[str, dict[str, set[str]]] = {
    "school": {
        "create": {ROLE_ADMIN},
        "read": {ROLE_ADMIN, ROLE_TEACHER},
        "update": {ROLE_ADMIN},
        "delete": {ROLE_ADMIN},
    },
    "grade": {
        "create": {ROLE_ADMIN},
        "read": {ROLE_ADMIN, ROLE_TEACHER, ROLE_STUDENT},
        "update": {ROLE_ADMIN},
        "delete": {ROLE_ADMIN},
    },
    "class": {
        "create": {ROLE_ADMIN},
        "read": {ROLE_ADMIN, ROLE_TEACHER},
        "update": {ROLE_ADMIN},
        "delete": {ROLE_ADMIN},
    },
    "teacher": {
        "create": {ROLE_ADMIN},
        "read": {ROLE_ADMIN, ROLE_TEACHER},
        "update": {ROLE_ADMIN},
        "delete": {ROLE_ADMIN},
    },
    "student": {
        "create": {ROLE_ADMIN},
        "read": {ROLE_ADMIN, ROLE_TEACHER, ROLE_PARENT},
        "update": {ROLE_ADMIN},
        "delete": {ROLE_ADMIN},
    },
    "exam": {
        "create": {ROLE_ADMIN, ROLE_TEACHER},
        "read": {ROLE_ADMIN, ROLE_TEACHER},
        "update": {ROLE_ADMIN, ROLE_TEACHER},
        "delete": {ROLE_ADMIN, ROLE_TEACHER},
        "publish": {ROLE_ADMIN, ROLE_TEACHER},
    },
    "exam_bank": {
        "create": {ROLE_ADMIN, ROLE_TEACHER},
        "read": {ROLE_ADMIN, ROLE_TEACHER},
        "update": {ROLE_ADMIN, ROLE_TEACHER},
        "delete": {ROLE_ADMIN, ROLE_TEACHER},
    },
    "question": {
        "create": {ROLE_ADMIN, ROLE_TEACHER},
        "read": {ROLE_ADMIN, ROLE_TEACHER},
        "update": {ROLE_ADMIN, ROLE_TEACHER},
    },
    "ocr": {
        "create": {ROLE_ADMIN, ROLE_TEACHER},
        "read": {ROLE_ADMIN, ROLE_TEACHER},
    },
    "diagnosis": {
        "read": {ROLE_ADMIN, ROLE_TEACHER, ROLE_STUDENT},
        "update": {ROLE_ADMIN, ROLE_TEACHER},
    },
    "practice": {
        "read": {ROLE_ADMIN, ROLE_TEACHER, ROLE_STUDENT},
        "create": {ROLE_ADMIN, ROLE_TEACHER, ROLE_STUDENT},
    },
    "report": {
        "read": {ROLE_ADMIN, ROLE_TEACHER, ROLE_STUDENT, ROLE_PARENT},
        "send": {ROLE_ADMIN, ROLE_TEACHER},
    },
    "parent": {
        "read": {ROLE_ADMIN, ROLE_STUDENT, ROLE_PARENT},
        "bind": {ROLE_ADMIN, ROLE_STUDENT, ROLE_PARENT},
    },
    "notification": {
        "read": {ROLE_ADMIN, ROLE_TEACHER, ROLE_STUDENT, ROLE_PARENT},
        "write": {ROLE_ADMIN, ROLE_TEACHER, ROLE_STUDENT, ROLE_PARENT},
    },
    "warning": {
        "read": {ROLE_ADMIN, ROLE_TEACHER, ROLE_STUDENT, ROLE_PARENT},
        "write": {ROLE_ADMIN, ROLE_TEACHER},
    },
}


def has_permission(
    *,
    top_role: str,
    resource: str,
    action: str,
    teacher_sub_role: str | None = None,
) -> bool:
    resource_map = ROLE_PERMISSIONS.get(resource)
    if not resource_map:
        return False
    allowed = resource_map.get(action)
    if not allowed:
        return False

    # Teacher.role overlays (evaluate broaden before base deny)
    if top_role == ROLE_TEACHER and teacher_sub_role == TEACHER_SUB_ACADEMIC:
        if resource in {"grade", "class", "student"} and action in {"create", "update", "delete", "read"}:
            return True

    if top_role not in allowed:
        return False

    if top_role == ROLE_TEACHER and teacher_sub_role == TEACHER_SUB_SUBJECT_LEAD:
        # subject lead: read-only for write actions on teaching resources
        if action in {"create", "update", "delete", "write", "send", "bind", "publish"} and resource in {
            "exam",
            "exam_bank",
            "question",
            "ocr",
            "student",
            "class",
            "grade",
            "warning",
        }:
            return False
    return True
