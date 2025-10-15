# FastAPI User Management API - Practice Project

A complete FastAPI application with PostgreSQL. This project demonstrates modern Python web API development with proper structure, error handling, testing, and Docker deployment.

## 🚀 Quick Start

### Prerequisites
- Docker and Docker Compose
- UV (Python package manager) or Python 3.10+
- Git (optional)

### Installation & Setup

1. **Clone or create the project:**
   ```bash
   mkdir fastapi_practice
   cd fastapi_practice
   # Copy all project files here
   ```

2. **Start the application:**
   ```bash
   make run
   ```

3. **Access the API:**
   - Interactive API Documentation: http://localhost:8000/docs
   - Alternative Documentation: http://localhost:8000/redoc
   - API Base URL: http://localhost:8000

## 📁 Project Structure

```
fastapi_practice/
├── docker-compose.yml      # Multi-container orchestration
├── Dockerfile             # Python API container
├── Makefile              # Common commands
├── pyproject.toml        # Python dependencies and config
├── uv.lock              # Locked dependency versions
├── bin/
│   └── postgres/
│       └── init-db.sql   # Database initialization
├── app/
│   ├── __init__.py
│   ├── main.py          # FastAPI application entry point
│   ├── database.py      # Database connection management
│   ├── models.py        # Pydantic models for request/response
│   └── routers/
│       ├── __init__.py
│       └── users.py     # User-related API endpoints
└── tests/
    ├── __init__.py
    └── test_users.py    # API endpoint tests
```

## 🛠 Available Commands

```bash
# Start the full application (API + Database)
make run

# Run tests
make test

# Stop all containers
make stop

# Clean up containers and volumes
make clean
```

## 📚 API Endpoints

### Users Management

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/v1/users/` | List all users (with pagination) |
| `POST` | `/api/v1/users/` | Create a new user |
| `GET` | `/api/v1/users/{id}` | Get user by ID |
| `PUT` | `/api/v1/users/{id}` | Update user |
| `DELETE` | `/api/v1/users/{id}` | Soft delete user |
| `POST` | `/api/v1/users/{id}/reactivate` | Reactivate deleted user |

### Projects Management

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/v1/projects/` | List all projects (with pagination) |
| `POST` | `/api/v1/projects/` | Create a new project |
| `GET` | `/api/v1/projects/{id}` | Get project by ID |
| `PUT` | `/api/v1/projects/{id}` | Update project |
| `DELETE` | `/api/v1/projects/{id}` | Soft delete project |
| `POST` | `/api/v1/projects/{id}/restore` | Restore deleted project |

### System Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | API welcome message |
| `GET` | `/health` | Health check |

## 🔧 API Features

- **Pagination**: List endpoints support `page` and `size` parameters
- **Search**: Filter users by name or email with `search` parameter  
- **Validation**: Input validation with Pydantic models
- **Error Handling**: Proper HTTP status codes and error messages
- **Soft Delete**: Users are deactivated, not permanently deleted
- **Auto Documentation**: Swagger UI and ReDoc automatically generated

## 💾 Database Schema

### Users Table
```sql
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    age INTEGER CHECK (age > 0 AND age < 150),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE
);
```

### Projects Table
```sql
CREATE TABLE projects (
    id SERIAL PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    description TEXT,
    owner_id INTEGER REFERENCES users(id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE
);
```

The database comes pre-populated with sample users for testing.

## 🧪 Testing

Run the test suite:
```bash
make test
```

Or run specific tests:
```bash
# Run tests locally (requires dependencies installed)
uv run pytest tests/ -v

# Run a specific test
uv run pytest tests/test_users.py::test_create_user -v
```

## 🛠 Development Setup

### Local Development (without Docker)

1. **Install dependencies:**
   ```bash
   uv sync
   # or with pip: pip install -r requirements.txt
   ```

2. **Start PostgreSQL:**
   ```bash
   docker run --name postgres-local \
     -e POSTGRES_PASSWORD=postgres \
     -e POSTGRES_DB=userdb \
     -p 5432:5432 -d postgres:16
   ```

3. **Run the API locally:**
   ```bash
   uv run uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
   ```

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `DATABASE_URL` | `host=postgres dbname=userdb user=postgres password=postgres` | PostgreSQL connection string |

## 📖 Usage Examples

### Create a User
```bash
curl -X POST "http://localhost:8000/api/v1/users/" \
     -H "Content-Type: application/json" \
     -d '{
       "name": "John Doe",
       "email": "john@example.com",
       "age": 30
     }'
```

### Get Users with Pagination
```bash
curl "http://localhost:8000/api/v1/users/?page=1&size=5&search=alice"
```

### Update a User
```bash
curl -X PUT "http://localhost:8000/api/v1/users/1" \
     -H "Content-Type: application/json" \
     -d '{"name": "Jane Doe", "age": 31}'
```

## 🎯 Practice Exercises

This project is designed for technical interview practice. Try these exercises:

### Beginner Level
1. **Test all endpoints** using the interactive documentation
2. **Create and modify users** through the API
3. **Run the test suite** and understand the test structure

### Intermediate Level
1. **Add input validation** (e.g., minimum age requirements)
2. **Create a statistics endpoint** showing user counts by age groups
3. **Add email domain validation** to only allow certain domains
4. **Implement user search** with multiple criteria

### Advanced Level
1. **Add authentication** with API keys or JWT tokens
2. **Implement user roles** and permissions
3. **Add rate limiting** to prevent API abuse
4. **Create audit logging** for all user changes
5. **Add caching** with Redis for frequently accessed data

## 🔍 Key Learning Points

- **FastAPI Features**: Auto-documentation, dependency injection, async support
- **Database Management**: Connection handling, transactions, migrations
- **API Design**: RESTful endpoints, proper HTTP status codes, error handling
- **Testing**: Unit tests, integration tests, test fixtures
- **Docker**: Multi-container applications, development vs production configs
- **Python Best Practices**: Type hints, code organization, error handling

## 🐛 Troubleshooting

### Common Issues

**Docker build fails with UV lock error:**
```bash
# Generate the lock file first
uv lock
make run
```

**Database connection errors:**
```bash
# Ensure PostgreSQL container is healthy
docker compose logs postgres
```

**Port already in use:**
```bash
# Stop existing containers
make stop
# Or kill processes on port 8000
lsof -ti:8000 | xargs kill
```

**Tests failing:**
```bash
# Ensure the API container is running
make run
# Then run tests in another terminal
make test
```

## 🏗 Technical Stack

- **Framework**: FastAPI 0.115+
- **Database**: PostgreSQL 16
- **ORM**: Raw SQL with psycopg3
- **Validation**: Pydantic v2
- **Testing**: pytest + httpx
- **Package Management**: UV
- **Containerization**: Docker + Docker Compose
- **Documentation**: Auto-generated with Swagger UI

## 📝 License

This project is for educational purposes. Feel free to use it for interview practice and learning.

## 🤝 Contributing

This is a practice project, but improvements are welcome:

1. Fork the repository
2. Create a feature branch
3. Add tests for new features  
4. Submit a pull request

## 📞 Support

For questions about this practice project:

1. Check the interactive API docs at `/docs`
2. Review the test files for usage examples
3. Examine the code structure in the `app/` directory

Happy practicing! 🚀