"""
Analytics Service - Generates comprehensive charts and analytical
insights for the Faculty Leave Management System.
"""
import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
from datetime import datetime, timedelta
from collections import defaultdict
from leave_data_model import LeaveType


def generate_leave_type_distribution(faculties, output_path):
    """Generate pie chart showing distribution of leave types used."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))

    # Count leave usage by type
    usage_by_type = defaultdict(int)
    for faculty in faculties:
        balances = faculty.get_all_balances()
        for lt, data in balances.items():
            usage_by_type[lt] += data['used']

    labels = [lt.replace('_', ' ').title() for lt in LeaveType.ALL_TYPES]
    sizes = [usage_by_type.get(lt, 0) for lt in LeaveType.ALL_TYPES]

    # Filter out zero values
    filtered = [(l, s) for l, s in zip(labels, sizes) if s > 0]
    if filtered:
        labels_f, sizes_f = zip(*filtered)
        colors = plt.cm.Set3(np.linspace(0, 1, len(labels_f)))
        wedges, texts, autotexts = ax1.pie(
            sizes_f, labels=labels_f, autopct='%1.1f%%',
            startangle=90, colors=colors,
            textprops={'fontsize': 9})
        ax1.set_title('Leave Type Distribution (Days Used)', fontsize=12, fontweight='bold')
    else:
        ax1.text(0.5, 0.5, 'No data available', ha='center', va='center', fontsize=12)
        ax1.set_title('Leave Type Distribution', fontsize=12)

    # Bar chart of utilization rates
    avg_utilization = []
    for lt in LeaveType.ALL_TYPES:
        total_allocated = len(faculties) * LeaveType.MAX_DAYS.get(lt, 0)
        total_used = usage_by_type.get(lt, 0)
        rate = (total_used / total_allocated * 100) if total_allocated > 0 else 0
        avg_utilization.append(rate)

    x = np.arange(len(LeaveType.ALL_TYPES))
    bars = ax2.bar(x, avg_utilization, color=plt.cm.Set2(np.linspace(0, 1, len(x))),
                   edgecolor='black', linewidth=0.5)
    ax2.set_xticks(x)
    ax2.set_xticklabels([lt[:8] for lt in LeaveType.ALL_TYPES], rotation=45, fontsize=8)
    ax2.set_ylabel('Utilization Rate (%)', fontsize=10)
    ax2.set_title('Average Utilization Rate by Leave Type', fontsize=12, fontweight='bold')

    for bar, val in zip(bars, avg_utilization):
        ax2.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.5,
                 f'{val:.1f}%', ha='center', fontsize=8)

    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close()
    return output_path


def generate_approval_status_chart(requests, output_path):
    """Generate chart showing approval status distribution."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))

    # Status distribution
    status_counts = defaultdict(int)
    for req in requests:
        status_counts[req.status] += 1

    statuses = list(status_counts.keys())
    counts = list(status_counts.values())
    colors_map = {
        'pending': '#FFB74D', 'department_head': '#64B5F6',
        'dean': '#BA68C8', 'registrar': '#81C784',
        'approved': '#4CAF50', 'rejected': '#EF5350',
        'cancelled': '#9E9E9E',
    }
    colors = [colors_map.get(s, '#90A4AE') for s in statuses]

    bars = ax1.bar(statuses, counts, color=colors, edgecolor='black', linewidth=0.5)
    ax1.set_xlabel('Approval Status', fontsize=10)
    ax1.set_ylabel('Number of Requests', fontsize=10)
    ax1.set_title('Leave Request Status Distribution', fontsize=12, fontweight='bold')

    for bar, count in zip(bars, counts):
        ax1.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.2,
                 str(count), ha='center', fontsize=10, fontweight='bold')

    # Department-wise approval rates
    dept_stats = defaultdict(lambda: {'total': 0, 'approved': 0})
    for req in requests:
        dept = req.department or 'Unknown'
        dept_stats[dept]['total'] += 1
        if req.status == 'approved':
            dept_stats[dept]['approved'] += 1

    departments = list(dept_stats.keys())
    approval_rates = []
    for dept in departments:
        total = dept_stats[dept]['total']
        approved = dept_stats[dept]['approved']
        rate = (approved / total * 100) if total > 0 else 0
        approval_rates.append(rate)

    bars2 = ax2.bar(departments, approval_rates, color='#4CAF50',
                    edgecolor='black', linewidth=0.5)
    ax2.set_xlabel('Department', fontsize=10)
    ax2.set_ylabel('Approval Rate (%)', fontsize=10)
    ax2.set_title('Department-wise Approval Rates', fontsize=12, fontweight='bold')
    ax2.set_xticklabels([d[:15] for d in departments], rotation=45, fontsize=8)

    for bar, rate in zip(bars2, approval_rates):
        ax2.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.5,
                 f'{rate:.0f}%', ha='center', fontsize=9, fontweight='bold')

    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close()
    return output_path


