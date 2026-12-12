# Test Report – Incubyte Event Booking System

## Backend Automated Tests
- Framework: Pytest
- Total Tests: 56
- Passed: 56
- Failed: 0
- Warnings: 1
- Result: PASS

## Frontend Quality Checks
- ESLint: Passed
- Production Build: Passed

## Manual Functional Testing

The following workflows were manually verified:

- User login and event browsing
- Ticket booking and booking confirmation
- Digital ticket and My Bookings page
- Booking cancellation and seat restoration
- Admin login and access restrictions
- Admin event creation and editing
- Admin adding seats
- Admin event deletion

## Test Environment
- Backend: Python, FastAPI, SQLite
- Frontend: React, Vite
- Automated testing: Pytest
- Browser testing: Local development environment

## Notes
Core backend tests and primary user/admin workflows passed. Not every possible frontend edge case or browser/network failure scenario was manually tested.
