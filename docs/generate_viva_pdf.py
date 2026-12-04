"""Create a standalone SmartQ project-viva PDF without external packages."""
from pathlib import Path
import textwrap


OUT = Path(__file__).with_name("SmartQ_Project_Viva.pdf")


def safe(text):
    return text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def wrap(text, width=90):
    if not text:
        return [""]
    return textwrap.wrap(text, width=width, break_long_words=False, break_on_hyphens=False) or [""]


PAGES = [
    [
        ("title", "SmartQ - Project Viva Guide"),
        ("sub", "Clinic Queue Management and Live Waiting-Time Prediction System"),
        ("gap", ""),
        ("h", "Project purpose"),
        ("p", "SmartQ is a Flask-based web application that helps a clinic manage online and walk-in patients in one live, priority-aware queue. It reduces overcrowding by showing patients their token status, people ahead, estimated waiting time, and expected arrival time."),
        ("h", "One-minute introduction"),
        ("p", "Our project solves the uncertainty and crowding caused by manual clinic queues. A patient can book a token, select a doctor, add symptoms, and monitor the queue online. Staff can call the next patient, start or complete a consultation, record a no-show, and add doctor delays. The system recalculates estimates from the current queue, recent consultation durations, and active delays. Administrators receive operational analytics."),
        ("h", "Core technologies"),
        ("p", "Python, Flask, SQLite, HTML/CSS/JavaScript, pytest, and an optional scikit-learn regression model. Symptom-to-department suggestions use a safe keyword fallback and can optionally use the Groq API when configured."),
        ("note", "Tip: Explain the problem first, then demonstrate one patient journey end to end."),
    ],
    [
        ("h", "Problem statement"),
        ("p", "Traditional clinic queues often give patients no reliable visibility into their turn. Patients arrive too early, waiting areas become crowded, staff manage changing priorities manually, and unexpected doctor delays make announced times inaccurate."),
        ("h", "Objectives"),
        ("b", "1. Combine online and walk-in registrations in one doctor-specific queue."),
        ("b", "2. Apply clinical priority fairly: emergency, senior citizen, follow-up, then normal."),
        ("b", "3. Provide a live patient status page and ETA."),
        ("b", "4. Give staff controlled actions for the full consultation workflow."),
        ("b", "5. Keep ETA transparent and adapt it to actual consultation duration and delays."),
        ("b", "6. Give administrators queue, load, and no-show metrics."),
        ("h", "Actors and main flow"),
        ("p", "Patient: books a token and checks status. Receptionist: manages the selected doctor's queue. Administrator: has staff functions plus analytics. The patient enters the waiting queue; staff calls the token; consultation starts; completion records the duration; the system uses this history for later estimates."),
        ("h", "Business rules"),
        ("b", "Priority patients are inserted ahead of lower-priority waiting or called tokens, while their relative order is retained."),
        ("b", "Only one token can be in consultation for a doctor at a time."),
        ("b", "A first no-show moves a called patient to the queue end; a second no-show expires the token."),
        ("b", "A doctor delay or break is added to every pending ETA until it is cleared."),
    ],
    [
        ("h", "System architecture"),
        ("p", "The browser communicates with a Flask application. Flask route modules handle patient, staff, authentication, and administrator requests. A service layer contains queue rules, ETA prediction, triage, notifications, and analytics. SQLite stores operational data. The optional ML artifact refines, but never blindly replaces, a transparent live estimate."),
        ("h", "Architecture walkthrough"),
        ("b", "Patient portal -> Patient routes -> Queue/Triage/Prediction services -> SQLite."),
        ("b", "Staff desk -> Staff routes -> Queue service -> SQLite -> refreshed patient ETA."),
        ("b", "Admin dashboard -> Admin routes -> Analytics service -> SQLite."),
        ("b", "Prediction service -> optional model.pkl; Triage service -> optional Groq API."),
        ("h", "Why use a service layer?"),
        ("p", "It separates business logic from web pages. For example, the no-show policy and queue ordering are implemented once in queue_service.py, so routes stay small, testing is simpler, and a future mobile client can reuse the same rules."),
        ("h", "Why SQLite?"),
        ("p", "SQLite is lightweight, file-based, easy to deploy, and appropriate for a classroom prototype or a small single-clinic installation. A larger multi-user deployment could migrate the same schema to PostgreSQL and add stronger concurrency controls."),
    ],
    [
        ("h", "Database design"),
        ("p", "The schema is normalized around patients, doctors, and tokens. Foreign keys link a patient and doctor to each token, and a consultation log records the actual duration after completion."),
        ("h", "Entities"),
        ("b", "Departments: department master data."),
        ("b", "Doctors: belongs to a department; stores configured average consultation minutes and availability."),
        ("b", "Patients: name, phone, age, and creation time."),
        ("b", "Tokens: queue transaction; stores source, priority, status, queue order, no-show count, symptoms, and timestamps."),
        ("b", "Doctor events: active delay or break records that affect pending ETAs."),
        ("b", "Consult logs: completed token, doctor, duration, and completion time."),
        ("h", "Important relationships"),
        ("p", "One department has many doctors. One patient can receive many tokens over time. One doctor serves many tokens and creates many doctor events and consultation logs. A token has at most one consultation log because it represents one visit."),
        ("h", "Why store consultation logs separately?"),
        ("p", "Queue state changes quickly, while completed duration is historical data. Separating it preserves an audit trail and lets the prediction service calculate a recent rolling average without mixing it with active queue records."),
    ],
    [
        ("h", "ETA prediction and ML"),
        ("p", "The primary live formula is: wait minutes = people ahead x recent doctor average consultation minutes + active delay minutes. The arrival time is the current time plus this estimate."),
        ("h", "How the estimate becomes adaptive"),
        ("b", "The system averages up to the latest 20 completed consultations for that doctor."),
        ("b", "If no recent history exists, it falls back to the doctor's configured average."),
        ("b", "Active doctor delay/break minutes are added immediately."),
        ("b", "When model.pkl is available, a regression prediction is accepted only when it is close to the transparent live baseline."),
        ("h", "Why the guarded ML refinement?"),
        ("p", "The supplied model is trained and evaluated on a synthetic dataset, so it should not override current clinic evidence if it makes an unrealistic prediction. The guard keeps the system reliable and explainable: the observed queue remains the source of truth."),
        ("h", "Triage feature"),
        ("p", "Symptoms can suggest a department. With no API key, a deterministic keyword map handles common terms and defaults to General Medicine. With a configured Groq key, the app requests one value from an allowed department list and still falls back safely on error."),
        ("note", "Do not describe this as medical diagnosis. It is only a routing suggestion and staff/clinical judgement remains necessary."),
    ],
    [
        ("h", "Testing, security, and limitations"),
        ("h", "Testing evidence"),
        ("p", "The pytest suite uses a temporary SQLite database, so it does not modify the production-like local database. The documented latest verification is 2 passed. Tests cover clinical priority ordering, the two-strike no-show policy, and ETA adjustment after a doctor delay or break. The optional regression model's documented MAE is 12.13 minutes on synthetic data."),
        ("h", "Security and validation"),
        ("b", "Patient booking validates required name/phone fields, valid age range, active doctor, token source, and priority."),
        ("b", "Staff and admin actions are protected by session-based role checks."),
        ("b", "SQL statements use parameter placeholders instead of string concatenation."),
        ("b", "Secrets and staff credentials are read from environment variables; .env.example contains placeholders only."),
        ("h", "Current limitations"),
        ("b", "SQLite is best for a small clinic, not high-concurrency multi-site deployment."),
        ("b", "Token status URLs are simple; production should use authenticated patient access or signed links."),
        ("b", "Synthetic ML evaluation is not a substitute for validation using real, approved clinic data."),
        ("b", "There are no SMS/push reminders, appointment slots, payments, or multilingual accessibility features yet."),
        ("h", "Future enhancements"),
        ("p", "Move to PostgreSQL, add real notifications, role/audit logging, patient authentication, appointment scheduling, operational dashboards, and ethically governed retraining on real anonymized data."),
    ],
    [
        ("h", "Likely viva questions with model answers"),
        ("q", "Q1. Why is SmartQ needed?"),
        ("a", "It makes waiting visible and adaptive, reducing crowding and helping staff manage priorities consistently."),
        ("q", "Q2. How is fairness preserved with priority?"),
        ("a", "Priority determines groups, but patients retain first-come order within the same priority group."),
        ("q", "Q3. How do you calculate ETA?"),
        ("a", "We multiply people ahead by that doctor's recent average consultation time, then add active delays. The ML model is only a guarded refinement."),
        ("q", "Q4. What happens when a patient does not appear?"),
        ("a", "After the first missed call, the token goes to the back. After the second, it expires."),
        ("q", "Q5. Why not let the ML model fully decide the waiting time?"),
        ("a", "Live queue and delay data are more trustworthy. The model was trained on synthetic data, so we keep a transparent baseline and reject large disagreement."),
        ("q", "Q6. How do you prevent SQL injection?"),
        ("a", "Database operations use parameterized SQL queries."),
        ("q", "Q7. What would you change for a hospital-scale release?"),
        ("a", "Use PostgreSQL, transactions/locking, stronger authentication, audit logs, notifications, monitoring, and privacy-reviewed real data."),
        ("q", "Q8. What is your key contribution?"),
        ("a", "A practical end-to-end workflow: booking, live queue visibility, staff control, explainable ETA, exception handling, and analytics in one system."),
        ("h", "Closing statement"),
        ("p", "SmartQ is designed as a usable clinic operations prototype. Its main strength is combining transparent queue rules with live operational data, while keeping ML optional, bounded, and explainable."),
    ],
]


