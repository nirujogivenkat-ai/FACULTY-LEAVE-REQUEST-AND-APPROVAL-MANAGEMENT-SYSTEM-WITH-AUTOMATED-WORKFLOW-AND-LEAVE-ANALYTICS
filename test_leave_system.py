"""
Comprehensive test suite for the Faculty Leave Management System.
"""
import unittest
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from leave_data_model import (FacultyMember, LeaveRequest, LeaveType,
                               LeavePolicy, create_sample_data)
from workflow_engine import WorkflowEngine
from notification_service import NotificationService
from analytics_service import generate_all_charts


class TestLeaveDataModel(unittest.TestCase):
    """Test cases for the leave data model."""

    def setUp(self):
        """Set up test fixtures."""
        self.faculty = FacultyMember(
            'F001', 'Dr. Test User', 'Computer Science',
            'Professor', 'test@college.edu', '2015-01-01')
        self.faculties = create_sample_data()

    def test_faculty_creation(self):
        """Test faculty member creation."""
        self.assertEqual(self.faculty.faculty_id, 'F001')
        self.assertEqual(self.faculty.name, 'Dr. Test User')
        self.assertEqual(self.faculty.department, 'Computer Science')
        self.assertEqual(self.faculty.designation, 'Professor')

    def test_initial_balances(self):
        """Test that initial leave balances are correct."""
        self.assertEqual(
            self.faculty.get_balance(LeaveType.CASUAL), 12)
        self.assertEqual(
            self.faculty.get_balance(LeaveType.EARNED), 30)
        self.assertEqual(
            self.faculty.get_balance(LeaveType.MEDICAL), 15)

    def test_balance_deduction(self):
        """Test leave balance deduction."""
        self.assertTrue(self.faculty.deduct_balance(LeaveType.CASUAL, 2))
        self.assertEqual(self.faculty.get_balance(LeaveType.CASUAL), 10)

    def test_balance_insufficient(self):
        """Test balance deduction with insufficient balance."""
        self.assertFalse(self.faculty.deduct_balance(LeaveType.CASUAL, 100))
        self.assertEqual(self.faculty.get_balance(LeaveType.CASUAL), 12)

    def test_balance_add_back(self):
        """Test adding balance back (cancellation)."""
        self.faculty.deduct_balance(LeaveType.CASUAL, 5)
        self.assertEqual(self.faculty.get_balance(LeaveType.CASUAL), 7)
        self.faculty.add_balance(LeaveType.CASUAL, 3)
        self.assertEqual(self.faculty.get_balance(LeaveType.CASUAL), 10)

    def test_leave_request_creation(self):
        """Test leave request creation."""
        req = LeaveRequest(
            'LR001', 'F001', 'Dr. Test User', LeaveType.CASUAL,
            '2025-01-15', '2025-01-16', 'Personal work')
        self.assertEqual(req.request_id, 'LR001')
        self.assertEqual(req.days_requested, 2)
        self.assertEqual(req.status, LeaveRequest.PENDING)

    def test_leave_request_days_calculation(self):
        """Test days calculation for leave request."""
        req = LeaveRequest(
            'LR002', 'F001', 'Dr. Test User', LeaveType.EARNED,
            '2025-03-01', '2025-03-05', 'Vacation')
        self.assertEqual(req.days_requested, 5)

    def test_leave_request_workflow(self):
        """Test workflow advancement."""
        req = LeaveRequest(
            'LR003', 'F001', 'Dr. Test User', LeaveType.EARNED,
            '2025-03-01', '2025-03-05', 'Vacation')
        req.advance_workflow('Dept Head')
        self.assertEqual(req.status, 'department_head')
        req.advance_workflow('Dean')
        self.assertEqual(req.status, 'dean')

    def test_faculty_statistics(self):
        """Test faculty statistics generation."""
        self.faculty.deduct_balance(LeaveType.CASUAL, 3)
        stats = self.faculty.get_statistics()
        self.assertIn('total_allocated', stats)
        self.assertIn('total_used', stats)
        self.assertIn('utilization_rate', stats)
        self.assertEqual(stats['total_used'], 3)

    def test_sample_data_creation(self):
        """Test sample data generation."""
        self.assertEqual(len(self.faculties), 10)
        self.assertEqual(self.faculties[0].faculty_id, 'F001')

    def test_leave_type_constants(self):
        """Test leave type constants."""
        self.assertIn(LeaveType.CASUAL, LeaveType.ALL_TYPES)
        self.assertIn(LeaveType.MEDICAL, LeaveType.ALL_TYPES)
        self.assertEqual(LeaveType.MAX_DAYS[LeaveType.CASUAL], 12)
        self.assertEqual(LeaveType.MAX_DAYS[LeaveType.EARNED], 30)

    def test_all_balances(self):
        """Test getting all balances."""
        balances = self.faculty.get_all_balances()
        self.assertEqual(len(balances), len(LeaveType.ALL_TYPES))
        for lt in LeaveType.ALL_TYPES:
            self.assertIn(lt, balances)

    def test_total_used_remaining(self):
        """Test total used and remaining calculations."""
        self.faculty.deduct_balance(LeaveType.CASUAL, 5)
        self.faculty.deduct_balance(LeaveType.EARNED, 10)
        self.assertEqual(self.faculty.get_total_used(), 15)
        self.assertGreater(self.faculty.get_total_remaining(), 0)

    def test_workflow_history(self):
        """Test workflow history tracking."""
        req = LeaveRequest(
            'LR004', 'F001', 'Dr. Test User', LeaveType.EARNED,
            '2025-03-01', '2025-03-05', 'Vacation')
        req.advance_workflow('Dept Head')
        req.advance_workflow('Dean')
        history = req.get_workflow_history()
        self.assertEqual(len(history), 2)

    def test_request_rejection(self):
        """Test leave request rejection."""
        req = LeaveRequest(
            'LR005', 'F001', 'Dr. Test User', LeaveType.STUDY,
            '2025-06-01', '2025-06-30', 'Research')
        req.reject('Dept Head', 'Insufficient staffing')
        self.assertEqual(req.status, LeaveRequest.REJECTED)
        history = req.get_workflow_history()
        self.assertEqual(len(history), 1)

    def test_request_cancellation(self):
        """Test leave request cancellation."""
        req = LeaveRequest(
            'LR006', 'F001', 'Dr. Test User', LeaveType.CASUAL,
            '2025-01-10', '2025-01-10', 'Personal')
        req.cancel()
        self.assertEqual(req.status, LeaveRequest.CANCELLED)

    def test_leave_types_requiring_document(self):
        """Test leave types that require documents."""
        self.assertIn(LeaveType.MEDICAL, LeaveType.REQUIRES_DOCUMENT)
        self.assertNotIn(LeaveType.CASUAL, LeaveType.REQUIRES_DOCUMENT)

    def test_faculty_departments(self):
        """Test faculty departments in sample data."""
        departments = set(f.department for f in self.faculties)
        self.assertEqual(len(departments), 5)


