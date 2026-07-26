from rest_framework import permissions
from rest_framework.views import APIView
from rest_framework.response import Response
from django.shortcuts import get_object_or_404

from .models import Certificate
from .serializers import CertificateSerializer, CertificateVerifySerializer


class MyCertificatesView(APIView):
    """GET /api/certificates/my/ -- the logged-in student's own certificates."""
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        certs = Certificate.objects.filter(
            enrollment__student=request.user
        ).select_related("enrollment__course", "enrollment__student")
        return Response(CertificateSerializer(certs, many=True).data)


class VerifyCertificateView(APIView):
    """
    GET /api/certificates/verify/<verification_code>/ -- PUBLIC, no auth.
    Lets anyone holding the code printed on a certificate (e.g. an
    employer checking a candidate's claim) confirm it's real, without
    needing an account. Uses CertificateVerifySerializer, never
    CertificateSerializer, to keep internal fields out of a public response.
    """
    permission_classes = [permissions.AllowAny]

    def get(self, request, verification_code):
        cert = get_object_or_404(
            Certificate.objects.select_related("enrollment__course", "enrollment__student"),
            verification_code=verification_code,
        )
        return Response(CertificateVerifySerializer(cert).data)