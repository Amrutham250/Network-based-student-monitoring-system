# College Management System

This is a simple web-based college management application built with static HTML pages and a minimal login flow. It supports separate views for administrators, teachers, and students.

## Overview

- `login.html`: Main login page with role selection for Admin, Teacher, and Student.
- `admin.html`: Admin dashboard with navigation buttons to student, teacher, course, diary, fee, and timetable sections.
- `teacher.html`: Teacher dashboard and related pages for attendance, marks, profile, students, study, and timetable.
- `student.html`: Student dashboard for study and timetable access.
- `register.html`: Registration page for new users.
- `forgotpassword.html`: Forgot password page.

## Features

- Login module with role-based redirection.
- Background image support for `login.html` and `admin.html`.
- Responsive and modern card-style login panel.
- Separate administration controls and navigation.

## File Structure

- `loginbg.jpeg` - background image used on the login page.
- `adminbg.jpg` - background image used on the admin dashboard.
- `app.py` - server or application entrypoint if using a Python backend.
- HTML pages for admin, student, teacher, and supporting workflows.

## Notes

- The app currently uses static page navigation and may require a backend or additional scripting for full authentication and data storage.
- Local browser storage is used for teacher profile data during login.

## How to Run

1. Open `login.html` in a browser.
2. Choose a role (Admin, Teacher, Student).
3. Enter credentials and proceed to the respective dashboard.

## License

This project is provided as-is for demonstration and testing purposes.
