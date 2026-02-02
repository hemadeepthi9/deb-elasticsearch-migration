# cnext-backend-deb

Standalone Django backend for DEB (Digital Education Bureau) functionality.

## Features
- **Complete DEB APIs** - News listing, detail, navbar, home page
- **DEB Consumers** - Kafka consumers for cache warming 
- **Dual-Mode DAO** - ORM and Raw SQL support
- **Environment Logging** - Optional detailed consumer logs
- **Shared Database** - Uses same MySQL database as cnext-news

## Architecture Flow

```mermaid
graph TD
    subgraph "External Clients"
        Browser[User Browser]
    end

    subgraph "cnext-backend-deb"
        API[Django REST API]
        DebApp[DEB App Logic]
        MainsiteApp[Mainsite Models]
        Consumers[Kafka Consumers]
    end

    subgraph "Infrastructure"
        Kafka[Kafka Broker]
        Redis[Redis Cache (DB 1)]
        MySQL[(MySQL Database)]
    end

    %% Flows
    Browser -- HTTP Request --> API
    API -- Calls --> DebApp
    DebApp -- Queries (QS/Raw) --> MySQL
    DebApp -- Uses --> MainsiteApp
    
    Kafka -- Push Events --> Consumers
    Consumers -- Process --> DebApp
    Consumers -- Warm Cache --> Redis
    
    API -- Read Cache --> Redis
    MainsiteApp -- ORM Mapping --> MySQL
```

## Project Structure
```
cnext-backend-deb/
├── backend/
│   ├── apps/
│   │   ├── deb/          # DEB API Logic & DAO
│   │   └── mainsite/     # Shared Models (News, Exam, etc.)
│   ├── consumers/
│   │   ├── deb_consumers.py  # Kafka Consumers
│   │   └── helper/           # Consumer Helpers
│   ├── helper/           # Shared utilities
│   ├── services/         # MySQL connection services
│   ├── settings/
│   │   └── base.py
│   └── urls/
│       └── deb_urls.py
├── manage.py
├── requirements.txt
└── .env
```

## Setup

### 1. Install Dependencies
```bash
# Create virtual environment
python3 -m venv env
source env/bin/activate

# Install requirements
pip install -r requirements.txt
```

### 2. Configure Environment
```bash
# Update .env with your credentials
nano .env
```

### 3. Run Migrations (if needed)
```bash
python manage.py migrate
```

### 4. Start Server
```bash
python manage.py runserver 0.0.0.0:8001
```

## API Endpoints

Running on: `http://localhost:8001`

- `GET /api/2/deb/home-page` - DEB home page data
- `GET /api/2/deb/news-listing?category_slug=X&page_type=Y&page=1` - News listing 
- `GET /api/2/deb/news-detail-page?slug=X` - News detail
- `GET /api/2/deb/navbar-listing` - Navbar data

## Consumers

### Start Consumer
```bash
python -m backend.consumers.start_consumer
```

### Enable Logging
Set in `.env`:
```
DEB_CONSUMER_LOGGING=true
```

## Configuration 

### Dual-Mode DAO
- `USE_DB_UTILITY=false` - Use Django ORM (development)
- `USE_DB_UTILITY=true` - Use Raw SQL (production)

### Redis
Uses Redis DB 1 (different from news project)

### Database
Shares `cnext_news_local` database with cnext-news project

## Development

```bash
# Run Django checks
python manage.py check

# Test database connection
python manage.py dbshell

# Start shell
python manage.py shell
```

## Port
Default: **8001** (cnext-news uses 8000)
