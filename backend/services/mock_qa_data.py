"""
Mock QA data generator for demo mode.
Generates realistic test cases across multiple categories.
"""
import random

MOCK_TEST_CASES = {
    "ui": [
        {
            "title": "Login page renders correctly",
            "description": "Verify login page displays all required elements",
            "preconditions": "User is not authenticated",
            "test_steps": [
                {"step_number": 1, "action": "Navigate to /login", "expected": "Login page loads within 2s"},
                {"step_number": 2, "action": "Check for email input field", "expected": "Email field is visible with placeholder"},
                {"step_number": 3, "action": "Check for password field", "expected": "Password field is visible with mask"},
                {"step_number": 4, "action": "Check for submit button", "expected": "Login button is visible and enabled"},
            ],
            "expected_result": "All login page elements render correctly with proper styling",
            "severity": "high",
            "priority": "p0",
        },
        {
            "title": "Dashboard responsive layout",
            "description": "Verify dashboard adapts to different screen sizes",
            "preconditions": "User is logged in",
            "test_steps": [
                {"step_number": 1, "action": "Open dashboard on desktop (1920x1080)", "expected": "Full layout with sidebar visible"},
                {"step_number": 2, "action": "Resize to tablet (768px)", "expected": "Sidebar collapses to hamburger menu"},
                {"step_number": 3, "action": "Resize to mobile (375px)", "expected": "Single column layout, bottom nav"},
            ],
            "expected_result": "Dashboard is fully responsive across all breakpoints",
            "severity": "medium",
            "priority": "p1",
        },
        {
            "title": "Form validation error messages",
            "description": "Verify inline validation shows proper error messages",
            "preconditions": "User is on registration form",
            "test_steps": [
                {"step_number": 1, "action": "Submit form with empty fields", "expected": "Required field errors appear"},
                {"step_number": 2, "action": "Enter invalid email format", "expected": "Email format error shown"},
                {"step_number": 3, "action": "Enter password < 8 chars", "expected": "Password length error shown"},
                {"step_number": 4, "action": "Fix all errors and submit", "expected": "Form submits successfully"},
            ],
            "expected_result": "All validation errors display correctly and clear on fix",
            "severity": "high",
            "priority": "p0",
        },
        {
            "title": "Dark mode toggle",
            "description": "Verify dark mode switches theme correctly",
            "preconditions": "App is in light mode",
            "test_steps": [
                {"step_number": 1, "action": "Click dark mode toggle", "expected": "Theme switches to dark"},
                {"step_number": 2, "action": "Verify all text is readable", "expected": "Sufficient contrast ratios"},
                {"step_number": 3, "action": "Refresh the page", "expected": "Dark mode persists"},
            ],
            "expected_result": "Dark mode toggles smoothly and persists across sessions",
            "severity": "low",
            "priority": "p2",
        },
        {
            "title": "Navigation breadcrumb trail",
            "description": "Verify breadcrumbs show correct hierarchy",
            "preconditions": "User is on a nested page",
            "test_steps": [
                {"step_number": 1, "action": "Navigate to Settings > Profile", "expected": "Breadcrumb: Home > Settings > Profile"},
                {"step_number": 2, "action": "Click 'Settings' breadcrumb", "expected": "Navigates to Settings page"},
                {"step_number": 3, "action": "Click 'Home' breadcrumb", "expected": "Navigates to Dashboard"},
            ],
            "expected_result": "Breadcrumbs accurately reflect navigation hierarchy",
            "severity": "medium",
            "priority": "p1",
        },
    ],
    "api": [
        {
            "title": "GET /users returns paginated list",
            "description": "Verify user listing endpoint with pagination",
            "preconditions": "Auth token is valid, 50+ users in DB",
            "test_steps": [
                {"step_number": 1, "action": "GET /api/users?page=1&limit=10", "expected": "200 OK with 10 users"},
                {"step_number": 2, "action": "Check response includes total count", "expected": "total field shows actual count"},
                {"step_number": 3, "action": "GET /api/users?page=999", "expected": "200 OK with empty array"},
            ],
            "expected_result": "API returns paginated results with correct metadata",
            "severity": "high",
            "priority": "p0",
        },
        {
            "title": "POST /auth/login with valid credentials",
            "description": "Verify authentication flow returns JWT token",
            "preconditions": "Test user exists in database",
            "test_steps": [
                {"step_number": 1, "action": "POST /auth/login with valid creds", "expected": "200 OK with access_token"},
                {"step_number": 2, "action": "Decode JWT token", "expected": "Token contains user_id and exp"},
                {"step_number": 3, "action": "Use token for protected route", "expected": "200 OK - access granted"},
            ],
            "expected_result": "Login returns valid JWT, token works for protected routes",
            "severity": "critical",
            "priority": "p0",
        },
        {
            "title": "PUT /users/:id updates user profile",
            "description": "Verify profile update endpoint",
            "preconditions": "Authenticated as the target user",
            "test_steps": [
                {"step_number": 1, "action": "PUT /users/123 with new name", "expected": "200 OK with updated user"},
                {"step_number": 2, "action": "GET /users/123 to verify", "expected": "Name is updated"},
                {"step_number": 3, "action": "PUT /users/456 (other user)", "expected": "403 Forbidden"},
            ],
            "expected_result": "Profile updates succeed for own user, blocked for others",
            "severity": "high",
            "priority": "p0",
        },
        {
            "title": "Rate limiting on auth endpoints",
            "description": "Verify rate limiting prevents brute force",
            "preconditions": "Rate limit set to 5 req/min on auth",
            "test_steps": [
                {"step_number": 1, "action": "Send 5 login requests rapidly", "expected": "All return responses"},
                {"step_number": 2, "action": "Send 6th request", "expected": "429 Too Many Requests"},
                {"step_number": 3, "action": "Wait 60 seconds, try again", "expected": "200 OK - rate limit reset"},
            ],
            "expected_result": "Rate limiting enforced correctly on auth endpoints",
            "severity": "critical",
            "priority": "p0",
        },
        {
            "title": "DELETE /posts/:id with cascade",
            "description": "Verify post deletion cascades to comments",
            "preconditions": "Post exists with 3 comments",
            "test_steps": [
                {"step_number": 1, "action": "DELETE /posts/123", "expected": "204 No Content"},
                {"step_number": 2, "action": "GET /posts/123", "expected": "404 Not Found"},
                {"step_number": 3, "action": "GET /comments?post_id=123", "expected": "Empty array - comments deleted"},
            ],
            "expected_result": "Post deletion cascades to all related comments",
            "severity": "high",
            "priority": "p1",
        },
    ],
    "e2e": [
        {
            "title": "Complete user registration flow",
            "description": "Test full signup from landing to dashboard",
            "preconditions": "Fresh browser session, no cookies",
            "test_steps": [
                {"step_number": 1, "action": "Navigate to homepage", "expected": "Landing page loads"},
                {"step_number": 2, "action": "Click 'Sign Up' button", "expected": "Registration form appears"},
                {"step_number": 3, "action": "Fill all fields with valid data", "expected": "Fields accept input"},
                {"step_number": 4, "action": "Click 'Create Account'", "expected": "Welcome email sent, redirect to dashboard"},
                {"step_number": 5, "action": "Verify dashboard shows user name", "expected": "Personalized greeting visible"},
            ],
            "expected_result": "User can register and land on personalized dashboard",
            "severity": "critical",
            "priority": "p0",
        },
        {
            "title": "Shopping cart to checkout flow",
            "description": "Complete purchase from browsing to order confirmation",
            "preconditions": "User is logged in, products in catalog",
            "test_steps": [
                {"step_number": 1, "action": "Browse product catalog", "expected": "Products display with prices"},
                {"step_number": 2, "action": "Add 2 items to cart", "expected": "Cart badge shows 2"},
                {"step_number": 3, "action": "Go to cart page", "expected": "Both items listed with subtotal"},
                {"step_number": 4, "action": "Click 'Checkout'", "expected": "Payment form appears"},
                {"step_number": 5, "action": "Enter payment info and confirm", "expected": "Order confirmation page with ID"},
            ],
            "expected_result": "Full purchase flow completes without errors",
            "severity": "critical",
            "priority": "p0",
        },
        {
            "title": "Password reset flow",
            "description": "Complete forgot password to new login",
            "preconditions": "User has an existing account",
            "test_steps": [
                {"step_number": 1, "action": "Click 'Forgot Password' on login", "expected": "Reset form appears"},
                {"step_number": 2, "action": "Enter registered email", "expected": "Confirmation message shown"},
                {"step_number": 3, "action": "Click link in reset email", "expected": "New password form opens"},
                {"step_number": 4, "action": "Enter new password and confirm", "expected": "Success message, redirect to login"},
                {"step_number": 5, "action": "Login with new password", "expected": "Login successful"},
            ],
            "expected_result": "Password reset flow works end-to-end including email",
            "severity": "high",
            "priority": "p0",
        },
        {
            "title": "Multi-step form with save draft",
            "description": "Verify form saves progress and resumes",
            "preconditions": "User is on multi-step application form",
            "test_steps": [
                {"step_number": 1, "action": "Fill Step 1 and click Next", "expected": "Step 2 loads, Step 1 marked complete"},
                {"step_number": 2, "action": "Fill Step 2, close browser", "expected": "Draft is auto-saved"},
                {"step_number": 3, "action": "Reopen page", "expected": "Resume from Step 2 with data intact"},
                {"step_number": 4, "action": "Complete remaining steps", "expected": "Submission confirmation"},
            ],
            "expected_result": "Multi-step form saves drafts and resumes correctly",
            "severity": "medium",
            "priority": "p1",
        },
        {
            "title": "Real-time notification delivery",
            "description": "Verify notifications appear in real-time",
            "preconditions": "Two users are logged in simultaneously",
            "test_steps": [
                {"step_number": 1, "action": "User A sends message to User B", "expected": "Message is sent"},
                {"step_number": 2, "action": "Check User B's notification bell", "expected": "Badge count increments"},
                {"step_number": 3, "action": "User B clicks notification", "expected": "Navigates to message thread"},
            ],
            "expected_result": "Notifications deliver in real-time across sessions",
            "severity": "high",
            "priority": "p1",
        },
    ],
    "workflow": [
        {
            "title": "Ticket lifecycle: Created → In Progress → Done",
            "description": "Verify ticket moves through all workflow states",
            "preconditions": "User has project manager role",
            "test_steps": [
                {"step_number": 1, "action": "Create new ticket", "expected": "Status is 'Created'"},
                {"step_number": 2, "action": "Assign to developer", "expected": "Status changes to 'Assigned'"},
                {"step_number": 3, "action": "Developer starts work", "expected": "Status changes to 'In Progress'"},
                {"step_number": 4, "action": "Submit for review", "expected": "Status changes to 'Review'"},
                {"step_number": 5, "action": "Approve and close", "expected": "Status changes to 'Done'"},
            ],
            "expected_result": "Ticket flows through all states with proper transitions",
            "severity": "critical",
            "priority": "p0",
        },
        {
            "title": "Approval chain with escalation",
            "description": "Verify multi-level approval and auto-escalation",
            "preconditions": "Approval workflow configured with 3 levels",
            "test_steps": [
                {"step_number": 1, "action": "Submit request for approval", "expected": "Level 1 approver notified"},
                {"step_number": 2, "action": "Level 1 approves", "expected": "Level 2 approver notified"},
                {"step_number": 3, "action": "Wait 48 hours (simulate)", "expected": "Auto-escalation triggers"},
                {"step_number": 4, "action": "Admin receives escalation", "expected": "Can approve or reject"},
            ],
            "expected_result": "Approval chain works with proper escalation on timeout",
            "severity": "high",
            "priority": "p0",
        },
        {
            "title": "Data import with validation",
            "description": "Verify CSV import validates and reports errors",
            "preconditions": "Import template available",
            "test_steps": [
                {"step_number": 1, "action": "Upload valid CSV file", "expected": "Preview table shown"},
                {"step_number": 2, "action": "Click 'Import'", "expected": "Progress bar shows import status"},
                {"step_number": 3, "action": "Upload CSV with errors", "expected": "Error report with row numbers"},
                {"step_number": 4, "action": "Fix errors and re-upload", "expected": "Import succeeds"},
            ],
            "expected_result": "Import process validates data and reports errors clearly",
            "severity": "medium",
            "priority": "p1",
        },
        {
            "title": "Scheduled report generation",
            "description": "Verify reports auto-generate on schedule",
            "preconditions": "Report schedule configured for daily at 9 AM",
            "test_steps": [
                {"step_number": 1, "action": "Configure daily report schedule", "expected": "Schedule saved"},
                {"step_number": 2, "action": "Wait for scheduled time", "expected": "Report generated automatically"},
                {"step_number": 3, "action": "Check report content", "expected": "Contains correct date range data"},
                {"step_number": 4, "action": "Verify email delivery", "expected": "Recipients received report"},
            ],
            "expected_result": "Reports generate on schedule and deliver to recipients",
            "severity": "medium",
            "priority": "p1",
        },
        {
            "title": "Role-based access control enforcement",
            "description": "Verify RBAC prevents unauthorized actions",
            "preconditions": "Three roles: Admin, Manager, Viewer",
            "test_steps": [
                {"step_number": 1, "action": "Login as Viewer, try to edit", "expected": "Edit button disabled or hidden"},
                {"step_number": 2, "action": "Login as Manager, try delete", "expected": "Delete requires Admin approval"},
                {"step_number": 3, "action": "Login as Admin, delete item", "expected": "Deletion succeeds"},
                {"step_number": 4, "action": "Direct API call as Viewer", "expected": "403 Forbidden response"},
            ],
            "expected_result": "RBAC correctly enforces permissions at all levels",
            "severity": "critical",
            "priority": "p0",
        },
    ],
    "performance": [
        {
            "title": "Dashboard load time under 2 seconds",
            "description": "Verify dashboard loads within performance budget",
            "preconditions": "Standard network conditions, warm cache",
            "test_steps": [
                {"step_number": 1, "action": "Clear browser cache", "expected": "Cache cleared"},
                {"step_number": 2, "action": "Navigate to dashboard", "expected": "Page loads"},
                {"step_number": 3, "action": "Measure Time to Interactive", "expected": "TTI < 2000ms"},
                {"step_number": 4, "action": "Check Largest Contentful Paint", "expected": "LCP < 2500ms"},
            ],
            "expected_result": "Dashboard meets performance budgets on standard hardware",
            "severity": "high",
            "priority": "p1",
        },
        {
            "title": "API response time under 200ms",
            "description": "Verify key API endpoints respond quickly",
            "preconditions": "Database has 10K+ records",
            "test_steps": [
                {"step_number": 1, "action": "GET /api/users (paginated)", "expected": "Response < 200ms"},
                {"step_number": 2, "action": "GET /api/dashboard/stats", "expected": "Response < 150ms"},
                {"step_number": 3, "action": "POST /api/search with query", "expected": "Response < 300ms"},
            ],
            "expected_result": "All critical API endpoints respond within SLA targets",
            "severity": "high",
            "priority": "p1",
        },
        {
            "title": "Concurrent user load test",
            "description": "Verify system handles 100 concurrent users",
            "preconditions": "Load testing tool configured",
            "test_steps": [
                {"step_number": 1, "action": "Simulate 50 concurrent users", "expected": "All requests succeed, p95 < 500ms"},
                {"step_number": 2, "action": "Ramp to 100 concurrent users", "expected": "Error rate < 1%, p95 < 1000ms"},
                {"step_number": 3, "action": "Check memory and CPU usage", "expected": "Under 80% utilization"},
            ],
            "expected_result": "System handles 100 concurrent users within SLAs",
            "severity": "medium",
            "priority": "p1",
        },
    ],
}


