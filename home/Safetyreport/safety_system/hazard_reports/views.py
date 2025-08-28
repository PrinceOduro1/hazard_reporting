from django.shortcuts import render,redirect
import openpyxl
from django.http import HttpResponse
from datetime import datetime
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from .models import IncidentReport
from collections import defaultdict
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.conf import settings
from django.db.models import Count

def report_incident(request):
    if request.method == 'POST':
        name = request.POST.get('name', '')
        department = request.POST.get('department', '')
        location = request.POST.get('location')
        description = request.POST.get('description', '')
        other_description = request.POST.get('other_description')  # get custom input if "Other" is selected
        action_taken = request.POST.get('action_taken')
        photo = request.FILES.get('photo')
        responsible_department = request.POST.get('responsible_department', '')

        # If user selected "Other", use the custom description input
        if description == 'Other' and other_description:
            description = other_description

        report = IncidentReport(
            name=name,
            department=department,
            location=location,
            description=description if description else None,
            action_taken=action_taken,
            responsible_department=responsible_department,

        )
         # If "Stop and Fix" was selected, set status to resolved and add completion date
        if action_taken.strip().lower() == "stop and fix":
            report.status = "resolved"
            report.completed_on = timezone.now()

        if photo:
            report.photo = photo

        report.save()
        print(name)

        # Send email after saving
        subject = 'New Hazard/Incident Report Submitted'
        message = render_to_string('email_template.html', {
            'name': name,
            'department': department,
            'location': location,
            'description': description,
            'action_taken': action_taken,
            'tracking_id': report.tracking_id,
        })

        try:
            send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, ['oduroprince1034@gmail.com'])
        except Exception as e:
            print("Email failed to send:", e)

        return render(request, 'success.html', {
            'name': name,
            'tracking_id': report.tracking_id
        })

    return render(request, 'report_form.html')


def track_report(request):
    report = None
    not_found = False

    if request.method == 'POST':
        tracking_id = request.POST.get('tracking_id', '').strip().upper()
        try:
            report = IncidentReport.objects.get(tracking_id=tracking_id)
        except IncidentReport.DoesNotExist:
            not_found = True

    return render(request, 'track_report.html', {
        'report': report,
        'not_found': not_found
    })

from django.contrib.auth.decorators import login_required
from django.db.models import Q,Count

@login_required(login_url='/admin/login/')

def admin_dashboard(request):
    from .models import IncidentReport
    from django.contrib.auth.models import User

    reports = IncidentReport.objects.all()

    if not request.user.is_superuser:
        reports = reports.filter(assigned_to=request.user)

    if request.method == "POST":
        for report in reports:
            status_key = f"status_{report.id}"
            assigned_key = f"assigned_to_{report.id}"

            old_assigned_to = report.assigned_to

            if status_key in request.POST:
                report.status = request.POST[status_key]

            if request.user.is_superuser and assigned_key in request.POST:
                assigned_id = request.POST[assigned_key]
                if assigned_id:
                    report.assigned_to_id = assigned_id
                else:
                    report.assigned_to = None

            report.save()

            # After saving, check if assignment changed and send email if so
            new_assigned_to = report.assigned_to
            if old_assigned_to != new_assigned_to and new_assigned_to is not None:
                # Prepare email
                subject = f'Incident Report Assigned: {report.tracking_id}'
                message = render_to_string('email_template.html', {
                'name': report.name,
                'department': report.department,
                'location': report.location,
                'description': report.description,
                'action_taken': report.action_taken,
                'tracking_id': report.tracking_id,
                'user': new_assigned_to,
            })
                recipient_email = new_assigned_to.email
                print(recipient_email)
                if recipient_email:
                    try:
                        send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [recipient_email])
                    except Exception as e:
                        print(f"Failed to send assignment email: {e}")

        return redirect('admin_dashboard')

    # (rest of your code unchanged)
    query = request.GET.get("q", "")
    if query:
        reports = reports.filter(
            Q(tracking_id__icontains=query) |
            Q(name__icontains=query) |
            Q(location__icontains=query) |
            Q(status__icontains=query)
        )

    month_filter = request.GET.get("month", "")
    if month_filter:
        try:
            selected_month = datetime.strptime(month_filter, "%Y-%m")
            reports = reports.filter(
                date_reported__year=selected_month.year,
                date_reported__month=selected_month.month
            )
        except ValueError:
            pass

    reports = reports.order_by("-date_reported")

    context = {
        "reports": reports,
        "query": query,
        "month_filter": month_filter,
        "users": User.objects.filter(is_staff=True) if request.user.is_superuser else None
    }
    return render(request, 'admin_dashboard.html', context)


