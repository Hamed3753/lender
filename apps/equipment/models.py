from django.contrib.auth.models import User
from django.db import models
from django.db.models import CASCADE


class EquipmentCategory(models.Model):
    name = models.CharField(max_length=50)
    details = models.TextField(null=True, blank=True)

    def __str__(self):
        return self.name


class Equipment(models.Model):
    name = models.CharField(max_length=100)
    manufacturers = models.CharField(max_length=200)
    categories = models.ManyToManyField(EquipmentCategory)
    supplier = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.name} / {self.manufacturers}"


class EquipmentNotification(models.Model):
    class Channels(models.TextChoices):
        TELEGRAM = "telegram", "Telegram"
        SMS = "sms", "SMS"
        WHATSAPP = "whatsapp", "WhatsApp"
        EMAIL = "email", "Email"
        SLACK = "slack", "Slack"

    equipment = models.ForeignKey(
        Equipment,
        related_name="notifications",
        on_delete=CASCADE,
    )
    channel = models.CharField(max_length=20, choices=Channels.choices)
    recipient = models.CharField(max_length=255)

    def send(self, message: str) -> None:
        from . import services

        if self.channel == self.Channels.TELEGRAM:
            services.send_telegram_notification(self, message)
        elif self.channel == self.Channels.SMS:
            services.send_sms_notification(self, message)
        elif self.channel == self.Channels.WHATSAPP:
            services.send_whatsapp_notification(self, message)
        elif self.channel == self.Channels.EMAIL:
            services.send_email_notification(self, message)
        elif self.channel == self.Channels.SLACK:
            services.send_slack_notification(self, message)
        else:
            raise ValueError(f"Unsupported notification channel: {self.channel}")