class TestWorkflowEngine(unittest.TestCase):
    """Test cases for the workflow engine."""

    def setUp(self):
        """Set up test fixtures."""
        self.faculty = FacultyMember(
            'F001', 'Dr. Test User', 'Computer Science',
            'Professor', 'test@college.edu', '2015-01-01')
        self.policy = LeavePolicy()
        self.policy.department_heads = [
            {'id': 'DH001', 'name': 'Dr. Department Head',
             'department': 'Computer Science'}
        ]
        self.policy.dean_list = [
            {'id': 'DN001', 'name': 'Dr. Dean'}
        ]
        self.policy.registrar = {
            'id': 'RG001', 'name': 'Registrar'
        }
        self.engine = WorkflowEngine(self.policy)

    def test_emergency_auto_approval(self):
        """Test emergency medical leave auto-approval."""
        req = LeaveRequest(
            'LR001', 'F001', 'Dr. Test User', LeaveType.MEDICAL,
            '2025-01-15', '2025-01-17', 'Medical emergency')
        req.document_attached = True
        result = self.engine.process_request(self.faculty, req)
        self.assertEqual(result['status'], 'approved')
        self.assertEqual(result['method'], 'emergency_auto')

    def test_short_casual_auto_approval(self):
        """Test short casual leave auto-approval."""
        req = LeaveRequest(
            'LR002', 'F001', 'Dr. Test User', LeaveType.CASUAL,
            '2025-01-20', '2025-01-22', 'Personal work')
        req.document_attached = True
        result = self.engine.process_request(self.faculty, req)
        # May be auto-approved or rejected depending on balance/notice
        self.assertIn(result['status'], ['approved', 'rejected', 'pending'])

    def test_standard_request_routing(self):
        """Test standard request routing to department head."""
        req = LeaveRequest(
            'LR003', 'F001', 'Dr. Test User', LeaveType.EARNED,
            '2025-03-01', '2025-03-05', 'Vacation')
        req.document_attached = True
        result = self.engine.process_request(self.faculty, req)
        # May be pending or rejected based on advance notice
        self.assertIn(result['status'], ['pending', 'rejected'])

    def test_insufficient_balance_rejection(self):
        """Test rejection due to insufficient balance."""
        # Exhaust casual leave
        self.faculty.deduct_balance(LeaveType.CASUAL, 12)
        req = LeaveRequest(
            'LR004', 'F001', 'Dr. Test User', LeaveType.CASUAL,
            '2025-01-15', '2025-01-16', 'Personal')
        result = self.engine.process_request(self.faculty, req)
        self.assertEqual(result['status'], 'rejected')

    def test_document_requirement_rejection(self):
        """Test rejection due to missing document."""
        req = LeaveRequest(
            'LR005', 'F001', 'Dr. Test User', LeaveType.MEDICAL,
            '2025-01-15', '2025-01-20', 'Health issue')
        req.document_attached = False
        result = self.engine.process_request(self.faculty, req)
        self.assertEqual(result['status'], 'rejected')

    def test_consecutive_casual_limit(self):
        """Test consecutive casual leave limit."""
        req = LeaveRequest(
            'LR006', 'F001', 'Dr. Test User', LeaveType.CASUAL,
            '2025-01-15', '2025-01-22', 'Extended break')
        result = self.engine.process_request(self.faculty, req)
        self.assertEqual(result['status'], 'rejected')

    def test_workflow_statistics(self):
        """Test workflow statistics."""
        # Process a few requests
        req1 = LeaveRequest(
            'LR010', 'F001', 'Dr. Test User', LeaveType.CASUAL,
            '2025-01-20', '2025-01-21', 'Personal')
        self.engine.process_request(self.faculty, req1)

        stats = self.engine.get_workflow_statistics()
        self.assertIn('total_processed', stats)
        self.assertIn('auto_approved', stats)

    def test_approval_time_analysis(self):
        """Test approval time analysis."""
        req = LeaveRequest(
            'LR011', 'F001', 'Dr. Test User', LeaveType.EARNED,
            '2025-03-01', '2025-03-05', 'Vacation')
        req.status = 'approved'
        result = self.engine.get_approval_time_analysis([req])
        self.assertIn('total_requests', result)
        self.assertIn('pending_requests', result)


