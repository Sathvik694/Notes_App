/**
 * NoteVault — Main JavaScript
 * Handles: sidebar toggle, dark mode, AJAX pin/archive, animations
 */

document.addEventListener('DOMContentLoaded', () => {

  // ── Sidebar ─────────────────────────────────────────────────────────
  const sidebar      = document.getElementById('sidebar');
  const sidebarToggle = document.getElementById('sidebarToggle');
  const mobileMenuBtn = document.getElementById('mobileMenuBtn');
  const sidebarOverlay = document.getElementById('sidebarOverlay');
  const mainContent  = document.getElementById('mainContent');

  // Desktop toggle (collapse/expand)
  if (sidebarToggle) {
    sidebarToggle.addEventListener('click', () => {
      sidebar.classList.toggle('collapsed');
      if (sidebar.classList.contains('collapsed')) {
        mainContent.style.marginLeft = '0';
      } else {
        mainContent.style.marginLeft = 'var(--sidebar-width)';
      }
    });
  }

  // Mobile toggle (slide in/out)
  if (mobileMenuBtn) {
    mobileMenuBtn.addEventListener('click', () => {
      sidebar.classList.toggle('open');
      sidebarOverlay.classList.toggle('active');
    });
  }

  if (sidebarOverlay) {
    sidebarOverlay.addEventListener('click', () => {
      sidebar.classList.remove('open');
      sidebarOverlay.classList.remove('active');
    });
  }

  // ── Dark / Light Mode Toggle ─────────────────────────────────────────
  const themeToggle = document.getElementById('themeToggle');
  const themeIcon   = document.getElementById('themeIcon');
  const html        = document.documentElement;

  // Load saved theme
  const savedTheme = localStorage.getItem('nv-theme') || 'dark';
  html.setAttribute('data-theme', savedTheme);
  updateThemeIcon(savedTheme);

  if (themeToggle) {
    themeToggle.addEventListener('click', () => {
      const current = html.getAttribute('data-theme');
      const next    = current === 'dark' ? 'light' : 'dark';
      html.setAttribute('data-theme', next);
      localStorage.setItem('nv-theme', next);
      updateThemeIcon(next);
    });
  }

  function updateThemeIcon(theme) {
    if (!themeIcon) return;
    themeIcon.className = theme === 'dark' ? 'fas fa-sun' : 'fas fa-moon';
  }

  // ── Auto-dismiss flash messages after 4s ────────────────────────────
  document.querySelectorAll('.alert').forEach(alert => {
    setTimeout(() => {
      alert.style.opacity = '0';
      alert.style.transform = 'translateY(-8px)';
      alert.style.transition = 'all 0.3s ease';
      setTimeout(() => alert.remove(), 300);
    }, 4000);
  });

  // ── AJAX Pin toggle ─────────────────────────────────────────────────
  // We use standard form POST (works without JS), but enhance with AJAX
  // for a smoother UX on the dashboard.
  document.querySelectorAll('[data-pin-form]').forEach(form => {
    form.addEventListener('submit', async (e) => {
      e.preventDefault();
      const btn = form.querySelector('button');
      const noteCard = form.closest('.note-card');

      try {
        const res = await fetch(form.action, {
          method: 'POST',
          headers: {
            'X-CSRFToken': getCookie('csrftoken'),
            'X-Requested-With': 'XMLHttpRequest',
          },
        });
        const data = await res.json();
        if (noteCard) {
          noteCard.classList.toggle('pinned', data.pinned);
        }
        btn.classList.toggle('active', data.pinned);
      } catch {
        form.submit(); // Fallback to regular submit
      }
    });
  });

  // ── Search input: clear button ──────────────────────────────────────
  const searchInput = document.querySelector('.search-input');
  if (searchInput && searchInput.value) {
    // Could add a clear × button dynamically here
  }

  // ── Card stagger animation ──────────────────────────────────────────
  document.querySelectorAll('.note-card').forEach((card, i) => {
    card.style.animationDelay = `${i * 0.04}s`;
  });

  document.querySelectorAll('.category-card').forEach((card, i) => {
    card.style.animationDelay = `${i * 0.06}s`;
    card.style.animation = 'cardIn 0.3s ease both';
  });

  // ── Tag input: display typed tags as pills (UX enhancement) ─────────
  const tagInput = document.getElementById('tag-input');
  if (tagInput) {
    tagInput.addEventListener('keydown', (e) => {
      // Prevent form submit on Enter in tag field
      if (e.key === 'Enter') e.preventDefault();
    });
  }

  // ── Keyboard shortcut: Ctrl+S to save note form ──────────────────────
  const noteForm = document.getElementById('noteForm');
  if (noteForm) {
    document.addEventListener('keydown', (e) => {
      if ((e.ctrlKey || e.metaKey) && e.key === 's') {
        e.preventDefault();
        // Sync Quill if available
        const quillEditor = document.querySelector('#quill-editor .ql-editor');
        const hiddenContent = document.getElementById('note-content');
        if (quillEditor && hiddenContent) {
          hiddenContent.value = quillEditor.innerHTML;
        }
        noteForm.submit();
      }
    });
  }

  // ── Utility: get cookie value by name ────────────────────────────────
  function getCookie(name) {
    const match = document.cookie.match(new RegExp('(^| )' + name + '=([^;]+)'));
    return match ? decodeURIComponent(match[2]) : null;
  }

});
