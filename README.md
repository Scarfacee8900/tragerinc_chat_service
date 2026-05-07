# Tragerinc Chatbot Service (v1.3.0)
**Production-Grade AI Inference Gateway for Energy Support**

## ??? High-Availability Architecture
This service acts as the intelligent interface between Tragerinc customers and the DeepSeek-R1 inference engine. It is engineered with a **Zero-Tolerance** philosophy to ensure the API never crashes, regardless of backend state.

### Key Implementation Features:
- **Global Exception Shields**: Implements custom FastAPI exception handlers to intercept critical system failures and return user-friendly, type-safe responses.
- **Strict Data Validation**: Uses Pydantic models for request/response schemas, ensuring every interaction is structurally sound before processing.
- **Time-Aware Contextual Logic**: Includes dynamic greeting algorithms to personalize user entry points based on their local time.
- **CORS-Ready Middleware**: Configured for seamless integration with web-based frontends and cross-origin dashboards.
- **Resilient Fallbacks**: Integrated logic to handle null or empty returns from the inference pipeline, guaranteeing a valid JSON response to the client.

## ?? Tech Stack
- **Framework**: FastAPI (Asynchronous Event Loop)
- **AI Integration**: Custom Inference Engine (via chain.py)
- **Validation**: Pydantic v2
- **Security**: CORS Middleware Integration

## ?? API Endpoints


| Endpoint | Method | Input | Description |
| :--- | :--- | :--- | :--- |
| / | GET | None | Service Health & Time-Aware Landing Message. |
| /chat | POST | ChatRequest | Core AI chat endpoint for customer inquiries. |

## ?? Testing the Service (PowerShell)

### 1. Check Service Health
`powershell
Invoke-RestMethod -Uri "http://localhost:8000/"
`

### 2. Simulate a Chat Session
`powershell
$body = @{
    user_message = "Why was my bill so high last month?"
    customer_id = "CUST001"
} | ConvertTo-Json

Invoke-RestMethod -Method Post -Uri "http://localhost:8000/chat" -Body $body -ContentType "application/json"
`

## ?? Setup & Deployment
1. **Activate Environment**:
   `powershell
   .\myenv1\Scripts\Activate
   `
2. **Install Requirements**:
   `powershell
   pip install fastapi pydantic uvicorn
   `
3. **Launch Service**:
   `powershell
   uvicorn main:app --reload --port 8001
   `

---
*Developed for Tragerinc Energy — Ensuring resilient, expert-level customer support through modern AI orchestration.*
