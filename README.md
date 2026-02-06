# Autonomous Insurance Claims Processing Agent

An AI-powered agent that extracts key fields from FNOL (First Notice of Loss) documents, identifies missing or inconsistent fields, classifies claims, and routes them to the appropriate workflow.

## 🚀 Features

- **AI-Powered Extraction**: Uses Google Gemini models to extract structured data from unstructured FNOL documents
- **PDF & TXT Support**: Handles both PDF documents (with OCR fallback) and plain text files
- **Smart Validation**: Identifies missing mandatory fields and data inconsistencies
- **Intelligent Routing**: Classifies claims based on business rules:
  - **Fast Track**: Damage < $25,000 with complete data
  - **Manual Review**: Missing mandatory fields
  - **Investigation**: Fraud indicators detected
  - **Specialist Queue**: Injury claims
  - **Standard Processing**: Default route
- **Modern UI**: React frontend with real-time results display

## 📋 Fields Extracted

| Category | Fields |
|----------|--------|
| **Policy Information** | Policy Number, Policyholder Name, Effective Dates |
| **Incident Information** | Date, Time, Location, Description |
| **Involved Parties** | Claimant, Third Parties, Contact Details |
| **Asset Details** | Asset Type, Asset ID (VIN), Make, Model, Year, Estimated Damage |
| **Other** | Claim Type, Attachments, Initial Estimate |

## 🛠️ Tech Stack

- **Backend**: Python 3.11+, FastAPI, Motor (async MongoDB)
- **Frontend**: React 18, TypeScript, Vite, TailwindCSS
- **Database**: MongoDB
- **AI**: Google Gemini 1.5 Flash
- **PDF Processing**: pdfplumber, pytesseract (OCR)

## 📦 Project Structure

```
synapx/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI application
│   │   ├── config.py            # Environment configuration
│   │   ├── database.py          # MongoDB connection
│   │   ├── models/              # Pydantic models
│   │   │   ├── claim.py         # Claim data models
│   │   │   └── routing.py       # Routing result models
│   │   ├── services/            # Business logic
│   │   │   ├── extractor.py     # PDF/TXT extraction
│   │   │   ├── llm_processor.py # LLM field extraction
│   │   │   ├── validator.py     # Field validation
│   │   │   └── router.py        # Routing rules engine
│   │   └── routers/
│   │       └── claims.py        # API endpoints
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── components/          # React components
│   │   ├── services/            # API client
│   │   └── types/               # TypeScript interfaces
│   ├── package.json
│   └── Dockerfile
├── sample_fnol/                  # Sample FNOL documents
├── docker-compose.yml
└── README.md
```

## 🚀 Quick Start

### Option 1: Docker (Recommended)

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd synapx
   ```

2. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env and add your OpenAI API key
   ```

3. **Start with Docker Compose**
   ```bash
   docker-compose up --build
   ```

4. **Access the application**
   - Frontend: http://localhost:3000
   - API Docs: http://localhost:8000/docs

### Option 2: Local Development

#### Backend

1. **Navigate to backend directory**
   ```bash
   cd backend
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # Linux/Mac
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment**
   ```bash
   cp .env.example .env
   # Edit .env with your settings
   ```

5. **Start MongoDB** (if not using Docker)
   ```bash
   # Make sure MongoDB is running on localhost:27017
   ```

6. **Run the server**
   ```bash
   uvicorn app.main:app --reload
   ```

#### Frontend

1. **Navigate to frontend directory**
   ```bash
   cd frontend
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

3. **Start development server**
   ```bash
   npm run dev
   ```

## 📡 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/v1/claims/process` | Upload and process FNOL document |
| `GET` | `/api/v1/claims` | List all processed claims |
| `GET` | `/api/v1/claims/{id}` | Get claim by ID |
| `PATCH` | `/api/v1/claims/{id}/status` | Update claim status |
| `DELETE` | `/api/v1/claims/{id}` | Delete a claim |

### Response Format

```json
{
  "extractedFields": {
    "policyInfo": { ... },
    "incidentInfo": { ... },
    "involvedParties": [ ... ],
    "assetDetails": { ... },
    "claimType": "collision",
    "attachments": [ ... ],
    "initialEstimate": 8500
  },
  "missingFields": [],
  "recommendedRoute": "fast_track",
  "reasoning": "Estimated damage ($8,500.00) is below fast-track threshold..."
}
```

## 🧪 Sample FNOL Documents

The `sample_fnol/` directory contains test documents for different routing scenarios:

| File | Expected Route | Description |
|------|----------------|-------------|
| `claim_001_complete_fasttrack.txt` | Fast Track | Complete claim, damage < $25k |
| `claim_002_missing_fields.txt` | Manual Review | Missing policy number, VIN, etc. |
| `claim_003_fraud_keywords.txt` | Investigation | Contains "staged", "inconsistent" |
| `claim_004_injury.txt` | Specialist Queue | Bodily injury claim |
| `claim_005_standard_commercial.txt` | Standard Processing | Commercial account, damage < $25k |

## ⚙️ Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `GEMINI_API_KEY` | Google Gemini API key for LLM extraction | Required |
| `GEMINI_MODEL` | Gemini model to use | `gemini-1.5-flash` |
| `MONGODB_URL` | MongoDB connection string | `mongodb://localhost:27017` |
| `MONGODB_DB_NAME` | Database name | `insurance_claims` |
| `DAMAGE_THRESHOLD` | Fast-track threshold | `25000.0` |
| `DEBUG` | Enable debug mode | `false` |

## 📊 Routing Rules

Claims are routed based on these priority rules:

1. **Manual Review** (Priority 3)
   - Any mandatory field is missing

2. **Investigation** (Priority 1 - Highest)
   - Description contains: "fraud", "staged", "inconsistent", "suspicious", etc.

3. **Specialist Queue** (Priority 2)
   - Claim type is "injury" or "bodily_injury"

4. **Fast Track** (Priority 5)
   - Estimated damage < $25,000
   - All mandatory fields present
   - No fraud indicators

5. **Standard Processing** (Priority 4)
   - Default for all other claims

## 🔒 Security Considerations

- API keys should never be committed to version control
- Use environment variables for all sensitive configuration
- In production, consider adding authentication (JWT, OAuth)
- Implement rate limiting for API endpoints

## 📝 License

This project was created as an assessment for Synapx.

## 🤝 Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request
