# Placement Portal Application

A role-based campus recruitment web application built with **Python**, **Flask**, **SQLite3**, **Jinja2**, and **Bootstrap** for the IIT Madras Modern Application Development I (MAD-1) project.

The platform streamlines campus hiring workflows across three distinct user roles—**Institute Admin**, **Recruiters (Companies)**, and **Students**—replacing manual tracking with structured approval pipelines, eligibility-based job applications, and real-time status management.

---

## Features

### Institute Admin
* **Recruiter Moderation Pipeline:** Reviews pending recruiter sign-ups in a staging table (`approve`) and migrates verified accounts into active `user` and `company` tables.
* **Drive Lifecycle Management:** Monitors all placement drives, automatically closes expired drives based on deadlines, and provides manual administrative override (`/complete_drive/<id>`).
* **Platform Oversight:** Tracks active companies, drives, and student application metrics from the Admin Dashboard.

### Companies (Recruiters)
* **Company Profile Management:** Maintains organization details and extended "About Us" information (`companyinfo`).
* **Placement Drive Creation:** Publishes new job drives with job descriptions, eligibility criteria, deadlines, and work modes.
* **Applicant Screening:** Reviews incoming applications and updates candidate stages (`Applied` → `Shortlisted` → `Selected` / `Rejected`) with recruiter remarks.

### Students
* **Profile Management:** Maintains personal and academic details (DOB, department, contact info).
* **One-Click Applications:** Browses active placement drives and applies directly.
* **Application History:** Tracks real-time application statuses and recruiter feedback across all applied drives.

---

## Tech Stack

* **Backend:** Python 3, Flask
* **Database:** SQLite3 (7-table normalized relational schema)
* **Templating & Frontend:** Jinja2, HTML5, CSS3, Bootstrap 4
* **Authentication:** Server-side Flask session management with Role-Based Access Control (RBAC)

---

## Database Schema

The relational database uses 7 core tables:
* `user` — Central authentication credentials and role assignments (`Admin`, `Company`, `Student`)
* `student` — Undergraduate student profiles linked 1:1 with `user`
* `company` — Approved recruiter profiles linked 1:1 with `user`
* `approve` — Staging table for pending company registrations awaiting Admin approval
* `companyinfo` — Extended company profile descriptions linked 1:1 with `company`
* `placement_drive` — Job listings created by approved companies
* `placement_applications` — Tracks student applications, timestamps, statuses, and recruiter remarks

---

## Project Structure

```text
placement-portal/
├── app.py                  # Main Flask application & route handlers
├── database.py             # SQLite3 connection & schema initialization (if separate)
├── templates/              # Jinja2 HTML templates (Admin, Company, Student views)
├── static/                 # Custom CSS, images, and static assets
├── requirements.txt        # Python dependencies
└── README.md
