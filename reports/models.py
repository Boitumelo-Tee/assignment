from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class Issue(models.Model):
    # Issue types
    ISSUE_TYPES = [
        ('WATER', '💧 Water Leak'),
        ('ELECTRICITY', '⚡ Electricity Fault'),
        ('POTHOLES', '🕳️ Potholes'),
        ('WASTE', '🗑️ Waste Collection'),
    ]
    
    # Status choices
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('IN_PROGRESS', 'In Progress'),
        ('RESOLVED', 'Resolved'),
        ('REJECTED', 'Rejected'),
    ]
    
    # Priority levels
    PRIORITY_CHOICES = [
        ('LOW', 'Low'),
        ('MEDIUM', 'Medium'),
        ('HIGH', 'High'),
        ('URGENT', 'Urgent'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reports')
    issue_type = models.CharField(max_length=20, choices=ISSUE_TYPES)
    description = models.TextField()
    location = models.CharField(max_length=255)
    image = models.ImageField(upload_to='reports/', blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='MEDIUM')
    admin_notes = models.TextField(blank=True, null=True, help_text="Internal notes for admin")
    assigned_to = models.CharField(max_length=100, blank=True, null=True, help_text="Department or person assigned")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    resolved_at = models.DateTimeField(blank=True, null=True)
    
    def __str__(self):
        return f"#{self.id} - {self.user.username} - {self.get_issue_type_display()}"
    
    def get_progress_width(self):
        """Return width percentage for progress bar"""
        if self.status == 'PENDING':
            return '25%'
        elif self.status == 'IN_PROGRESS':
            return '75%'
        elif self.status == 'RESOLVED':
            return '100%'
        else:  # REJECTED
            return '0%'
    
    def save(self, *args, **kwargs):
        if self.status == 'RESOLVED' and not self.resolved_at:
            self.resolved_at = timezone.now()
        super().save(*args, **kwargs)
    
    class Meta:
        ordering = ['-created_at']