# Foodi RecSys Analytics API

FastAPI backend for analyzing and monitoring Foodi Recommendation System data.

## 🚀 Quick Start

### 1. Install Dependencies

```bash
cd ui/backend
pip install -r requirements.txt
```

### 2. Environment Setup

```bash
# Copy environment file
cp env.example .env

# Edit .env file with your database credentials
```

### 3. Run the Application

```bash
# Development mode
python -m app.main

# Or using uvicorn directly
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 4. Access API Documentation

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 📋 API Endpoints

### Health Check

- `GET /` - Root endpoint
- `GET /health` - Health check

## 🔧 Configuration

The application uses environment variables for configuration. See `env.example` for available options.

## 📊 Database

The API connects to the PostgreSQL database with the following default settings:

- **Host**: localhost
- **Port**: 5434
- **Database**: foodi_recsys_db
- **Username**: postgres
- **Password**: password

## 🛠️ Development

### Project Structure

```
ui/backend/
├── app/
│   ├── __init__.py
│   ├── main.py          # FastAPI app
│   ├── config.py        # Configuration
│   ├── database.py      # Database setup
│   ├── models/          # SQLAlchemy models
│   ├── routers/         # API routes
│   └── schemas/         # Pydantic schemas
├── requirements.txt
├── env.example
└── README.md
```

### Testing

```bash
# Run tests
pytest

# Run with coverage
pytest --cov=app
```