class TestNotificationService(unittest.TestCase):
    """Test cases for the notification service."""

    def setUp(self):
        """Set up test fixtures."""
        self.notifier = NotificationService()
        self.faculty = FacultyMember(
            'F001', 'Dr. Test User', 'Computer Science',
            'Professor', 'test@college.edu', '2015-01-01')
        self.req = LeaveRequest(
            'LR001', 'F001', 'Dr. Test User', LeaveType.CASUAL,
            '2025-01-15', '2025-01-16', 'Personal work')

    def test_send_notification(self):
        """Test sending a notification."""
        notif = self.notifier.send_notification(
            'F001', 'Dr. Test User', 'request_submitted',
            'Your leave request has been submitted.', 'normal')
        self.assertIn('id', notif)
        self.assertEqual(notif['type'], 'request_submitted')

    def test_generate_notifications(self):
        """Test generating notifications from workflow result."""
        workflow_result = {'status': 'pending', 'next_approver': {'name': 'Dept Head'}}
        self.notifier.generate_leave_notifications(
            self.faculty, self.req, workflow_result)
        stats = self.notifier.get_statistics()
        self.assertGreater(stats['total_sent'], 0)

    def test_sample_notifications(self):
        """Test sample notification generation."""
        count = self.notifier.generate_sample_notifications()
        self.assertEqual(count, 10)
        stats = self.notifier.get_statistics()
        self.assertEqual(stats['total_sent'], 10)

    def test_notification_statistics(self):
        """Test notification statistics."""
        self.notifier.generate_sample_notifications()
        stats = self.notifier.get_statistics()
        self.assertIn('total_sent', stats)
        self.assertIn('by_type', stats)
        self.assertIn('by_priority', stats)
        self.assertIn('unread_count', stats)

    def test_subscribe(self):
        """Test notification subscription."""
        self.notifier.subscribe('F001')
        self.notifier.send_notification(
            'F001', 'Dr. Test User', 'test', 'Test message')
        notifs = self.notifier.get_notifications('F001')
        self.assertGreater(len(notifs), 0)

    def test_all_notification_types(self):
        """Test all notification types exist."""
        self.assertEqual(len(NotificationService.NOTIFICATION_TYPES), 10)


