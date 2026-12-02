# Campusflow — working school management foundation

React + TypeScript interface, Django backend and a persistent SQLite database. The interface follows the supplied soft blue dashboard references. This is executable application code with connected workflows and role checks. It is a development build for local review, not a production deployment.

## Run on Windows

1. Extract this entire ZIP into a folder you own (not inside the ZIP viewer).
2. Install Python **3.11 or newer** with pip. Internet is needed on the first start to install Django.
3. Double-click **start_windows.bat**. In PowerShell, run **`.\start_windows.bat`** from the extracted folder.
4. Your browser opens **http://127.0.0.1:8000**. Keep the terminal open. Ctrl+C stops the server.

The launcher creates `.venv`, installs requirements, applies database migrations and loads fictional review schools once. Repeated starts preserve your data. A compiled frontend is included: **Node.js is not required just to run the application**.

On macOS/Linux: `python3 run.py` (Python venv support must be installed).

## Sign in

School code: **northstar** or **riverside**. Select a role, then choose **Fill review credentials**.

| Role | Northstar username | Password |
| --- | --- | --- |
| Admin | northstar.admin | Campus12345! |
| Teacher | northstar.teacher | Campus12345! |
| Student | northstar.student | Campus12345! |
| Parent | northstar.parent | Campus12345! |
| Driver | northstar.driver | Campus12345! |

Riverside usernames use `riverside.` instead. All seeded names and records are fictional. Click your account at the bottom of the sidebar to sign out/change role. New institutions can register their own initial admin from the entry screen. These development account credentials must never be reused for a live school.

## Working features

- Institution selection, role selection, individual username/password sign-in, registration and logout.
- Distinct admin, teacher, student, parent and driver menus; server-side school/role filtering.
- School settings, class/section creation and editing, student admission/profile editing.
- Timetable periods with overlap checks and class/day filters.
- Period attendance with class roster, bulk present, individual status, server submission and family history.
- Study notes, URLs and authenticated file downloads; file uploads up to 20 MB.
- Assignments, text/file submission, late label, teacher scoring/feedback and parent visibility.
- Single-choice quiz builder with multiple questions, timed server attempts, answer saving, refresh/resume and score.
- Exam creation, mark entry, submission, admin approval/return, publication and printable results.
- Fee charges, manual collections, outstanding/credit balance, unique references and printable receipts.
- Bus registration/assignments, start/end trip, actual browser geolocation upload, freshness status, map link.
- Bed allocation/release, leave request/approve/reject/check-out/return and complaint resolution.
- School/class notices, role-scoped CSV exports and audit activity.
- Responsive desktop and phone layouts; forms, modals, loading/error states and feedback.

## Review a connected journey

1. Admin: open Students, add a student to an existing class, then view the saved profile.
2. Teacher: Attendance → choose date and assigned period → mark roster → submit.
3. Parent: see the linked child's period history. Parents see only their linked student.
4. Teacher: Learning studio → create assignment. Student submits; teacher reviews/publishes feedback; parent views it.
5. Teacher: create exam, save all class marks, submit. Admin approves and publishes. Family can then view/print.
6. Admin: Fee accounts → record an actually received collection; balance and receipt update.
7. Driver: start assigned trip, share phone GPS, then end. Parent sees status and actual fix age.
8. Admin: allocate bed, approve leave, record checkout and return.

## Development

Frontend source: `frontend/src/main.tsx` and `style.css`. Backend: `server/core/models.py`, `views.py`, migrations and tests.

```sh
cd frontend
npm ci
npm run build
npx tsc -p tsconfig.json
```

Refresh the browser after rebuilding. The build outputs to `server/static/` and is served by Django locally. There is no separate frontend dev server to configure.

```sh
# From server/, using your .venv Python
python manage.py check
python manage.py test core
python manage.py runserver 127.0.0.1:8000
```

To create additional individual review accounts:

```sh
python manage.py create_account --school northstar --username northstar.teacher2 --name "Teacher Two" --role teacher --classroom 1
python manage.py create_account --school northstar --username northstar.parent2 --name "Parent Two" --role parent --student 2
```

Use actual IDs from CSV exports. The command prompts for a password. For student/parent, `--student` is required; for teacher, `--classroom` is required. Driver assignment currently matches the display name exactly. User provisioning UI and granular permission administration are the next phase.

## Data, deployment and limits

Data is stored at `server/campus.sqlite3`; uploads at `server/private_uploads/`. Stop the server before backing up both together. Do not delete the database to update code; apply migrations. The seed command skips existing seeded schools.

`runserver` and the default configuration are local development only. Hosting requires PostgreSQL, a production WSGI/ASGI server, reverse proxy/HTTPS, secret/environment management, backups, upload scanning, operational monitoring and a security review. Read **docs/IMPLEMENTATION_STATUS.md** for the exact implemented and deferred scope.

Phone GPS needs HTTPS or localhost and permission. A phone opening another computer's plain HTTP address usually cannot share GPS. Keeping the browser visible/screen awake is required; locked-screen tracking is not guaranteed. Real-device tracking acceptance is still pending.

Online payment is intentionally not simulated as successful: the payment information screen says merchant integration is not connected. Only an admin-recorded collection changes the balance. Email/SMS, cloud files, gateway reconciliation and production maps are not connected.

## Verification

Ten backend integration tests cover tenant/role boundaries, admissions, attendance, assignments/grading, quiz expiry/key privacy, marks approval, exact fee amounts/references, hostel transitions, trip permissions and protected files. TypeScript checking and frontend production build pass. Browser journeys covered all admin modules plus notice creation, attendance, student submission/quiz, teacher grading, parent feedback, and driver start/end. See docs/VERIFICATION.md.
