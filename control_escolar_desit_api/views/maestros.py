import json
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

class MaestroAll(generics.CreateAPIView):
    #Necesita permisos de autenticación de usuario para acceder a la petición
    permission_classes = (permissions.IsAuthenticated,)
    def get(self, request, *args, **kwargs):
        maestros = Maestros.objects.filter(user__is_active=1).order_by('id')
        lista = MaestroSerializer(maestros, many=True).data
        for maestro in lista:
            if isinstance(maestro, dict) and 'materias_json' in maestro:
                try:
                    maestro['materias_json'] = json.loads(maestro['materias_json'])
                except Exception:
                    maestro['materias_json'] = []
        return Response(lista, 200)

class MaestroView(generics.CreateAPIView):
    # Obtener un maestro por ID
    def get(self, request, *args, **kwargs):
        maestro = get_object_or_404(Maestros, id=request.GET.get("id"))
        maestro = MaestroSerializer(maestro).data

        # Convertir JSON string a lista
        try:
            maestro["materias_json"] = json.loads(maestro.get("materias_json"))
        except Exception:
            maestro["materias_json"] = []

        return Response(maestro, 200)
    # Registrar un nuevo maestro
    @transaction.atomic
    def post(self, request, *args, **kwargs):
        # Serializar los datos del maestro para volverlo un nuevo JSON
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
                return Response({"message": "Email " + email + " is already taken"}, 400)

            user = User.objects.create(username=email,
                                       email=email,
                                       first_name=first_name,
                                       last_name=last_name,
                                       is_active=1)
            user.set_password(password)
            user.save()

            group, created = Group.objects.get_or_create(name=role)
            group.user_set.add(user)
            group.save()

            # Almacenar los datos adicionales del maestro
            maestro = Maestros.objects.create(
                user=user,
                clave_maestro=request.data['id_trabajador'],
                telefono=request.data.get('telefono', ''),
                edad=request.data.get('edad', None),
                rfc=request.data.get('rfc', '').upper(),
                cubiculo=request.data.get('cubiculo', ''),
                area_investigacion=request.data.get('area_investigacion', ''),
                materias_json=request.data.get('materias_json', []),
                fecha_nacimiento=request.data.get('fecha_nacimiento', '')
            )
            return Response({"maestro_created_id": maestro.id}, 201)

        return Response(user.errors, status=status.HTTP_400_BAD_REQUEST)
    
    # Editar maestro
    @transaction.atomic
    def put(self, request, *args, **kwargs):

        maestro = get_object_or_404(Maestros, id=request.data["id"])

        #Actualizar datos del maestro
        maestro.clave_maestro = request.data["id_trabajador"]
        maestro.telefono = request.data.get("telefono", "")
        maestro.edad = request.data.get("edad", None)
        maestro.rfc = request.data.get("rfc", "").upper()
        maestro.cubiculo = request.data.get("cubiculo", "")
        maestro.area_investigacion = request.data.get("area_investigacion", "")
        maestro.fecha_nacimiento = request.data.get("fecha_nacimiento", "")
        materias_json = request.data.get("materias_json", [])
        maestro.materias_json = json.dumps(materias_json)

        maestro.save()

        #Actualizar datos del usuario asociado
        user = maestro.user
        user.first_name = request.data["first_name"]
        user.last_name = request.data["last_name"]
        user.save()

        return Response({"message": "Maestro actualizado correctamente"}, 200)