from .base import ApiClient


class RagClient(ApiClient):
    """RAG 问答与会话接口。"""

    def ask(self, question: str, **payload):
        body = {"question": question}
        body.update(payload)
        return self.post("/api/rag/ask/", json=body, timeout=120)

    def create_session(self):
        return self.post("/api/rag/sessions/")

    def list_sessions(self):
        return self.get("/api/rag/sessions/")

    def session_messages(self, session_id: int):
        return self.get(f"/api/rag/sessions/{session_id}/messages/")

    def delete_session(self, session_id: int):
        return self.delete(f"/api/rag/sessions/{session_id}/")