def page_stream(items, number):
    lines = ["BT", "/F1 9 Tf", "50 792 Td", "(SmartQ Project Viva Guide) Tj", "ET"]
    y = 752
    for kind, text in items:
        if kind == "gap":
            y -= 12
            continue
        size = {"title": 24, "sub": 13, "h": 15, "note": 9, "q": 10}.get(kind, 10)
        leading = {"title": 30, "sub": 18, "h": 22, "note": 13, "q": 14}.get(kind, 14)
        width = {"title": 46, "sub": 75, "h": 80, "note": 90, "q": 88}.get(kind, 92)
        prefix = "- " if kind == "b" else ""
        if kind == "a":
            prefix = "   "
        if kind == "note":
            prefix = "Note: "
        for index, part in enumerate(wrap(prefix + text, width)):
            font = "/F2" if kind in {"title", "h", "q"} else "/F1"
            indent = 50 if index == 0 else 60
            lines += ["BT", f"{font} {size} Tf", f"{indent} {y} Td", f"({safe(part)}) Tj", "ET"]
            y -= leading
        y -= 5 if kind in {"h", "sub", "a"} else 2
    lines += ["BT", "/F1 8 Tf", "500 28 Td", f"(Page {number}) Tj", "ET"]
    return "\n".join(lines).encode("latin-1", "replace")


