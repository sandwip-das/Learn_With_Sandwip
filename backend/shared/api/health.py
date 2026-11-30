"""Public healthcheck endpoint for container & load balancer probes."""
from django.db import connection
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView


class HealthCheckView(APIView):
    """Verify application and database connectivity."""

    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    def get(self, request):
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
        return Response({"status": "ok", "service": "lws-backend"}, status=status.HTTP_200_OK)
