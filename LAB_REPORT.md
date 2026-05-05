# BÁO CÁO BÀI LAB DAY 19: XÂY DỰNG HỆ THỐNG GRAPHRAG

**Họ và tên:** Nguyễn Đức Cường 
**Mã sinh viên:** 2A202600147  
**Chủ đề dữ liệu:** Tech Company Corpus (Focus: AI, Alan Turing, ML, Neural Networks, NLP).

---

## 1. Mã nguồn (Source Code)
Mã nguồn được tổ chức theo cấu trúc module hóa chuyên nghiệp:
- `main.py`: Script điều phối toàn bộ pipeline.
- `src/extractor.py`: Trích xuất thực thể và quan hệ bằng LLM (GPT-4o-mini). Tích hợp cơ chế **Entity Resolution** để thống nhất các thực thể trùng lặp/đại từ.
- `src/data_loader.py`: Tách văn bản (chunking) theo cấu trúc đoạn văn thay vì cắt ngang ký tự để giữ nguyên ngữ nghĩa.
- `src/graph_manager.py`: Quản lý kết nối và thực thi truy vấn Cypher trên Neo4j.
- `src/vector_manager.py`: Quản lý Qdrant cho Flat RAG và Embeddings.
- `src/retriever.py`: Thực hiện truy vấn GraphRAG (2-hop traversal) và Flat RAG.

## 2. Ảnh chụp màn hình đồ thị tri thức (Knowledge Graph)

![image](relation_graph.png)

> **Nhận xét đồ thị:** Đồ thị tri thức đã trích xuất thành công các mối quan hệ đa tầng giữa các thực thể như Alan Turing, Machine Learning, và các công ty công nghệ. Các nút (Node) đã được chuẩn hóa, không xuất hiện các đại từ thay thế.

## 3. Bảng so sánh kết quả Benchmark (20 câu hỏi)

Dưới đây là tóm tắt kết quả so sánh giữa Flat RAG (dùng Qdrant) và Graph RAG (dùng Neo4j + Vector):

| Chỉ số trung bình | Flat RAG | Graph RAG |
| :--- | :---: | :---: |
| **Thời gian phản hồi** | 8.54s | 15.45s |
| **Token tiêu thụ** | 1614 tokens | 1724 tokens |

### Phân tích định tính:
- **Flat RAG:** Thường gặp khó khăn với các câu hỏi đòi hỏi sự xâu chuỗi tri thức giữa các văn bản rời rạc (ví dụ: liên hệ giữa nghiên cứu của Turing và các doanh nghiệp hiện đại). Câu trả lời thường bị rời rạc hoặc bỏ sót mối quan hệ bắc cầu.
- **Graph RAG:** Nhờ việc duyệt đồ thị (Graph Traversal), hệ thống tìm được các thực thể lân cận mà search vector thông thường có thể bỏ qua. Câu trả lời có tính liên kết logic cực kỳ chặt chẽ và sâu sắc hơn.

## 4. Phân tích chi phí và thời gian xây dựng đồ thị

Dữ liệu thu được từ quá trình **Indexing** 5 văn bản kỹ thuật chuyên sâu:

- **Tổng thời gian xây dựng:** **387.56 giây (~6.5 phút)**.
- **Tổng lượng Token tiêu thụ:** **74,820 tokens**.
- **Chi phí tài chính ước tính:** **~$0.0112 (khoảng 285 VNĐ)**.

**Phân tích ngắn gọn:**
- Việc xây dựng đồ thị tri thức (Graph Indexing) tốn nhiều thời gian và token hơn đáng kể so với Indexing vector thông thường do phải gọi LLM nhiều lần để trích xuất và chuẩn hóa thực thể.
- Tuy nhiên, với mô hình tiết kiệm như **gpt-4o-mini**, tổng chi phí là rất thấp (chưa tới 300 VNĐ), hoàn toàn khả thi để triển khai cho các kho dữ liệu doanh nghiệp lớn nhằm đổi lấy chất lượng câu trả lời vượt trội.

---