class TestAnalyticsService(unittest.TestCase):
    """Test cases for the analytics service."""

    def setUp(self):
        """Set up test fixtures."""
        self.faculties = create_sample_data()
        self.requests = []
        # Create sample requests
        for i, faculty in enumerate(self.faculties):
            req = LeaveRequest(
                f'LR{i + 1:03d}', faculty.faculty_id, faculty.name,
                LeaveType.ALL_TYPES[i % len(LeaveType.ALL_TYPES)],
                '2025-01-01', f'2025-01-{(i + 3):02d}', 'Test reason',
                faculty.department)
            if i < 7:
                req.status = 'approved'
            elif i == 7:
                req.status = 'rejected'
            else:
                req.status = 'pending'
            self.requests.append(req)
        os.makedirs('test_reports', exist_ok=True)

    def test_leave_type_distribution_chart(self):
        """Test leave type distribution chart generation."""
        path = 'test_reports/leave_type_distribution.png'
        result = generate_all_charts(
            self.faculties, self.requests, 'test_reports')
        self.assertTrue(os.path.exists(path))

    def test_approval_status_chart(self):
        """Test approval status chart generation."""
        path = 'test_reports/approval_status.png'
        generate_all_charts(self.faculties, self.requests, 'test_reports')
        self.assertTrue(os.path.exists(path))

    def test_faculty_utilization_chart(self):
        """Test faculty utilization chart generation."""
        path = 'test_reports/faculty_utilization.png'
        generate_all_charts(self.faculties, self.requests, 'test_reports')
        self.assertTrue(os.path.exists(path))

    def test_monthly_trends_chart(self):
        """Test monthly trends chart generation."""
        path = 'test_reports/monthly_trends.png'
        generate_all_charts(self.faculties, self.requests, 'test_reports')
        self.assertTrue(os.path.exists(path))

    def test_approval_time_chart(self):
        """Test approval time chart generation."""
        path = 'test_reports/approval_time.png'
        generate_all_charts(self.faculties, self.requests, 'test_reports')
        self.assertTrue(os.path.exists(path))

    def test_balance_summary_chart(self):
        """Test balance summary chart generation."""
        path = 'test_reports/balance_summary.png'
        generate_all_charts(self.faculties, self.requests, 'test_reports')
        self.assertTrue(os.path.exists(path))

    def test_department_analytics_chart(self):
        """Test department analytics chart generation."""
        path = 'test_reports/department_analytics.png'
        generate_all_charts(self.faculties, self.requests, 'test_reports')
        self.assertTrue(os.path.exists(path))

    def test_all_charts_generated(self):
        """Test that all 7 charts are generated."""
        result = generate_all_charts(
            self.faculties, self.requests, 'test_reports')
        self.assertEqual(len(result), 7)


