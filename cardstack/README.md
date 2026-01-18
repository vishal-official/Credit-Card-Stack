# CardStack: Premium Credit Card Life-Cycle Manager

![Final Dashboard State](file:///Users/vishal/.gemini/antigravity/brain/97d14681-7417-42de-a1ce-c8f5450483fa/cardstack_final_verification_1768754704616.png)

CardStack is a premium, local-first intelligent system designed for high-net-worth individuals and families to manage their credit card portfolio with surgical precision. It combines high-performance data processing with modern AI to maximize every Rupee spent.

## Core Pillars

### 1. Interactive Portfolio Management
Manage your cards with a sleek, modern dashboard built for speed and clarity.
*   **Dynamic Card Deck**: Add/Remove cards instantly with real-time updates.
*   **Spending Intelligence**: Category-wise breakdown of expenses.
*   **Milestone Monitoring**: Never miss a fee-waiver or bonus threshold again.

### 2. Gemini-Powered AI Agent
The embedded **Gemini Portfolio AI** isn't just a chatbot; it's a functional assistant.
*   **Tool-Augmented Chat**: "Add my new HDFC Infinia card" or "Record ₹5,000 for dinner." The agent executes these actions directly on your backend.
*   **Strategic Optimization**: Ask Gemini for real-time purchase advice. It analyzes your entire stack to find the best effective reward rate.

### 3. Automated Statement Parsing
Stop manual entry. Upload PDF/CSV statements directly.
*   **Zero-Effort Ingestion**: Automatically extracts dates, merchants, and amounts.
*   **LLM-Assisted Categorization**: Uses intelligent heuristics to map transactions to the right reward buckets.

---

## Technical Architecture: Why Python + React?

CardStack uses a hybrid "Local-First" architecture that prioritizes logic and security without sacrificing user experience.

### Why Python for the Backend?
For a project focused on financial data and AI integration, **Python** was the only choice:
1.  **AI Native Ecosystem**: The `google-generativeai` SDK and function-calling capabilities are first-class in Python, making the agent integration seamless.
2.  **Financial Analysis**: Libraries like `pandas` and `SQLAlchemy` allow for robust, type-safe data modeling and complex reward calculations (greedy optimization logic) that are more procedurally complex in JavaScript.
3.  **PDF/CSV Processing**: Python’s mature PDF parsing ecosystem (`pdfplumber`) is significantly more reliable for extracting tabular data from bank statements than JS alternatives.

### Why React for the Frontend?
While Python handles the "brain," **JavaScript (React/Vite)** handles the "body":
*   **Premium UI/UX**: Achieving glassmorphism, fluid `framer-motion` animations, and high-performance charts in a web browser is an industry standard for JS.
*   **Real-time Interactivity**: Axios + React state management provides the "snappy" feeling of a premium financial application.

---

## Security & Privacy: Local-First by Design

We understand the sensitivity of financial data. CardStack is built on a **Security-First** philosophy:

> [!IMPORTANT]
> **No Sensitive Data Stored**: CardStack *never* asks for or stores credit card numbers, CVVs, or expirations. We only track nicknames and reward parameters.

1.  **Local SQLite Storage**: Your transaction history stays on *your* machine in a local database file. No central server has access to your data.
2.  **Private AI**: While prompts are sent to Gemini for analysis, they are scoped to your card nicknames and spend categories. No PII (Personally Identifiable Information) is ever transmitted.
3.  **Environment Isolation**: API keys and configurations are managed via a local `.env` file, ensuring no secrets are ever committed to the codebase.

---

## Installation & Quickstart

### Prerequisites
- Python 3.10+
- Node.js & npm (for Web Dashboard)
- Google Gemini API Key

### Backend Setup
```bash
# Install Python dependencies
pip install -r requirements.txt

# Create .env and add GOOGLE_API_KEY
cp .env.example .env

# Initialize and Start API
python3 -m uvicorn cardstack.web_api:app --reload
```

### Frontend Setup
```bash
cd web-dashboard
npm install
npm run dev
```

## Demo & Proof of Work
View the full feature set in action:

![Advanced Features Verification](file:///Users/vishal/.gemini/antigravity/brain/97d14681-7417-42de-a1ce-c8f5450483fa/advanced_features_verification_final_1768753961281.webp)

---

*This project was developed by Antigravity as a showcase of high-end agentic coding and local-first architecture.*
