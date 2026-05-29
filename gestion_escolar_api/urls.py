from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from .views.bootstrap import VersionView
from gestion_escolar_api.views import users
from gestion_escolar_api.views import auth
from gestion_escolar_api.views import bootstrap
from gestion_escolar_api.views import alumnos
from gestion_escolar_api.views import maestros

urlpatterns = [
    #Create Admin
        path("admin/", users.AdminView.as_view()),
    #Admin Data
        path("lista-admins/", users.AdminAll.as_view()),
    #Edit Admin
        #path("admins-edit/", users.AdminEditView.as_view()),

    #Create Alumnos
        path("alumnos/", alumnos.AlumnoView.as_view()),
    #Alumnos Data
        path("lista-alumnos/", alumnos.AlumnoAll.as_view()),
    #Edit Alumnos
        #path("alumnos-edit/", alumnos.AlumnoEditView.as_view()),

    #Create Maestros
        path("maestros/", maestros.MaestroView.as_view()),
    #Maestros Data
        path("lista-maestros/", maestros.MaestroAll.as_view()),
    #Edit Maestros
        #path("maestros-edit/", maestros.MaestroEditView.as_view()),

    #login y Logout
    path("login/", auth.CustomAuthToken.as_view()),
    path("logout/", auth.Logout.as_view()),

    #Graficas
    path("total-usuarios/", users.TotalUsers.as_view()),
    path("admins-categorias/", users.TotalAdmins.as_view()),
    path("maestros-campus/", users.TotalMaestros.as_view()),
    path("sexo-alumnos/", users.TotalAlumnos.as_view()),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
