**Notification Prioritization Engine**

Round 1 – AI-Native Solution Crafting Test
Cyepro Solutions

**Problem Summary**
Users receive excessive notifications from multiple services (messages, reminders, promotions, alerts, etc.).
Many are repetitive, poorly timed, or low-value.
This system evaluates each incoming notification event and classifies it as:

NOW → send immediately

LATER → defer/schedule

NEVER → suppress

The system prioritizes importance while reducing alert fatigue and ensuring explainability.

**High-Level Architecture**
Logical Flow
Incoming Notification
        ↓
Expiry Check
        ↓
Exact Duplicate Check
        ↓
Near Duplicate Check
        ↓
Fatigue Check
        ↓
Score Computation
        ↓
Classification (NOW / LATER / NEVER)
        ↓
Audit Logging
**Components**
1.FastAPI API Layer
2.Deduplication Engine
3.Fatigue Manager
4.Scoring Engine
5.Classification Layer
6.Audit Logging System

**Decision Logic Design**
Step 1 – Hard Suppression Rules
Expired notifications → NEVER
Exact duplicates → NEVER
Near duplicates → NEVER

Step 2 – Fatigue Evaluation
If user receives ≥ 5 notifications in 10 minutes:
Apply score penalty

Step 3 – Scoring
score = priority_hint
        - fatigue_penalty
        - similarity_penalty
        
Step 4 – Classification
Score	Decision
≥ 70	NOW
40–69	LATER
< 40	NEVER

**Duplicate Prevention Strategy**
__Exact Duplicate__
Uses SHA-256 hash of user_id + dedupe_key
Stored in memory cache
Suppresses identical notifications

__Near Duplicate__
Uses TF-IDF vectorization
Computes cosine similarity
Suppresses if similarity > 0.85

**Alert Fatigue Strategy**
Sliding 10-minute window
If ≥ 5 notifications → fatigue triggered
Fatigue reduces score dynamically
High-priority alerts can still bypass fatigue

**Explainability & Auditability**
Every decision logs:
  Notification ID
  Final decision
  Score
  Reason string
__Audit logs accessible via:__
GET /audit
This ensures transparency and traceability.

**API Interfaces**
__Evaluate Notification__
POST /notifications/evaluate
__Audit Logs__
GET /audit
__Documentation__
GET /
→ Redirects to Swagger UI

**Failure & Fallback Strategy (Design)**
This prototype runs rule-based scoring locally.
In production:
  AI scoring service would run with timeout (e.g., 50ms)
  On timeout → fallback to rule-based scoring
  Circuit breaker pattern would disable failing AI service
  Critical alerts default to NOW (fail-safe)
  No important notifications are silently dropped.

**Scalability & Production Design (Future Improvements)**
This prototype uses in-memory storage.
Production-ready design would include:
  PostgreSQL → notification history + audit logs
  Redis → dedupe cache + fatigue counters
  Message Queue → deferred (LATER) notifications
  Metrics system (Prometheus/Grafana)
  Horizontal scaling with stateless API nodes

**Tradeoffs Made**
  In-memory storage used for simplicity
  TF-IDF used instead of embeddings for lightweight prototype
  LATER is classification only (not scheduled in this version)
  No persistent database to reduce setup complexity
Design favors clarity and explainability over infrastructure complexity.

**How To Run**
python -m venv venv
venv\Scripts\activate
pip install fastapi uvicorn scikit-learn
python -m uvicorn app.main:app --reload
**Open:**
http://127.0.0.1:8000

**Evaluation Coverage**
✔ Now / Later / Never classification
✔ Exact duplicate prevention
✔ Near duplicate prevention
✔ Alert fatigue handling
✔ Expiry handling
✔ Explainable decisions
✔ Auditable logs
✔ Clean API design

**Tools Used**
Python 3.12
FastAPI
Scikit-learn
Uvicorn

