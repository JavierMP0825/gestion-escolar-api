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

class AdminAll(generics.CreateAPIView):
    permission_classes = (permissions.IsAuthenticated,)
    def get(self, request, *args, **kwargs):
        admin = Administradores.objects.filter(user__is_active=1).order_by('id')
        lista = AdminSerializer(admin, many=True).data
        return Response(lista, 200)

class AdminView(generics.CreateAPIView):
    # Permisos por metodo (sobreescribe el comportamiento por defecto)
    # Verifica que el usuario este autenticado para GEt, PUT, DELETE
    def get_permissions(self):
        if self.request.method in ['GET', 'PUT', 'DELETE']:
            return [permissions.IsAuthenticated()]
        return [] # POST no necesita autenticación

    #Obtener un administrador por su ID
    def get(self, request, *args, **kwargs):
        admin = Administradores.objects.filter(id=request.GET.get("id"), user__is_active=1).first()
        if not admin:
            return Response({"message": "Administrador con ID "+ str(request.GET.get("id")) +" no encontrado."}, status=status.HTTP_404_NOT_FOUND)
        serializer = AdminSerializer(admin)
        return Response(serializer.data, status=status.HTTP_200_OK)
        
    #Registrar un nuevo administrador
    @transaction.atomic
    def post(self, request, *args, **kwargs):
        #Serializar los datos del administrador para volverlo un nuevo JSON
        user = UserSerializer(data=request.data)

        if user.is_valid():
            #Grabar datos del administrador
            role = request.data['rol']
            first_name = request.data['first_name']
            last_name = request.data['last_name']
            email = request.data['email']
            password = request.data['password']

            #Validar si existe el usuario o bien el email registrado
            existing_user = User.objects.filter(email=email).first()

            if existing_user:
                return Response({"message":"Username "+email+", is already taken"},400)

            user = User.objects.create( username = email,
                                        email = email,
                                        first_name = first_name,
                                        last_name = last_name,
                                        is_active = 1)


            user.save()
            user.set_password(password)
            user.save()

            group, created = Group.objects.get_or_create(name=role)
            group.user_set.add(user)
            group.save()

            #Almacenar los datos adicionales del administrador
            admin = Administradores.objects.create(user=user,
                                                    clave_admin=request.data['clave_admin'],
                                                    telefono=request.data['telefono'],
                                                    rfc=request.data['rfc'].upper(),
                                                    edad=request.data['edad'],
                                                    ocupacion=request.data['ocupacion'],
                                                    categoria=request.data['categoria'],
                                                    grado_academico=request.data['grado_academico']
                
            )
            admin.save()

            return Response({"admin_created_id": admin.id }, 201)

        return Response(user.errors, status=status.HTTP_400_BAD_REQUEST)
    
    #Editar un administrador existente
    @transaction.atomic
    def put(self, request, *args, **kwargs):
        admin = Administradores.objects.filter(id=request.data["id"], user__is_active=1).first()
        if not admin:
            return Response({"message": "Administrador con ID "+ str(request.data["id"]) +" no encontrado."}, status=status.HTTP_404_NOT_FOUND)

        user = admin.user
        #Actualizar datos del usuario base
        user.first_name = request.data["first_name"]
        user.last_name = request.data["last_name"]
        user.save()

        #Actualizar datos del administrador
        admin.clave_admin = request.data["clave_admin"]
        admin.telefono = request.data["telefono"]
        admin.rfc = request.data["rfc"].upper()
        admin.edad = request.data["edad"]
        admin.ocupacion = request.data["ocupacion"]
        admin.categoria = request.data["categoria"]
        admin.grado_academico = request.data["grado_academico"]
        admin.save()   

        admin.save()

        return Response({"message": "Administrador actualizado correctamente"}, status=status.HTTP_200_OK)
    
    #Eliminar un administrador
    #@transaction.atomic
    #def delete(self, request, *args, **kwargs):
    #    admin = get_object_or_404(Administradores, id=request.GET.get('id'))
    #    try:
    #        admin.user.delete()
    #        return Response({"detail": "Administrador eliminado correctamente."}, 200)
    #    except Exception as e:
    #        return Response({"detail": "Error al eliminar el administrador: " + str(e)}, 400)
        
    #eliminar administrador (desactivar su usuario)
    @transaction.atomic
    def patch(self, request, *args, **kwargs):
        admin = Administradores.objects.filter(id=request.data["id"], user__is_active=1).first()
        if not admin:
            return Response({"message": "Administrador con ID "+ str(request.data["id"]) +" no encontrado."}, status=status.HTTP_404_NOT_FOUND)
        try:
            admin.user.is_active = False
            admin.user.save()
            return Response({"detail": "Administrador desactivado correctamente."}, 200)
        except Exception as e:
            return Response({"detail": "Error al desactivar el administrador: " + str(e)}, 400)

