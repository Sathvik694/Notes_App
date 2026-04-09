"""
Forms for the Notes application.
Covers note creation/editing, categories, and user authentication.
"""

from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.models import User
from .models import Note, Category, Tag


# ─── Authentication Forms ───────────────────────────────────────────────────

class SignupForm(UserCreationForm):
    """Extended signup form with email field."""
    email = forms.EmailField(required=True, help_text='Required. Enter a valid email address.')

    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Apply CSS classes to all fields for consistent dark-mode styling
        for field_name, field in self.fields.items():
            field.widget.attrs.update({'class': 'form-control dark-input'})
        self.fields['username'].widget.attrs['placeholder'] = 'Choose a username'
        self.fields['email'].widget.attrs['placeholder'] = 'your@email.com'
        self.fields['password1'].widget.attrs['placeholder'] = 'Create a password'
        self.fields['password2'].widget.attrs['placeholder'] = 'Confirm password'

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
        return user


class LoginForm(AuthenticationForm):
    """Styled login form."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({'class': 'form-control dark-input'})
        self.fields['username'].widget.attrs['placeholder'] = 'Username'
        self.fields['password'].widget.attrs['placeholder'] = 'Password'


# ─── Note Forms ─────────────────────────────────────────────────────────────

class NoteForm(forms.ModelForm):
    """
    Form for creating and editing notes.
    Content field accepts HTML (from rich text editor).
    Tags are entered as a comma-separated string and parsed server-side.
    """
    # Custom field: tags entered as free-text comma list
    tag_input = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control dark-input',
            'placeholder': 'e.g. work, ideas, personal',
            'id': 'tag-input',
        }),
        label='Tags (comma-separated)',
    )

    reminder = forms.DateTimeField(
        required=False,
        widget=forms.DateTimeInput(attrs={'class': 'form-control dark-input', 'type': 'datetime-local'}),
        label='Reminder',
        input_formats=['%Y-%m-%dT%H:%M'],
    )

    class Meta:
        model = Note
        fields = ['title', 'content', 'category', 'is_pinned', 'reminder']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control dark-input note-title-input',
                'placeholder': 'Note title...',
            }),
            'content': forms.Textarea(attrs={
                'class': 'form-control dark-input d-none',  # Hidden; replaced by rich editor
                'id': 'note-content',
                'rows': 12,
            }),
            'category': forms.Select(attrs={
                'class': 'form-select dark-input',
            }),
            'is_pinned': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
        }

    def __init__(self, user, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Limit category choices to the current user's categories only
        self.fields['category'].queryset = Category.objects.filter(user=user)
        self.fields['category'].empty_label = '— No category —'

        # Pre-populate tag_input from existing tags if editing
        if self.instance.pk:
            self.fields['tag_input'].initial = ', '.join(
                tag.name for tag in self.instance.tags.all()
            )

    def save_tags(self, user, note):
        """
        Parse the tag_input field and attach Tag objects to the note.
        Creates tags that don't exist yet for this user.
        """
        tag_names = [
            t.strip().lower()
            for t in self.cleaned_data.get('tag_input', '').split(',')
            if t.strip()
        ]
        note.tags.clear()
        for name in tag_names:
            if name:
                tag, _ = Tag.objects.get_or_create(name=name, user=user)
                note.tags.add(tag)


class CategoryForm(forms.ModelForm):
    """Form for creating / editing note categories."""

    # Predefined color palette for category badges
    COLOR_CHOICES = [
        ('#7C3AED', 'Purple'),
        ('#2563EB', 'Blue'),
        ('#059669', 'Green'),
        ('#DC2626', 'Red'),
        ('#D97706', 'Amber'),
        ('#DB2777', 'Pink'),
        ('#0891B2', 'Cyan'),
        ('#4F46E5', 'Indigo'),
    ]

    color = forms.ChoiceField(
        choices=COLOR_CHOICES,
        widget=forms.RadioSelect(attrs={'class': 'color-radio'}),
        initial='#7C3AED',
    )

    class Meta:
        model = Category
        fields = ['name', 'color']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control dark-input',
                'placeholder': 'Category name...',
            }),
        }
