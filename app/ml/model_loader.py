import joblib
from pathlib import Path


ARTIFACT_DIR = Path(__file__).resolve().parents[2] / "artifacts"


class RecommendationModel:

    def __init__(self):
        self.train_data = None

        # Content-Based artifacts
        self.tfidf_vectorizer = None
        self.tfidf_matrix_content = None

        # Collaborative artifacts
        self.user_item_sparse = None
        self.user_index = None
        self.item_columns = None
        self.rated = None
        self.product_catalog = None
        self.tfidf_matrix_catalog = None

    def load(self):

        self.train_data = joblib.load(
            ARTIFACT_DIR / "train_data.pkl"
        )

        self.tfidf_vectorizer = joblib.load(
            ARTIFACT_DIR / "tfidf_vectorizer.pkl"
        )

        self.tfidf_matrix_content = joblib.load(
            ARTIFACT_DIR / "tfidf_matrix_content.pkl"
        )

        self.user_item_sparse = joblib.load(
            ARTIFACT_DIR / "user_item_sparse.pkl"
        )

        self.user_index = joblib.load(
            ARTIFACT_DIR / "user_index.pkl"
        )

        self.item_columns = joblib.load(
            ARTIFACT_DIR / "item_columns.pkl"
        )

        self.rated = joblib.load(
            ARTIFACT_DIR / "rated.pkl"
        )

        # Alignment validation
        assert (
            self.tfidf_matrix_content.shape[0]
            == len(self.train_data)
        )

        assert (
            self.user_item_sparse.shape[1]
            == len(self.item_columns)
        )

        print("Recommendation models loaded successfully!")

    def load_product_catalog(self, db):
        from app.repositories.product_repository import get_all_products

        self.product_catalog = get_all_products(db)

        if self.product_catalog.empty:
            raise ValueError("Product catalog is empty")

        self.tfidf_matrix_catalog = self.tfidf_vectorizer.transform(
            self.product_catalog["tags"].fillna("").astype(str)
        )

        assert (
            self.tfidf_matrix_catalog.shape[0]
            == len(self.product_catalog)
        )

        print(
            f"Dynamic product catalog loaded: "
            f"{len(self.product_catalog)} products"
        )

recommendation_model = RecommendationModel()
