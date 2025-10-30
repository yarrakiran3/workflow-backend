# Workflow Automation Platform - Backend

A FastAPI-based backend for a No-Code/Low-Code workflow automation platform with intelligent document processing, vector embeddings, and LLM integration.

## 🚀 Features

- **Document Processing**: Upload and extract text from PDF documents
- **Vector Embeddings**: Create and search embeddings using OpenAI and ChromaDB
- **LLM Integration**: Generate responses using OpenAI GPT models
- **Workflow Management**: Create, update, and execute custom workflows
- **Chat Interface**: Interactive chat with context-aware responses
- **PostgreSQL Database**: Persistent storage for documents, workflows, and chat history

## 📋 Prerequisites

- Python 3.9 or higher
- PostgreSQL 13 or higher
- OpenAI API key
- (Optional) Docker and Docker Compose

## 🛠️ Installation

### Option 1: Local Setup

#### 1. Clone and Setup Environment

```bash
# Create project directory
mkdir workflow-backend
cd workflow-backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate
```

#### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

#### 3. Setup PostgreSQL Database

```bash
# Create database
createdb workflow_db

# Or using psql:
psql -U postgres
CREATE DATABASE workflow_db;
\q
```

#### 4. Configure Environment Variables

```bash
# Copy example env file
cp .env.example .env

# Edit .env file with your settings
```

Required environment variables in `.env`:
```env
DATABASE_URL=postgresql://username:password@localhost:5432/workflow_db
OPENAI_API_KEY=your_openai_api_key_here
```

#### 5. Create Required Directories

```bash
mkdir uploads chroma_db logs
```

#### 6. Run the Application

```bash
# Development mode with auto-reload
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Production mode
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

### Option 2: Docker Setup

#### 1. Create .env File

```bash
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY
```

#### 2. Build and Run with Docker Compose

```bash
# Build and start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

The API will be available at `http://localhost:8000`

## 📚 API Documentation

Once the server is running, visit:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🔌 API Endpoints

### Documents
- `POST /api/documents/upload` - Upload PDF document
- `GET /api/documents/` - List all documents
- `GET /api/documents/{id}` - Get document by ID
- `DELETE /api/documents/{id}` - Delete document

### Workflows
- `POST /api/workflows/` - Create workflow
- `GET /api/workflows/` - List all workflows
- `GET /api/workflows/{id}` - Get workflow by ID
- `PUT /api/workflows/{id}` - Update workflow
- `DELETE /api/workflows/{id}` - Delete workflow

### Embeddings
- `POST /api/embeddings/create` - Create embeddings for document
- `POST /api/embeddings/search` - Search similar chunks

### Chat
- `POST /api/chat/query` - Process chat query through workflow
- `GET /api/chat/history/{workflow_id}` - Get chat history
- `DELETE /api/chat/history/{workflow_id}` - Clear chat history

## 🏗️ Project Structure

```
workflow-backend/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI app initialization
│   ├── config.py            # Configuration settings
│   ├── database.py          # Database connection
│   ├── models.py            # SQLAlchemy models
│   ├── schemas.py           # Pydantic schemas
│   ├── routers/             # API endpoints
│   │   ├── documents.py
│   │   ├── workflows.py
│   │   ├── chat.py
│   │   └── embeddings.py
│   ├── services/            # Business logic
│   │   ├── document_processor.py
│   │   ├── embeddings_service.py
│   │   └── llm_service.py
│   └── utils/
│       └── logger.py        # Logging configuration
├── uploads/                 # Uploaded files
├── chroma_db/              # Vector database
├── logs/                   # Application logs
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .env
└── README.md
```

## 🔧 Configuration

### Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `DATABASE_URL` | PostgreSQL connection string | Yes |
| `OPENAI_API_KEY` | OpenAI API key | Yes |
| `GEMINI_API_KEY` | Google Gemini API key | No |
| `SERPAPI_KEY` | SerpAPI key for web search | No |
| `CHROMA_DB_PATH` | Path to ChromaDB storage | No |
| `UPLOAD_DIR` | Directory for uploaded files | No |
| `MAX_UPLOAD_SIZE` | Max file size in bytes | No |
| `ALLOWED_ORIGINS` | CORS allowed origins | No |

## 🧪 Testing

### Test Document Upload

```bash
curl -X POST "http://localhost:8000/api/documents/upload" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@sample.pdf"
```

### Test Workflow Creation

```bash
curl -X POST "http://localhost:8000/api/workflows/" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "My Workflow",
    "description": "Test workflow",
    "definition_json": {
      "nodes": [],
      "edges": []
    }
  }'
```

## 🐛 Troubleshooting

### Database Connection Issues

```bash
# Check PostgreSQL is running
pg_isready -h localhost -p 5432

# Test connection
psql -U postgres -d workflow_db -c "SELECT 1;"
```

### Python Package Issues

```bash
# Reinstall all packages
pip install --force-reinstall -r requirements.txt

# Upgrade pip
pip install --upgrade pip
```

### Port Already in Use

```bash
# Find process using port 8000
# Windows:
netstat -ano | findstr :8000
# macOS/Linux:
lsof -i :8000

# Kill the process or use different port
uvicorn app.main:app --port 8001
```

## 📝 Development Tips

### Enable Debug Mode

Set `DEBUG=True` in `.env` to see detailed SQL queries and error messages.

### Database Migrations

If you modify models, you may want to use Alembic for migrations:

```bash
# Initialize Alembic
alembic init alembic

# Create migration
alembic revision --autogenerate -m "description"

# Apply migration
alembic upgrade head
```

### Adding New Endpoints

1. Create router in `app/routers/`
2. Add business logic in `app/services/`
3. Import and include router in `app/main.py`

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## 📄 License

This project is licensed under the MIT License.

## 🆘 Support

For issues and questions:
- Check the API documentation at `/docs`
- Review logs in the `logs/` directory
- Enable debug mode for detailed error messages

## 🔒 Security Notes

- Never commit `.env` file
- Keep API keys secure
- Use environment variables for sensitive data
- Enable authentication for production use
- Validate and sanitize all inputs

---

Made with ❤️ using FastAPI