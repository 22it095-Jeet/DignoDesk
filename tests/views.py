from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.exceptions import PermissionDenied, ValidationError

from .models import MasterTest, LabTest
from .serializers import MasterTestSerializer, LabTestSerializer
from labs.models import Laboratory


class MasterTestListView(generics.ListAPIView):
    queryset = MasterTest.objects.all().order_by("name")
    serializer_class = MasterTestSerializer
    permission_classes = [permissions.AllowAny]


class LabTestManageAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        # Add or update a lab test for the authenticated lab owner
        try:
            lab = Laboratory.objects.get(owner=request.user)
        except Laboratory.DoesNotExist:
            raise PermissionDenied("Only lab owners can manage lab tests.")

        serializer = LabTestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        master_test = serializer.validated_data["master_test"]
        price = serializer.validated_data["price"]
        is_available = serializer.validated_data.get("is_available", True)

        lab_test, created = LabTest.objects.update_or_create(
            lab=lab,
            master_test=master_test,
            defaults={"price": price, "is_available": is_available},
        )

        output = LabTestSerializer(lab_test).data
        return Response(output, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)

    def delete(self, request):
        # Remove a lab test from the authenticated lab owner's menu
        try:
            lab = Laboratory.objects.get(owner=request.user)
        except Laboratory.DoesNotExist:
            raise PermissionDenied("Only lab owners can manage lab tests.")

        master_test_id = request.data.get("master_test_id")
        if not master_test_id:
            raise ValidationError({"master_test_id": "This field is required."})

        try:
            lab_test = LabTest.objects.get(lab=lab, master_test_id=master_test_id)
        except LabTest.DoesNotExist:
            raise ValidationError({"detail": "LabTest not found for this lab and master test."})

        lab_test.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


