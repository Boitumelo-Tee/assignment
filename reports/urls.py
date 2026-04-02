from django.urls import path
from . import views

urlpatterns = [
    # Public URLs
    path('', views.home, name='home'),
    
    # User URLs (Residents)
    path('dashboard/', views.user_dashboard, name='user_dashboard'),
    path('report/', views.report_issue, name='report_issue'),
    path('track/', views.track_issues, name='track_issues'),
    path('delete/<int:issue_id>/', views.delete_issue, name='delete_issue'),
    
    # Admin URLs - Using 'staff' to avoid conflict with Django's built-in admin
    path('staff/dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('staff/issue/<int:issue_id>/', views.admin_issue_detail, name='admin_issue_detail'),
    path('staff/bulk-update/', views.admin_bulk_update, name='admin_bulk_update'),
    path('staff/reports-summary/', views.admin_reports_summary, name='admin_reports_summary'),
]