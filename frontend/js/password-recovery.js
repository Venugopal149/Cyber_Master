(() => {
  'use strict';
  const token = new URLSearchParams(location.search).get('token');
  // Keep the credential out of browser history and subsequent requests.
  if (token) history.replaceState(null, '', location.pathname);
  const form = document.getElementById('recovery-form');
  const email = document.getElementById('recovery-email');
  const password = document.getElementById('new-password');
  const confirmation = document.getElementById('confirm-password');
  const submit = document.getElementById('recovery-submit');
  const status = document.getElementById('recovery-status');
  const newLink = document.getElementById('new-link');
  if (token) {
    document.title = 'Reset password · Cyber Master';
    document.getElementById('heading').textContent = 'Choose a new password';
    document.getElementById('intro').textContent = 'Enter and confirm your new password. Your reset link works once and expires after 30 minutes.';
    document.getElementById('email-fields').hidden = true;
    document.getElementById('password-fields').hidden = false;
    email.required = false;
    password.required = confirmation.required = true;
    submit.textContent = 'Reset password';
    newLink.hidden = false;
    password.focus();
  } else email.focus();
  document.getElementById('show-password').addEventListener('change', event => {
    password.type = confirmation.type = event.target.checked ? 'text' : 'password';
  });
  form.addEventListener('submit', async event => {
    event.preventDefault();
    status.textContent = '';
    status.className = '';
    if (token && password.value !== confirmation.value) {
      status.className = 'error';
      status.textContent = 'The passwords do not match. Please enter them again.';
      confirmation.focus();
      return;
    }
    submit.disabled = true;
    submit.textContent = token ? 'Updating password…' : 'Sending link…';
    try {
      const response = await fetch('/api/auth/' + (token ? 'reset-password' : 'forgot-password'), {
        method: 'POST', headers: {'Content-Type': 'application/json'},
        body: JSON.stringify(token ? {token, password: password.value} : {email: email.value.trim()})
      });
      const data = await response.json();
      if (!response.ok) throw Error(data.error || 'Unable to complete your request. Please try again.');
      status.textContent = data.message;
      if (token) {
        form.hidden = true;
        newLink.hidden = true;
        password.value = confirmation.value = '';
      }
    } catch (error) {
      status.className = 'error';
      status.textContent = error instanceof TypeError ? 'Cannot connect to Cyber Master. Please try again.' : error.message;
    } finally {
      submit.disabled = false;
      submit.textContent = token ? 'Reset password' : 'Send reset link';
    }
  });
})();
