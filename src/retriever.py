from src.extractor import EntityExtractor
from src.graph_manager import GraphManager
from src.vector_manager import VectorManager
from openai import OpenAI
from src.config import Config

class RAGSystem:
    def __init__(self):
        self.extractor = EntityExtractor()
        self.graph_db = GraphManager()
        self.vector_db = VectorManager()
        self.client = OpenAI(api_key=Config.OPENAI_API_KEY)

    def query_flat_rag(self, question: str) -> tuple[str, int]:
        total_tokens = 0
        context_chunks, search_tokens = self.vector_db.search(question, limit=5)
        total_tokens += search_tokens
        
        context = "\n---\n".join(context_chunks)
        
        prompt = f"""Sử dụng ngữ cảnh sau để trả lời câu hỏi:
        Ngữ cảnh: {context}
        Câu hỏi: {question}
        Trả lời:"""
        
        response = self.client.chat.completions.create(
            model=Config.OPENAI_MODEL,
            messages=[{"role": "user", "content": prompt}]
        )
        total_tokens += response.usage.total_tokens
        return response.choices[0].message.content, total_tokens

    def query_graph_rag(self, question: str) -> tuple[str, int]:
        total_tokens = 0
        
        # 1. Trích xuất thực thể chính
        # extract_main_entity doesn't have token tracking in extractor yet, let's add it or assume small
        prompt_entity = f"Trích xuất thực thể chính (một danh từ duy nhất) từ câu hỏi sau để tìm kiếm trong đồ thị: \"{question}\""
        resp_entity = self.client.chat.completions.create(
            model=Config.OPENAI_MODEL,
            messages=[{"role": "user", "content": prompt_entity}]
        )
        main_entity = resp_entity.choices[0].message.content.strip()
        total_tokens += resp_entity.usage.total_tokens
        
        # 2. Tìm 2-hop neighbors trong đồ thị
        neighbors = self.graph_db.get_2_hop_neighbors(main_entity)
        
        # 3. Chuyển tri thức đồ thị thành văn bản (Textualization)
        graph_context = f"Thực thể liên quan đến '{main_entity}': " + ", ".join(neighbors)
        
        # 4. Có thể kết hợp thêm Vector search dựa trên thực thể để lấy chi tiết
        vector_context_chunks, v_tokens = self.vector_db.search(f"{main_entity} {', '.join(neighbors[:5])}", limit=3)
        total_tokens += v_tokens
        
        combined_context = graph_context + "\nChi tiết văn bản:\n" + "\n---\n".join(vector_context_chunks)

        prompt = f"""Dựa trên kiến thức từ đồ thị và văn bản sau, hãy trả lời câu hỏi một cách chi tiết:
        Kiến thức đồ thị: {graph_context}
        Văn bản chi tiết: {combined_context}
        Câu hỏi: {question}
        Trả lời:"""
        
        response = self.client.chat.completions.create(
            model=Config.OPENAI_MODEL,
            messages=[{"role": "user", "content": prompt}]
        )
        total_tokens += response.usage.total_tokens
        return response.choices[0].message.content, total_tokens

