from django.contrib import admin
from django.urls import path
from django.contrib.auth import views as auth_views
from django.conf import settings
from django.conf.urls.static import static
from inventory.views import dashboard
from inventory import views
urlpatterns = [
    path("master/<str:kind>/",views.master,name="master"),
    path("master/<str:kind>/<int:pk>/",views.master,name="master_edit"),
    path("master/<str:kind>/<int:pk>/delete/",views.delete,name="master_delete"),
    path("movement/<str:kind>/",views.movement,name="movement"),
    path("history/",views.history,name="history"),
    path("approvals/",views.approvals,name="approvals"),
    path("approvals/<int:pk>/<str:action>/",views.decide,name="decide"),
    path("reports/",views.reports,name="reports"),
    path("reports/<str:fmt>/",views.reports,name="report_export"),path('admin/',admin.site.urls),path('',dashboard,name='dashboard'),path('login/',auth_views.LoginView.as_view(template_name='registration/login.html'),name='login'),path('logout/',auth_views.LogoutView.as_view(),name='logout')]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL,document_root=settings.MEDIA_ROOT)
