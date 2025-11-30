# Manual Testing Checklist

This document provides a comprehensive checklist for manual testing of the Vehicle Parking App V2.

## Responsive Design Testing

### Desktop (>= 1200px)
- [ ] Navigation bar displays horizontally with all links visible
- [ ] Dashboard cards display in a grid layout (3-4 columns)
- [ ] Tables display with all columns visible
- [ ] Charts render at full width with proper aspect ratio
- [ ] Forms display with proper spacing and alignment
- [ ] No horizontal scrolling required

### Tablet (768px - 1199px)
- [ ] Navigation bar remains horizontal but may wrap
- [ ] Dashboard cards display in 2-3 columns
- [ ] Tables remain readable with proper column sizing
- [ ] Charts scale appropriately
- [ ] Forms maintain usability
- [ ] Touch targets are appropriately sized

### Mobile (< 768px)
- [ ] Navigation collapses to hamburger menu
- [ ] Hamburger menu opens/closes correctly
- [ ] Dashboard cards stack vertically (1 column)
- [ ] Tables use responsive classes or card layout
- [ ] Charts scale to fit mobile viewport
- [ ] Forms stack vertically with full-width inputs
- [ ] No horizontal scrolling
- [ ] Touch targets are at least 44x44px
- [ ] Text remains readable without zooming

## Browser Testing

### Chrome
- [ ] All features work correctly
- [ ] Charts render properly
- [ ] No console errors
- [ ] Responsive design works

### Firefox
- [ ] All features work correctly
- [ ] Charts render properly
- [ ] No console errors
- [ ] Responsive design works

### Safari
- [ ] All features work correctly
- [ ] Charts render properly
- [ ] No console errors
- [ ] Responsive design works

### Edge
- [ ] All features work correctly
- [ ] Charts render properly
- [ ] No console errors
- [ ] Responsive design works

## User Flow Testing

### Registration Flow
1. [ ] Navigate to registration page
2. [ ] Enter valid username, email, and password
3. [ ] Submit form
4. [ ] Verify success message
5. [ ] Verify redirect to login page

### Login Flow
1. [ ] Navigate to login page
2. [ ] Enter valid credentials
3. [ ] Submit form
4. [ ] Verify redirect to dashboard
5. [ ] Verify user information displayed correctly

### Booking Flow
1. [ ] View available parking lots
2. [ ] Select a parking lot
3. [ ] Click "Book Spot" button
4. [ ] Verify success message
5. [ ] Verify reservation appears in "Active Reservations"
6. [ ] Verify spot count decreases

### Release Flow
1. [ ] Navigate to active reservations
2. [ ] Click "Release" button on a reservation
3. [ ] Verify success message
4. [ ] Verify reservation moves to history
5. [ ] Verify spot count increases
6. [ ] Verify cost is calculated correctly

### CSV Export Flow
1. [ ] Navigate to user dashboard
2. [ ] Click "Export History" button
3. [ ] Verify loading indicator appears
4. [ ] Wait for export to complete
5. [ ] Verify notification when ready
6. [ ] Click download link
7. [ ] Verify CSV file downloads
8. [ ] Open CSV and verify data is correct

## Admin Flow Testing

### Admin Login
1. [ ] Login with admin credentials (admin/admin123)
2. [ ] Verify redirect to admin dashboard
3. [ ] Verify admin-specific features are visible

### Create Parking Lot
1. [ ] Navigate to parking lot management
2. [ ] Click "Add Parking Lot" button
3. [ ] Fill in all required fields:
   - [ ] Name
   - [ ] Location
   - [ ] Address
   - [ ] Pin Code
   - [ ] Price per hour
   - [ ] Number of spots
4. [ ] Submit form
5. [ ] Verify success message
6. [ ] Verify parking lot appears in list
7. [ ] Verify correct number of spots created

### View Statistics
1. [ ] Navigate to admin dashboard
2. [ ] Verify statistics cards display:
   - [ ] Total parking lots
   - [ ] Total spots
   - [ ] Occupied spots
   - [ ] Total users
   - [ ] Active reservations
3. [ ] Verify numbers are accurate

### View All Spots
1. [ ] Navigate to spots overview
2. [ ] Verify all spots are listed
3. [ ] For occupied spots, verify:
   - [ ] Username is displayed
   - [ ] Parking timestamp is displayed
   - [ ] Lot name is displayed
4. [ ] For available spots, verify:
   - [ ] Status shows "Available"
   - [ ] No user details shown

### View Charts
1. [ ] Navigate to admin dashboard
2. [ ] Scroll to charts section
3. [ ] Verify "Spots per Lot" bar chart:
   - [ ] All parking lots are shown
   - [ ] Bar heights match spot counts
4. [ ] Verify "Occupancy Rate" line chart:
   - [ ] Data points are visible
   - [ ] Trend is clear
5. [ ] Verify "Reservation Status" pie chart:
   - [ ] All statuses are shown
   - [ ] Percentages add up to 100%