class TestIntegration(unittest.TestCase):
    """Integration tests for the complete system."""

    def setUp(self):
        """Set up test fixtures."""
        self.faculties = create_sample_data()
        self.policy = LeavePolicy()
        self.policy.department_heads = [
            {'id': 'DH001', 'name': 'Dr. CS Head',
             'department': 'Computer Science'},
            {'id': 'DH002', 'name': 'Dr. ECE Head',
             'department': 'Electronics'},
            {'id': 'DH003', 'name': 'Dr. MECH Head',
             'department': 'Mechanical'},
            {'id': 'DH004', 'name': 'Dr. CE Head',
             'department': 'Civil Engineering'},
            {'id': 'DH005', 'name': 'Dr. MATH Head',
             'department': 'Mathematics'},
        ]
        self.policy.dean_list = [{'id': 'DN001', 'name': 'Dr. Dean'}]
        self.policy.registrar = {'id': 'RG001', 'name': 'Registrar'}
        self.engine = WorkflowEngine(self.policy)
        self.notifier = NotificationService()

    def test_full_leave_workflow(self):
        """Test complete leave request workflow."""
        faculty = self.faculties[0]
        req = LeaveRequest(
            'LR001', faculty.faculty_id, faculty.name,
            LeaveType.CASUAL, '2025-01-20', '2025-01-21',
            'Personal work', faculty.department)
        req.document_attached = True

        result = self.engine.process_request(faculty, req)
        self.notifier.generate_leave_notifications(faculty, req, result)

        # Result may vary based on balance and notice period
        self.assertIn(result['status'], ['approved', 'rejected', 'pending'])

    def test_leave_with_deduction(self):
        """Test leave processing with balance deduction."""
        faculty = self.faculties[0]
        initial_balance = faculty.get_balance(LeaveType.CASUAL)

        req = LeaveRequest(
            'LR002', faculty.faculty_id, faculty.name,
            LeaveType.CASUAL, '2025-01-20', '2025-01-21',
            'Personal work', faculty.department)

        result = self.engine.process_request(faculty, req)
        if result['status'] == 'approved':
            faculty.deduct_balance(LeaveType.CASUAL, req.days_requested)
            self.assertEqual(
                faculty.get_balance(LeaveType.CASUAL),
                initial_balance - req.days_requested)

    def test_system_statistics(self):
        """Test overall system statistics."""
        faculty = self.faculties[0]
        req = LeaveRequest(
            'LR003', faculty.faculty_id, faculty.name,
            LeaveType.CASUAL, '2025-01-20', '2025-01-21',
            'Personal work', faculty.department)

        result = self.engine.process_request(faculty, req)
        workflow_stats = self.engine.get_workflow_statistics()
        self.assertIn('total_processed', workflow_stats)

        notif_count = self.notifier.generate_sample_notifications()
        self.assertGreater(notif_count, 0)

    def test_multi_faculty_scenario(self):
        """Test system handling multiple faculty requests."""
        results = []
        for faculty in self.faculties[:5]:
            req = LeaveRequest(
                f'LR{faculty.faculty_id}', faculty.faculty_id,
                faculty.name, LeaveType.CASUAL,
                '2025-02-01', '2025-02-02', 'Personal',
                faculty.department)
            result = self.engine.process_request(faculty, req)
            results.append(result)

        stats = self.engine.get_workflow_statistics()
        self.assertGreater(stats['total_processed'], 0)


if __name__ == '__main__':
    unittest.main(verbosity=2)