class TotalUsers(generics.CreateAPIView):
    permission_classes = (permissions.IsAuthenticated,)
    def get(self, request, *args, **kwargs):
        # total de administradores 
        admin_qs = Administradores.objects.filter(user__is_active=True)
        total_admins = admin_qs.count()

        # total de maestros
        maestro_qs = Maestros.objects.filter(user__is_active=True)
        lista_maestros = MaestroSerializer(maestro_qs, many=True).data

        #convertir materias_json solo si hay maestros
        for maestro in lista_maestros:
            try:
                maestro['materias_json'] = json.loads(maestro['materias_json'])
            except Exception:
                maestro['materias_json'] = []
        
        total_maestros = maestro_qs.count()

        # total de alumnos
        alumno_qs = Alumnos.objects.filter(user__is_active=True)
        total_alumnos = alumno_qs.count()

        #respuesta
        return Response({
            "admins": total_admins,
            "maestros": total_maestros,
            "alumnos": total_alumnos
        }, status=200)
    
class TotalAdmins(generics.CreateAPIView):
    permission_classes = (permissions.IsAuthenticated,)
    def get(self, request, *args, **kwargs):
        tiempo_completo = Administradores.objects.filter(user__is_active=True,categoria='1').count()

        medio_tiempo = Administradores.objects.filter(user__is_active=True,categoria='2').count()

        hora_clase = Administradores.objects.filter(user__is_active=True,categoria='3').count()

        return Response({
            "tiempo_completo": tiempo_completo,
            "medio_tiempo": medio_tiempo,
            "hora_clase": hora_clase
        }, status=200)

class TotalMaestros(generics.CreateAPIView):
    permission_classes = (permissions.IsAuthenticated,)
    def get(self, request, *args, **kwargs):
        maestros = Maestros.objects.filter(user__is_active=True)

        cu_san_manuel = 0
        cu_2 = 0

        for maestro in maestros: 
            campus = maestro.campus_json 
            # Si viene como string JSON 
            if isinstance(campus, str): 
                try: 
                    campus = json.loads(campus) 
                except Exception: 
                    campus = [] 
            
            # Si viene null 
            if campus is None: 
                campus = [] 
            
            # Contadores 
            if "CU San Manuel" in campus: 
                cu_san_manuel += 1 
            if "CU 2" in campus: 
                cu_2 += 1 
        return Response({ "cu_san_manuel": cu_san_manuel, "cu_2": cu_2 }, status=200)

    
class TotalAlumnos(generics.CreateAPIView):
    permission_classes = (permissions.IsAuthenticated,)
    def get(self, request, *args, **kwargs):
        masculino = Alumnos.objects.filter(user__is_active=True,sexo='M').count()

        femenino = Alumnos.objects.filter(user__is_active=True,sexo='F').count()

        otro = Alumnos.objects.filter(user__is_active=True,sexo='O').count()

        return Response({
            "masculino": masculino,
            "femenino": femenino,
            "otro": otro
        }, status=200)