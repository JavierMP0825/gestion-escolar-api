from django.db.models import *
from django.db import transaction
from control_escolar_desit_api.serializers import UserSerializer
from control_escolar_desit_api.serializers import *
from control_escolar_desit_api.models import *
from rest_framework import permissions
from rest_framework import generics
from rest_framework import status
from rest_framework.response import Response
from django.contrib.auth.models import Group
from django.shortcuts import get_object_or_404

class AdminAll(generics.CreateAPIView):
    permission_classes = (permissions.IsAuthenticated,)
    def get(self, request, *args, **kwargs):
        admin = Administradores.objects.filter(user__is_active=1).order_by('id')
        lista = AdminSerializer(admin, many=True).data
        return Response(lista, 200)

class AdminView(generics.CreateAPIView):
    #Obtener un administrador por su ID
    permission_classes = (permissions.IsAuthenticated,)
    def get(self, request, *args, **kwargs):
        admin = get_object_or_404(Administradores, id = request.GET.get("id"))
        admin = AdminSerializer(admin).data
        #Si todo es correcto, devolver los datos del administradors
        return Response(admin, 200)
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
                                                    ocupacion=request.data['ocupacion']
                
            )
            admin.save()

            return Response({"admin_created_id": admin.id }, 201)

        return Response(user.errors, status=status.HTTP_400_BAD_REQUEST)
    
    #Editar un administrador existente
    @transaction.atomic
    def put(self, request, *args, **kwargs):
        permission_classes = (permissions.IsAuthenticated,)
        #Obtener el administrador a editar
        admin = get_object_or_404(Administradores, id=request.data['id'])
        admin.clave_admin = request.data['clave_admin']
        admin.telefono = request.data['telefono']
        admin.rfc = request.data['rfc']
        admin.edad = request.data['edad']
        admin.ocupacion = request.data['ocupacion']
        admin.save()

        #Actualizar datos del usuario asociado
        user = admin.user
        user.first_name = request.data['first_name']
        user.last_name = request.data['last_name']
        user.save()
        return Response({"message": "Administrador actualizado correctamente"}, 200)