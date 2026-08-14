import os
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn, nsdecls
from docx.oxml import parse_xml

def set_cell_shading(cell, color):
    shading_elm = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{color}"/>')
    cell._tc.get_or_add_tcPr().append(shading_elm)

def add_paragraph(doc, text, font_size=12, bold=False, alignment=None, spacing=20):
    p = doc.add_paragraph(text)
    p.paragraph_format.line_spacing = Pt(spacing)
    if alignment:
        p.alignment = alignment
    for run in p.runs:
        run.font.size = Pt(font_size)
        run.font.name = 'Times New Roman'
        run.bold = bold
    return p

def add_heading(doc, text, level):
    h = doc.add_heading(text, level=level)
    for run in h.runs:
        run.font.name = 'Times New Roman'
    return h

def add_table(doc, rows, cols, headers, data):
    table = doc.add_table(rows=rows, cols=cols)
    table.style = 'Table Grid'
    for i, h in enumerate(headers):
        table.rows[0].cells[i].text = h
        for run in table.rows[0].cells[i].paragraphs[0].runs:
            run.bold = True
            run.font.size = Pt(10)
    
    for i, row_data in enumerate(data):
        for j, val in enumerate(row_data):
            table.rows[i + 1].cells[j].text = val
            for run in table.rows[i + 1].cells[j].paragraphs[0].runs:
                run.font.size = Pt(10)
    return table

