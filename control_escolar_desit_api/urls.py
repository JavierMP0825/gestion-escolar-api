from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from .views.bootstrap import VersionView
from control_escolar_desit_api.views import users
from control_escolar_desit_api.views import alumnos
from control_escolar_desit_api.views import maestros
from control_escolar_desit_api.views import auth
from control_escolar_desit_api.views import bootstrap

from control_escolar_desit_api.views import materias

urlpatterns = [
    #Create Admin
        path("admin/", users.AdminView.as_view()),
    #Admin Data
        path("lista-admins/", users.AdminAll.as_view()),
        

    #Create Alumnos
        path("alumnos/", alumnos.AlumnoView.as_view()),
    #Alumnos Data
        path("lista-alumnos/", alumnos.AlumnoAll.as_view()),


    #Create Maestros
        path("maestros/", maestros.MaestroView.as_view()),
    #Maestros Data
        path("lista-maestros/", maestros.MaestroAll.as_view()),


    #Crear Materias
        path("materias/", materias.MateriasView.as_view()),
    #Materias Data
        path("lista-materias/", materias.MateriasAll.as_view()),


    #total de usuarios
        path("total-usuarios/", users.TotalUsers.as_view()),


    #login y Logout
    path("login/", auth.CustomAuthToken.as_view()),
    path("logout/", auth.Logout.as_view()),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