### Delete Parking Lot
1. [ ] Ensure parking lot has no occupied spots
2. [ ] Click "Delete" button
3. [ ] Verify confirmation dialog (if implemented)
4. [ ] Confirm deletion
5. [ ] Verify success message
6. [ ] Verify parking lot removed from list
7. [ ] Verify associated spots are deleted

### Attempt to Delete Occupied Lot
1. [ ] Create a reservation in a parking lot
2. [ ] Attempt to delete that parking lot
3. [ ] Verify error message appears
4. [ ] Verify parking lot is NOT deleted

## Validation Testing

### Frontend Validation
1. [ ] Try to submit empty registration form
   - [ ] Verify HTML5 validation prevents submission
2. [ ] Enter invalid email format
   - [ ] Verify validation error appears
3. [ ] Enter password that's too short
   - [ ] Verify validation error appears
4. [ ] Try to create parking lot with negative price
   - [ ] Verify validation prevents submission
5. [ ] Try to create parking lot with 0 spots
   - [ ] Verify validation prevents submission

### Backend Validation
1. [ ] Use browser dev tools or Postman to send invalid requests
2. [ ] Send request with missing required fields
   - [ ] Verify 400 error with descriptive message
3. [ ] Send request with invalid data types
   - [ ] Verify 400 error with field-specific message
4. [ ] Send request without authentication
   - [ ] Verify 401 error
5. [ ] Send user request to admin-only endpoint
   - [ ] Verify 403 error

## Chart Testing

### User Charts
1. [ ] Login as user with reservation history
2. [ ] Navigate to dashboard
3. [ ] Scroll to charts section
4. [ ] Verify "Monthly Bookings" chart:
   - [ ] Data is accurate
   - [ ] Labels are clear
   - [ ] Chart is interactive (hover shows values)
5. [ ] Verify "Spending Over Time" chart:
   - [ ] Data is accurate
   - [ ] Trend is visible
6. [ ] Verify "Favorite Lots" chart:
   - [ ] Most used lots are shown
   - [ ] Percentages are correct

### Admin Charts
1. [ ] Login as admin
2. [ ] Navigate to dashboard
3. [ ] Verify all charts render correctly
4. [ ] Verify data accuracy by comparing with database
5. [ ] Test chart interactivity (hover, click)

## Caching Testing

1. [ ] Open browser dev tools (Network tab)
2. [ ] Navigate to parking lots page
3. [ ] Note the response time
4. [ ] Refresh the page
5. [ ] Verify second request is faster (cache hit)
6. [ ] Create a new parking lot
7. [ ] Verify parking lots list updates immediately
8. [ ] Verify cache was invalidated

## Scheduled Jobs Testing

### Daily Reminders
1. [ ] Check Celery worker logs
2. [ ] Verify daily reminder task is scheduled
3. [ ] Manually trigger task (if possible)
4. [ ] Verify users without recent bookings receive reminders
5. [ ] Check email/notification delivery

### Monthly Reports
1. [ ] Check Celery beat schedule
2. [ ] Verify monthly report task is scheduled for 1st of month
3. [ ] Manually trigger task (if possible)
4. [ ] Verify report includes:
   - [ ] Total bookings
   - [ ] Total spending
   - [ ] Most used lot
5. [ ] Verify report is sent via email

## Performance Testing

1. [ ] Create 50+ parking lots
2. [ ] Create 100+ reservations
3. [ ] Test page load times
4. [ ] Verify caching improves performance
5. [ ] Test with multiple concurrent users (if possible)

## Security Testing

1. [ ] Verify passwords are hashed (not stored in plain text)
2. [ ] Verify JWT tokens expire after configured time
3. [ ] Verify users cannot access admin endpoints
4. [ ] Verify users can only see their own reservations
5. [ ] Verify SQL injection is prevented (parameterized queries)
6. [ ] Verify XSS is prevented (proper escaping)

## Accessibility Testing

1. [ ] Navigate using keyboard only
   - [ ] All interactive elements are reachable
   - [ ] Tab order is logical
2. [ ] Test with screen reader (if available)
   - [ ] All content is readable
   - [ ] Form labels are associated correctly
3. [ ] Verify color contrast meets WCAG standards
4. [ ] Verify form error messages are clear

## Error Handling Testing

1. [ ] Stop Redis server
   - [ ] Verify app handles gracefully
2. [ ] Stop Celery worker
   - [ ] Verify tasks queue correctly
3. [ ] Corrupt database file
   - [ ] Verify error messages are user-friendly
4. [ ] Test with slow network connection
   - [ ] Verify loading indicators appear
   - [ ] Verify timeouts are handled

## Notes

- Use browser dev tools to test responsive design (Device Toolbar)
- Test on actual mobile devices when possible
- Document any bugs or issues found
- Take screenshots of any visual issues
- Note browser/device combinations that fail

## Sign-off

- [ ] All critical tests passed
- [ ] All bugs documented
- [ ] Ready for deployment

Tested by: _______________
Date: _______________
