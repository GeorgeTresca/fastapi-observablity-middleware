# FastAPI SIEM-Ready Observability Interceptor

A highly optimized structural middleware extension for the FastAPI/Starlette ASGI pipeline. This component implements an inline interceptor pattern to capture deep network metadata, client security posture, and high-precision transaction latency, serializing the data into a hierarchical, SIEM-compliant JSON schema.

---

## 🚀 Key Features

* **Pipeline Interception Isolation:** Fully decouples logging, auditing, and telemetry logic from your application controllers, honoring the **Single Responsibility Principle (SRP)**.
* **Hierarchical Schema Design:** Outputs structured, nested JSON records ready for direct ingestion by enterprise log aggregators (e.g., OpenSearch, Elasticsearch, Splunk, Fluentd).
* **Distributed Tracing (`Correlation ID`):** Tracks inbound trace identities or dynamically instantiates unique `UUIDv4` tokens, injecting them back into egress headers for client-side transaction mapping.
* **Fault Isolation Handling:** Intercepts runtime application failures and gracefully handles them to prevent async task group collapse, while mapping complete structural error contexts.
* **Advanced Ingress Metadata:** Captures ephemeral client ports, protocol schemes, HTTP version boundaries, authorization header compliance flags, and localization headers.

---

## 🗺️ Pipeline Lifecycle Architecture

The component executes inline across the HTTP request lifecycle, capturing performance and network footprints during both request ingress and response egress:

```text
                  [ Client Request ]
                          │
                          ▼
┌────────────────────────────────────────────────────────┐
│ Ingress Hook (Pre-Routing Capture)                     │
│  - Generates immutable trace context (UUIDv4)          │
│  - Captures network layer & security posture           │
│  - Starts high-precision monotonic processing clock    │
└─────────────────────────┬──────────────────────────────┘
                          │
                          ▼ [ await call_next(request) ]
┌────────────────────────────────────────────────────────┐
│ FastAPI Router Engine & Business Logic Core            │
│  - Executes matching application endpoint handler     │
└─────────────────────────┬──────────────────────────────┘
                          │
                          ▼ [ Normal Response OR Exception ]
┌────────────────────────────────────────────────────────┐
│ Egress Hook (Post-Routing Telemetry Integration)       │
│  - Halts performance clock & calculates precise Δt     │
│  - Evaluates byte size and HTTP status code maps        │
│  - Captures and normalizes crash traces if exceptions  │
│  - Injects trace correlation back into egress headers   │
└─────────────────────────┬──────────────────────────────┘
                          │
                          ▼
                  [ Client Response ]
```
##📂 Project Structure
```text
fastapi-observability-middleware/
│
├── .gitignore              
├── middleware.py           # Enriched interceptor middleware engine
└── main.py                 # Core routing configurations & mock controllers
```

## 🛠️ Installation & Setup

1. **Clone the repository or open the project folder inside PyCharm:**
   ```bash
   git clone https://github.com/GeorgeTresca/fastapi-observablity-middleware
   cd fastapi-observability-middleware
   ```

2. **Boot the local application gateway server via Uvicorn:**
   ```bash
   uvicorn main:app --reload
   ```
## 💻 Verification & Testing

Open a separate terminal tab or use a command-line tool like curl to trigger target route endpoints. This drives data execution loops directly through the custom pipeline:

1. **Case Study 1: Successful Resource Query (200 OK)**
```bash
curl "[http://127.0.0.1:8000/api/v1/items?category=electronics](http://127.0.0.1:8000/api/v1/items?category=electronics)"
```
**Console Telemetry Log Output:**
```json
{
  "timestamp": "2026-05-18T09:01:24.811402+00:00",
  "correlation_id": "21d9c408-730b-4bea-b813-217f5cfa2f92",
  "network": {
    "client_ip": "127.0.0.1",
    "client_port": 51690,
    "scheme": "http",
    "http_version": "1.1"
  },
  "request": {
    "method": "GET",
    "path": "/api/v1/items",
    "query_params": {"category": "electronics"},
    "content_type": "none"
  },
  "security": {
    "has_authorization_token": false,
    "has_cookie_context": false
  },
  "client_device": {
    "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36...",
    "accept_language": "en-US,en;q=0.9,ro;q=0.8"
  },
  "response": {
    "status_code": 200,
    "content_length_bytes": "46",
    "content_type": "application/json"
  },
  "telemetry": {
    "duration_ms": 1.18,
    "execution_status": "SUCCESS"
  }
}
```
2. **Case Study 2: System Defect & Core Fault Isolation (500 Internal Server Error)**
 ```bash
   curl [http://127.0.0.1:8000/api/v1/simulate-error](http://127.0.0.1:8000/api/v1/simulate-error)
  ```

**Console Telemetry Log Output:**
```json
{
  "timestamp": "2026-05-18T09:03:53.000604+00:00",
  "correlation_id": "38d70e4a-ad9c-4529-b08d-b96b3961b11a",
  "network": {
    "client_ip": "127.0.0.1",
    "client_port": 52877,
    "scheme": "http",
    "http_version": "1.1"
  },
  "request": {
    "method": "GET",
    "path": "/api/v1/simulate-error",
    "query_params": {},
    "content_type": "none"
  },
  "security": {
    "has_authorization_token": false,
    "has_cookie_context": false
  },
  "client_device": {
    "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36...",
    "accept_language": "en-US,en;q=0.9,ro;q=0.8"
  },
  "response": {
    "status_code": 500,
    "content_length_bytes": null,
    "content_type": "application/json"
  },
  "telemetry": {
    "duration_ms": 0.72,
    "execution_status": "CRITICAL_EXCEPTION"
  },
  "exception_details": {
    "type": "ConnectionRefusedError",
    "message": "The upstream cluster database failed to acknowledge handshake protocol."
  }
}
```
**🏛️ Software Quality Metrics Compliance**


Single Responsibility Principle (SRP): Cross-cutting monitoring, logging, and performance evaluation responsibilities are entirely contained inside middleware.py. Route controllers inside main.py handle purely domain logic without pipeline instrumentation overhead.

High Portability Matrix: Built cleanly on top of Starlette's core abstract middleware layers. This structural extension can be dropped into alternate, separate production FastAPI microservices instantly with a single declaration: app.add_middleware(EnhancedObservabilityMiddleware).

Low Execution Overhead: Relies entirely on highly optimized Python native utilities (time.perf_counter) and standard library string serialization mechanisms, ensuring that request latency footprint impacts remain minimal and bound to sub-millisecond windows.
