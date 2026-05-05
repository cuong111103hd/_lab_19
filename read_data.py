from datasets import load_dataset
import os

# Đường dẫn tới thư mục data trong project
data_path = "data"

# Load tất cả các file parquet trong thư mục data
dataset = load_dataset("parquet", data_files=os.path.join(data_path, "*.parquet"))

# Kiểm tra dữ liệu
print("Cấu trúc dataset:", dataset)
print("\nVí dụ dòng đầu tiên:")
print(len(dataset['train'][0]['text']))

