"""
Faculty Leave Data Model - Manages faculty records, leave balances,
leave types, and institutional policies.
"""
from datetime import datetime, date, timedelta
from collections import defaultdict


class LeaveType:
    """Represents a type of leave available to faculty."""

    CASUAL = 'casual'
    MEDICAL = 'medical'
    EARNED = 'earned'
    MATERNITY = 'maternity'
    PATERNITY = 'paternity'
    STUDY = 'study'
    SABBATICAL = 'sabbatical'
    COMPENSATORY = 'compensatory'

    ALL_TYPES = [CASUAL, MEDICAL, EARNED, MATERNITY, PATERNITY,
                 STUDY, SABBATICAL, COMPENSATORY]

    MAX_DAYS = {
        CASUAL: 12,
        MEDICAL: 15,
        EARNED: 30,
        MATERNITY: 180,
        PATERNITY: 15,
        STUDY: 365,
        SABBATICAL: 365,
        COMPENSATORY: 10,
    }

    REQUIRES_DOCUMENT = [MEDICAL, MATERNITY, PATERNITY, STUDY, SABBATICAL]


class FacultyMember:
    """Represents a faculty member with leave balance tracking."""

    def __init__(self, faculty_id, name, department, designation,
                 email, joining_date):
        self.faculty_id = faculty_id
        self.name = name
        self.department = department
        self.designation = designation
        self.email = email
        self.joining_date = joining_date
        self._leave_balances = {}
        self._leave_history = []
        self._initialize_balances()

    def _initialize_balances(self):
        """Initialize leave balances for all leave types."""
        for leave_type in LeaveType.ALL_TYPES:
            self._leave_balances[leave_type] = {
                'allocated': LeaveType.MAX_DAYS[leave_type],
                'used': 0,
                'remaining': LeaveType.MAX_DAYS[leave_type],
            }

    def get_balance(self, leave_type):
        """Get remaining balance for a specific leave type."""
        return self._leave_balances[leave_type]['remaining']

    def get_all_balances(self):
        """Get all leave balances."""
        return dict(self._leave_balances)

    def deduct_balance(self, leave_type, days):
        """Deduct days from the leave balance."""
        balance = self._leave_balances[leave_type]
        if balance['remaining'] >= days:
            balance['used'] += days
            balance['remaining'] -= days
            return True
        return False

    def add_balance(self, leave_type, days):
        """Add days back to the leave balance (for cancellations)."""
        balance = self._leave_balances[leave_type]
        total_allocated = balance['allocated']
        new_remaining = min(balance['remaining'] + days, total_allocated)
        balance['used'] = total_allocated - new_remaining
        balance['remaining'] = new_remaining

    def get_total_used(self):
        """Get total leave days used across all types."""
        return sum(b['used'] for b in self._leave_balances.values())

    def get_total_remaining(self):
        """Get total remaining leave days across all types."""
        return sum(b['remaining'] for b in self._leave_balances.values())

    def get_statistics(self):
        """Get comprehensive leave statistics for the faculty member."""
        stats = {}
        stats['total_allocated'] = sum(
            b['allocated'] for b in self._leave_balances.values())
        stats['total_used'] = self.get_total_used()
        stats['total_remaining'] = self.get_total_remaining()
        stats['utilization_rate'] = (
            stats['total_used'] / stats['total_allocated'] * 100
            if stats['total_allocated'] > 0 else 0)
        stats['leave_by_type'] = {
            lt: {
                'allocated': self._leave_balances[lt]['allocated'],
                'used': self._leave_balances[lt]['used'],
                'remaining': self._leave_balances[lt]['remaining'],
            }
            for lt in LeaveType.ALL_TYPES
        }
        stats['active_leave_count'] = len(
            [l for l in self._leave_history if l['status'] == 'active'])
        return stats


class LeaveRequest:
    """Represents a faculty leave request."""

    PENDING = 'pending'
    DEPARTMENT_HEAD = 'department_head'
    DEAN = 'dean'
    REGISTRAR = 'registrar'
    APPROVED = 'approved'
    REJECTED = 'rejected'
    CANCELLED = 'cancelled'

    STATUS_WORKFLOW = {
        PENDING: DEPARTMENT_HEAD,
        DEPARTMENT_HEAD: DEAN,
        DEAN: REGISTRAR,
        REGISTRAR: APPROVED,
    }

    def __init__(self, request_id, faculty_id, faculty_name,
                 leave_type, start_date, end_date, reason,
                 department=None):
        self.request_id = request_id
        self.faculty_id = faculty_id
        self.faculty_name = faculty_name
        self.leave_type = leave_type
        self.start_date = start_date
        self.end_date = end_date
        self.reason = reason
        self.department = department
        self.days_requested = self._calculate_days()
        self.status = self.PENDING
        self.approval_chain = []
        self.comments = []
        self.created_at = datetime.now()
        self.last_updated = datetime.now()
        self.document_attached = False
        self.replacement_arranged = False

    def _calculate_days(self):
        """Calculate number of leave days requested."""
        if isinstance(self.start_date, str):
            start = datetime.strptime(self.start_date, '%Y-%m-%d').date()
        else:
            start = self.start_date
        if isinstance(self.end_date, str):
            end = datetime.strptime(self.end_date, '%Y-%m-%d').date()
        else:
            end = self.end_date
        return (end - start).days + 1

    def advance_workflow(self, approver):
        """Advance the leave request to the next stage."""
        current = self.status
        next_stage = self.STATUS_WORKFLOW.get(current)
        if next_stage is None:
            return False
        self.approval_chain.append({
            'stage': current,
            'approver': approver,
            'action': 'approved',
            'timestamp': datetime.now(),
        })
        self.status = next_stage
        self.last_updated = datetime.now()
        return True

    def reject(self, approver, comment):
        """Reject the leave request."""
        self.comments.append({
            'approver': approver,
            'action': 'rejected',
            'comment': comment,
            'timestamp': datetime.now(),
        })
        self.status = self.REJECTED
        self.last_updated = datetime.now()

    def cancel(self):
        """Cancel the leave request."""
        self.status = self.CANCELLED
        self.last_updated = datetime.now()

    def get_workflow_history(self):
        """Get the complete workflow history."""
        history = []
        for step in self.approval_chain:
            history.append(step)
        for comment in self.comments:
            history.append(comment)
        return sorted(history, key=lambda x: x.get('timestamp', datetime.min))

    def to_dict(self):
        """Convert to dictionary for API responses."""
        return {
            'request_id': self.request_id,
            'faculty_id': self.faculty_id,
            'faculty_name': self.faculty_name,
            'leave_type': self.leave_type,
            'start_date': str(self.start_date),
            'end_date': str(self.end_date),
            'days_requested': self.days_requested,
            'status': self.status,
            'reason': self.reason,
            'department': self.department,
            'approval_chain': self.approval_chain,
            'created_at': str(self.created_at),
        }


