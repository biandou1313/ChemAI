"""Import all models so Base.metadata is complete for Alembic."""

from app.domain.identity import models as identity_models  # noqa: F401
from app.domain.ocr import models as ocr_models  # noqa: F401
from app.domain.org import models as org_models  # noqa: F401
from app.domain.teaching import models as teaching_models  # noqa: F401
