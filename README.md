# AI Resume Analyzer & ATS Score System

A production-ready AI-powered web application that analyzes resumes against job descriptions and generates an ATS (Applicant Tracking System) score along with actionable improvement suggestions.

![Python](https://img.shields.io/badge/Python-3.11-blue)
![Django](https://img.shields.io/badge/Django-4.2-green)
![React](https://img.shields.io/badge/React-18-blue)
![License](https://img.shields.io/badge/License-MIT-yellow)

## Features

- **Resume Upload**: Support for PDF and DOCX file formats
- **NLP Processing**: Advanced text extraction using PyMuPDF with spaCy for NER and skill extraction
- **ATS Scoring**: Weighted scoring system (40% Skills, 30% Keywords, 20% Experience, 10% Structure)
- **Smart Suggestions**: AI-generated recommendations for resume improvements
- **Real-time Visualization**: Interactive charts and progress bars
- **Authentication**: JWT-based user authentication
- **History Tracking**: View and compare past analyses
- **PDF Export**: Generate detailed analysis reports

## Tech Stack

### Backend
- **Framework**: Django 4.2 with Django REST Framework
- **NLP**: spaCy + Sentence Transformers for semantic similarity
- **PDF Processing**: PyMuPDF, pdfminer.six
- **Database**: SQLite (default), PostgreSQL (production)
- **Authentication**: djangorestframework-simplejwt

### Frontend
- **Framework**: React 18
- **Routing**: React Router v6
- **Charts**: Recharts
- **Styling**: Custom CSS with CSS variables
- **HTTP Client**: Axios with interceptors

## Getting Started

### Prerequisites

- Python 3.11+
- Node.js 18+
- npm or yarn

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd Capstone
```

2. Set up the backend:
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

3. Set up the frontend:
```bash
cd frontend
npm install
```

4. Run the backend:
```bash
cd backend
python manage.py migrate
python manage.py runserver
```

5. Run the frontend (in a new terminal):
```bash
cd frontend
npm start
```

### Docker Deployment

```bash
docker-compose up --build
```

## API Endpoints

### Authentication
- `POST /api/auth/register/` - User registration
- `POST /api/auth/login/` - User login
- `GET /api/auth/me/` - Get current user

### Resumes
- `POST /api/resumes/` - Upload a resume
- `GET /api/resumes/` - List user's resumes
- `GET /api/resumes/{id}/` - Get resume details

### Analysis
- `POST /api/analyze/analyze/` - Analyze a resume
- `GET /api/analyze/{id}/result/` - Get analysis result
- `GET /api/analyze/history/` - Get analysis history

### Documentation
- `GET /api/docs/` - Swagger UI
- `GET /api/schema/` - OpenAPI schema

## Project Structure

```
Capstone/
├── backend/
│   ├── api/                 # REST API
│   │   ├── views.py
│   │   ├── serializers.py
│   │   └── urls.py
│   ├── analyzer/           # Core analysis engine
│   │   ├── models.py       # Database models
│   │   ├── services/        # NLP & analysis services
│   │   │   ├── pdf_processor.py
│   │   │   ├── skill_extractor.py
│   │   │   ├── ats_scorer.py
│   │   │   └── suggestion_engine.py
│   │   └── utils/          # Utilities
│   ├── core/               # Django settings
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/     # React components
│   │   ├── pages/         # Page components
│   │   ├── context/       # React context
│   │   └── utils/         # Utilities
│   └── package.json
├── data/
│   └── skills_database.json
├── docker-compose.yml
└── README.md
```

## ATS Scoring System

| Component | Weight | Description |
|-----------|--------|-------------|
| Skill Match | 40% | Match between resume skills and job requirements |
| Keyword Match | 30% | Presence of important keywords from JD |
| Experience | 20% | Years of experience vs requirements |
| Structure | 10% | Resume format and completeness |

## Environment Variables

Create a `.env` file in the backend directory:

```env
DEBUG=True
SECRET_KEY=your-secret-key
ALLOWED_HOSTS=localhost,127.0.0.1
DATABASE_URL=sqlite:///db.sqlite3
JWT_SECRET_KEY=your-jwt-secret
```

## Deployment

### Docker (Recommended)

```bash
docker-compose up -d
```

### Manual Deployment

1. Set up a PostgreSQL database
2. Configure environment variables
3. Run migrations: `python manage.py migrate`
4. Collect static files: `python manage.py collectstatic`
5. Use gunicorn: `gunicorn core.wsgi:application`

## Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Open a Pull Request

## License

This project is licensed under the MIT License.
