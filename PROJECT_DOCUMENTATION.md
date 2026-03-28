# AI Resume Analyzer & ATS Score System
## Project Documentation

---

## Project Overview

This is a production-ready AI-powered web application that analyzes resumes against job descriptions and generates an ATS (Applicant Tracking System) score along with actionable improvement suggestions and CV content additions.

---

## Table of Contents

1. [Project Architecture](#project-architecture)
2. [Technology Stack](#technology-stack)
3. [Features](#features)
4. [Workflow](#workflow)
5. [API Endpoints](#api-endpoints)
6. [ATS Scoring System](#ats-scoring-system)
7. [NLP Pipeline](#nlp-pipeline)
8. [Database Schema](#database-schema)
9. [Setup & Installation](#setup--installation)
10. [Deployment](#deployment)

---

## Project Architecture

```
AI Resume Analyzer/
├── backend/                    # Django REST API
│   ├── api/                    # REST API endpoints
│   │   ├── views.py          # API views and serializers
│   │   ├── urls.py          # URL routing
│   │   ├── serializers.py    # Data serialization
│   │   └── admin.py         # Admin interface
│   ├── analyzer/              # Core analysis engine
│   │   ├── models.py        # Database models
│   │   ├── services/        # Business logic
│   │   │   ├── pdf_processor.py       # PDF text extraction
│   │   │   ├── text_extractor.py      # Text processing
│   │   │   ├── skill_extractor.py    # NLP skill extraction
│   │   │   ├── job_desc_parser.py    # JD parsing
│   │   │   ├── similarity_engine.py  # ML similarity
│   │   │   ├── ats_scorer.py         # ATS scoring
│   │   │   └── suggestion_engine.py  # Recommendations
│   │   └── utils/
│   │       └── report_generator.py   # PDF report generation
│   └── core/                  # Django settings
├── frontend/                   # React application
│   └── src/
│       ├── components/       # UI components
│       ├── pages/           # Page views
│       ├── context/         # React context
│       └── utils/          # Utilities
├── data/                     # Skills database
├── docker-compose.yml        # Docker setup
└── requirements.txt         # Dependencies
```

---

## Technology Stack

### Backend
| Technology | Purpose |
|-----------|---------|
| Django 4.2 | Web framework |
| Django REST Framework | REST API |
| spaCy | NLP processing |
| Sentence Transformers | Semantic similarity |
| PyMuPDF | PDF text extraction |
| scikit-learn | ML/TF-IDF |
| PostgreSQL/SQLite | Database |
| JWT (SimpleJWT) | Authentication |

### Frontend
| Technology | Purpose |
|-----------|---------|
| React 18 | UI framework |
| React Router 6 | Routing |
| Recharts | Data visualization |
| Axios | HTTP client |
| Lucide React | Icons |

---

## Features

### 1. Resume Upload & Processing
- Support for PDF and DOCX formats
- Multi-column layout detection
- OCR for embedded images (optional)
- Text extraction and cleaning

### 2. NLP Processing
- **Named Entity Recognition (NER)** - Extracts names, organizations, locations
- **Skill Extraction** - Identifies technical and soft skills
- **Experience Parsing** - Extracts years of experience
- **Education Parsing** - Identifies degrees and institutions

### 3. Job Description Analysis
- Required skills extraction
- Experience requirements parsing
- Education requirements identification
- Role-specific keyword extraction

### 4. ATS Scoring System
Weighted scoring based on:
- **Skill Match (25%)** - Technical skills alignment
- **Keyword Match (20%)** - Important keywords presence
- **Semantic Similarity (20%)** - Overall content relevance
- **Experience (15%)** - Years and level matching
- **Education (10%)** - Degree requirements
- **Content Quality (10%)** - Formatting and structure

### 5. AI-Powered Suggestions
- Missing skills identification with how-to-add guidance
- Keyword gap analysis
- Action verb recommendations
- Achievement quantification tips
- Role-specific improvements

### 6. CV Content Generator
- Professional summary templates
- Bullet point suggestions
- Skills to add with examples
- Keyword phrases to include

---

## Workflow

### User Flow

```
┌─────────────────────────────────────────────────────────────────────┐
│                         USER WORKFLOW                                │
└─────────────────────────────────────────────────────────────────────┘

1. USER REGISTRATION/LOGIN
       │
       ▼
2. UPLOAD RESUME (PDF/DOCX)
       │
       ▼
3. PASTE JOB DESCRIPTION
       │
       ▼
4. ANALYZE
       │
       ▼
5. VIEW RESULTS
       │
       ├── Overall ATS Score
       ├── Score Breakdown (6 categories)
       ├── Skills Analysis (matched/missing)
       ├── Suggestions
       └── CV Additions (what to add)
```

### Backend Processing Flow

```
┌─────────────────────────────────────────────────────────────────────┐
│                    BACKEND PROCESSING FLOW                           │
└─────────────────────────────────────────────────────────────────────┘

1. RECEIVE REQUEST
    │
    ├── Upload resume file
    └── Receive job description
    │
    ▼
2. RESUME PROCESSING
    │
    ├── Extract text (PyMuPDF)
    ├── Clean and normalize text
    ├── Extract skills (spaCy + PhraseMatcher)
    ├── Extract experience
    ├── Extract education
    └── Extract NER entities
    │
    ▼
3. JOB DESCRIPTION PARSING
    │
    ├── Parse required skills
    ├── Extract experience requirements
    ├── Parse education requirements
    ├── Identify role keywords
    └── Extract soft skills
    │
    ▼
4. SIMILARITY CALCULATION
    │
    ├── TF-IDF Vectorization
    ├── Sentence Transformer Embeddings
    └── Cosine Similarity
    │
    ▼
5. ATS SCORING
    │
    ├── Calculate skill match (25%)
    ├── Calculate keyword match (20%)
    ├── Calculate semantic similarity (20%)
    ├── Calculate experience score (15%)
    ├── Calculate education score (10%)
    └── Calculate content quality (10%)
    │
    ▼
6. GENERATE SUGGESTIONS
    │
    ├── Skill suggestions
    ├── Keyword suggestions
    ├── Experience suggestions
    ├── Education suggestions
    └── Content suggestions
    │
    ▼
7. GENERATE CV ADDITIONS
    │
    ├── Summary templates
    ├── Skills to add
    ├── Bullet point templates
    └── Keyword phrases
    │
    ▼
8. SAVE & RETURN RESULTS
    │
    ├── Store in database
    ├── Generate report (optional)
    └── Return JSON response
```

---

## API Endpoints

### Authentication
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/register/` | User registration |
| POST | `/api/auth/login/` | User login |
| GET | `/api/auth/me/` | Get current user |
| POST | `/api/auth/token/refresh/` | Refresh JWT token |

### Resumes
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/resumes/` | Upload resume |
| GET | `/api/resumes/` | List user resumes |
| GET | `/api/resumes/{id}/` | Get resume details |

### Analysis
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/analyze/analyze/` | Analyze resume vs JD |
| GET | `/api/analyze/{id}/result/` | Get analysis result |
| GET | `/api/analyze/history/` | Get analysis history |
| GET | `/api/analyze/{id}/cv_additions/` | Get CV additions |
| POST | `/api/analyze/{id}/export_report/` | Export PDF report |

---

## ATS Scoring System

### Score Weights
```
┌────────────────────────────────────────┐
│           ATS SCORE BREAKDOWN           │
├────────────────────────────────────────┤
│  Skill Match          │   25%         │
│  Keyword Match        │   20%         │
│  Semantic Similarity   │   20%         │
│  Experience           │   15%         │
│  Education            │   10%         │
│  Content Quality      │   10%         │
├────────────────────────────────────────┤
│  TOTAL               │  100%          │
└────────────────────────────────────────┘
```

### Score Interpretation
| Score Range | Grade | Recommendation |
|-------------|-------|----------------|
| 85-100 | A+ / A | Highly Recommended |
| 75-84 | A- / B+ | Strong Candidate |
| 65-74 | B / B- | Consider |
| 55-64 | C+ / C | Borderline |
| 45-54 | C- / D | Needs Improvement |
| 0-44 | F | Not Recommended |

---

## NLP Pipeline

### 1. Text Extraction
```python
# PDF Processing
- Use PyMuPDF for text extraction
- Handle multi-column layouts
- Extract from embedded images (OCR)
- Clean and normalize text
```

### 2. Skill Extraction
```python
# spaCy + PhraseMatcher
- Load pre-trained model (en_core_web_sm)
- Create phrase matcher with skills database
- Categories: programming, frameworks, databases, cloud, ML/AI, tools
```

### 3. Semantic Similarity
```python
# Sentence Transformers
- Model: all-MiniLM-L6-v2
- Generate embeddings for resume and JD
- Calculate cosine similarity
```

---

## Database Schema

### Models

#### Resume
```
- id (UUID)
- user (FK to User)
- file (FileField)
- file_type (PDF/DOCX)
- original_filename
- extracted_text
- is_processed
- created_at, updated_at
```

#### AnalysisResult
```
- id (UUID)
- resume (FK to Resume)
- job_description
- ats_score
- skill_match_score
- keyword_match_score
- experience_score
- structure_score
- matched_skills (JSON)
- missing_skills (JSON)
- suggestions (JSON)
- status (pending/processing/completed/failed)
- created_at, completed_at
```

#### UserProfile
```
- user (OneToOne with User)
- company
- job_title
- phone
- total_analyses
- subscription_type
```

---

## Setup & Installation

### Prerequisites
- Python 3.11+
- Node.js 18+
- npm or yarn

### Backend Setup
```bash
# Navigate to backend
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Download spaCy model
python -m spacy download en_core_web_sm

# Run migrations
python manage.py makemigrations
python manage.py migrate

# Start server
python manage.py runserver
```

### Frontend Setup
```bash
# Navigate to frontend
cd frontend

# Install dependencies
npm install

# Start development server
npm start
```

### Docker Setup
```bash
# Build and run
docker-compose up --build

# Access at
# Frontend: http://localhost:3000
# Backend: http://localhost:8000
# API Docs: http://localhost:8000/api/docs/
```

---

## Deployment

### Docker (Recommended)
```bash
docker-compose up -d
```

### Manual Deployment
1. Set up PostgreSQL database
2. Configure environment variables
3. Run migrations: `python manage.py migrate`
4. Collect static files: `python manage.py collectstatic`
5. Use gunicorn: `gunicorn core.wsgi:application`

---

## Sample API Usage

### Register User
```bash
curl -X POST http://localhost:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "johndoe",
    "email": "john@example.com",
    "password": "SecurePass123!",
    "password_confirm": "SecurePass123!",
    "first_name": "John",
    "last_name": "Doe"
  }'
```

### Login
```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "johndoe",
    "password": "SecurePass123!"
  }'
```

### Upload Resume
```bash
curl -X POST http://localhost:8000/api/resumes/ \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "file=@resume.pdf" \
  -F "job_description=Paste job description here..."
```

### Analyze
```bash
curl -X POST http://localhost:8000/api/analyze/analyze/ \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "resume_id": "uuid-here",
    "job_description": "Full job description..."
  }'
```

---

## Project Statistics

- **Total Files Created**: ~50
- **Backend Files**: 25+
- **Frontend Files**: 20+
- **Lines of Code**: ~5000+
- **API Endpoints**: 12+
- **NLP Models Used**: 3 (spaCy, Sentence Transformers, TF-IDF)

---

## Future Enhancements

1. **LLM Integration** - Use GPT/Claude for intelligent suggestions
2. **Real-time Collaboration** - Multiple users analyzing together
3. **Resume Comparison** - Compare multiple resumes for same JD
4. **Cover Letter Generator** - AI-generated cover letters
5. **Job Matching** - Match resumes to suitable jobs
6. **Mobile App** - React Native mobile application
7. **Analytics Dashboard** - Track application success rates

---

## Credits

Built with ❤️ for the 4th Semester Capstone Project

**Technologies Used:**
- Django & Django REST Framework
- React & Node.js
- spaCy & Sentence Transformers
- PyMuPDF & pdfminer
- scikit-learn

---

*Last Updated: March 2026*
