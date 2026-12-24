from .base import ApiClient


class CommentClient(ApiClient):
    """评论相关接口。"""

    def create(self, article_id: int, content: str, parent_uuid: str = None):
        payload = {
            "article_id": article_id,
            "content": content,
        }
        if parent_uuid:
            payload["parent"] = parent_uuid
        return self.post("/api/comments/", json=payload)

    def list_comments(self, **params):
        return self.get("/api/comments/", params=params)

    def detail(self, comment_uuid: str):
        return self.get(f"/api/comments/{comment_uuid}/")

    def reply(self, comment_uuid: str, content: str):
        return self.post(f"/api/comments/{comment_uuid}/reply/", json={"content": content})

    def like(self, comment_uuid: str):
        return self.post(f"/api/comments/{comment_uuid}/like/")

    def unlike(self, comment_uuid: str):
        return self.post(f"/api/comments/{comment_uuid}/unlike/")

    def stats(self, article_id: int):
        return self.get(f"/api/comments/article/{article_id}/stats/")

    def report(self, comment_uuid: str, reason: str, report_type: str = "spam"):
        return self.post(
            f"/api/comments/{comment_uuid}/report/",
            json={"reason": reason, "type": report_type},
        )

    def toggle_show(self, comment_uuid: str):
        return self.post(f"/api/comments/{comment_uuid}/toggle_show/")

    def remove(self, comment_uuid: str):
        return self.delete(f"/api/comments/{comment_uuid}/")
