from django.db.models import *
from django.db import transaction
from gestion_escolar_api.serializers import UserSerializer
from gestion_escolar_api.serializers import *
from gestion_escolar_api.models import *
from rest_framework import permissions
from rest_framework import generics
from rest_framework import status
from rest_framework.response import Response
from django.contrib.auth.models import Group
from django.shortcuts import get_object_or_404
import json

class AlumnoAll(generics.CreateAPIView):
    permission_classes = (permissions.IsAuthenticated,)
    def get(self, request, *args, **kwargs):
        alumnos = Alumnos.objects.filter(user__is_active=1).order_by('id')
        lista = AlumnoSerializer(alumnos, many=True).data
        return Response(lista, 200)

class AlumnoView(generics.CreateAPIView):
    # Permisos por metodo (sobreescribe el comportamiento por defecto)
    # Verifica que el usuario este autenticado para GEt, PUT, DELETE
    def get_permissions(self):
        if self.request.method in ['GET', 'PUT', 'DELETE']:
            return [permissions.IsAuthenticated()]
        return [] # POST no necesita autenticación
    
    # Obtener un alumno por su ID
    def get(self, request, *args, **kwargs):
        alumno = get_object_or_404(Alumnos, id = request.GET.get("id"))
        alumno = AlumnoSerializer(alumno, many = False).data
        # Si todo es correcto, devolver los datos del alumno
        return Response(alumno, 200)
    
    # Registrar un nuevo alumno
    @transaction.atomic
    def post(self, request, *args, **kwargs):
        # Serializar los datos del alumno para volverlo un nuevo JSON
        user = UserSerializer(data=request.data)

        if user.is_valid():
            # Grabar datos del usuario base
            role = request.data['rol']
            first_name = request.data['first_name']
            last_name = request.data['last_name']
            email = request.data['email']
            password = request.data['password']

            # Validar si existe el usuario o bien el email registrado
            existing_user = User.objects.filter(email=email).first()
            if existing_user:
                return Response({"message": "Username " + email + " is already taken"}, 400)

            user = User.objects.create(username=email,
                                        email=email,
                                        first_name=first_name,
                                        last_name=last_name,
                                        is_active=1
            )
            user.save()
            user.set_password(password)
            user.save()

            group, created = Group.objects.get_or_create(name=role)
            group.user_set.add(user)
            group.save()

            # Almacenar los datos adicionales del alumno
            alumno = Alumnos.objects.create(user=user,
                                            matricula=request.data['matricula'],
                                            curp=request.data['curp'].upper(),
                                            rfc=request.data['rfc'].upper(),
                                            edad=request.data['edad'],
                                            telefono=request.data['telefono'],
                                            ocupacion=request.data['ocupacion'],
                                            fecha_nacimiento=request.data['fecha_nacimiento'],
                                            direccion=request.data['direccion'],
                                            sexo=request.data['sexo']
            )
            alumno.save()

            return Response({"alumno_created_id": alumno.id}, 201)

        return Response(user.errors, status=status.HTTP_400_BAD_REQUEST)
    
    #editar alumno
    @transaction.atomic
    def put(self, request, *args, **kwargs):
        alumno = get_object_or_404(Alumnos, id=request.data["id"])

        #Actualizar datos del alumno
        alumno.matricula = request.data["matricula"]
        alumno.curp = request.data["curp"].upper()
        alumno.rfc = request.data["rfc"].upper()
        alumno.edad = request.data["edad"]
        alumno.telefono = request.data["telefono"]
        alumno.ocupacion = request.data["ocupacion"]
        alumno.fecha_nacimiento = request.data["fecha_nacimiento"]
        alumno.direccion = request.data["direccion"]
        alumno.sexo = request.data["sexo"]
        alumno.save()

        #actualizar datos del usuario base
        user = alumno.user
        user.first_name = request.data["first_name"]
        user.last_name = request.data["last_name"]
        user.save()

        return Response({"message": "Alumno actualizado correctamente", "alumno": AlumnoSerializer(alumno).data}, 200)
    
    #eliminar alumno (borrar de la base de datos)
    @transaction.atomic
    def delete(self, request, *args, **kwargs):
        alumno = get_object_or_404(Alumnos, id=request.GET.get("id"))
        try:
            alumno.user.delete()
            return Response({"details": "Alumno eliminado correctamente"}, 200)
        except Exception as e:
            return Response({"details": "Error al eliminar el alumno: " + str(e)}, 400)
        
    # Eliminar alumno (desactivar)
    #@transaction.atomic
    #def delete(self, request, *args, **kwargs):
    #    id_alumno = kwargs.get("id_alumno", None)
    #    if id_alumno:
    #        try:
    #            alumno = Alumnos.objects.get(id=id_alumno)
    #            user = alumno.user
    #            user.is_active = 0
    #            user.save()
    #            return Response({"message": "Alumno con ID "+str(id_alumno)+" eliminado correctamente")}, 200)
    #        except Alumnos.DoesNotExist:
    #            return Response({"message": "Alumno con ID "+str(id_alumno)+" no encontrado"}, 404)
    #    return Response({"message": "ID de alumno no proporcionado"}, 400)

