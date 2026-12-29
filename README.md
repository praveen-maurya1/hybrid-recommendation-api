# Hybrid Recommendation System API

A production-oriented **Hybrid Recommendation System** built with FastAPI and PostgreSQL. It combines Content-Based Filtering and Collaborative Filtering to generate personalized product recommendations through REST APIs.

The system also supports dynamic product catalog management, allowing newly added or updated products to participate in content-based and hybrid recommendations without retraining the existing recommendation models.

## Live Deployment

| Resource | Link |
|---|---|
| API Home | [Open API](https://hybrid-recommendation-api.onrender.com/) |
| Swagger Documentation | [Explore API Docs](https://hybrid-recommendation-api.onrender.com/docs) |
| Health Check | [Check API Health](https://hybrid-recommendation-api.onrender.com/api/v1/health) |

## Screenshots

### API Home
![API Home](docs/images/home.png)

### Swagger API Documentation
![Swagger Documentation](docs/images/docs.png)

### API Health Check
![API Health](docs/images/health.png)

## Features

- **Content-Based Filtering (CBF):** Recommends products based on product attributes, categories, and TF-IDF text similarity.
- **Collaborative Filtering (CF):** Uses user-item interactions and similarity between users to generate recommendations.
- **Hybrid Recommendation:** Combines content-based and collaborative recommendation scores using a 50:50 weighting strategy.
- **Dynamic Product Catalog:** Supports product creation, updates, and deletion through REST APIs.
- **Dynamic TF-IDF Transformation:** Newly added products are transformed using the existing trained TF-IDF vectorizer without retraining.
- **Popularity Fallback:** Provides popularity-based recommendations when genuine collaborative recommendations are unavailable.
- **Brand Diversity:** Limits recommendations to a maximum of two products per brand.
- **RESTful API:** Exposes recommendation and product management functionality through FastAPI.
- **Database Integration:** Uses PostgreSQL for persistent product catalog storage.
- **API Rate Limiting:** Applies request rate limits to recommendation endpoints.

## Recommendation Architecture

The system uses three recommendation approaches:

### 1. Content-Based Filtering

Uses product category and TF-IDF similarity to identify products with similar characteristics.

- Category similarity: 15%
- TF-IDF text similarity: 85%

### 2. Collaborative Filtering

Uses a sparse user-item interaction matrix and cosine similarity to identify users with similar preferences.

Recommendations are generated using ratings from similar users. Popularity-based fallback is maintained separately from genuine collaborative filtering.

### 3. Hybrid Recommendation

Combines normalized Content-Based and Collaborative Filtering scores.

**Hybrid Score = (0.5 × CBF Score) + (0.5 × CF Score)**

The hybrid approach combines product similarity with user preference patterns.

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| API Framework | FastAPI |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Data Processing | Pandas, NumPy |
| Machine Learning | Scikit-learn |
| Text Vectorization | TF-IDF |
| Similarity Calculation | Cosine Similarity |
| Sparse Matrix | SciPy |
| Model Serialization | Joblib |
| API Documentation | Swagger / OpenAPI |
| Deployment | Render |
| Version Control | Git, GitHub |

## API Endpoints

### Recommendation APIs

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/v1/recommend/content` | Content-based recommendations |
| POST | `/api/v1/recommend/collaborative` | Collaborative recommendations |
| POST | `/api/v1/recommend/hybrid` | Hybrid recommendations |

### Product Management APIs

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/v1/products` | Create a product |
| GET | `/api/v1/products` | Retrieve products |
| GET | `/api/v1/products/{product_key}` | Retrieve a specific product |
| PATCH | `/api/v1/products/{product_key}` | Update a product |
| DELETE | `/api/v1/products/{product_key}` | Delete a product |

For request parameters, response schemas, and interactive testing, visit the [Swagger Documentation](https://hybrid-recommendation-api.onrender.com/docs).

## Dynamic Catalog Synchronization

The product catalog is stored in PostgreSQL and synchronized with the recommendation model.

When a product is created, updated, or deleted:

1. The database operation is performed.
2. The product catalog is fetched again.
3. The existing TF-IDF vectorizer transforms the updated product tags.
4. The in-memory catalog and TF-IDF matrix are refreshed.
5. Subsequent content-based and hybrid requests use the updated catalog.

This allows the catalog to evolve without rebuilding the existing Collaborative Filtering artifacts or retraining the TF-IDF vectorizer.

## Project Structure

```text
hybrid-recommendation-api/
│
├── app/
│   ├── api/
│   │   └── v1/
│   │       ├── endpoints/
│   │       │   ├── products.py
│   │       │   └── recommendations.py
│   │       └── router.py
│   │
│   ├── core/
│   ├── ml/
│   │   ├── content_based.py
│   │   ├── collaborative.py
│   │   ├── hybrid.py
│   │   ├── dynamic_hybrid.py
│   │   └── model_loader.py
│   │
│   ├── repositories/
│   ├── schemas/
│   ├── services/
│   ├── database.py
│   ├── dependencies.py
│   └── main.py
│
├── artifacts/
├── docs/
│   └── images/
│       ├── home.png
│       ├── docs.png
│       └── health.png
│
├── requirements.txt
├── .gitignore
└── README.md
```

## Local Installation

### 1. Clone the repository

```bash
git clone https://github.com/praveen-maurya1/hybrid-recommendation-api.git

cd hybrid-recommendation-api
```

### 2. Create a virtual environment

```bash
python -m venv hybridEnv
```

Activate it:

**Windows PowerShell**

```powershell
.\hybridEnv\Scripts\Activate.ps1
```

**Linux / macOS**

```bash
source hybridEnv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file using the environment variable configuration required by the application.

Configure your PostgreSQL database connection and other required application settings.

Never commit database credentials, secret keys, or production environment files.

### 5. Run the application

```bash
uvicorn app.main:app --reload
```

The local API will be available at:

```text
http://127.0.0.1:8000
```

Swagger documentation:

```text
http://127.0.0.1:8000/docs
```

## Deployment

The API is deployed on Render.

- **Platform:** Render
- **Framework:** FastAPI
- **Database:** PostgreSQL

Live deployment: [hybrid-recommendation-api.onrender.com](https://hybrid-recommendation-api.onrender.com/)

## Docker Image

Docker Hub: [hybrid-recommendation-api](https://hub.docker.com/r/praveenmaurya1/hybrid-recommendation-api)

Pull image:

```bash
docker pull praveenmaurya1/hybrid-recommendation-api:1.5
```

## Future Improvements

- Distributed catalog synchronization for multiple application workers.
- Automated model monitoring and recommendation evaluation.
- Improved recommendation ranking and personalization.
- Integration with a frontend application.

## Author

**Praveen Maurya**

- GitHub: [@praveen-maurya1](https://github.com/praveen-maurya1)
- LinkedIn: [Praveen Maurya](https://www.linkedin.com/in/praveen-maurya-722a393a1/)

---

*Built with Python, FastAPI, PostgreSQL, and Machine Learning.*