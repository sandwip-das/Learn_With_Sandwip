from django.utils import timezone
from rest_framework import generics, serializers
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.platform.models import Notification, NotificationStatus


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ("public_id", "channel", "notification_status", "subject", "body", "read_at", "created_at")
        read_only_fields = fields


class MyNotificationsView(generics.ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = NotificationSerializer

    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user).order_by("-created_at")


class MarkNotificationReadView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, public_id):
        notification = Notification.objects.filter(user=request.user, public_id=public_id).first()
        if notification is None:
            from rest_framework.exceptions import NotFound
            raise NotFound()
        if notification.read_at is None:
            notification.read_at = timezone.now()
            if notification.notification_status == NotificationStatus.SENT:
                notification.notification_status = NotificationStatus.READ
            notification.save(update_fields=["read_at", "notification_status"])
        return Response(NotificationSerializer(notification).data)
