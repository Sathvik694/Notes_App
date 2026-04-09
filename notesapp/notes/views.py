"""
Views for the Notes application.
All note-related views require login (enforced via @login_required).
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.utils import timezone

from .models import Note, Category, Tag
from .forms import NoteForm, CategoryForm, SignupForm, LoginForm


# ─── Authentication Views ────────────────────────────────────────────────────

def signup_view(request):
    """Handle user registration."""
    if request.user.is_authenticated:
        return redirect('dashboard')

    form = SignupForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        # Auto-login after signup
        login(request, user)
        messages.success(request, f'Welcome, {user.username}! Your account is ready.')
        # Create default categories for new users
        _create_default_categories(user)
        return redirect('dashboard')

    return render(request, 'notes/auth/signup.html', {'form': form, 'title': 'Sign Up'})


def login_view(request):
    """Handle user login."""
    if request.user.is_authenticated:
        return redirect('dashboard')

    form = LoginForm(request, request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.get_user()
        login(request, user)
        messages.success(request, f'Welcome back, {user.username}!')
        next_url = request.GET.get('next', 'dashboard')
        return redirect(next_url)

    return render(request, 'notes/auth/login.html', {'form': form, 'title': 'Login'})


def logout_view(request):
    """Log user out and redirect to login."""
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('login')


def _create_default_categories(user):
    """Create starter categories for a new user."""
    defaults = [
        ('Personal', '#7C3AED'),
        ('Work', '#2563EB'),
        ('Ideas', '#059669'),
    ]
    for name, color in defaults:
        Category.objects.get_or_create(name=name, user=user, defaults={'color': color})


# ─── Dashboard ───────────────────────────────────────────────────────────────

@login_required
def dashboard(request):
    """
    Main dashboard showing:
    - Pinned notes at the top
    - Recent notes
    - Stats sidebar
    - Search bar
    """
    query = request.GET.get('q', '').strip()
    category_id = request.GET.get('category', '')
    tag_filter = request.GET.get('tag', '')
    show_archived = request.GET.get('archived', '') == '1'

    # Base queryset: current user's notes only
    notes_qs = Note.objects.filter(user=request.user)

    # Filter archived vs active
    if show_archived:
        notes_qs = notes_qs.filter(is_archived=True)
    else:
        notes_qs = notes_qs.filter(is_archived=False)

    # Search across title, content, and tags
    if query:
        notes_qs = notes_qs.filter(
            Q(title__icontains=query) |
            Q(content__icontains=query) |
            Q(tags__name__icontains=query)
        ).distinct()

    # Filter by category
    if category_id:
        notes_qs = notes_qs.filter(category_id=category_id)

    # Filter by tag
    if tag_filter:
        notes_qs = notes_qs.filter(tags__name=tag_filter)

    # Split pinned and regular notes
    pinned_notes = notes_qs.filter(is_pinned=True)
    regular_notes = notes_qs.filter(is_pinned=False)

    # Sidebar data
    categories = Category.objects.filter(user=request.user)
    all_tags = Tag.objects.filter(user=request.user)

    # Stats for dashboard header
    total_notes = Note.objects.filter(user=request.user, is_archived=False).count()
    pinned_count = Note.objects.filter(user=request.user, is_pinned=True, is_archived=False).count()
    today_count = Note.objects.filter(
        user=request.user,
        created_at__date=timezone.now().date()
    ).count()

    context = {
        'pinned_notes': pinned_notes,
        'regular_notes': regular_notes,
        'categories': categories,
        'all_tags': all_tags,
        'query': query,
        'selected_category': category_id,
        'selected_tag': tag_filter,
        'show_archived': show_archived,
        'total_notes': total_notes,
        'pinned_count': pinned_count,
        'today_count': today_count,
        'title': 'My Notes',
    }
    return render(request, 'notes/dashboard.html', context)


# ─── Note CRUD Views ─────────────────────────────────────────────────────────

@login_required
def note_create(request):
    """Create a new note."""
    form = NoteForm(user=request.user, data=request.POST or None)

    if request.method == 'POST' and form.is_valid():
        note = form.save(commit=False)
        note.user = request.user
        note.save()
        form.save_tags(request.user, note)
        messages.success(request, f'Note "{note.title}" created!')
        return redirect('dashboard')

    context = {
        'form': form,
        'title': 'New Note',
        'action': 'Create',
        'categories': Category.objects.filter(user=request.user),
    }
    return render(request, 'notes/note_form.html', context)


@login_required
def note_detail(request, pk):
    """View a single note in read-only mode."""
    note = get_object_or_404(Note, pk=pk, user=request.user)
    return render(request, 'notes/note_detail.html', {'note': note, 'title': note.title})


@login_required
def note_edit(request, pk):
    """Edit an existing note."""
    note = get_object_or_404(Note, pk=pk, user=request.user)
    form = NoteForm(user=request.user, data=request.POST or None, instance=note)

    if request.method == 'POST' and form.is_valid():
        note = form.save()
        form.save_tags(request.user, note)
        messages.success(request, f'Note "{note.title}" updated!')
        return redirect('dashboard')

    context = {
        'form': form,
        'note': note,
        'title': f'Edit: {note.title}',
        'action': 'Update',
        'categories': Category.objects.filter(user=request.user),
    }
    return render(request, 'notes/note_form.html', context)


@login_required
def note_delete(request, pk):
    """Delete a note (POST confirmation)."""
    note = get_object_or_404(Note, pk=pk, user=request.user)

    if request.method == 'POST':
        title = note.title
        note.delete()
        messages.success(request, f'Note "{title}" deleted.')
        return redirect('dashboard')

    return render(request, 'notes/note_confirm_delete.html', {'note': note})


# ─── Note Actions (AJAX-friendly) ───────────────────────────────────────────

@login_required
@require_POST
def note_toggle_pin(request, pk):
    """Toggle the pinned state of a note. Returns JSON for AJAX calls."""
    note = get_object_or_404(Note, pk=pk, user=request.user)
    note.is_pinned = not note.is_pinned
    note.save(update_fields=['is_pinned'])

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'pinned': note.is_pinned})

    messages.success(request, f'Note {"pinned" if note.is_pinned else "unpinned"}.')
    return redirect('dashboard')


@login_required
@require_POST
def note_toggle_archive(request, pk):
    """Toggle archived status of a note."""
    note = get_object_or_404(Note, pk=pk, user=request.user)
    note.is_archived = not note.is_archived
    note.save(update_fields=['is_archived'])

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'archived': note.is_archived})

    status = 'archived' if note.is_archived else 'restored'
    messages.success(request, f'Note {status}.')
    return redirect('dashboard')


# ─── Category Views ──────────────────────────────────────────────────────────

@login_required
def category_list(request):
    """Show all categories with note counts."""
    categories = Category.objects.filter(user=request.user)
    return render(request, 'notes/categories.html', {
        'categories': categories,
        'title': 'Categories',
    })


@login_required
def category_create(request):
    """Create a new category."""
    form = CategoryForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        category = form.save(commit=False)
        category.user = request.user
        category.save()
        messages.success(request, f'Category "{category.name}" created!')
        return redirect('category_list')

    return render(request, 'notes/category_form.html', {
        'form': form,
        'title': 'New Category',
        'action': 'Create',
    })


@login_required
def category_edit(request, pk):
    """Edit an existing category."""
    category = get_object_or_404(Category, pk=pk, user=request.user)
    form = CategoryForm(request.POST or None, instance=category)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, f'Category updated!')
        return redirect('category_list')

    return render(request, 'notes/category_form.html', {
        'form': form,
        'category': category,
        'title': f'Edit: {category.name}',
        'action': 'Update',
    })


@login_required
def category_delete(request, pk):
    """Delete a category (notes become uncategorized)."""
    category = get_object_or_404(Category, pk=pk, user=request.user)
    if request.method == 'POST':
        name = category.name
        category.delete()
        messages.success(request, f'Category "{name}" deleted.')
        return redirect('category_list')

    return render(request, 'notes/category_confirm_delete.html', {'category': category})
