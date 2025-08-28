from django.urls import path
from . import views
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import TemplateView



urlpatterns = [
    path('', views.report_incident, name='report_incident'),
    path('track/', views.track_report, name='track_report'),
    path('admin-panel/', views.admin_dashboard, name='admin_dashboard'),
    path('export-excel/', views.export_to_excel, name='export_to_excel'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('logout/', views.logout_view, name='logout'),


]

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)