import uuid
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from openai import OpenAI
from src.config import Config

class VectorManager:
    def __init__(self):
        self.client = QdrantClient(url=Config.QDRANT_URL)
        self.openai_client = OpenAI(api_key=Config.OPENAI_API_KEY)
        self.collection_name = Config.QDRANT_COLLECTION

    def ensure_collection(self):
        collections = self.client.get_collections().collections
        if not any(c.name == self.collection_name for c in collections):
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(size=1536, distance=Distance.COSINE),
            )

    def get_embeddings(self, texts):
        # OpenAI hỗ trợ gửi danh sách texts để lấy embeddings cùng lúc
        texts = [t.replace("\n", " ") for t in texts]
        response = self.openai_client.embeddings.create(
            input=texts, 
            model="text-embedding-3-small"
        )
        return [item.embedding for item in response.data], response.usage.total_tokens

    def get_embedding(self, text):
        embs, tokens = self.get_embeddings([text])
        return embs[0], tokens

    def add_texts(self, texts, metadata=None):
        if not texts:
            return 0
            
        total_tokens = 0
        # Chia nhỏ texts thành các batch (tối đa 100 chunks mỗi lần gửi)
        batch_size = 100
        for i in range(0, len(texts), batch_size):
            batch = texts[i:i + batch_size]
            embeddings, tokens = self.get_embeddings(batch)
            total_tokens += tokens
            
            points = []
            for j, emb in enumerate(embeddings):
                points.append(PointStruct(
                    id=str(uuid.uuid4()),
                    vector=emb,
                    payload={"text": batch[j], **(metadata or {})}
                ))
            self.client.upsert(collection_name=self.collection_name, points=points)
        return total_tokens

    def search(self, query, limit=5):
        # Giữ lại hàm cũ để không làm hỏng logic khác, nhưng có đếm token ngầm
        query_vector, tokens = self.get_embedding(query)
        
        # Thử dùng search (API cũ) hoặc query_points (API mới)
        try:
            if hasattr(self.client, "search"):
                hits = self.client.search(
                    collection_name=self.collection_name,
                    query_vector=query_vector,
                    limit=limit
                )
            else:
                from qdrant_client import models
                hits = self.client.query_points(
                    collection_name=self.collection_name,
                    query=query_vector,
                    limit=limit
                ).points
            return [hit.payload["text"] for hit in hits], tokens
        except Exception as e:
            print(f"Lỗi khi search Qdrant: {e}")
            return [], tokens


    def clear_collection(self):
        self.client.delete_collection(collection_name=self.collection_name)
        self.ensure_collection()
