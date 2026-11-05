(() => {
  'use strict';
  const $ = id => document.getElementById(id);
  let token = new URLSearchParams(location.search).get('token');
  if (token) history.replaceState(null, '', location.pathname);
  const dialog = $('reset-dialog');
  const status = $('recovery-status');
  const feedback = $('reset-status');
  async function post(path, data) {
    const response = await fetch('/api/auth/' + path, {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(data)});
    const result = await response.json();
    if (!response.ok) throw Error(result.error || 'Please try again.');
    return result;
  }
  function openReset() {
    feedback.textContent = '';
    $('reset-form').hidden = false;
    $('reset-submit').textContent = 'Change password';
    dialog.showModal();
  }
  $('show-password').addEventListener('change', event => {
    $('new-password').type = $('confirm-password').type = event.target.checked ? 'text' : 'password';
  });
  $('close-reset').addEventListener('click', () => dialog.close());
  $('recovery-form').addEventListener('submit', async event => {
    event.preventDefault();
    const button = $('recovery-submit');
    button.disabled = true;
    status.className = '';
    status.textContent = 'Sending reset link…';
    try {
      const data = await post('forgot-password', {identifier:$('recovery-email').value.trim()});
      token = null;
      $('reset-form').reset();
      status.textContent = data.message;
    } catch (error) { status.className = 'error'; status.textContent = error.message; }
    finally { button.disabled = false; }
  });
  $('reset-form').addEventListener('submit', async event => {
    event.preventDefault();
    feedback.className = 'error';
    if ($('new-password').value !== $('confirm-password').value) {
      feedback.textContent = 'The passwords do not match.';
      return;
    }
    const button = $('reset-submit');
    button.disabled = true;
    feedback.textContent = 'Updating password…';
    try {
      const data = await post('reset-password', {token,password:$('new-password').value});
      feedback.className = '';
      feedback.textContent = data.message;
      status.className = '';
      status.textContent = data.message;
      $('reset-form').reset();
      $('reset-form').hidden = true;
      token = null;
    } catch (error) { feedback.textContent = error.message; }
    finally { button.disabled = false; }
  });
  if (token) openReset();
  else $('recovery-email').focus();
})();
