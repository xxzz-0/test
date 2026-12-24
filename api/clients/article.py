from .base import ApiClient


class ArticleClient(ApiClient):
    """文章相关接口。"""

    def list_articles(self, **params):
        return self.get("/api/articles/", params=params)

    def create(self, *, title: str, content: str, category_id: int, **overrides):
        payload = {
            "title": title,
            "content": content,
            "category": category_id,
        }
        payload.update(overrides)
        return self.post("/api/articles/", json=payload)

    def find_id_by_title(self, title: str, status: str = None):
        """创建接口不返回 id，通过列表搜索按标题取回文章 id。

        草稿不会出现在公开列表里，需要传 status="draft" 才能查到。
        """
        params = {"search": title, "page": 1, "page_size": 20}
        if status:
            params["status"] = status
        body = self.list_articles(**params).json()
        results = (body.get("data") or {}).get("results") or []
        for item in results:
            if item.get("title") == title:
                return item["id"]
        raise AssertionError(f"未在文章列表中找到刚创建的文章: {title}")

    def detail(self, article_id: int):
        return self.get(f"/api/articles/{article_id}/")

    def update(self, article_id: int, **payload):
        return self.patch(f"/api/articles/{article_id}/", json=payload)

    def remove(self, article_id: int):
        return self.delete(f"/api/articles/{article_id}/")

    def my_drafts(self):
        return self.get("/api/articles/my_drafts/")

    def my_articles(self):
        return self.get("/api/articles/my_articles/")

    def hot(self):
        return self.get("/api/articles/hot/")

    def archive(self):
        return self.get("/api/articles/archive/")

    def search(self, keyword: str):
        return self.get("/api/articles/search/", params={"q": keyword})

    def like(self, article_id: int):
        return self.post(f"/api/articles/{article_id}/like/")

    def unlike(self, article_id: int):
        return self.post(f"/api/articles/{article_id}/unlike/")

    def check_like(self, article_id: int):
        return self.get(f"/api/articles/{article_id}/check_like/")

    def collect(self, article_id: int):
        return self.post(f"/api/articles/{article_id}/collect/")

    def uncollect(self, article_id: int):
        return self.post(f"/api/articles/{article_id}/uncollect/")

    def check_collect(self, article_id: int):
        return self.get(f"/api/articles/{article_id}/check_collect/")

    def approve(self, article_id: int):
        return self.post(f"/api/articles/{article_id}/approve/")

    def reject(self, article_id: int):
        return self.post(f"/api/articles/{article_id}/reject/")

    def upload_cover(self, file_tuple):
        return self.post("/api/articles/upload_cover/", files={"file": file_tuple})

    # ---------- 分类 ----------
    def list_categories(self, **params):
        return self.get("/api/categories/", params=params)

    def create_category(self, name: str, **payload):
        body = {"name": name}
        body.update(payload)
        return self.post("/api/categories/", json=body)

    def update_category(self, category_id: int, **payload):
        return self.patch(f"/api/categories/{category_id}/", json=payload)

    def delete_category(self, category_id: int):
        return self.delete(f"/api/categories/{category_id}/")
