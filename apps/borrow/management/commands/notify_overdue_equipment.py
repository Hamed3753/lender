from django.core.management.base import BaseCommand

from apps.borrow.services import notify_overdue_equipment_owners


class Command(BaseCommand):
    help = "Notify equipment owners about users with overdue equipment returns"

    def handle(self, *args, **options):
        result = notify_overdue_equipment_owners()
        
        if result["users_count"] == 0:
            self.stdout.write(
                self.style.SUCCESS("No overdue equipment found.")
            )
            return
        
        for username, notifications in result["notifications_by_user"].items():
            for notification in notifications:
                self.stdout.write(
                    self.style.SUCCESS(
                        f"Sent notification via {notification['channel']} to "
                        f"{notification['recipient']} about {notification['equipment']}"
                    )
                )
        
        self.stdout.write(
            self.style.SUCCESS(
                f"\nCompleted! Processed {result['users_count']} user(s) "
                f"with {result['total_overdue_items']} overdue equipment item(s). "
                f"Sent {result['notifications_sent']} notification(s)."
            )
        )


