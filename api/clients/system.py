from .base import ApiClient


class SystemClient(ApiClient):
    """系统设置与后台统计接口。"""

    def settings(self):
        return self.get("/api/settings/")

    def dashboard_stats(self):
        return self.get("/api/dashboard/dashboard_stats/")

    def images(self, **params):
        return self.get("/api/images/", params=params)

    def delete_image(self, image_id: int):
        return self.delete(f"/api/images/{image_id}/")

    def batch_delete_images(self, image_ids):
        return self.post("/api/images/batch_delete/", json={"ids": list(image_ids)})
