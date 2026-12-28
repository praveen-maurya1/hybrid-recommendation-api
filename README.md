# Hybrid Recommendation System API

A standalone recommendation backend built using Python, FastAPI, PostgreSQL and machine learning.

## Project Overview

This project implements a hybrid recommendation system that combines:

- **Content-Based Filtering (CBF):** Recommends products based on product attributes and similarity.
- **Collaborative Filtering (CF):** Recommends products using user-item interaction patterns.
- **Hybrid Recommendation:** Combines content-based and collaborative recommendations using a 50:50 weighting strategy.
- **Dynamic Product Catalog:** Supports adding and updating catalog products without rebuilding the content-based model from scratch.

## Technology Stack

- Python 3.12
- FastAPI
- PostgreSQL
- SQLAlchemy
- Alembic
- Pandas and NumPy
- Scikit-learn
- SciPy
- Docker
- Pytest

## Database Backup & Migration Notes

The database backup and baseline migration workflow was introduced with AI assistance during project development.

- Existing database schema and data were backed up before migration setup.
- An Alembic baseline migration was created to represent the existing database schema.
- The existing database was stamped with the baseline revision instead of being recreated.
- I implemented this workflow with AI guidance. I am still learning database backup, restore and migration management, and do not claim independent expertise in these areas.

## Development Approach

This project was developed with AI assistance for selected implementation, debugging, configuration and deployment tasks. I have worked through the implementation and testing process and continue to strengthen my understanding of the underlying technologies.

## Installation & Environment Setup

### 1. Clone the Repository

```bash
git clone <repository-url>
cd hybrid-recommendation-api
```

### 2. Create a Virtual Environment

```bash
python -m venv hybridEnv
```

Activate it:

**Windows PowerShell**
```powershell
.\hybridEnv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root.

Configure the following variables:

```env
APP_NAME=Hybrid Recommendation API
APP_ENV=development
DEBUG=False

DATABASE_URL=postgresql+psycopg://username:password@localhost:5432/database_name

DB_ECHO=False
DB_POOL_SIZE=10
DB_MAX_OVERFLOW=20
DB_POOL_TIMEOUT=30
DB_POOL_RECYCLE=1800
DB_CONNECT_TIMEOUT=10

API_V1_PREFIX=/api/v1
LOG_LEVEL=INFO
```

Replace the database credentials and database name with your local PostgreSQL configuration.

**Important:** Never commit `.env` or expose database credentials publicly.

### 5. Run the API

```bash
uvicorn app.main:app --reload
```

### 6. Access API Documentation

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`
- Health Check: `http://localhost:8000/api/v1/health`

## API Endpoints

Base URL: `/api/v1`

### Health Check

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Checks API and database health |

### Recommendation Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/recommend/content` | Content-based recommendations |
| POST | `/recommend/collaborative` | User-based collaborative recommendations |
| POST | `/recommend/hybrid` | Hybrid recommendations |
| POST | `/recommend/content/dynamic` | Content-based recommendations using the live product catalog |
| POST | `/recommend/hybrid/dynamic` | Hybrid recommendations using the live product catalog |

### Request Examples

**1. Content-Based**

```json
{
  "item_name": "Product Name",
  "top_n": 10
}
```

**2. Collaborative Filtering**

```json
{
  "user_id": 317,
  "top_n": 10,
  "min_similarity": 0.0
}
```

**3. Hybrid Recommendation**

```json
{
  "user_id": 317,
  "item_name": "Product Name",
  "top_n": 10,
  "content_weight": 0.5
}
```

**4. Dynamic Content-Based**

```json
{
  "item_name": "Product Name",
  "top_n": 10
}
```

**5. Dynamic Hybrid**

```json
{
  "user_id": 317,
  "item_name": "Product Name",
  "top_n": 10,
  "content_weight": 0.5
}
```
### Request Validation

| Field | Required | Default | Validation |
|---|---|---|---|
| `item_name` | Yes (where applicable) | — | Non-empty string; whitespace is stripped |
| `user_id` | Yes (where applicable) | — | Positive integer |
| `top_n` | No | `10` | 1–50 |
| `min_similarity` | No | `0.0` | 0.0–1.0 |
| `content_weight` | No | `0.5` | 0.0–1.0 |

Invalid request data is rejected by FastAPI/Pydantic with a validation error response (HTTP 422).

### Rate Limiting

- Recommendation endpoints are limited to 60 requests per minute per client IP.
- Rate-limit response: HTTP `429 Too Many Requests`.
- Health endpoint is exempt from this rate limit.

### Interactive API Documentation

Use Swagger UI at `/docs` to explore endpoints, inspect request schemas and execute API requests.

