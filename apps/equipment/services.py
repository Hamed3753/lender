from typing import TYPE_CHECKING

if TYPE_CHECKING:  # pragma: no cover
    from .models import EquipmentNotification


def send_telegram_notification(notification: "EquipmentNotification", message: str) -> None:
    print(f"[TELEGRAM] -> {notification.recipient}: {message}")


def send_sms_notification(notification: "EquipmentNotification", message: str) -> None:
    print(f"[SMS] -> {notification.recipient}: {message}")


def send_whatsapp_notification(notification: "EquipmentNotification", message: str) -> None:
    print(f"[WHATSAPP] -> {notification.recipient}: {message}")


def send_email_notification(notification: "EquipmentNotification", message: str) -> None:
    print(f"[EMAIL] -> {notification.recipient}: {message}")


def send_slack_notification(notification: "EquipmentNotification", message: str) -> None:
    print(f"[SLACK] -> {notification.recipient}: {message}")
