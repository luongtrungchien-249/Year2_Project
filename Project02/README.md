# ⚡ AI Agent Enterprise Platform (Production v2.0)

Hệ thống AI Agent tự trị cấp Enterprise được xây dựng dựa trên **Clean Architecture** kết hợp **FastAPI Async**, **Native Tool Calling (Pydantic v2)**, **Isolated Sandboxing**, **AI Observability** và **Containerization (Docker)**.

---

## 🏗️ Kiến trúc Hệ thống (Clean Architecture & Layers)

```
Project02/
├── app/
│   ├── core/                  # [Core Layer] Cấu hình Pydantic BaseSettings, Security & Observability
│   │   ├── config.py          # Biến môi trường & App Settings
│   │   ├── security.py        # Sandbox boundary & Path Traversal Prevention
│   │   └── telemetry.py       # Tracing, Spans, Logging
│   ├── domain/                # [Domain Layer] Thực thể & Hợp đồng (Pure Python/Pydantic)
│   │   ├── entities.py        # Message, ToolCall, Step, TokenUsage, LLMResponse
│   │   └── interfaces.py      # Async ILLMService, ITool, IConfigRepository
│   ├── usecases/              # [Use Cases Layer] Điều phối luồng nghiệp vụ không đồng bộ
│   │   ├── async_agent_engine.py # Core ReAct & Native Tool Calling Orchestrator
│   │   └── chat_usecase.py    # Direct chat completion usecase
│   ├── adapters/              # [Adapters Layer] Cổng giao tiếp ngoại vi
│   │   ├── llm/
│   │   │   ├── openai_adapter.py # Async OpenAI/Ollama Client + Exponential Backoff Retry
│   │   │   └── mock_adapter.py   # Decoupled Mock LLM Service cho offline testing
│   │   ├── tools/             # Tool implementations với Pydantic validation
│   │   │   ├── registry.py    # Central Tool Registry & OpenAPI Schema Generator
│   │   │   ├── math_tool.py   # SymPy Safe Math Engine
│   │   │   └── file_tools.py  # Sandboxed Read, Write, List directory tools
│   │   └── storage/
│   │       └── json_config_repo.py # Thread-safe & Async-ready Config Repository
│   └── infra/                 # [Infrastructure Layer] FastAPI, Web UI, Templates
│       └── web/
│           ├── app.py         # FastAPI Composition Root & Server Entrypoint
│           ├── routes/        # REST & SSE Streaming Routers (/api/v1/agent, /api/v1/config)
│           ├── templates/     # UI HTML (Glassmorphism & Dark Mode)
│           └── static/        # CSS & JavaScript Stream Reader
├── storage/
│   └── sandbox/               # 🛡️ Thư mục cô lập tuyệt đối cho các thao tác file của Agent
├── tests/                     # 🧪 Toàn bộ Test Suite tự động (Pytest Async)
├── .env.example               # File cấu hình môi trường mẫu
├── Dockerfile                 # Multi-stage production build
├── docker-compose.yml         # Container stack
└── requirements.txt           # Danh mục dependencies
```

---

## ⚡ Các Tính năng Nổi bật Cấp Production

### 1. Native Tool Calling (Không dùng Regex ReAct thô sơ)
* Hệ thống sử dụng cơ chế **Function Calling / Tool Calling native** chuẩn OpenAI/Ollama kết hợp **Pydantic v2 JSON Schema**.
* Tự động xác thực tham số đầu vào (Type validation, required fields), loại bỏ triệt để lỗi do LLM sinh sai định dạng hoặc vỡ chuỗi Regex.

### 2. Isolated Storage Sandbox (Bảo mật tuyệt đối)
* Toàn bộ thao tác file (`read_file`, `write_file`, `list_directory`) được giam lỏng (sandboxed) bên trong `./storage/sandbox/`.
* Cơ chế `SandboxSecurity` tự động phát hiện và chặn đứng mọi hành vi **Path Traversal Attack** (ví dụ `../../`, `../app/` hoặc đường dẫn tuyệt đối ra ngoài sandbox).
* Giới hạn kích thước file (Quota Limit 5MB) và Whitelist định dạng file cho phép.

### 3. Asynchronous I/O & Server-Sent Events (SSE)
* Xây dựng trên **FastAPI & AsyncIO**, không gây nghẽn (non-blocking) các worker thread khi LLM hoặc Tool đang thực thi.
* Truyền phát (stream) trực tiếp từng bước suy nghĩ `Thought -> Tool Call -> Observation -> Final Answer` tới Client theo thời gian thực.

### 4. Decoupled Mock Simulator & Testing Suite
* Tách biệt hoàn toàn `MockLLMServiceAdapter` khỏi code Production, cho phép chạy offline 100% không tốn token và kiểm thử tự động CI/CD mượt mà.

---

## 🚀 Hướng dẫn Cài đặt & Khởi chạy

### 1. Cài đặt Dependencies
```powershell
pip install -r requirements.txt
```

### 2. Chạy Kiểm thử Tự động (Pytest Async)
```powershell
pytest tests/ -v
```

### 3. Khởi chạy Server FastAPI
```powershell
uvicorn app.infra.web.app:app --host 127.0.0.1 --port 8000 --reload
```
Truy cập giao diện Web tại: **`http://127.0.0.1:8000`**

### 4. Triển khai bằng Docker Compose
```bash
docker-compose up --build -d
```

---

## 🛠️ Danh mục Công cụ (Registered Tools)
1. **`calculate`**: Giải biểu thức toán học đại số an toàn bằng SymPy.
2. **`list_directory`**: Xem danh sách các file trong sandbox.
3. **`read_file`**: Đọc nội dung file văn bản trong sandbox.
4. **`write_file`**: Ghi nội dung mới vào file trong sandbox.
