"""
Notes application models.
Defines Note, Category, and Tag data structures.
"""

from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class Category(models.Model):
    """
    Organizes notes into named categories per user.
    Each user has their own independent set of categories.
    """
    name = models.CharField(max_length=100)
    color = models.CharField(max_length=7, default='#7C3AED')  # Hex color for UI badge
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='categories')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = 'Categories'
        ordering = ['name']
        unique_together = ['name', 'user']  # Unique per user

    def __str__(self):
        return f"{self.name} ({self.user.username})"

    def note_count(self):
        """Returns number of notes in this category."""
        return self.notes.count()


class Tag(models.Model):
    """
    Flexible labels that can be attached to multiple notes.
    Tags are user-scoped for privacy.
    """
    name = models.CharField(max_length=50)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='tags')

    class Meta:
        ordering = ['name']
        unique_together = ['name', 'user']

    def __str__(self):
        return self.name


class Note(models.Model):
    """
    Core model representing a single note.
    Supports rich text content, pinning, categorization, tagging,
    and optional reminders.
    """
    # Ownership
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notes')

    # Content
    title = models.CharField(max_length=255)
    content = models.TextField(blank=True, default='')  # HTML content from rich editor

    # Organization
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='notes'
    )
    tags = models.ManyToManyField(Tag, blank=True, related_name='notes')

    # Status flags
    is_pinned = models.BooleanField(default=False)
    is_archived = models.BooleanField(default=False)

    # Optional reminder
    reminder = models.DateTimeField(null=True, blank=True)

    # Timestamps (auto-managed)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-is_pinned', '-updated_at']  # Pinned first, then most recent

    def __str__(self):
        return f"{self.title} — {self.user.username}"

    def short_content(self, length=150):
        """Returns plain-text excerpt for note cards (strips HTML tags)."""
        import re
        clean = re.sub(r'<[^>]+>', '', self.content)  # Strip HTML tags
        return clean[:length] + ('...' if len(clean) > length else '')

    def has_reminder(self):
        """True if a reminder is set and it's in the future."""
        return self.reminder is not None

    def reminder_overdue(self):
        """True if reminder time has passed."""
        return self.reminder and self.reminder < timezone.now()

    def tag_list(self):
        """Returns comma-separated tag names."""
        return ', '.join(tag.name for tag in self.tags.all())
