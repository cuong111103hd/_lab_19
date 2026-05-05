import json
import time
from src.retriever import RAGSystem

class Evaluator:
    def __init__(self):
        self.rag = RAGSystem()

    def run_benchmark(self, questions_file="test_question.json"):
        with open(questions_file, "r", encoding="utf-8") as f:
            questions = json.load(f)
        
        results = []
        for i, item in enumerate(questions):
            q = item["question"]
            print(f"[{i+1}/{len(questions)}] Đang đánh giá câu hỏi: {q}")
            
            # Flat RAG
            start = time.time()
            ans_flat, tokens_flat = self.rag.query_flat_rag(q)
            time_flat = time.time() - start
            
            # Graph RAG
            start = time.time()
            ans_graph, tokens_graph = self.rag.query_graph_rag(q)
            time_graph = time.time() - start
            
            results.append({
                "question": q,
                "flat_rag": {"answer": ans_flat, "time": time_flat, "tokens": tokens_flat},
                "graph_rag": {"answer": ans_graph, "time": time_graph, "tokens": tokens_graph}
            })
            
        return results

    def save_report(self, results, output_file="benchmark_report.md"):
        with open(output_file, "w", encoding="utf-8") as f:
            f.write("# Báo cáo so sánh Flat RAG vs Graph RAG\n\n")
            
            # Tóm tắt tổng quan
            f.write("## 1. Tóm tắt tổng quan\n\n")
            f.write("| Chỉ số | Flat RAG | Graph RAG |\n")
            f.write("| :--- | :--- | :--- |\n")
            avg_time_flat = sum(r['flat_rag']['time'] for r in results) / len(results)
            avg_time_graph = sum(r['graph_rag']['time'] for r in results) / len(results)
            avg_tokens_flat = sum(r['flat_rag']['tokens'] for r in results) / len(results)
            avg_tokens_graph = sum(r['graph_rag']['tokens'] for r in results) / len(results)
            f.write(f"| Thời gian TB | {avg_time_flat:.2f}s | {avg_time_graph:.2f}s |\n")
            f.write(f"| Tokens TB | {avg_tokens_flat:.0f} | {avg_tokens_graph:.0f} |\n\n")

            f.write("## 2. Chi tiết câu hỏi\n\n")
            for i, r in enumerate(results):
                f.write(f"### Q{i+1}: {r['question']}\n\n")
                f.write(f"- **Flat RAG**: {r['flat_rag']['time']:.2f}s | {r['flat_rag']['tokens']} tokens\n")
                f.write(f"  - *Trả lời*: {r['flat_rag']['answer']}\n\n")
                f.write(f"- **Graph RAG**: {r['graph_rag']['time']:.2f}s | {r['graph_rag']['tokens']} tokens\n")
                f.write(f"  - *Trả lời*: {r['graph_rag']['answer']}\n\n")
                f.write("---\n\n")
        print(f"Đã lưu báo cáo tại {output_file}")
