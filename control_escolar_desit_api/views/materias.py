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

class MateriasAll(generics.CreateAPIView):
    permission_classes = (permissions.IsAuthenticated,)

    def get(self, request, *args, **kwargs):
        materias = Materias.objects.all().order_by('id')
        lista = MateriaSerializer(materias, many=True).data

        # Convertir dias_json de texto a lista
        for materia in lista:
            if isinstance(materia, dict) and 'dias_json' in materia:
                try:
                    materia['dias_json'] = json.loads(materia['dias_json'])
                except:
                    materia['dias_json'] = []

        return Response(lista, status=200)

class MateriasView(generics.CreateAPIView):

    def get_permissions(self):
        if self.request.method in ['POST', 'GET', 'PUT', 'DELETE']:
            return [permissions.IsAuthenticated()]
        return []  # POST es libre

    # Obtener materia por ID
    def get(self, request, *args, **kwargs):
        materia = get_object_or_404(Materias, id=request.GET.get("id"))
        materia = MateriaSerializer(materia, many=False).data
        return Response(materia, status=200)

    # Registrar nueva materia
    @transaction.atomic
    def post(self, request, *args, **kwargs):

        # Validar NRC único
        if Materias.objects.filter(nrc=request.data["nrc"]).exists():
            return Response({"error": "El NRC ya está registrado"}, 400)

        # Validar nombre único
        if Materias.objects.filter(nombre_materia=request.data["nombre_materia"]).exists():
            return Response({"error": "El nombre de la materia ya existe"}, 400)

        # Maestro FK opcional
        maestro_id = request.data.get("maestro", None)
        maestro = None

        if maestro_id:
            maestro = get_object_or_404(Maestros, id=maestro_id)

        materia = Materias.objects.create(
            nrc=request.data["nrc"],
            nombre_materia=request.data["nombre_materia"],
            section=request.data.get("section", ""),
            dias_json=json.dumps(request.data.get('dias_json', [])),
            hora_inicio=request.data.get("hora_inicio", None),
            hora_fin=request.data.get("hora_fin", None),
            salon=request.data.get("salon", ""),
            programa_educativo=request.data.get("programa_educativo", ""),
            maestro=maestro,
            creditos=request.data.get("creditos", None))
        
        materia.save()

        return Response({"Materia creada con el ID: ": materia.id}, status=201)

    # Editar materia
    @transaction.atomic
    def put(self, request, *args, **kwargs):
        materia = get_object_or_404(Materias, id=request.data["id"])

        # Evitar conflictos de NRC o nombre duplicados
        if Materias.objects.exclude(id=materia.id).filter(nrc=request.data["nrc"]).exists():
            return Response({"error": "El NRC ya está registrado"}, 400)

        if Materias.objects.exclude(id=materia.id).filter(nombre_materia=request.data["nombre_materia"]).exists():
            return Response({"error": "El nombre ya existe"}, 400)

        maestro_id = request.data.get("maestro", None)
        maestro = None

        if maestro_id:
            maestro = get_object_or_404(Maestros, id=maestro_id)

        materia.nrc = request.data["nrc"]
        materia.nombre_materia = request.data["nombre_materia"]
        materia.section = request.data.get("section", "")
        materia.dias_json = request.data.get("dias_json", [])
        materia.hora_inicio = request.data.get("hora_inicio", None)
        materia.hora_fin = request.data.get("hora_fin", None)
        materia.salon = request.data.get("salon", "")
        materia.programa_educativo = request.data.get("programa_educativo", "")
        materia.maestro = maestro
        materia.creditos = request.data.get("creditos", None)
        materia.save()

        return Response({
            "message": "Materia actualizada correctamente",
            "materia": MateriaSerializer(materia).data
        }, 200)

    # Eliminar materia
    @transaction.atomic
    def delete(self, request, *args, **kwargs):
        materia = get_object_or_404(Materias, id=request.GET.get("id"))
        materia.delete()
        return Response({"details": "Materia eliminada correctamente"}, 200)