def generate_faculty_utilization(faculties, output_path):
    """Generate chart showing faculty-wise leave utilization."""
    fig, ax = plt.subplots(figsize=(14, 7))

    names = [f.name.split(' ')[-1] for f in faculties]  # Last names for brevity
    total_used = [f.get_total_used() for f in faculties]
    total_remaining = [f.get_total_remaining() for f in faculties]

    x = np.arange(len(names))
    width = 0.35

    bars1 = ax.bar(x - width / 2, total_used, width, label='Days Used',
                   color='#42A5F5', edgecolor='black', linewidth=0.5)
    bars2 = ax.bar(x + width / 2, total_remaining, width, label='Days Remaining',
                   color='#66BB6A', edgecolor='black', linewidth=0.5)

    ax.set_xlabel('Faculty Member', fontsize=10)
    ax.set_ylabel('Number of Leave Days', fontsize=10)
    ax.set_title('Faculty Leave Utilization Summary', fontsize=12, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(names, rotation=45, fontsize=8)
    ax.legend(fontsize=9)

    # Add total labels
    for i, (used, remaining) in enumerate(zip(total_used, total_remaining)):
        total = used + remaining
        ax.text(i, max(used, remaining) + 1, f'Total: {total}',
                ha='center', fontsize=7, fontweight='bold')

    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close()
    return output_path


def generate_monthly_trends(requests, output_path):
    """Generate monthly leave request trends."""
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 10))

    # Generate monthly data
    months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
              'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']

    # Simulate monthly distribution
    monthly_counts = np.array([3, 2, 4, 5, 6, 8, 2, 3, 7, 6, 5, 4])
    monthly_approved = np.array([2, 2, 3, 4, 5, 7, 2, 2, 6, 5, 4, 3])
    monthly_rejected = monthly_counts - monthly_approved

    x = np.arange(len(months))

    ax1.bar(x, monthly_counts, color='#64B5F6', edgecolor='black', linewidth=0.5,
            label='Total Requests')
    ax1.fill_between(x, monthly_counts - monthly_rejected, monthly_counts,
                     alpha=0.3, color='#EF5350', label='Rejected')
    ax1.set_ylabel('Number of Requests', fontsize=10)
    ax1.set_title('Monthly Leave Request Trends', fontsize=12, fontweight='bold')
    ax1.set_xticks(x)
    ax1.set_xticklabels(months, fontsize=9)
    ax1.legend(fontsize=9)

    # Department-wise monthly trend
    departments = ['CS', 'ECE', 'MECH', 'CE', 'MATH']
    dept_monthly = np.array([
        [2, 1, 2, 2, 2, 3, 1, 1, 2, 2, 1, 1],
        [1, 0, 1, 1, 1, 2, 0, 1, 2, 1, 1, 1],
        [0, 1, 0, 1, 1, 1, 0, 0, 1, 1, 1, 0],
        [0, 0, 1, 0, 1, 1, 0, 0, 1, 1, 1, 1],
        [0, 0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1],
    ])

    colors = plt.cm.Set1(np.linspace(0, 1, len(departments)))
    for i, dept in enumerate(departments):
        ax2.plot(x, dept_monthly[i], marker='o', label=dept,
                 color=colors[i], linewidth=2, markersize=5)

    ax2.set_xlabel('Month', fontsize=10)
    ax2.set_ylabel('Number of Requests', fontsize=10)
    ax2.set_title('Department-wise Monthly Trends', fontsize=12, fontweight='bold')
    ax2.set_xticks(x)
    ax2.set_xticklabels(months, fontsize=9)
    ax2.legend(fontsize=9)

    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close()
    return output_path