class LeavePolicy:
    """Represents institutional leave policies and rules."""

    def __init__(self):
        self.department_heads = []
        self.dean_list = []
        self.registrar = None
        self.min_advance_notice = 3  # days
        self.max_consecutive_casual = 3
        self.blackout_periods = []
        self.emergency_override = True

    def get_approver(self, faculty, current_stage):
        """Determine the appropriate approver for the current stage."""
        if current_stage == LeaveRequest.PENDING:
            # Find department head
            for dh in self.department_heads:
                if dh['department'] == faculty.department:
                    return dh
            return None
        elif current_stage == LeaveRequest.DEPARTMENT_HEAD:
            return self.dean_list[0] if self.dean_list else None
        elif current_stage == LeaveRequest.DEAN:
            return self.registrar
        return None

    def validate_request(self, faculty, request):
        """Validate a leave request against institutional policies."""
        issues = []

        # Check balance
        if faculty.get_balance(request.leave_type) < request.days_requested:
            issues.append('Insufficient leave balance')

        # Check advance notice
        created_date = request.created_at.date()
        if isinstance(request.start_date, str):
            start_date = datetime.strptime(request.start_date, '%Y-%m-%d').date()
        else:
            start_date = request.start_date
        if created_date > start_date:
            days_notice = (start_date - created_date).days
            if days_notice < self.min_advance_notice:
                if request.leave_type != LeaveType.MEDICAL:
                    issues.append('Insufficient advance notice')

        # Check consecutive casual leave
        if request.leave_type == LeaveType.CASUAL:
            if request.days_requested > self.max_consecutive_casual:
                issues.append(f'CASUAL leave limited to {self.max_consecutive_casual} consecutive days')

        # Check document requirement
        if (request.leave_type in LeaveType.REQUIRES_DOCUMENT
                and not request.document_attached):
            issues.append(f'Document required for {request.leave_type} leave')

        # Check blackout periods
        for period in self.blackout_periods:
            if request.start_date <= period['end'] and request.end_date >= period['start']:
                issues.append(f'Blackout period: {period["start"]} to {period["end"]}')

        return {
            'valid': len(issues) == 0,
            'issues': issues,
        }


def create_sample_data():
    """Create sample faculty data and leave requests for testing."""
    faculties = []
    dept_names = ['Computer Science', 'Electronics', 'Mechanical',
                  'Civil Engineering', 'Mathematics']

    designations = ['Professor', 'Associate Professor', 'Assistant Professor',
                    'Lecturer']

    faculty_data = [
        ('F001', 'Dr. Rajesh Kumar', dept_names[0], designations[0],
         'rajesh.kumar@college.edu', '2015-06-01'),
        ('F002', 'Dr. Priya Sharma', dept_names[0], designations[2],
         'priya.sharma@college.edu', '2018-08-15'),
        ('F003', 'Dr. Amit Patel', dept_names[1], designations[1],
         'amit.patel@college.edu', '2016-01-10'),
        ('F004', 'Dr. Sneha Reddy', dept_names[1], designations[3],
         'sneha.reddy@college.edu', '2020-07-01'),
        ('F005', 'Prof. Vikram Singh', dept_names[2], designations[0],
         'vikram.singh@college.edu', '2012-03-20'),
        ('F006', 'Dr. Kavita Mehta', dept_names[2], designations[2],
         'kavita.mehta@college.edu', '2019-09-01'),
        ('F007', 'Dr. Suresh Joshi', dept_names[3], designations[1],
         'suresh.joshi@college.edu', '2014-11-15'),
        ('F008', 'Dr. Anjali Desai', dept_names[3], designations[3],
         'anjali.desai@college.edu', '2021-01-10'),
        ('F009', 'Prof. Manoj Gupta', dept_names[4], designations[0],
         'manoj.gupta@college.edu', '2010-07-01'),
        ('F010', 'Dr. Neha Kapoor', dept_names[4], designations[2],
         'neha.kapoor@college.edu', '2019-06-15'),
    ]

    for data in faculty_data:
        faculty = FacultyMember(*data)
        faculties.append(faculty)

    return faculties
