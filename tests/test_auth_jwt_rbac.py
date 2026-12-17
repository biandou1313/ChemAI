"""JWT claims + RBAC matrix."""

from jose import jwt

from app.auth.permissions import ROLE_PERMISSIONS, has_permission
from app.auth.security import create_access_token, create_refresh_token, parse_access_token
from app.core.config import get_settings
from app.domain.identity.models import (
    ROLE_ADMIN,
    ROLE_PARENT,
    ROLE_STUDENT,
    ROLE_TEACHER,
    TEACHER_SUB_ACADEMIC,
    TEACHER_SUB_SUBJECT_LEAD,
    TEACHER_SUB_TEACHER,
)


def test_access_token_claims_and_ttl():
    get_settings.cache_clear()
    settings = get_settings()
    token = create_access_token(user_id=42, role=ROLE_TEACHER, school_id=7, settings=settings)
    payload = parse_access_token(token, settings=settings)
    assert payload["user_id"] == 42
    assert payload["role"] == ROLE_TEACHER
    assert payload["school_id"] == 7
    assert payload["iss"] == settings.jwt_issuer
    assert payload["aud"] == settings.jwt_audience
    assert payload["type"] == "access"
    raw = jwt.get_unverified_claims(token)
    assert raw["exp"] - raw["iat"] == settings.access_token_minutes * 60


def test_parent_token_omits_school_id():
    token = create_access_token(user_id=1, role=ROLE_PARENT, school_id=99)
    payload = parse_access_token(token)
    assert "school_id" not in payload


def test_refresh_token_type():
    token = create_refresh_token(user_id=3)
    claims = jwt.get_unverified_claims(token)
    assert claims["type"] == "refresh"
    assert claims["user_id"] == 3


def test_role_permissions_four_keys():
    roles_seen = set()
    for actions in ROLE_PERMISSIONS.values():
        for allowed in actions.values():
            roles_seen |= allowed
    assert {ROLE_ADMIN, ROLE_TEACHER, ROLE_STUDENT, ROLE_PARENT} <= roles_seen


def test_teacher_overlays():
    assert has_permission(top_role=ROLE_TEACHER, resource="exam", action="create", teacher_sub_role=TEACHER_SUB_TEACHER)
    assert not has_permission(
        top_role=ROLE_TEACHER, resource="exam", action="create", teacher_sub_role=TEACHER_SUB_SUBJECT_LEAD
    )
    assert has_permission(
        top_role=ROLE_TEACHER, resource="student", action="create", teacher_sub_role=TEACHER_SUB_ACADEMIC
    )
    assert not has_permission(top_role=ROLE_STUDENT, resource="exam", action="create")
    assert has_permission(top_role=ROLE_PARENT, resource="report", action="read")


def test_exam_bank_and_publish_permissions():
    assert has_permission(top_role=ROLE_TEACHER, resource="exam_bank", action="create")
    assert has_permission(top_role=ROLE_TEACHER, resource="exam", action="publish")
    assert has_permission(top_role=ROLE_ADMIN, resource="exam_bank", action="delete")
    assert not has_permission(top_role=ROLE_STUDENT, resource="exam_bank", action="create")
    assert not has_permission(top_role=ROLE_STUDENT, resource="exam", action="publish")
    assert not has_permission(
        top_role=ROLE_TEACHER, resource="exam", action="publish", teacher_sub_role=TEACHER_SUB_SUBJECT_LEAD
    )
    assert not has_permission(
        top_role=ROLE_TEACHER, resource="exam_bank", action="delete", teacher_sub_role=TEACHER_SUB_SUBJECT_LEAD
    )


def test_diagnosis_permissions_matrix():
    assert has_permission(top_role=ROLE_TEACHER, resource="diagnosis", action="update")
    assert has_permission(top_role=ROLE_ADMIN, resource="diagnosis", action="update")
    assert has_permission(top_role=ROLE_TEACHER, resource="diagnosis", action="read")
    assert has_permission(top_role=ROLE_STUDENT, resource="diagnosis", action="read")
    assert not has_permission(top_role=ROLE_STUDENT, resource="diagnosis", action="update")
    assert not has_permission(top_role=ROLE_PARENT, resource="diagnosis", action="update")
    assert not has_permission(top_role=ROLE_PARENT, resource="diagnosis", action="read")
