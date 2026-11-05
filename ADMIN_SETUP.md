# Cyber Master: submission setup

Run the project through Flask with MySQL running:

```powershell
python -m pip install -r Backend/requirements.txt
python Backend/app.py
```

Open http://127.0.0.1:5000/login.html. Sign in with your existing administrator account to open `/admin/admin.html`. Normal accounts open the learning dashboard. Public registration cannot grant administrator access. If needed, promote an existing registered account on the server:

```powershell
python Backend/manage_admin.py your-email@example.com
```

## Admin controls

The separate admin page manages lessons, simulations, challenges, quizzes and practice activities. You can add, edit, preview, order, publish, archive and remove items; change descriptions, scenario text, objectives, instructions, difficulty, points and questions; manage other accounts' roles/access; edit the platform name and announcement; view completion reports and change history. Removing content hides it while retaining historical records. You cannot disable or demote your own account.

All active admin storage now uses the existing MySQL tables in `cyber_master`: content tables, `content_overrides`, `platform_settings`, `user_access`, `audit_events`, attempt tables and `progress`. No new tables are required. The ten existing lessons are preserved. The previously empty categories were initialized with two scenarios, six challenges, one quiz and four practice activities. Initial content is in `Backend/content_seed.json`. The old local SQLite file is no longer used. MySQL backups must be exported separately from the project files.

The simulation catalog now includes six editable scenarios: Suspicious Network Activity, Phishing Investigation, Malware Detection, Password Attack, Security Incident Response, and System Security. To add missing default simulations to an existing database, run `python Backend/sync_simulations.py`. This preserves existing entries, edits, and archived or deleted records, and can be run again without duplicating scenarios with the same title.

The five user learning overview pages show published database content. The original standalone HTML pages and custom terminal interactions remain code-based; the editor manages text and multiple-choice activities, not arbitrary application code, scanning tools or page layouts.

## User read-aloud voice

The user lesson overview, all ten standalone lesson pages, and quiz page include Read aloud, Pause/Resume, Stop and reading speed. Voice-language choices are English, Kannada, Hindi, Tamil and Telugu. An offline eSpeak voice is bundled for each of the five languages, including Kannada and Telugu; no Windows voice installation or API key is required. Available device voices are also listed. Offline voices sound synthetic. The bundled engine and data are in `frontend/vendor/espeak` with license and source references. This feature reads existing visible text; it does not translate or use a microphone. Hidden answers and form controls are excluded. Playback stops when the activity changes or the user leaves the page.

## Verification and deployment

### Password recovery

The login page's Forgot password link opens `/forgot-password.html`. Learners enter their username or registered email and receive a reset link. Clicking the link opens a separate popup to enter and confirm a new password, without an OTP. Links expire after 30 minutes and work once. A successful reset invalidates all reset links for that account. Requests are rate limited and unknown accounts receive the same response as known accounts. Only a unique account match receives mail. Passwords and reset tokens are stored as hashes.

Copy the settings from `Backend/password-recovery.env.example` into `Backend/.env`, enter your email provider's SMTP details, and restart Flask. Use the provider's SMTP or app password. `CYBER_PUBLIC_URL` must be the trusted site address; use HTTPS for a public deployment. Port 587 uses STARTTLS; for implicit TLS use port 465 and `CYBER_SMTP_SSL=1`. Email delivery requires a working SMTP account. Recovery shows a configuration message until a sender is configured. SMTP delivery errors are recorded on the server without exposing account existence in the browser.

Recovery automatically creates two MySQL tables, `password_reset_tokens` and `password_reset_limits`, on first use; the database user needs CREATE TABLE permission. Existing learner and admin content tables are preserved. The recovery tests use mocked database and email delivery; they do not send email.

MySQL integration checks cover all five content sections, publication, answer checking, duplicate completion prevention, access controls, settings, account restrictions and change history. Test writes are rolled back:

```powershell
$env:CYBER_TEST_MYSQL="1"
python -m unittest discover -s Backend/tests -v
```

Set a long random private `CYBER_SESSION_SECRET` in `Backend/.env` to preserve sessions across restarts. For HTTPS deployment set `CYBER_COOKIE_SECURE=1`. Never publish `.env`, local runtimes, caches or local data. These are ignored for new Git additions. Already tracked files are unaffected by ignore rules.
