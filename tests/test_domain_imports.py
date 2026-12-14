"""Package layout imports resolve."""


def test_domain_and_auth_imports():
    from app.auth import deps, middleware, permissions, security
    from app.domain.identity import models as identity
    from app.domain.ocr import models as ocr
    from app.domain.org import models as org
    from app.domain.teaching import models as teaching

    assert identity.Account.__tablename__ == "accounts"
    assert org.School.__tablename__ == "schools"
    assert teaching.ExamRecord.__tablename__ == "exam_records"
    assert ocr.UploadSession.__tablename__ == "upload_sessions"
    assert security.create_access_token is not None
    assert permissions.has_permission is not None
    assert deps.get_current_user is not None
    assert middleware.AuthMiddleware is not None
