// movaX front-end helpers — UI only, no backend/API logic here.
document.addEventListener('DOMContentLoaded', function () {

  /* Back button -> browser history */
  document.querySelectorAll('[data-go-back]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      if (window.history.length > 1) {
        window.history.back();
      } else {
        window.location.href = '/';
      }
    });
  });

  /* Autosize any textarea marked with data-autosize */
  function autosize(el) {
    el.style.height = 'auto';
    el.style.height = el.scrollHeight + 'px';
  }
  document.querySelectorAll('[data-autosize]').forEach(function (el) {
    autosize(el);
    el.addEventListener('input', function () { autosize(el); });
  });

  /* Character counter for compose textareas with data-maxlength */
  document.querySelectorAll('[data-maxlength]').forEach(function (el) {
    var max = parseInt(el.getAttribute('data-maxlength'), 10);
    var counterEl = document.querySelector(el.getAttribute('data-counter-target'));
    var submitBtn = document.querySelector(el.getAttribute('data-submit-target'));

    function update() {
      var remaining = max - el.value.length;
      if (counterEl) {
        counterEl.textContent = remaining;
        counterEl.classList.remove('warn', 'danger');
        if (remaining <= 20 && remaining > 0) counterEl.classList.add('warn');
        if (remaining <= 0) counterEl.classList.add('danger');
      }
      if (submitBtn) {
        submitBtn.disabled = el.value.trim().length === 0 || remaining < 0;
      }
    }
    el.addEventListener('input', update);
    update();
  });

  /* Live preview of selected images/videos before upload (compose/create post) */
  document.querySelectorAll('[data-media-input]').forEach(function (input) {
    var previewWrap = document.querySelector(input.getAttribute('data-preview-target'));
    if (!previewWrap) return;

    input.addEventListener('change', function () {
      previewWrap.innerHTML = '';
      var files = Array.from(input.files || []).slice(0, 6);
      files.forEach(function (file) {
        var url = URL.createObjectURL(file);
        var thumb = document.createElement('div');
        thumb.className = 'media-thumb';

        var el;
        if (file.type.startsWith('video')) {
          el = document.createElement('video');
          el.src = url;
          el.muted = true;
        } else {
          el = document.createElement('img');
          el.src = url;
        }
        thumb.appendChild(el);
        previewWrap.appendChild(thumb);
      });
    });
  });

  /* Generic dropdown menu (e.g. post "more" options menu) — UI only */
  document.querySelectorAll('[data-dropdown-toggle]').forEach(function (toggleBtn) {
    var menu = document.getElementById(toggleBtn.getAttribute('data-dropdown-toggle'));
    if (!menu) return;

    toggleBtn.addEventListener('click', function (e) {
      e.stopPropagation();
      var isOpen = menu.classList.contains('open');
      document.querySelectorAll('.dropdown-menu.open').forEach(function (openMenu) {
        openMenu.classList.remove('open');
      });
      if (!isOpen) menu.classList.add('open');
    });
  });

  document.addEventListener('click', function (e) {
    document.querySelectorAll('.dropdown-menu.open').forEach(function (openMenu) {
      if (!openMenu.contains(e.target) && e.target.getAttribute('data-dropdown-toggle') === null) {
        openMenu.classList.remove('open');
      }
    });
  });

});


