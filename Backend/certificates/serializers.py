from rest_framework import serializers

from .models import Certificate


class CertificateSerializer(serializers.ModelSerializer):
    """Used when a student views their OWN certificates -- can safely
    show everything relevant to them."""
    course_title = serializers.CharField(source="enrollment.course.title", read_only=True)

    class Meta:
        model = Certificate
        fields = ["id", "course_title", "verification_code", "issued_at", "status"]


class CertificateVerifySerializer(serializers.ModelSerializer):
    """
    Used ONLY by the PUBLIC verification endpoint. Deliberately excludes
    revoked_reason and revoked_at -- those are internal context (why/when
    it was revoked), not something a stranger verifying a certificate
    needs. Anyone with the code should be able to confirm exactly four
    things: who it belongs to, which course, when issued, and whether
    it's currently valid -- nothing more.
    """
    course_title = serializers.CharField(source="enrollment.course.title", read_only=True)
    recipient_name = serializers.SerializerMethodField()

    class Meta:
        model = Certificate
        fields = ["course_title", "recipient_name", "issued_at", "status"]

    def get_recipient_name(self, obj):
        student = obj.enrollment.student
        full_name = student.get_full_name()
        return full_name if full_name else student.username