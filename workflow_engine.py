"""
Automated Approval Workflow Engine - Manages the multi-level approval
process for faculty leave requests based on institutional policies.
"""
from datetime import datetime
from leave_data_model import LeaveRequest, LeavePolicy, LeaveType


class WorkflowEngine:
    """Manages the automated approval workflow for leave requests."""

    def __init__(self, policy=None):
        self.policy = policy or LeavePolicy()
        self._workflow_log = []
        self._escalation_rules = {
            'department_head_timeout': 48,  # hours
            'dean_timeout': 72,
            'auto_approve_threshold': 3,  # days
        }

    def process_request(self, faculty, request):
        """Process a new leave request through the workflow."""
        # Step 1: Validate against policies
        validation = self.policy.validate_request(faculty, request)
        if not validation['valid']:
            request.reject('System', f'Validation failed: {", ".join(validation["issues"])}')
            self._log_workflow(request.request_id, 'validation_failed',
                               validation['issues'])
            return {'status': 'rejected', 'reasons': validation['issues']}

        # Step 2: Check if emergency leave
        if (request.leave_type == LeaveType.MEDICAL
                and request.days_requested <= 3):
            request.advance_workflow('auto_approved_emergency')
            request.advance_workflow('auto_approved_emergency')
            request.advance_workflow('auto_approved_emergency')
            self._log_workflow(request.request_id, 'auto_approved',
                               'Emergency medical leave - auto approved')
            return {'status': 'approved', 'method': 'emergency_auto'}

        # Step 3: Check if short casual leave
        if (request.leave_type == LeaveType.CASUAL
                and request.days_requested <= self._escalation_rules['auto_approve_threshold']):
            request.advance_workflow('auto_approved_casual')
            request.advance_workflow('auto_approved_casual')
            request.advance_workflow('auto_approved_casual')
            self._log_workflow(request.request_id, 'auto_approved',
                               'Short casual leave - auto approved')
            return {'status': 'approved', 'method': 'casual_auto'}

        # Step 4: Route to department head
        approver = self.policy.get_approver(faculty, request.status)
        if approver:
            request.advance_workflow(approver.get('name', 'Unknown'))
            self._log_workflow(request.request_id, 'routed_to',
                               f"Department Head: {approver.get('name')}")
            return {'status': 'pending', 'next_approver': approver}

        return {'status': 'error', 'message': 'No approver found'}

    def escalate_request(self, request):
        """Escalate a request to the next level due to timeout."""
        current = request.status
        next_stage = LeaveRequest.STATUS_WORKFLOW.get(current)
        if next_stage is None:
            return False
        request.status = next_stage
        self._log_workflow(request.request_id, 'escalated',
                           f'Escalated from {current} to {next_stage}')
        return True

    def check_timeout(self, request):
        """Check if a request has timed out at its current stage."""
        hours_waiting = (datetime.now() - request.last_updated).total_seconds() / 3600

        if request.status == LeaveRequest.DEPARTMENT_HEAD:
            return hours_waiting > self._escalation_rules['department_head_timeout']
        elif request.status == LeaveRequest.DEAN:
            return hours_waiting > self._escalation_rules['dean_timeout']
        return False

    def get_workflow_statistics(self):
        """Get statistics about workflow processing."""
        stats = {
            'total_processed': len(self._workflow_log),
            'auto_approved': 0,
            'manual_approved': 0,
            'rejected': 0,
            'escalated': 0,
        }
        for entry in self._workflow_log:
            if entry['action'] == 'auto_approved':
                stats['auto_approved'] += 1
            elif entry['action'] == 'routed_to':
                stats['manual_approved'] += 1
            elif entry['action'] == 'validation_failed':
                stats['rejected'] += 1
            elif entry['action'] == 'escalated':
                stats['escalated'] += 1
        return stats

    def _log_workflow(self, request_id, action, details):
        """Log a workflow event."""
        self._workflow_log.append({
            'request_id': request_id,
            'action': action,
            'details': details,
            'timestamp': datetime.now(),
        })

    def get_approval_time_analysis(self, requests):
        """Analyze approval processing times."""
        approval_times = []
        pending_count = 0

        for req in requests:
            if req.status == LeaveRequest.APPROVED:
                elapsed = (req.last_updated - req.created_at).total_seconds()
                approval_times.append({
                    'request_id': req.request_id,
                    'faculty_name': req.faculty_name,
                    'leave_type': req.leave_type,
                    'days': req.days_requested,
                    'approval_time_hours': round(elapsed / 3600, 1),
                })
            elif req.status not in [LeaveRequest.REJECTED, LeaveRequest.CANCELLED]:
                pending_count += 1

        if approval_times:
            avg_time = sum(a['approval_time_hours'] for a in approval_times) / len(approval_times)
        else:
            avg_time = 0

        return {
            'approved_requests': approval_times,
            'average_approval_time_hours': avg_time,
            'pending_requests': pending_count,
            'total_requests': len(requests),
        }
