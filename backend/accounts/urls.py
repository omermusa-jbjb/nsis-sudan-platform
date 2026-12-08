from django.urls import path
from accounts.views import (
    AdminUserApprovalView,
    AttestationDecisionView,
    AttestationView,
    LoginView,
    LogoutView,
    MeAccountDeleteView,
    MeConsentsView,
    MeProfileView,
    PasswordResetView,
    RegisterView,
    SudaPassCallbackView,
    TokenRefreshView,
    VerifyOTPView,
)

urlpatterns = [
    path("auth/register", RegisterView.as_view(), name="auth-register"),
    path("auth/login", LoginView.as_view(), name="auth-login"),
    path("auth/logout", LogoutView.as_view(), name="auth-logout"),
    path("auth/password-reset", PasswordResetView.as_view(), name="auth-password-reset"),
    path("auth/otp/verify", VerifyOTPView.as_view(), name="auth-otp-verify"),
    path("auth/sudapass/callback", SudaPassCallbackView.as_view(), name="auth-sudapass-callback"),
    path("auth/token/refresh", TokenRefreshView.as_view(), name="auth-token-refresh"),
    path("attestations", AttestationView.as_view(), name="attestations"),
    path("attestations/<uuid:pk>/decide", AttestationDecisionView.as_view(), name="attestation-decide"),
    path("me/consents", MeConsentsView.as_view(), name="me-consents"),
    path("me/profile", MeProfileView.as_view(), name="me-profile"),
    path("me/account", MeAccountDeleteView.as_view(), name="me-account-delete"),
    path("admin/users/<uuid:pk>/approval", AdminUserApprovalView.as_view(), name="admin-user-approval"),
]
