document.querySelectorAll('form').forEach(form => form.addEventListener('submit', () => {form.setAttribute('data-submitted', 'true');}));
