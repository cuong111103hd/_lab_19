import os
from datasets import load_dataset
from src.config import Config

class DataLoader:
    def __init__(self):
        self.data_path = "data"
        self.dataset = None

    def load_ai_docs(self):
        if self.dataset is None:
            data_files = os.path.join(self.data_path, "*.parquet")
            self.dataset = load_dataset("parquet", data_files=data_files)
        
        selected_docs = []
        for idx in Config.SELECTED_INDICES:
            if idx < len(self.dataset['train']):
                doc = self.dataset['train'][idx]
                selected_docs.append({
                    "id": idx,
                    "text": doc['text'],
                    "title": doc['text'][:100].split('\n')[0] # Heuristic title
                })
        return selected_docs

    def chunk_text(self, text, max_chunk_length=1500):
        # Tách văn bản theo đoạn (đoạn cách nhau bằng \n\n)
        paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]
        chunks = []
        current_chunk = ""
        
        for p in paragraphs:
            # Nếu một đoạn đơn lẻ quá dài, tách tiếp bằng \n
            if len(p) > max_chunk_length:
                lines = [line.strip() for line in p.split('\n') if line.strip()]
                for line in lines:
                    if len(current_chunk) + len(line) + 1 > max_chunk_length and current_chunk:
                        chunks.append(current_chunk.strip())
                        current_chunk = line
                    else:
                        current_chunk += ("\n" + line if current_chunk else line)
            else:
                if len(current_chunk) + len(p) + 2 > max_chunk_length and current_chunk:
                    chunks.append(current_chunk.strip())
                    current_chunk = p
                else:
                    current_chunk += ("\n\n" + p if current_chunk else p)
                    
        if current_chunk:
            chunks.append(current_chunk.strip())
            
        return chunks

if __name__ == "__main__":
    data_loader = DataLoader()
    docs = data_loader.load_ai_docs()
    print(docs[0]['text'])
