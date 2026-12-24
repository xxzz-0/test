from .base import ApiClient


class NotificationClient(ApiClient):
    """站内通知接口。"""

    def list_notifications(self, **params):
        return self.get("/api/notification/", params=params)

    def unread_count(self):
        return self.get("/api/notification/unread_count/")

    def mark_read(self, notification_id: int):
        return self.post(f"/api/notification/{notification_id}/mark_read/")

    def mark_all_read(self):
        return self.post("/api/notification/mark_all_read/")
