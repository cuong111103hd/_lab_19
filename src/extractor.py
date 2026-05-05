from typing import List
from pydantic import BaseModel, Field
from openai import OpenAI
from src.config import Config

class Triple(BaseModel):
    subject: str = Field(..., description="The main entity or node.")
    relation: str = Field(..., description="The relationship between the subject and object (e.g., FOUNDED_BY, PART_OF, DEVELOPED).")
    object: str = Field(..., description="The target entity or attribute.")

class TripleList(BaseModel):
    triples: List[Triple]

class EntityExtractor:
    def __init__(self):
        self.client = OpenAI(api_key=Config.OPENAI_API_KEY)
        self.model = Config.OPENAI_MODEL

    def extract_triples(self, text: str) -> tuple[List[Triple], int]:
        prompt = f"""
        Trích xuất các thực thể và quan hệ (triples) từ đoạn văn bản sau để xây dựng đồ thị tri thức (Knowledge Graph).
        Tập trung vào các thực thể chính liên quan đến AI, Công nghệ và Lịch sử.
        
        Định dạng trả về: Danh sách các bộ ba (Subject, Relation, Object).
        Ví dụ: (OpenAI, FOUNDED_BY, Sam Altman)
        
        Văn bản:
        \"\"\"{text}\"\"\"
        """
        
        try:
            response = self.client.beta.chat.completions.parse(
                model=self.model,
                messages=[
                    {"role": "system", "content": "Bạn là một chuyên gia trích xuất dữ liệu đồ thị tri thức."},
                    {"role": "user", "content": prompt}
                ],
                response_format=TripleList
            )
            return response.choices[0].message.parsed.triples, response.usage.total_tokens
        except Exception as e:
            print(f"Lỗi khi trích xuất triples: {e}")
            return [], 0

    def resolve_entities(self, triples: List[Triple], batch_size: int = 40) -> tuple[List[Triple], int]:
        if not triples:
            return [], 0
            
        resolved_all = []
        total_tokens = 0
        for i in range(0, len(triples), batch_size):
            batch = triples[i:i + batch_size]
            triples_text = "\n".join([f"({t.subject}, {t.relation}, {t.object})" for t in batch])
            
            prompt = f"""
            Đây là danh sách các bộ ba (triples) được trích xuất từ một văn bản.
            Nhiệm vụ của bạn là thực hiện Entity Resolution (Thống nhất thực thể):
            1. Thay thế các đại từ (he, she, it, they, nó, ông ấy...) bằng tên thực thể chính xác.
            2. Chuẩn hóa các tên gọi khác nhau về một tên duy nhất.
            3. Loại bỏ các bộ ba trùng lặp hoàn toàn.
            
            Danh sách:
            {triples_text}
            
            Hãy trả về danh sách bộ ba đã được chuẩn hóa.
            """
            
            try:
                print(f"      -> Đang resolve batch {i//batch_size + 1}/{(len(triples) + batch_size - 1)//batch_size} ({len(batch)} triples)...")
                response = self.client.beta.chat.completions.parse(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": "Bạn là một chuyên gia Entity Resolution cho Knowledge Graph."},
                        {"role": "user", "content": prompt}
                    ],
                    response_format=TripleList,
                )
                resolved_all.extend(response.choices[0].message.parsed.triples)
                total_tokens += response.usage.total_tokens
            except Exception as e:
                print(f"      -> Lỗi khi resolve batch {i//batch_size + 1}: {e}. Sẽ giữ nguyên triples gốc.")
                resolved_all.extend(batch)
                
        # Lọc trùng lặp lần cuối trên bộ nhớ Python
        unique_triples = []
        seen = set()
        for t in resolved_all:
            identifier = f"{t.subject}|{t.relation}|{t.object}".lower()
            if identifier not in seen:
                seen.add(identifier)
                unique_triples.append(t)
                
        return unique_triples, total_tokens



    def extract_main_entity(self, question: str) -> str:
        prompt = f"Trích xuất thực thể chính (một danh từ duy nhất) từ câu hỏi sau để tìm kiếm trong đồ thị: \"{question}\""
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}]
            )
            return response.choices[0].message.content.strip()
        except:
            return ""
