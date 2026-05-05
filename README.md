# GraphRAG System with Tech Company Corpus (Lab Day 19)

Dự án này triển khai hệ thống GraphRAG (Graph Retrieval-Augmented Generation) kết hợp giữa đồ thị tri thức (Knowledge Graph) và tìm kiếm vector (Vector Search) để tối ưu hóa việc trả lời các câu hỏi phức tạp (multi-hop).

## 🛠 Công nghệ sử dụng
- **LLM:** OpenAI `gpt-4o-mini` (Structured Output & Chat).
- **Graph Database:** Neo4j (Xử lý mối quan hệ thực thể).
- **Vector Database:** Qdrant (Tìm kiếm ngữ cảnh phẳng - Flat RAG).
- **Framework:** Python, Pydantic, Docker.

## 📁 Cấu trúc thư mục
- `src/`: Mã nguồn chính của hệ thống.
  - `data_loader.py`: Tải dữ liệu Parquet và logic chunking theo đoạn văn.
  - `extractor.py`: Trích xuất Triples và thực hiện Entity Resolution.
  - `graph_manager.py`: Quản lý Neo4j.
  - `vector_manager.py`: Quản lý Qdrant & Embeddings.
  - `retriever.py`: Logic truy vấn GraphRAG (2-hop) và Flat RAG.
  - `evaluator.py`: Chạy benchmark và xuất báo cáo.
- `main.py`: Script điều phối chính.
- `docker-compose.yml`: Khởi chạy Neo4j và Qdrant.

## 🚀 Hướng dẫn cài đặt

1. **Khởi chạy Database:**
   ```bash
   docker-compose up -d
   ```

2. **Cài đặt thư viện (Khuyên dùng uv):**
   ```bash
   # Cách 1: Sử dụng uv (nhanh và chính xác)
   uv sync
   
   # Cách 2: Sử dụng pip thông thường
   pip install datasets neo4j openai qdrant-client pydantic python-dotenv
   ```

3. **Cấu hình API Key:**
   Tạo file `.env` và điền `OPENAI_API_KEY=your_key_here`.

## 📂 Chuẩn bị dữ liệu

Dự án sử dụng tập dữ liệu Wikipedia 100k từ HuggingFace: [chonkie-ai/wikipedia-100k](https://huggingface.co/datasets/chonkie-ai/wikipedia-100k).

**Cách tải:**
1. Truy cập link trên, vào tab **Files and versions**.
2. Tải file `train-00000-of-00001.parquet`.
3. Tạo thư mục `data/` trong project và bỏ file vừa tải vào đó:
   ```text
   /D19
   ├── data/
   │   └── train-00000-of-00001.parquet
   ├── src/
   └── ...
   ```

## 📈 Cách vận hành

- **Xây dựng đồ thị & Vector Index:**
  ```bash
  python main.py --step indexing
  ```
- **Chạy đánh giá so sánh (Benchmarking):**
  ```bash
  python main.py --step eval
  ```
