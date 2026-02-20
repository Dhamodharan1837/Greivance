from django.urls import path
from grievances.views import (
    GrievanceSubmitView, GrievanceListView, GrievanceDetailView,
    AnonymousTrackView, StatusUpdateView, AssignedGrievancesView, FeedbackView,
    EvidenceUploadView
)
from grievances.dashboard_views import (
    StudentDashboardView, OfficerDashboardView, DeptHeadDashboardView
)

urlpatterns = [
    path('', GrievanceListView.as_view(), name='grievance-list'),
    path('submit/', GrievanceSubmitView.as_view(), name='grievance-submit'),
    path('assigned/', AssignedGrievancesView.as_view(), name='grievance-assigned'),
    path('track/<uuid:token>/', AnonymousTrackView.as_view(), name='grievance-track'),
    path('<uuid:grievance_id>/', GrievanceDetailView.as_view(), name='grievance-detail'),
    path('<uuid:grievance_id>/status/', StatusUpdateView.as_view(), name='grievance-status'),
    path('<uuid:grievance_id>/feedback/', FeedbackView.as_view(), name='grievance-feedback'),
    path('<uuid:grievance_id>/evidence/', EvidenceUploadView.as_view(), name='evidence-upload'),
    # Dashboards
    path('dashboard/student/', StudentDashboardView.as_view(), name='dashboard-student'),
    path('dashboard/officer/', OfficerDashboardView.as_view(), name='dashboard-officer'),
    path('dashboard/dept-head/', DeptHeadDashboardView.as_view(), name='dashboard-dept-head'),
]
