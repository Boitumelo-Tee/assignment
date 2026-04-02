from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db.models import Count, Q
from .models import Issue
from .forms import IssueForm
from django.contrib.admin.views.decorators import staff_member_required

# Helper function to check if user is admin/staff
def is_admin(user):
    return user.is_staff or user.is_superuser

def home(request):
    """Home page - redirects logged-in users to their dashboard"""
    if request.user.is_authenticated:
        if request.user.is_staff or request.user.is_superuser:
            return redirect('admin_dashboard')
        else:
            return redirect('user_dashboard')
    return render(request, 'reports/home.html')
@login_required
def report_issue(request):
    if request.method == 'POST':
        form = IssueForm(request.POST, request.FILES)
        if form.is_valid():
            issue = form.save(commit=False)
            issue.user = request.user
            issue.save()
            messages.success(request, '✅ Your issue has been reported successfully! An admin will review it soon.')
            return redirect('track_issues')
    else:
        form = IssueForm()
    
    return render(request, 'reports/report_issue.html', {'form': form})

@login_required
def track_issues(request):
    issues = Issue.objects.filter(user=request.user)
    return render(request, 'reports/track_issues.html', {'issues': issues})

@login_required
def delete_issue(request, issue_id):
    issue = get_object_or_404(Issue, id=issue_id, user=request.user)
    if request.method == 'POST':
        issue.delete()
        messages.success(request, '🗑️ Issue deleted successfully!')
    return redirect('track_issues')

# ============= ADMIN DASHBOARD VIEWS =============

@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
    """Main admin dashboard showing all reports"""
    # Get all issues with user information
    all_issues = Issue.objects.select_related('user').all()
    
    # Statistics for dashboard
    stats = {
        'total': all_issues.count(),
        'pending': all_issues.filter(status='PENDING').count(),
        'in_progress': all_issues.filter(status='IN_PROGRESS').count(),
        'resolved': all_issues.filter(status='RESOLVED').count(),
        'rejected': all_issues.filter(status='REJECTED').count(),
        'high_priority': all_issues.filter(priority__in=['HIGH', 'URGENT']).count(),
    }
    
    # Issues by type
    issues_by_type = all_issues.values('issue_type').annotate(count=Count('id'))
    
    # Recent issues (last 7 days)
    from datetime import timedelta
    from django.utils import timezone
    week_ago = timezone.now() - timedelta(days=7)
    recent_issues = all_issues.filter(created_at__gte=week_ago)
    
    context = {
        'issues': all_issues,
        'stats': stats,
        'issues_by_type': issues_by_type,
        'recent_count': recent_issues.count(),
    }
    return render(request, 'reports/admin_dashboard.html', context)

@login_required
@user_passes_test(is_admin)
def admin_issue_detail(request, issue_id):
    """View and update a specific issue"""
    issue = get_object_or_404(Issue, id=issue_id)
    
    if request.method == 'POST':
        # Update issue status and admin notes
        new_status = request.POST.get('status')
        new_priority = request.POST.get('priority')
        admin_notes = request.POST.get('admin_notes')
        assigned_to = request.POST.get('assigned_to')
        
        if new_status:
            issue.status = new_status
        if new_priority:
            issue.priority = new_priority
        if admin_notes:
            issue.admin_notes = admin_notes
        if assigned_to:
            issue.assigned_to = assigned_to
        
        issue.save()
        
        # Create notification message for user (can be expanded)
        messages.success(request, f'✅ Issue #{issue.id} has been updated to status: {issue.get_status_display()}')
        
        return redirect('admin_issue_detail', issue_id=issue_id)
    
    # Get all issues for sidebar
    recent_issues = Issue.objects.select_related('user').all()[:10]
    
    context = {
        'issue': issue,
        'recent_issues': recent_issues,
        'status_choices': Issue.STATUS_CHOICES,
        'priority_choices': Issue.PRIORITY_CHOICES,
    }
    return render(request, 'reports/admin_issue_detail.html', context)

@login_required
@user_passes_test(is_admin)
def admin_bulk_update(request):
    """Bulk update multiple issues at once"""
    if request.method == 'POST':
        issue_ids = request.POST.getlist('issue_ids')
        action = request.POST.get('action')
        
        if issue_ids and action:
            issues = Issue.objects.filter(id__in=issue_ids)
            
            if action == 'delete':
                count = issues.delete()[0]
                messages.success(request, f'🗑️ Deleted {count} issues')
            elif action == 'mark_in_progress':
                count = issues.update(status='IN_PROGRESS')
                messages.success(request, f'✅ Marked {count} issues as In Progress')
            elif action == 'mark_resolved':
                count = issues.update(status='RESOLVED')
                messages.success(request, f'✅ Marked {count} issues as Resolved')
            elif action == 'mark_pending':
                count = issues.update(status='PENDING')
                messages.success(request, f'✅ Marked {count} issues as Pending')
    
    return redirect('admin_dashboard')

@login_required
@user_passes_test(is_admin)
def admin_reports_summary(request):
    """Generate summary reports for admins"""
    from django.db.models import Count, Q
    from datetime import datetime, timedelta
    
    # Get current month and previous month data
    today = datetime.now().date()
    first_day_month = today.replace(day=1)
    last_month = first_day_month - timedelta(days=1)
    first_day_last_month = last_month.replace(day=1)
    
    # Current month stats
    current_month_issues = Issue.objects.filter(
        created_at__year=today.year,
        created_at__month=today.month
    )
    
    # Last month stats
    last_month_issues = Issue.objects.filter(
        created_at__year=first_day_last_month.year,
        created_at__month=first_day_last_month.month
    )
    
    context = {
        'current_month_count': current_month_issues.count(),
        'current_month_resolved': current_month_issues.filter(status='RESOLVED').count(),
        'last_month_count': last_month_issues.count(),
        'last_month_resolved': last_month_issues.filter(status='RESOLVED').count(),
        'avg_response_time': '3.5 days',  # This could be calculated properly
    }
    return render(request, 'reports/admin_reports_summary.html', context)
@login_required
def user_dashboard(request):
    """Dashboard for regular users"""
    # Only allow non-staff users
    if request.user.is_staff:
        return redirect('admin_dashboard')
    
    issues = Issue.objects.filter(user=request.user)
    
    # Calculate statistics
    stats = {
        'total_reports': issues.count(),
        'pending_reports': issues.filter(status='PENDING').count(),
        'in_progress_reports': issues.filter(status='IN_PROGRESS').count(),
        'resolved_reports': issues.filter(status='RESOLVED').count(),
    }
    
    recent_reports = issues[:5]  # Last 5 reports
    
    context = {
        'total_reports': stats['total_reports'],
        'pending_reports': stats['pending_reports'],
        'in_progress_reports': stats['in_progress_reports'],
        'resolved_reports': stats['resolved_reports'],
        'recent_reports': recent_reports,
    }
    return render(request, 'reports/user_dashboard.html', context)