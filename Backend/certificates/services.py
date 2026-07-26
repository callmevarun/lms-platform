"""
Business logic for issuing certificates.

Why this lives here and not on the Certificate model:
issue_certificate() needs to read from the quizzes app (to check
eligibility) and write to the certificates app (to create the record).
Putting that orchestration on Certificate itself would mean
certificates/models.py importing from quizzes — making the certificates
app depend on quizzes at the model layer, which is backwards. Certificates
should not need to know quizzes exist just to define their own fields.
Keeping it here confines the cross-app dependency to one file.
"""

import secrets

from django.utils import timezone

from .models import Certificate
from quizzes.services import is_eligible_for_certificate


class NotEligibleError(Exception):
    """Raised when an enrollment hasn't met the requirements for a certificate."""
    pass


def _generate_verification_code():
    """
    16-character hex code, short enough for a human to read or retype,
    long enough to be unguessable. secrets (not random) because this
    is a security-relevant token, not a simulation/game value.
    """
    return secrets.token_hex(8)


def issue_certificate(enrollment):
    """
    Issues a Certificate for the given enrollment, if eligible.

    Raises NotEligibleError if the student hasn't passed all quizzes
    flagged is_required_for_certificate on this course.
    Raises ValueError if a certificate already exists for this enrollment
    (the OneToOneField would raise IntegrityError anyway, but checking
    first gives a clearer error message before we hit the database).
    """
    if hasattr(enrollment, "certificate"):
        raise ValueError(
            f"Certificate already exists for enrollment {enrollment.id}."
        )

    if not is_eligible_for_certificate(enrollment):
        raise NotEligibleError(
            f"Enrollment {enrollment.id} has not passed all quizzes "
            f"required for certification."
        )

    return Certificate.objects.create(
        enrollment=enrollment,
        verification_code=_generate_verification_code(),
        status="VALID",
    )


def revoke_certificate(certificate, reason):
    """
    Revokes a certificate. Kept here alongside issue_certificate rather
    than as a bare model save, so revocation always goes through one
    place that stamps revoked_at consistently.
    """
    certificate.status = "REVOKED"
    certificate.revoked_reason = reason
    certificate.revoked_at = timezone.now()
    certificate.save()
    return certificate
