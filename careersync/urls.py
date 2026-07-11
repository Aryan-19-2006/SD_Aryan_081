"""
careersync — root URL configuration.

Each module's app plugs in here under its own namespace/prefix.
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("accounts.urls")),    # Module 1
    path("jobseeker/", include("jobseeker.urls")),   # Module 2
    path("jobs/", include("jobs.urls")),             # Module 3
    path("applications/", include("applications.urls")), # Module 5
    path("dashboard/", include("dashboard.urls")),        # Module 6
    path("saved-jobs/", include("savedjobs.urls")),        # Module 7
    path("reviews/", include("reviews.urls")),              # Module 8
    path("certificates/", include("certificates.urls")),    # Module 9
    path("resume/", include("resumeai.urls")),               # Module 10/12/18
    path("recommendations/", include("recommendations.urls")), # Module 11
    path("interviews/", include("interviews.urls")),        # Module 13
    path("chat/", include("chat.urls")),                     # Module 14
    path("assessments/", include("assessments.urls")),      # Module 15
    path("notifications/", include("notifications.urls")),  # Module 16
    path("verification/", include("verification.urls")),    # Module 17
    path("analytics/", include("analytics.urls")),          # Module 19
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