def create_pdf():
    objects = [b"<< /Type /Catalog /Pages 2 0 R >>", b""]
    page_ids = []
    for index, items in enumerate(PAGES, start=1):
        page_id = len(objects) + 1
        content_id = page_id + 1
        page_ids.append(page_id)
        stream = page_stream(items, index)
        objects.append(f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 {len(PAGES)*2+3} 0 R /F2 {len(PAGES)*2+4} 0 R >> >> /Contents {content_id} 0 R >>".encode())
        objects.append(b"<< /Length " + str(len(stream)).encode() + b" >>\nstream\n" + stream + b"\nendstream")
    objects[1] = ("<< /Type /Pages /Kids [" + " ".join(f"{x} 0 R" for x in page_ids) + f"] /Count {len(page_ids)} >>").encode()
    objects.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")
    objects.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>")
    data = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = [0]
    for number, obj in enumerate(objects, start=1):
        offsets.append(len(data))
        data += f"{number} 0 obj\n".encode() + obj + b"\nendobj\n"
    xref = len(data)
    data += f"xref\n0 {len(objects)+1}\n0000000000 65535 f \n".encode()
    for offset in offsets[1:]:
        data += f"{offset:010d} 00000 n \n".encode()
    data += f"trailer\n<< /Size {len(objects)+1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
    OUT.write_bytes(data)
    print(OUT)


if __name__ == "__main__":
    create_pdf()
