import argparse
import sys
from src.data_loader import DataLoader
from src.extractor import EntityExtractor
from src.graph_manager import GraphManager
from src.vector_manager import VectorManager
from src.evaluator import Evaluator

def indexing():
    import time
    start_time = time.time()
    total_tokens = 0
    
    print("--- Bắt đầu giai đoạn Indexing ---")
    loader = DataLoader()
    extractor = EntityExtractor()
    graph_db = GraphManager()
    vector_db = VectorManager()
    
    # Clean up old data
    graph_db.clear_graph()
    vector_db.clear_collection()
    
    docs = loader.load_ai_docs()
    print(f"Đã load {len(docs)} văn bản AI.")
    
    for doc in docs:
        print(f"Đang xử lý: {doc['title']}...")
        
        # 1. Chunking & Vector Indexing
        chunks = loader.chunk_text(doc['text'])
        v_tokens = vector_db.add_texts(chunks, metadata={"title": doc['title'], "doc_id": doc['id']})
        total_tokens += v_tokens
        print(f"  - Đã thêm {len(chunks)} chunks vào Vector DB ({v_tokens} tokens).")
        
        # 2. Graph Extraction (thực hiện trên từng chunk)
        all_triples = []
        extraction_tokens = 0
        # Xử lý tối đa 10 chunks đầu tiên mỗi văn bản để đảm bảo thời gian chạy hợp lý
        for i, chunk in enumerate(chunks[:10]):
            triples, tokens = extractor.extract_triples(chunk)
            all_triples.extend(triples)
            extraction_tokens += tokens
            total_tokens += tokens
            
        print(f"  - Đã trích xuất {len(all_triples)} triples thô từ các chunks ({extraction_tokens} tokens).")
        
        # 3. Entity Resolution
        resolved_triples, r_tokens = extractor.resolve_entities(all_triples)
        total_tokens += r_tokens
        print(f"  - Sau Entity Resolution, còn {len(resolved_triples)} triples chuẩn hóa ({r_tokens} tokens).")
        
        # 4. Graph Construction
        graph_db.add_triples(resolved_triples)
        print(f"  - Đã thêm {len(resolved_triples)} quan hệ vào Graph DB.")

    end_time = time.time()
    duration = end_time - start_time
    print(f"\n--- Hoàn thành Indexing ---")
    print(f"Tổng thời gian: {duration:.2f}s")
    print(f"Tổng Tokens tiêu thụ: {total_tokens}")
    print(f"Chi phí ước tính: ${(total_tokens/1000000)*0.15:.4f} (Dựa trên giá GPT-4o-mini)")

def evaluate():
    print("--- Bắt đầu giai đoạn Đánh giá (Benchmarking) ---")
    evaluator = Evaluator()
    results = evaluator.run_benchmark()
    evaluator.save_report(results)
    print("--- Hoàn thành Đánh giá ---")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="GraphRAG Lab Pipeline")
    parser.add_argument("--step", choices=["indexing", "eval", "all"], default="all")
    args = parser.parse_args()

    if args.step in ["indexing", "all"]:
        indexing()
    
    if args.step in ["eval", "all"]:
        evaluate()
