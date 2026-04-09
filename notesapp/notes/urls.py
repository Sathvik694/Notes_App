"""
URL patterns for the notes application.
All routes require authentication (enforced in views.py).
"""

from django.urls import path
from . import views

urlpatterns = [
    # Dashboard / Home
    path('', views.dashboard, name='dashboard'),

    # Note CRUD
    path('notes/new/', views.note_create, name='note_create'),
    path('notes/<int:pk>/', views.note_detail, name='note_detail'),
    path('notes/<int:pk>/edit/', views.note_edit, name='note_edit'),
    path('notes/<int:pk>/delete/', views.note_delete, name='note_delete'),

    # Note actions
    path('notes/<int:pk>/pin/', views.note_toggle_pin, name='note_toggle_pin'),
    path('notes/<int:pk>/archive/', views.note_toggle_archive, name='note_toggle_archive'),

    # Categories
    path('categories/', views.category_list, name='category_list'),
    path('categories/new/', views.category_create, name='category_create'),
    path('categories/<int:pk>/edit/', views.category_edit, name='category_edit'),
    path('categories/<int:pk>/delete/', views.category_delete, name='category_delete'),
]