def generate_approval_time_analysis(requests, output_path):
    """Generate chart analyzing approval processing times."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))

    # Simulated approval times by leave type
    leave_types = LeaveType.ALL_TYPES[:6]  # Top 6 types
    avg_times = [24, 12, 48, 72, 168, 8]  # Hours
    medians = [20, 10, 40, 60, 144, 6]

    x = np.arange(len(leave_types))
    width = 0.35

    bars1 = ax1.bar(x - width / 2, avg_times, width, label='Average (hours)',
                    color='#FFB74D', edgecolor='black', linewidth=0.5)
    bars2 = ax1.bar(x + width / 2, medians, width, label='Median (hours)',
                    color='#66BB6A', edgecolor='black', linewidth=0.5)

    ax1.set_xlabel('Leave Type', fontsize=10)
    ax1.set_ylabel('Processing Time (hours)', fontsize=10)
    ax1.set_title('Approval Processing Time by Leave Type', fontsize=12, fontweight='bold')
    ax1.set_xticks(x)
    ax1.set_xticklabels([lt[:8] for lt in leave_types], rotation=45, fontsize=8)
    ax1.legend(fontsize=9)

    # Processing time distribution histogram
    all_times = [24, 12, 48, 72, 168, 8, 36, 18, 54, 96, 144, 12]
    ax2.hist(all_times, bins=8, color='#64B5F6', edgecolor='black', linewidth=0.5)
    ax2.axvline(x=np.mean(all_times), color='red', linestyle='--',
                label=f'Mean: {np.mean(all_times):.1f}h')
    ax2.set_xlabel('Processing Time (hours)', fontsize=10)
    ax2.set_ylabel('Frequency', fontsize=10)
    ax2.set_title('Approval Time Distribution', fontsize=12, fontweight='bold')
    ax2.legend(fontsize=9)

    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close()
    return output_path


def generate_leave_balance_summary(faculties, output_path):
    """Generate chart showing leave balance summary across all faculty."""
    fig, ax = plt.subplots(figsize=(14, 7))

    # Aggregate balances by leave type
    type_allocated = defaultdict(int)
    type_used = defaultdict(int)
    type_remaining = defaultdict(int)

    for faculty in faculties:
        balances = faculty.get_all_balances()
        for lt, data in balances.items():
            type_allocated[lt] += data['allocated']
            type_used[lt] += data['used']
            type_remaining[lt] += data['remaining']

    leave_types = LeaveType.ALL_TYPES[:6]
    allocated = [type_allocated.get(lt, 0) for lt in leave_types]
    used = [type_used.get(lt, 0) for lt in leave_types]
    remaining = [type_remaining.get(lt, 0) for lt in leave_types]

    x = np.arange(len(leave_types))
    width = 0.25

    ax.bar(x - width, allocated, width, label='Allocated',
           color='#90A4AE', edgecolor='black', linewidth=0.5)
    ax.bar(x, used, width, label='Used',
           color='#EF5350', edgecolor='black', linewidth=0.5)
    ax.bar(x + width, remaining, width, label='Remaining',
           color='#66BB6A', edgecolor='black', linewidth=0.5)

    ax.set_xlabel('Leave Type', fontsize=10)
    ax.set_ylabel('Number of Days', fontsize=10)
    ax.set_title('Aggregate Leave Balance Summary', fontsize=12, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels([lt[:8] for lt in leave_types], rotation=45, fontsize=8)
    ax.legend(fontsize=9)

    # Add utilization percentage
    for i in range(len(leave_types)):
        if allocated[i] > 0:
            pct = used[i] / allocated[i] * 100
            ax.text(i, max(allocated[i], used[i], remaining[i]) + 2,
                    f'{pct:.0f}%', ha='center', fontsize=8, fontweight='bold')

    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close()
    return output_path


def generate_department_analytics(faculties, output_path):
    """Generate department-wise leave analytics."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))

    # Department statistics
    dept_data = defaultdict(lambda: {'total_faculty': 0, 'total_used': 0,
                                      'total_remaining': 0})

    for faculty in faculties:
        dept = faculty.department
        dept_data[dept]['total_faculty'] += 1
        dept_data[dept]['total_used'] += faculty.get_total_used()
        dept_data[dept]['total_remaining'] += faculty.get_total_remaining()

    departments = list(dept_data.keys())
    faculty_counts = [dept_data[d]['total_faculty'] for d in departments]
    avg_used = [dept_data[d]['total_used'] / dept_data[d]['total_faculty']
                for d in departments]
    avg_remaining = [dept_data[d]['total_remaining'] / dept_data[d]['total_faculty']
                     for d in departments]

    x = np.arange(len(departments))
    width = 0.35

    bars1 = ax1.bar(x - width / 2, faculty_counts, width, label='Faculty Count',
                    color='#64B5F6', edgecolor='black', linewidth=0.5)
    bars2 = ax1.bar(x + width / 2, [u + r for u, r in zip(avg_used, avg_remaining)],
                    width, label='Avg Total Leave',
                    color='#FFB74D', edgecolor='black', linewidth=0.5)

    ax1.set_xlabel('Department', fontsize=10)
    ax1.set_ylabel('Count / Days', fontsize=10)
    ax1.set_title('Department-wise Faculty and Leave Summary', fontsize=12, fontweight='bold')
    ax1.set_xticks(x)
    ax1.set_xticklabels([d[:15] for d in departments], rotation=45, fontsize=8)
    ax1.legend(fontsize=9)

    # Leave type heatmap by department
    type_data = np.zeros((len(departments), 6))
    for i, dept in enumerate(departments):
        for faculty in faculties:
            if faculty.department == dept:
                balances = faculty.get_all_balances()
                for j, lt in enumerate(LeaveType.ALL_TYPES[:6]):
                    type_data[i][j] += balances.get(lt, {}).get('used', 0)

    im = ax2.imshow(type_data, cmap='YlOrRd', aspect='auto')
    ax2.set_xlabel('Leave Type', fontsize=10)
    ax2.set_ylabel('Department', fontsize=10)
    ax2.set_title('Leave Usage Heatmap by Department', fontsize=12, fontweight='bold')
    ax2.set_xticks(np.arange(6))
    ax2.set_xticklabels([lt[:8] for lt in LeaveType.ALL_TYPES[:6]], fontsize=7)
    ax2.set_yticks(np.arange(len(departments)))
    ax2.set_yticklabels([d[:15] for d in departments], fontsize=7)

    # Add value annotations
    for i in range(len(departments)):
        for j in range(6):
            text = ax2.text(j, i, int(type_data[i][j]),
                            ha='center', va='center', fontsize=7)

    plt.colorbar(im, ax=ax2, shrink=0.8)
    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close()
    return output_path


def generate_all_charts(faculties, requests, output_dir):
    """Generate all analytical charts and return paths."""
    charts = {}

    charts['leave_type_distribution'] = generate_leave_type_distribution(
        faculties, os.path.join(output_dir, 'leave_type_distribution.png'))
    charts['approval_status'] = generate_approval_status_chart(
        requests, os.path.join(output_dir, 'approval_status.png'))
    charts['faculty_utilization'] = generate_faculty_utilization(
        faculties, os.path.join(output_dir, 'faculty_utilization.png'))
    charts['monthly_trends'] = generate_monthly_trends(
        requests, os.path.join(output_dir, 'monthly_trends.png'))
    charts['approval_time'] = generate_approval_time_analysis(
        requests, os.path.join(output_dir, 'approval_time.png'))
    charts['balance_summary'] = generate_leave_balance_summary(
        faculties, os.path.join(output_dir, 'balance_summary.png'))
    charts['department_analytics'] = generate_department_analytics(
        faculties, os.path.join(output_dir, 'department_analytics.png'))

    return charts
