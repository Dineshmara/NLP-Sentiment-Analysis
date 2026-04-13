from pathlib import Path
from typing import Optional

try:
    from backend.main import SentimentAnalysisPipeline
except ModuleNotFoundError:
    from main import SentimentAnalysisPipeline


class SentimentService:
    def __init__(self, default_model_path: Optional[str] = None):
        self.default_model_path = default_model_path or str(
            Path(__file__).resolve().parent / "sentiment_model.pkl"
        )
        self.pipeline: Optional[SentimentAnalysisPipeline] = None
        self.model_path: Optional[str] = None

    def create_pipeline(
        self,
        use_lemmatization: bool,
        feature_method: str,
        max_features: int,
        model_type: str,
    ) -> SentimentAnalysisPipeline:
        return SentimentAnalysisPipeline(
            use_lemmatization=use_lemmatization,
            feature_method=feature_method,
            max_features=max_features,
            model_type=model_type,
        )

    def train(
        self,
        sample_size: int,
        test_size: float,
        use_lemmatization: bool,
        feature_method: str,
        max_features: int,
        model_type: str,
    ) -> dict:
        self.pipeline = self.create_pipeline(
            use_lemmatization=use_lemmatization,
            feature_method=feature_method,
            max_features=max_features,
            model_type=model_type,
        )
        metrics = self.pipeline.run_complete_pipeline(
            sample_size=sample_size,
            test_size=test_size,
            model_path=self.default_model_path,
        )
        self.model_path = self.default_model_path
        return metrics

    def load_model(self, model_path: Optional[str] = None) -> bool:
        selected_path = model_path or self.default_model_path
        if not Path(selected_path).exists():
            return False

        if self.pipeline is None:
            self.pipeline = self.create_pipeline(
                use_lemmatization=True,
                feature_method="tfidf",
                max_features=5000,
                model_type="logistic_regression",
            )

        self.pipeline.load_pipeline(selected_path)
        self.model_path = selected_path
        return True

    def predict(self, text: str) -> dict:
        if self.pipeline is None or not self.pipeline.is_trained:
            raise ValueError("Model is not loaded or trained")

        label, confidence = self.pipeline.predict_sentiment(text)
        return {
            "sentiment": "positive" if int(label) == 1 else "negative",
            "label": int(label),
            "confidence": confidence,
        }

    def predict_batch(self, texts: list[str]) -> list[dict]:
        if self.pipeline is None or not self.pipeline.is_trained:
            raise ValueError("Model is not loaded or trained")

        predictions, probabilities = self.pipeline.predict_batch(texts)
        results = []
        for index, label in enumerate(predictions):
            confidence = None
            if probabilities is not None:
                confidence = float(probabilities[index][int(label)])
            results.append({
                "text": texts[index],
                "sentiment": "positive" if int(label) == 1 else "negative",
                "label": int(label),
                "confidence": confidence,
            })
        return results

    def get_model_info(self) -> dict:
        if self.pipeline is None:
            return {
                "is_trained": False,
                "model_path": self.model_path,
                "use_lemmatization": None,
                "feature_method": None,
                "max_features": None,
                "model_type": None,
            }

        return {
            "is_trained": self.pipeline.is_trained,
            "model_path": self.model_path,
            "use_lemmatization": self.pipeline.use_lemmatization,
            "feature_method": self.pipeline.feature_method,
            "max_features": self.pipeline.max_features,
            "model_type": self.pipeline.model_type,
        }
