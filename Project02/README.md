# Clean Architecture Local LLM Agent Console

Hệ thống Agent LLM chạy trên localhost được thiết kế theo cấu trúc **Clean Architecture** (Kiến trúc Sạch), đáp ứng các tiêu chuẩn kỹ thuật phần mềm cấp cao (Senior/Academic Level). Hệ thống tách biệt hoàn toàn logic nghiệp vụ cốt lõi (Core Business Rules) khỏi các chi tiết hạ tầng (Web framework, local file system, LLM client SDKs).

---

## 🏗️ Kiến trúc Hệ thống (Clean Architecture Layers)

Dự án được phân cấp rõ rệt thành 4 lớp độc lập theo nguyên lý **Dependency Rule** (Các phụ thuộc chỉ hướng vào trong):

```
Research02/
├── domain/               # [Lớp 1 - Core Domain Entities & Interfaces]
│   ├── entities.py       # Khởi tạo Message, AgentConfig, AgentStep, TokenUsage
│   └── interfaces.py     # Định nghĩa ILLMService, ITool, IConfigRepository
├── usecases/             # [Lớp 2 - Core Application Logic]
│   ├── run_agent.py      # Thực thi chu trình ReAct loop (Thought -> Action -> Observation)
│   ├── run_chat.py       # Thực thi hội thoại chatbot thông thường
│   └── manage_config.py  # Điều phối tải và cập nhật cấu hình hệ thống
├── adapters/             # [Lớp 3 - Gateways & Controllers]
│   ├── llm_service.py    # Kết nối OpenAI / Local LLM Server & Tích hợp Mock Simulator
│   ├── tools_impl.py     # Triển khai các công cụ cụ thể (SymPy, Thao tác File System)
│   └── config_repo.py    # Triển khai bộ nhớ cấu hình JSON tối ưu
└── infra/                # [Lớp 4 - Web Frameworks & UI (Outer Layer)]
    └── web/
        ├── app.py        # Flask Server (Composition Root tiêm phụ thuộc)
        ├── templates/    # UI Giao diện (HTML templates)
        └── static/       # Assets giao diện (CSS/JS)
```

### Chi tiết các phân lớp:
1. **Domain Layer**: Lớp cốt lõi chứa các thực thể và giao diện nghiệp vụ. Không phụ thuộc vào bất kỳ framework hoặc thư viện ngoài nào (kể cả Flask hay OpenAI). Điều này giúp lõi hệ thống bất biến trước sự thay đổi của công nghệ ngoại vi.
2. **Use Cases Layer**: Chứa logic luồng công việc của ứng dụng. Vận dụng **Dependency Inversion** để giao tiếp với hạ tầng thông qua các Interface trừu tượng của lớp Domain.
3. **Adapters Layer**: Đóng gói và chuyển đổi dữ liệu giữa các Use Cases và thế giới bên ngoài.
4. **Infra Layer**: Chứa các chi tiết hạ tầng (Flask, File System). `app.py` đóng vai trò là **Composition Root** để khởi tạo các Adapter cụ thể và thực hiện Dependency Injection (tiêm phụ thuộc) vào các Use Case.

---

## ⚡ Các Tính năng Nổi bật & Tối ưu hóa (Optimizations)

### 1. Caching & Thread-Safety tại `JSONConfigRepository`
Bộ lưu trữ cấu hình `JSONConfigRepository` được thiết kế tối ưu phục vụ môi trường Web đa luồng (multi-threaded Flask):
* **Thread-Safety (Đồng bộ hóa luồng)**: Sử dụng khóa loại trừ lẫn nhau `threading.RLock()` nhằm đảm bảo không xảy ra hiện tượng tranh chấp ghi/đọc tệp tin (`agent_config.json`) giữa các luồng HTTP request.
* **In-Memory Caching (Bộ nhớ đệm)**: Hạn chế tối đa việc đọc/ghi ổ đĩa (Disk I/O) liên tục. Tệp cấu hình chỉ được đọc từ đĩa khi có sự thay đổi thời gian ghi cuối cùng (`os.path.getmtime`). Nếu tệp không thay đổi, hệ thống sẽ trả ngay đối tượng cấu hình trong RAM, tăng tốc độ phản hồi cực cao.

### 2. Local Mock Simulation Mode (Chế độ giả lập)
Hỗ trợ chạy ngoại tuyến không cần Internet, không tốn phí API OpenAI và không cần cài đặt Ollama:
* Khi thiết lập Model Name là `"mock"`, Adapter `LLMServiceAdapter` sẽ tự động chuyển sang chế độ mô phỏng AI Agent.
* AI Agent ảo tự phân tích câu lệnh, đưa ra Thought, tự động kích hoạt gọi các công cụ thực tế (`calculate` tính toán bằng SymPy, `list_directory`, `write_local_file`, `read_local_file`), nhận kết quả từ Tool (Observation) và đưa ra câu trả lời Final Answer.

### 3. Server-Sent Events (SSE) Streaming
Hệ thống sử dụng cơ chế truyền dữ liệu thời gian thực SSE. Trình duyệt UI nhận các bước suy nghĩ của Agent (`Thought -> Action -> Observation -> Final Answer`) ngay khi nó vừa được xử lý, mang lại trải nghiệm mượt mà giống như ChatGPT.

---

## 🚀 Hướng dẫn khởi chạy & Sử dụng

### 1. Kiểm tra Unit Test (Offline)
Chạy bộ kiểm thử độc lập mà không cần mạng hoặc server:
```powershell
python test_run_agent.py
```
Nếu màn hình thông báo `OK` nghĩa là toàn bộ luồng nghiệp vụ của Agent đang hoạt động chính xác.

### 2. Khởi chạy Server
Khởi chạy Flask server tại thư mục dự án:
```powershell
python infra/web/app.py
```
Server sẽ kích hoạt tại địa chỉ: **`http://127.0.0.1:5000`**

### 3. Cấu hình & Trải nghiệm
Mở trình duyệt truy cập `http://127.0.0.1:5000` và thiết lập tại panel cấu hình bên trái:
* **Chế độ Offline/Simulate**: Đặt `Model Name` là `mock`, bấm **Lưu cấu hình**.
* **Chế độ OpenAI API**: Đổi Provider sang OpenAI, nhập API Key và Model (ví dụ: `gpt-4o-mini`).
* **Chế độ Ollama Local**: Chọn Localhost, cài đặt mô hình Ollama trên máy (ví dụ `qwen2.5:7b`), khởi chạy Ollama và cấu hình Model tương tự.

---

## 🗂️ Danh sách công cụ (Tools) của Agent
* **`calculate`**: Tính toán các biểu thức toán học phức tạp thông qua phân tích cú pháp ký hiệu của `sympy`.
* **`list_directory`**: Liệt kê các file trong thư mục sandbox (Research02).
* **`read_local_file`**: Đọc nội dung tệp tin cục bộ.
* **`write_local_file`**: Ghi nội dung vào tệp tin cục bộ.