def generate_mock_test_cases(project_name: str = "Demo Project") -> list[dict]:
    """Generate a full set of mock test cases across all categories."""
    all_cases = []
    tc_counter = 1

    for category, cases in MOCK_TEST_CASES.items():
        for case in cases:
            prefix = category.upper()[:3]
            tc = {
                "category": category,
                "tc_number": f"TC-{prefix}-{tc_counter:03d}",
                "title": case["title"],
                "description": case["description"],
                "preconditions": case["preconditions"],
                "test_steps": case["test_steps"],
                "expected_result": case["expected_result"],
                "status": "not_tested",
                "severity": case["severity"],
                "priority": case["priority"],
                "ai_generated": True,
            }
            all_cases.append(tc)
            tc_counter += 1

    return all_cases


def get_mock_categories() -> list[str]:
    """Return list of available mock categories."""
    return list(MOCK_TEST_CASES.keys())


def generate_mock_summary(project_name: str, total: int, passed: int, failed: int) -> str:
    """Generate a mock AI summary for a QA run."""
    pass_rate = (passed / total * 100) if total > 0 else 0
    risk = "Low" if pass_rate > 90 else ("Medium" if pass_rate > 70 else "High")

    return f"""## QA Analysis Summary — {project_name}

### Overall Results
- **Total Test Cases**: {total}
- **Passed**: {passed} ({pass_rate:.1f}%)
- **Failed**: {failed}
- **Pass Rate**: {pass_rate:.1f}%
- **Risk Level**: {risk}

### Key Findings
1. {"All critical test cases are passing. The application is stable." if pass_rate > 90 else "Several test cases require attention before release."}
2. UI components have been verified across responsive breakpoints.
3. API endpoints are responding within acceptable latency thresholds.
4. End-to-end workflows complete successfully for core user journeys.

### Recommendations
- {"Proceed with release after final regression check." if pass_rate > 90 else "Address failed test cases before proceeding to production."}
- Increase coverage for edge cases in payment flow.
- Add performance monitoring for dashboard load times.
- Schedule security penetration testing for next sprint.

### Risk Assessment
**Overall Risk**: {risk}
{"No critical blockers identified." if pass_rate > 80 else "Critical issues detected — requires immediate attention."}

*Generated by AI QA Analyst (Demo Mode)*
"""
