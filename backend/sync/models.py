"""
Group 3 Physical Database Tables (cont. §5.8.4 - Table 5.11):
19. Notification (SMS & In-App notifications)
20. Sync_Operation (Offline queue idempotency via client_op_id UUIDv7 & state machine)
"""
from django.db import models
from django.db.models import Q
from core.crypto import uuid7


class Notification(models.Model):
    """Table 19: Notification (SMS and In-App notification delivery tracking)."""

    CHANNEL_CHOICES = [
        ("sms", "رسالة نصية قصيرة (SMS)"),
        ("inapp", "إشعار داخل التطبيق"),
    ]
    STATUS_CHOICES = [
        ("queued", "في الطابور"),
        ("sent", "تم الإرسال"),
        ("failed", "فشل الإرسال"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid7, editable=False)
    user = models.ForeignKey(
        "accounts.User",
        on_delete=models.CASCADE,
        related_name="notifications",
        db_column="user_id",
    )
    channel = models.CharField(max_length=12, choices=CHANNEL_CHOICES, default="inapp")
    template = models.CharField(max_length=64, default="general")
    payload = models.JSONField(default=dict)
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default="sent")
    sent_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "Notification"
        constraints = [
            models.CheckConstraint(
                check=Q(channel__in=["sms", "inapp"]),
                name="chk_notification_channel",
            ),
            models.CheckConstraint(
                check=Q(status__in=["queued", "sent", "failed"]),
                name="chk_notification_status",
            ),
        ]


class Sync_Operation(models.Model):
    """
    Table 20: Sync_Operation (Offline queue processing & idempotency via UQ(client_op_id);
    status IN ('applied','conflict','rejected_stale') - §5.6.4 & §5.12.1).
    """

    STATUS_CHOICES = [
        ("applied", "تم التطبيق بنجاح"),
        ("conflict", "تم حل التعارض بالدمج"),
        ("rejected_stale", "مرفوضة لتقادم العمر (> 30 يوماً)"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid7, editable=False)
    client_op_id = models.UUIDField(unique=True, db_index=True)
    user = models.ForeignKey(
        "accounts.User",
        on_delete=models.CASCADE,
        related_name="sync_operations",
        db_column="user_id",
    )
    op_type = models.CharField(max_length=40)
    payload = models.JSONField(default=dict)
    result_summary = models.JSONField(default=dict, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="applied")
    client_ts = models.DateTimeField()
    applied_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "Sync_Operation"
        constraints = [
            models.CheckConstraint(
                check=Q(status__in=["applied", "conflict", "rejected_stale"]),
                name="chk_sync_op_status",
            ),
        ]
