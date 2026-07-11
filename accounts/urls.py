from django.urls import path
from . import views

app_name = "accounts"

urlpatterns = [
    # Registration
    path("register/", views.register_choice, name="register_choice"),
    path("register/job-seeker/", views.JobSeekerRegisterView.as_view(), name="register_jobseeker"),
    path("register/recruiter/", views.RecruiterRegisterView.as_view(), name="register_recruiter"),

    # Login / Logout
    path("login/", views.EmailLoginView.as_view(), name="login"),
    path("logout/", views.logout_view, name="logout"),

    # Password reset
    path("password-reset/", views.CBPasswordResetView.as_view(), name="password_reset"),
    path("password-reset/done/", views.CBPasswordResetDoneView.as_view(), name="password_reset_done"),
    path("reset/<uidb64>/<token>/", views.CBPasswordResetConfirmView.as_view(), name="password_reset_confirm"),
    path("reset/done/", views.CBPasswordResetCompleteView.as_view(), name="password_reset_complete"),

    # Profile
    path("profile/", views.profile_view, name="profile"),
]
