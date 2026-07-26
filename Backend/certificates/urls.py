from django.urls import path

from . import api_views

urlpatterns = [
    path("certificates/my/", api_views.MyCertificatesView.as_view(), name="my-certificates"),
    path(
        "certificates/verify/<str:verification_code>/",
        api_views.VerifyCertificateView.as_view(),
        name="certificate-verify",
    ),
]