from collections import defaultdict
@login_required(login_url='/admin/login/')

def export_to_excel(request):
    wb = openpyxl.Workbook()

    headers = [
        'Tracking ID', 'Name', 'Department', 'Location',
        'Description', 'Action Taken', 'Date Reported', 'Time Reported',
        'Status', 'Assigned To', 'Date Completed'
    ]

    # Group incidents by assigned_to
    reports_by_user = defaultdict(list)
    for report in IncidentReport.objects.all():
        if report.assigned_to:
            reports_by_user[report.assigned_to.username].append(report)

    # Create sheets for assigned users
    for idx, (username, reports) in enumerate(reports_by_user.items()):
        if idx == 0:
            ws = wb.active
            ws.title = username
        else:
            ws = wb.create_sheet(title=username)

        ws.append(headers)

        for report in reports:
            date_only = report.date_reported.date()
            time_only = report.date_reported.time().strftime("%H:%M:%S")
            completed_date = report.completed_on.date() if report.completed_on else ""
            ws.append([
                report.tracking_id,
                report.name,
                report.department,
                report.location,
                report.description,
                report.action_taken,
                date_only,
                time_only,
                report.status,
                report.assigned_to.username,
                completed_date
            ])

    # "Not Assigned" sheet
    ws_not_assigned = wb.create_sheet(title="Not Assigned")
    ws_not_assigned.append(headers)
    for report in IncidentReport.objects.filter(assigned_to__isnull=True):
        date_only = report.date_reported.date()
        time_only = report.date_reported.time().strftime("%H:%M:%S")
        completed_date = report.completed_on.date() if report.completed_on else ""
        ws_not_assigned.append([
            report.tracking_id,
            report.name,
            report.department,
            report.location,
            report.description,
            report.action_taken,
            date_only,
            time_only,
            report.status,
            "Not Assigned",
            completed_date
        ])

    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
    )
    response['Content-Disposition'] = 'attachment; filename=incident_reports_by_user.xlsx'
    wb.save(response)
    return response


@login_required(login_url='/admin/login/')
def dashboard(request):
    filter_id = request.GET.get('id_filter', '')
    filter_name = request.GET.get('name_filter', '')
    filter_location = request.GET.get('location_filter', '')
    month_filter = request.GET.get('month_filter', '')  # <-- new

    incidents = IncidentReport.objects.all()

    # Month filter (based on date_reported)
    if month_filter:
        try:
            selected_month = datetime.strptime(month_filter, '%Y-%m')
            incidents = incidents.filter(
                date_reported__year=selected_month.year,
                date_reported__month=selected_month.month
            )
        except ValueError:
            pass  # Ignore invalid input

    # Apply other filters
    if filter_id:
        incidents = incidents.filter(tracking_id__icontains=filter_id)
    if filter_name:
        incidents = incidents.filter(name__icontains=filter_name)
    if filter_location:
        incidents = incidents.filter(location__icontains=filter_location)

    # Use filtered incidents for stats
    total_incidents = incidents.count()

    inprogress_incidents = incidents.filter(status__in=['Submitted', 'In Progress']).count()

    completed_incidents = incidents.filter(status__iexact='Resolved').count()

    # Chart data
    chart_data = defaultdict(lambda: {'completed': 0, 'not_completed': 0})
    for incident in incidents:
        label = incident.department.strip()
        status = incident.status.strip().lower()
        if status == 'resolved':
            chart_data[label]['completed'] += 1
        else:
            chart_data[label]['not_completed'] += 1

    completion_labels = list(chart_data.keys())
    completed_counts = [chart_data[label]['completed'] for label in completion_labels]
    not_completed_counts = [chart_data[label]['not_completed'] for label in completion_labels]

    department_data = incidents.values('department').annotate(count=Count('id'))
    location_data = incidents.values('location').annotate(count=Count('id'))

    context = {
        'total_incidents': total_incidents,
        'inprogress_incidents': inprogress_incidents,
        'completed_incidents': completed_incidents,
        'completion_labels': completion_labels,
        'completed_counts': completed_counts,
        'not_completed_counts': not_completed_counts,
        'department_data': list(department_data),
        'location_data': list(location_data),
        'filter_id': filter_id,
        'filter_name': filter_name,
        'filter_location': filter_location,
        'month_filter': month_filter,  # for retaining value in input
    }
    return render(request, 'dashboard.html', context)

from django.contrib.auth import logout

@login_required(login_url='/admin/login/')
def logout_view(request):
    logout(request)
    return redirect('report_incident')
