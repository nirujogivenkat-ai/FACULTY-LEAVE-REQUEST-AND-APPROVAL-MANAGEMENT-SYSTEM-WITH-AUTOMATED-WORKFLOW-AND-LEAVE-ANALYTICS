"""
Notification Service - Manages real-time notifications for faculty
members and administrators at every stage of the leave process.
"""
from datetime import datetime
from collections import defaultdict


class NotificationService:
    """Manages notifications for the leave management system."""

    NOTIFICATION_TYPES = {
        'request_submitted': 'Leave request submitted',
        'routed_to_approver': 'Request forwarded to approver',
        'approval_received': 'Approval received from approver',
        'request_approved': 'Leave request approved',
        'request_rejected': 'Leave request rejected',
        'request_cancelled': 'Leave request cancelled',
        'balance_updated': 'Leave balance updated',
        'escalation_alert': 'Request escalated to next level',
        'deadline_reminder': 'Leave period ending soon',
        'document_required': 'Supporting document required',
    }

    def __init__(self):
        self._notifications = []
        self._subscribers = defaultdict(list)
        self._notification_stats = defaultdict(int)

    def send_notification(self, recipient_id, recipient_name,
                          notification_type, message, priority='normal'):
        """Send a notification to a specific recipient."""
        notification = {
            'id': f'N{len(self._notifications) + 1:04d}',
            'recipient_id': recipient_id,
            'recipient_name': recipient_name,
            'type': notification_type,
            'message': message,
            'priority': priority,
            'timestamp': datetime.now(),
            'read': False,
        }
        self._notifications.append(notification)
        self._notification_stats[notification_type] += 1

        # Also store in subscriber list
        if recipient_id in self._subscribers:
            self._subscribers[recipient_id].append(notification)

        return notification

    def subscribe(self, faculty_id):
        """Subscribe a faculty member to notifications."""
        if faculty_id not in self._subscribers:
            self._subscribers[faculty_id] = []

    def get_notifications(self, faculty_id=None):
        """Get notifications for a specific faculty or all."""
        if faculty_id and faculty_id in self._subscribers:
            return self._subscribers[faculty_id]
        return self._notifications

    def get_statistics(self):
        """Get notification statistics."""
        stats = {
            'total_sent': len(self._notifications),
            'by_type': dict(self._notification_stats),
            'by_priority': defaultdict(int),
            'unread_count': 0,
        }
        for notif in self._notifications:
            stats['by_priority'][notif['priority']] += 1
            if not notif['read']:
                stats['unread_count'] += 1
        stats['by_priority'] = dict(stats['by_priority'])
        return stats

    def generate_leave_notifications(self, faculty, request, workflow_result):
        """Generate appropriate notifications based on workflow result."""
        status = workflow_result.get('status', 'unknown')

        # Notification to faculty
        if status == 'pending':
            self.send_notification(
                faculty.faculty_id, faculty.name,
                'request_submitted',
                f'Your {request.leave_type} leave request ({request.request_id}) '
                f'for {request.days_requested} days has been submitted and forwarded '
                f'to {workflow_result.get("next_approver", {}).get("name", "Department Head")}.',
                'normal'
            )

        elif status == 'approved':
            method = workflow_result.get('method', 'standard')
            self.send_notification(
                faculty.faculty_id, faculty.name,
                'request_approved',
                f'Your {request.leave_type} leave request ({request.request_id}) '
                f'for {request.days_requested} days has been approved. '
                f'(Method: {method})',
                'normal'
            )

        elif status == 'rejected':
            self.send_notification(
                faculty.faculty_id, faculty.name,
                'request_rejected',
                f'Your leave request ({request.request_id}) has been rejected. '
                f'Reasons: {", ".join(workflow_result.get("reasons", []))}',
                'high'
            )

        # Notification to approver
        if status == 'pending':
            approver = workflow_result.get('next_approver', {})
            if approver:
                self.send_notification(
                    approver.get('id', 'approver'),
                    approver.get('name', 'Department Head'),
                    'routed_to_approver',
                    f'Leave request ({request.request_id}) from {faculty.name} '
                    f'is pending your approval. Type: {request.leave_type}, '
                    f'Days: {request.days_requested}',
                    'high'
                )

    def generate_sample_notifications(self):
        """Generate sample notifications for demonstration."""
        samples = [
            ('F001', 'Dr. Rajesh Kumar', 'request_submitted',
             'Your casual leave request (LR001) for 2 days has been submitted.', 'normal'),
            ('F002', 'Dr. Priya Sharma', 'request_approved',
             'Your medical leave request (LR002) for 3 days has been approved.', 'normal'),
            ('F003', 'Dr. Amit Patel', 'routed_to_approver',
             'Leave request (LR003) from Dr. Amit Patel is pending your approval.', 'high'),
            ('F004', 'Dr. Sneha Reddy', 'balance_updated',
             'Your leave balance has been updated: Earned - 28 remaining.', 'low'),
            ('F005', 'Prof. Vikram Singh', 'request_rejected',
             'Your study leave request (LR005) has been rejected: Document required.', 'high'),
            ('F006', 'Dr. Kavita Mehta', 'escalation_alert',
             'Leave request (LR006) has been escalated to Dean for approval.', 'high'),
            ('F007', 'Dr. Suresh Joshi', 'deadline_reminder',
             'Your leave period ends in 2 days. Please plan your return.', 'normal'),
            ('F008', 'Dr. Anjali Desai', 'document_required',
             'Please upload medical certificate for your medical leave request.', 'high'),
            ('F009', 'Prof. Manoj Gupta', 'request_approved',
             'Your sabbatical leave request (LR009) has been approved by all authorities.', 'normal'),
            ('F010', 'Dr. Neha Kapoor', 'request_cancelled',
             'Your leave request (LR010) has been cancelled as per your request.', 'normal'),
        ]

        for data in samples:
            self.send_notification(*data)

        return len(samples)