## Recommendation Engine Architecture

The system uses a hybrid recommendation approach combining Content-Based Filtering and User-Based Collaborative Filtering.

### 1. Content-Based Filtering (CBF)

- Uses product categories and TF-IDF-based text similarity.
- Product tags are used for feature extraction.
- Category matching contributes 15% to the content score.
- TF-IDF similarity contributes 85%.
- Limits recommendations to a maximum of two products per brand.

### 2. Collaborative Filtering (CF)

- Uses user-item rating interactions.
- Builds a sparse user-item matrix using CSR representation.
- Calculates user similarity using cosine similarity.
- Identifies similar users and recommends products they have interacted with.
- Uses weighted mean ratings and support counts for recommendation scoring.
- Excludes products already interacted with by the target user.

### 3. Hybrid Recommendation

Combines Content-Based Filtering and genuine Collaborative Filtering.

| Component | Weight |
|---|---:|
| Content-Based Filtering | 50% |
| Collaborative Filtering | 50% |

Additional rules:
- Maximum two recommendations per brand.
- Popularity-based fallback is kept separate from genuine collaborative recommendations.
- Popularity fallback is not treated as genuine CF output.

### 4. Product Identity

The system uses a normalized `ProductKey`, constructed from product Name and Brand, to identify products consistently instead of relying on potentially unreliable product IDs.

### 5. Dynamic Product Catalog

- Supports new catalog products without rebuilding the entire content-based model.
- Uses the existing TF-IDF vectorizer's `transform()` method for new products.
- Keeps the collaborative filtering model artifacts separate from live catalog updates.
- Model retraining remains a separate process.

## Testing

The project includes automated tests using Pytest.

### Run Tests

```bash
pytest -v
```

### Test Coverage

The test suite covers:

- Database connectivity and database operations.
- API health and root endpoints.
- Recommendation endpoints.
- Dynamic product catalog functionality.
- Exception handling.
- Rate limiting behavior.

**Latest verified test result:** 28 passed, 1 warning.

The warning relates to a Starlette TestClient and HTTPX deprecation notice.

## Docker Deployment

The application is containerized using a multi-stage Docker build.

### Build Docker Image

```bash
docker build -t praveenmaurya1/hybrid-recommendation-api:1.4 .
```

### Run Docker Container

Create a `.env.docker` file containing the required production environment variables.

```bash
docker run -d \
  --name hybrid-recommendation-api-v14 \
  -p 8004:8000 \
  --restart unless-stopped \
  --env-file .env.docker \
  praveenmaurya1/hybrid-recommendation-api:1.4
```

### Verify Container

```bash
docker ps
```

### Check Application Logs

```bash
docker logs hybrid-recommendation-api-v14
```

### Check Container Health

```bash
docker inspect -f '{{.State.Health.Status}}' hybrid-recommendation-api-v14
```

### Access the API

- API: `http://localhost:8004`
- Swagger UI: `http://localhost:8004/docs`
- Health Check: `http://localhost:8004/api/v1/health`

The Docker image includes:

- Multi-stage build.
- Non-root application user.
- Docker health check.
- Production dependency installation.
- Container restart policy (`unless-stopped`).

**Note:** The commands document the v1.4 deployment configuration. Database connectivity and environment variables must be configured before running the container.

## Current Limitations

- The API is currently designed as a standalone recommendation backend.
- User authentication and authorization are not yet integrated.
- Rate limiting currently uses client IP addresses rather than authenticated user identities.
- Collaborative filtering depends on the available user-item interaction data and trained model artifacts.
- Dynamic catalog updates do not automatically retrain the collaborative filtering model.
- Production deployment still requires environment-specific infrastructure and security configuration.

## Future Improvements

- Integrate with a MERN application through authenticated API requests.
- Implement RS256 JWT verification for secure communication between the application backend and recommendation API.
- Introduce model monitoring and scheduled retraining.
- Improve recommendation quality through additional evaluation metrics and experiments.
- Add recommendation performance monitoring and structured observability.
- Explore scalable model-serving and caching strategies.

## AI Assistance & Learning Disclosure

AI tools were used during selected parts of this project for implementation guidance, debugging, configuration and documentation.

Some infrastructure-related tasks, particularly database backup, restore and baseline migration setup, were implemented with AI guidance.

I am continuing to strengthen my independent understanding of these areas. I aim to understand, explain and maintain the implemented system rather than claim expertise in tools or workflows I am still learning.

## Project Status

The standalone recommendation backend has been implemented and locally tested using FastAPI, PostgreSQL, Docker and automated tests.

Further integration and deployment improvements are planned as future development work.