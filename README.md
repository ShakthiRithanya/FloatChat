# FloatChat 🌊

**AI-Powered Conversational Interface for ARGO Ocean Data Discovery and Visualization**

Built for Smart India Hackathon (SIH) 2025

## 🎯 Project Overview

FloatChat democratizes access to complex oceanographic datasets through natural language queries, enabling researchers, students, and ocean enthusiasts to explore ARGO float data intuitively.

### Key Features
- 🤖 **AI-Powered Chat Interface** - Natural language queries using RAG pipeline
- 📊 **Dynamic Visualizations** - Interactive plots, maps, and 3D ocean data views
- 🗄️ **Intelligent Data Retrieval** - Vector embeddings + SQL for semantic search
- 🌍 **Geospatial Analysis** - ARGO float trajectories and parameter mapping
- 🔄 **Real-time Data Ingestion** - Process NetCDF files from ARGO repositories

## 🏗️ Architecture

```
FloatChat/
├── backend/              # FastAPI server
│   ├── api/             # REST endpoints
│   ├── core/            # Configuration & utilities
│   ├── models/          # Database models
│   ├── services/        # Business logic
│   └── rag/             # RAG pipeline & LLM integration
├── frontend/            # Streamlit dashboard
│   ├── components/      # Reusable UI components
│   ├── pages/           # Multi-page app
│   └── utils/           # Helper functions
├── data_pipeline/       # ETL & data processing
│   ├── ingest/          # NetCDF ingestion
│   ├── transform/       # Data transformation
│   └── embeddings/      # Vector generation
├── database/            # Database schemas & migrations
├── docker/              # Docker configurations
└── notebooks/           # Jupyter notebooks for analysis
```

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- Docker & Docker Compose
- PostgreSQL 14+
- 8GB+ RAM (for LLM inference)

### Installation

1. **Clone and setup environment**
```bash
cd "Float chat"
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

2. **Configure environment variables**
```bash
cp .env.example .env
# Edit .env with your configurations
```

3. **Start services with Docker**
```bash
docker-compose up -d
```

4. **Initialize database**
```bash
cd backend
python -m alembic upgrade head
python scripts/seed_data.py
```

5. **Run the application**
```bash
# Terminal 1: Backend API
cd backend
uvicorn main:app --reload --port 8000

# Terminal 2: Frontend Dashboard
cd frontend
streamlit run app.py
```

6. **Access the application**
- Frontend: http://localhost:8501
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## 📊 Data Sources

- **ARGO FTP**: ftp.ifremer.fr/ifremer/argo
- **INCOIS**: https://incois.gov.in/OON/index.jsp
- **Indian Ocean Data**: Specialized datasets for regional analysis

## 🛠️ Tech Stack

### Backend
- **FastAPI** - High-performance API framework
- **SQLAlchemy** - ORM for PostgreSQL
- **LangChain** - RAG pipeline orchestration
- **FAISS** - Vector similarity search
- **Sentence Transformers** - Embedding generation

### Frontend
- **Streamlit** - Interactive dashboard
- **Plotly** - Dynamic visualizations
- **Folium/Leaflet** - Geospatial mapping
- **Pandas** - Data manipulation

### Data Processing
- **xarray** - NetCDF file handling
- **PyArrow** - Parquet format support
- **GeoPandas** - Geospatial operations

### AI/ML
- **Ollama** - Local LLM inference (Qwen/Mistral/LLaMA)
- **HuggingFace Transformers** - Model loading
- **LangChain** - RAG implementation

## 📖 Example Queries

```
"Show me salinity profiles near the equator in March 2023."
"Compare BGC parameters in the Arabian Sea for the last six months."
"List active ARGO floats near 10°N, 75°E."
"Plot temperature variation with depth for float ID 2903321."
"What's the average dissolved oxygen at 500m depth in the Indian Ocean?"
```

## 🗂️ Project Structure Details

### Backend Services
- **Data Ingestion API** (`/api/ingest`) - Upload and process NetCDF files
- **Query API** (`/api/query`) - Natural language to SQL/data retrieval
- **Visualization API** (`/api/visualize`) - Generate plots and maps
- **RAG Pipeline** - Context retrieval + LLM generation

### Frontend Pages
- **Chat Interface** - Conversational AI interaction
- **Map Explorer** - ARGO float locations and trajectories
- **Data Browser** - Browse and filter datasets
- **Analytics Dashboard** - Statistics and insights
- **Admin Panel** - Data management and monitoring

## 🐳 Docker Deployment

```bash
# Build and run all services
docker-compose up --build

# Scale specific services
docker-compose up --scale backend=3

# View logs
docker-compose logs -f backend
```

## 🧪 Development

### Running Tests
```bash
# Backend tests
cd backend
pytest tests/ -v

# Frontend tests
cd frontend
pytest tests/ -v
```

### Code Quality
```bash
# Format code
black .
isort .

# Lint
flake8 .
mypy .
```

## 📈 Roadmap

- [x] Project scaffolding
- [ ] NetCDF ingestion pipeline
- [ ] PostgreSQL schema design
- [ ] FAISS vector store setup
- [ ] RAG pipeline implementation
- [ ] Basic chat interface
- [ ] Geospatial visualizations
- [ ] Advanced analytics
- [ ] Role-based access control
- [ ] Production deployment

## 🤝 Contributing

This project is developed for SIH 2025. For questions or contributions, please contact the team.

## 📄 License

MIT License - See LICENSE file for details

## 🙏 Acknowledgments

- ARGO Program for oceanographic data
- INCOIS for Indian Ocean datasets
- Smart India Hackathon 2025

---

**Built with ❤️ for ocean data exploration**