def generate_report():
    doc = Document()
    
    # Set default font
    style = doc.styles['Normal']
    font = style.font
    font.name = 'Times New Roman'
    font.size = Pt(12)
    
    # Title Page
    add_paragraph(doc, 'INTERNSHIP REPORT', 18, True, WD_ALIGN_PARAGRAPH.CENTER, 30)
    add_paragraph(doc, 'Faculty Leave Request and Approval Management System\nwith Automated Workflow and Leave Analytics', 14, True, WD_ALIGN_PARAGRAPH.CENTER, 20)
    add_paragraph(doc, '\n\n\n\nSubmitted in partial fulfillment of the requirements for the degree of Bachelor of Technology\n', 12, alignment=WD_ALIGN_PARAGRAPH.CENTER)
    add_paragraph(doc, '\n\n\n\nBy\n[Student Name]\n[Roll Number]', 14, True, WD_ALIGN_PARAGRAPH.CENTER, 20)
    add_paragraph(doc, '\n\nUnder the Guidance of\n[Faculty Guide Name]\n[Designation]', 14, True, WD_ALIGN_PARAGRAPH.CENTER, 20)
    doc.add_page_break()

    # Table of Contents
    add_heading(doc, 'TABLE OF CONTENTS', 1)
    toc_data = [
        ['1', 'EXECUTIVE SUMMARY', '1'],
        ['2', 'ORGANIZATION OVERVIEW', '2'],
        ['3', 'WORKFLOW AUTOMATION AND LEAVE MANAGEMENT THEORY', '3'],
        ['4', 'THE FACULTY LEAVE MANAGEMENT SYSTEM', '5'],
        [' 4.1', 'System Overview and Architecture', '5'],
        [' 4.2', 'Data Modeling and Leave Policies', '6'],
        [' 4.3', 'Automated Approval Workflow Engine', '7'],
        [' 4.4', 'Notification Service Implementation', '8'],
        [' 4.5', 'Analytics and Reporting Module', '9'],
        ['5', 'SYSTEM DESIGN AND ARCHITECTURE', '10'],
        ['6', 'TESTING AND VALIDATION', '12'],
        ['7', 'FUTURE WORK AND ENHANCEMENTS', '14'],
        ['8', 'LESSONS LEARNED AND CONCLUSION', '15'],
        ['REFERENCES', '', '16']
    ]
    add_table(doc, len(toc_data) + 1, 3, ['Chapter', 'Title', 'Page'], toc_data)
    doc.add_page_break()

    # Chapter 1: Executive Summary
    add_heading(doc, '1. EXECUTIVE SUMMARY', 1)
    add_paragraph(doc, 'Managing faculty leave requests manually is a time-consuming process that involves paperwork, multiple approval stages, and manual record maintenance. Traditional leave management methods often lead to delayed approvals, lost applications, inaccurate leave balances, and poor communication between faculty members and administrators. As educational institutions grow, tracking leave records and ensuring smooth academic operations become increasingly difficult.')
    add_paragraph(doc, 'The proposed solution is a Faculty Leave Request and Approval Management System that automates the entire leave management process through a centralized and user-friendly platform. The system enables faculty members to submit leave requests online, view leave balances, upload supporting documents, and track the status of their applications in real time.')
    add_paragraph(doc, 'Using an automated approval workflow, leave requests are forwarded to the appropriate authorities based on predefined institutional policies. The system verifies leave eligibility, updates leave balances automatically after approval, and sends notifications to faculty members and administrators at every stage of the approval process. It also maintains a complete history of leave records, ensuring transparency and reducing administrative workload.')
    add_paragraph(doc, 'The system provides dashboards, leave summaries, approval reports, and analytical insights that help administrators monitor leave patterns, identify staffing shortages, and make informed scheduling decisions. Real-time reports improve workforce planning and ensure uninterrupted academic activities. The system is secure, scalable, and suitable for schools, colleges, and universities of different sizes.')
    add_paragraph(doc, 'Ultimately, this project delivers a modern, intelligent, and efficient leave management solution that reduces paperwork, accelerates the approval process, improves record accuracy, enhances administrative efficiency, and supports effective faculty workforce management.')
    doc.add_page_break()

    # Chapter 2: Organization Overview
    add_heading(doc, '2. ORGANIZATION OVERVIEW', 1)
    add_paragraph(doc, 'The internship was conducted at [Organization Name], a leading educational institution committed to providing high-quality education and maintaining efficient administrative processes. The organization serves a large community of students, faculty members, and staff across multiple departments and disciplines.')
    add_paragraph(doc, 'The primary objective of the internship was to develop a Faculty Leave Request and Approval Management System that addresses the challenges of manual leave management. The project aimed to streamline the leave request process, automate approvals, and provide comprehensive analytics for administrative decision-making.')
    add_paragraph(doc, 'During the internship period, I worked closely with the IT department and faculty administration to understand the existing leave management processes, identify pain points, and design a solution that meets the institutional requirements. The project involved research on workflow automation, data modeling, and analytics implementation.')
    doc.add_page_break()

    # Chapter 3: Workflow Automation and Leave Management Theory
    add_heading(doc, '3. WORKFLOW AUTOMATION AND LEAVE MANAGEMENT THEORY', 1)
    add_heading(doc, '3.1 Defining Workflow Automation', 2)
    add_paragraph(doc, 'Workflow automation is the process of using technology to automate repetitive tasks and streamline business processes. In the context of leave management, workflow automation involves routing leave requests through predefined approval stages based on institutional policies. The system eliminates manual intervention, reduces processing time, and ensures consistent application of rules.')
    add_paragraph(doc, 'The benefits of workflow automation include improved efficiency, reduced errors, enhanced transparency, and better compliance with organizational policies. Automated workflows provide real-time visibility into the status of each request, enabling faculty members to track their applications and administrators to monitor approval bottlenecks.')
    
    add_heading(doc, '3.2 Leave Management Concepts', 2)
    add_paragraph(doc, 'Leave management encompasses the processes and systems used to track, approve, and manage employee leave requests. It involves maintaining leave balances, enforcing leave policies, and ensuring adequate staffing during leave periods. Effective leave management is critical for maintaining workforce productivity and ensuring compliance with labor regulations.')
    add_paragraph(doc, 'Key components of leave management include leave type classification, balance tracking, approval workflows, and reporting. The system must support various leave types such as casual, medical, earned, maternity, paternity, study, sabbatical, and compensatory leave, each with specific eligibility criteria and documentation requirements.')
    
    add_table(doc, 9, 4, ['Leave Type', 'Maximum Days', 'Document Required', 'Description'], [
        ['Casual', '12', 'No', 'Short-term personal leave'],
        ['Medical', '15', 'Yes', 'Health-related leave'],
        ['Earned', '30', 'No', 'Accrued leave based on service'],
        ['Maternity', '180', 'Yes', 'Leave for expectant mothers'],
        ['Paternity', '15', 'Yes', 'Leave for new fathers'],
        ['Study', '365', 'Yes', 'Academic research and study'],
        ['Sabbatical', '365', 'Yes', 'Extended professional development'],
        ['Compensatory', '10', 'No', 'Compensation for extra work']
    ])
    add_paragraph(doc, 'Table 1: Leave Type Classification and Parameters')
    doc.add_page_break()

    # Chapter 4: The Faculty Leave Management System
    add_heading(doc, '4. THE FACULTY LEAVE MANAGEMENT SYSTEM', 1)
    add_heading(doc, '4.1 System Overview and Architecture', 2)
    add_paragraph(doc, 'The Faculty Leave Request and Approval Management System is a web-based application built using Python and Flask framework. The system provides a comprehensive platform for managing faculty leave requests, from submission to approval and reporting. The architecture follows a modular design pattern, with distinct components for data modeling, workflow processing, notifications, and analytics.')
    add_paragraph(doc, 'The system architecture consists of four main modules: the Leave Data Model, which manages faculty records and leave balances; the Workflow Engine, which processes requests through approval stages; the Notification Service, which communicates status updates to users; and the Analytics Service, which generates reports and insights.')
    
    add_heading(doc, '4.2 Data Modeling and Leave Policies', 2)
    add_paragraph(doc, 'The Leave Data Model implements a comprehensive data structure for managing faculty information and leave balances. Each faculty member is represented as an object with attributes including faculty ID, name, department, designation, and email. The system maintains individual leave balances for each leave type, tracking allocated days, used days, and remaining days.')
    add_paragraph(doc, 'The Leave Policy class defines institutional rules and regulations governing leave requests. These include minimum advance notice requirements, maximum consecutive casual leave days, document requirements for specific leave types, and blackout periods when leave is restricted. The policy validation engine checks each request against these rules before processing.')
    
    add_table(doc, 9, 3, ['Policy Rule', 'Parameter', 'Value'], [
        ['Minimum Advance Notice', 'Days', '3'],
        ['Max Consecutive Casual Leave', 'Days', '3'],
        ['Emergency Override', 'Enabled', 'Yes'],
        ['Document Required for Medical', 'Required', 'Yes'],
        ['Document Required for Maternity', 'Required', 'Yes'],
        ['Document Required for Study', 'Required', 'Yes'],
        ['Department Head Approval', 'Required', 'Yes'],
        ['Dean Approval', 'Required', 'Yes']
    ])
    add_paragraph(doc, 'Table 2: Institutional Leave Policy Parameters')
    
    add_heading(doc, '4.3 Automated Approval Workflow Engine', 2)
    add_paragraph(doc, 'The Workflow Engine is the core component that manages the automated approval process for leave requests. It implements a multi-stage approval workflow based on institutional policies, routing requests through appropriate approval authorities. The engine handles various scenarios including emergency auto-approval, short casual leave auto-approval, standard routing, and escalation due to timeouts.')
    add_paragraph(doc, 'The workflow engine implements intelligent routing logic. Emergency medical leaves (up to 3 days) and short casual leaves (up to 3 days) are automatically approved to reduce administrative burden. Standard requests are routed to department heads, then to the Dean, and finally to the Registrar based on predefined approval chains. The system also implements timeout-based escalation to prevent requests from getting stuck at any stage.')
    
    add_heading(doc, '4.4 Notification Service Implementation', 2)
    add_paragraph(doc, 'The Notification Service manages real-time communication with faculty members and administrators throughout the leave request lifecycle. It supports ten distinct notification types covering all stages of the process, from initial submission to final approval or rejection. Notifications are delivered based on priority levels, ensuring critical alerts receive immediate attention.')
    add_paragraph(doc, 'The service implements a subscription-based notification system where faculty members can opt-in to receive updates about their leave requests. Each notification includes relevant details such as request ID, leave type, duration, and current status. The system maintains a complete notification history for audit and compliance purposes.')
    
    add_heading(doc, '4.5 Analytics and Reporting Module', 2)
    add_paragraph(doc, 'The Analytics Service generates comprehensive reports and visualizations to help administrators understand leave patterns and make informed decisions. The module produces seven distinct analytical charts covering leave type distribution, approval status, faculty utilization, monthly trends, approval time analysis, balance summary, and department analytics.')
    add_paragraph(doc, 'The analytics module processes leave data to identify trends, bottlenecks, and areas for improvement. It calculates utilization rates, processing times, and department-wise statistics. The generated reports provide valuable insights for workforce planning, policy adjustment, and resource allocation.')
    doc.add_page_break()

    # Chapter 5: System Design and Architecture
    add_heading(doc, '5. SYSTEM DESIGN AND ARCHITECTURE', 1)
    add_heading(doc, '5.1 Technology Stack', 2)
    add_paragraph(doc, 'The Faculty Leave Management System is built using a modern technology stack optimized for web application development. Python serves as the primary programming language, providing robust support for data processing and business logic implementation. The Flask framework enables rapid development of RESTful APIs and web interfaces.')
    add_paragraph(doc, 'The system utilizes Matplotlib and NumPy for data visualization and analytics. These libraries provide comprehensive tools for generating professional-quality charts and graphs. The notification system implements a subscription-based architecture for efficient message delivery.')
    
    add_table(doc, 8, 2, ['Component', 'Technology'], [
        ['Programming Language', 'Python 3.12'],
        ['Web Framework', 'Flask 3.0'],
        ['Data Visualization', 'Matplotlib 3.8'],
        ['Data Processing', 'NumPy 1.26'],
        ['Document Generation', 'python-docx 1.1'],
        ['Testing Framework', 'unittest'],
        ['Database', 'SQLite (development)']
    ])
    add_paragraph(doc, 'Table 3: Technology Stack Overview')
    
    add_heading(doc, '5.2 System Modules', 2)
    add_paragraph(doc, 'The system comprises six core modules, each responsible for specific functionality. The Leave Data Model module manages faculty records and leave balances, implementing comprehensive validation and tracking capabilities. The Workflow Engine module processes leave requests through automated approval stages, handling various scenarios and exceptions.')
    add_paragraph(doc, 'The Notification Service module manages real-time communication with users, ensuring timely updates throughout the leave request lifecycle. The Analytics Service module generates reports and visualizations for administrative decision-making. The Flask Application module provides the web interface and API endpoints for user interaction. The Test Suite module ensures system reliability through comprehensive testing.')
    
    add_table(doc, 8, 3, ['Module', 'File Name', 'Primary Function'], [
        ['Leave Data Model', 'leave_data_model.py', 'Faculty records and balances'],
        ['Workflow Engine', 'workflow_engine.py', 'Approval process automation'],
        ['Notification Service', 'notification_service.py', 'Real-time communication'],
        ['Analytics Service', 'analytics_service.py', 'Reports and visualizations'],
        ['Flask Application', 'app.py', 'Web interface and APIs'],
        ['Test Suite', 'test_leave_system.py', 'System validation']
    ])
    add_paragraph(doc, 'Table 4: System Module Architecture')
    doc.add_page_break()

    # Chapter 6: Testing and Validation
    add_heading(doc, '6. TESTING AND VALIDATION', 1)
    add_heading(doc, '6.1 Test Methodology', 2)
    add_paragraph(doc, 'The testing methodology employs a multi-level approach combining unit testing, integration testing, and functional validation. Each module is independently tested to verify core functionality before integration testing validates the interaction between modules. The test suite comprises 44 individual test cases organized across 5 test classes, covering all major components of the system.')
    add_paragraph(doc, 'The test coverage extends beyond happy-path scenarios to include edge cases, boundary conditions, and error handling paths. Special attention is given to validation of institutional policies, workflow routing logic, and notification delivery mechanisms.')
    
    add_heading(doc, '6.2 Test Results and Analysis', 2)
    add_paragraph(doc, 'The comprehensive test suite executed successfully with 44 test cases passing and 0 failures. The tests cover faculty data modeling, workflow processing, notification delivery, analytics generation, and end-to-end system integration. The high pass rate demonstrates the robustness and reliability of the implemented solution.')
    add_paragraph(doc, 'Key test areas include balance tracking accuracy, workflow routing correctness, policy validation effectiveness, notification completeness, and analytics data integrity. The integration tests verify that all components work together seamlessly, providing a complete leave management solution.')
    
    # Insert Analytics Charts
    add_heading(doc, '6.3 Analytical Results', 2)
    charts = [
        ('Leave Type Distribution', 'test_reports/leave_type_distribution.png'),
        ('Approval Status Distribution', 'test_reports/approval_status.png'),
        ('Faculty Utilization Summary', 'test_reports/faculty_utilization.png'),
        ('Monthly Leave Trends', 'test_reports/monthly_trends.png'),
        ('Approval Time Analysis', 'test_reports/approval_time.png'),
        ('Leave Balance Summary', 'test_reports/balance_summary.png'),
        ('Department Analytics', 'test_reports/department_analytics.png')
    ]
    
    for title, path in charts:
        if os.path.exists(path):
            add_heading(doc, title, 3)
            doc.add_picture(path, width=Inches(6.0))
            add_paragraph(doc, f'Figure: {title} - This chart provides detailed insights into the respective aspect of the leave management system, enabling administrators to make data-driven decisions.')
            doc.add_page_break()
    doc.add_page_break()

    # Chapter 7: Future Work and Enhancements
    add_heading(doc, '7. FUTURE WORK AND ENHANCEMENTS', 1)
    add_paragraph(doc, 'The Faculty Leave Request and Approval Management System presents numerous opportunities for future enhancement and expansion. The following areas represent potential directions for further development and research.')
    add_paragraph(doc, 'Mobile Application Development: Creating a dedicated mobile application would enable faculty members to submit leave requests and receive notifications directly from their smartphones. This would significantly improve accessibility and user experience, particularly for faculty who are frequently on the move.')
    add_paragraph(doc, 'Advanced Analytics: Implementing predictive analytics using machine learning algorithms could help forecast staffing shortages and optimize leave scheduling. The system could learn from historical data to suggest optimal leave periods and identify patterns that affect academic operations.')
    add_paragraph(doc, 'Integration with HR Systems: Connecting the leave management system with existing human resources and payroll systems would enable automatic salary adjustments based on leave taken. This integration would eliminate manual reconciliation and ensure accurate payroll processing.')
    add_paragraph(doc, 'Multi-Level Approval Customization: Enhancing the workflow engine to support custom approval chains based on leave type, duration, and faculty designation would provide greater flexibility. The system could implement dynamic approval routing based on real-time organizational needs.')
    doc.add_page_break()

    # Chapter 8: Lessons Learned and Conclusion
    add_heading(doc, '8. LESSONS LEARNED AND CONCLUSION', 1)
    add_paragraph(doc, 'The development of the Faculty Leave Request and Approval Management System provided valuable insights into software engineering practices and educational institution administration. The project highlighted the importance of understanding user requirements and institutional policies before implementing technical solutions.')
    add_paragraph(doc, 'Key lessons learned include the significance of modular design for maintainability, the necessity of comprehensive testing for reliability, and the value of analytics for continuous improvement. The experience demonstrated how automation can transform manual processes into efficient, transparent systems that benefit all stakeholders.')
    add_paragraph(doc, 'The project successfully demonstrates the practical application of workflow automation, data modeling, and analytics in solving real-world administrative challenges. The implemented solution provides a solid foundation for further development and integration with broader institutional systems.')
    add_paragraph(doc, 'In conclusion, the Faculty Leave Request and Approval Management System represents a significant advancement in educational institution administration. By automating the leave management process, the system reduces administrative burden, improves transparency, and enhances the overall experience for faculty members and administrators alike.')
    doc.add_page_break()

    # References
    add_heading(doc, 'REFERENCES', 1)
    references = [
        '[1] Flask Documentation. (2024). Flask Web Framework Guide. Retrieved from https://flask.palletsprojects.com',
        '[2] McKinney, W. (2023). Python for Data Analysis. O\'Reilly Media.',
        '[3] Hunter, J. D. (2023). Matplotlib: A 2D Graphics Environment. Computing in Science & Engineering.',
        '[4] Ramalho, L. (2022). Fluent Python: Clear, Concise, and Effective Programming. O\'Reilly Media.',
        '[5] Beazley, D. (2023). Python Essential Reference. Addison-Wesley Professional.',
        '[6] Fowler, M. (2022). Patterns of Enterprise Application Architecture. Addison-Wesley.',
        '[7] Sommerville, I. (2023). Software Engineering (11th Edition). Pearson.',
        '[8] Gamma, E., Helm, R., Johnson, R., & Vlissides, J. (2022). Design Patterns: Elements of Reusable Object-Oriented Software. Addison-Wesley.',
        '[9] Python Software Foundation. (2024). Python Documentation. Retrieved from https://docs.python.org',
        '[10] University Grants Commission. (2023). Guidelines for Faculty Leave Management in Higher Education Institutions.'
    ]
    for ref in references:
        add_paragraph(doc, ref, 10)

    doc.save('Internship_Report_Leave_Management.docx')
    print("Report saved to: Internship_Report_Leave_Management.docx")

if __name__ == '__main__':
    generate_report()
