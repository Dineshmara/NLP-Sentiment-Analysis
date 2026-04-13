import pandas as pd
from sklearn.model_selection import train_test_split
import pickle

try:
    from backend.feature_extraction import FeatureExtractor
    from backend.model_training import SentimentModel
    from backend.preprocessing import TextPreprocessor
except ModuleNotFoundError:
    from feature_extraction import FeatureExtractor
    from model_training import SentimentModel
    from preprocessing import TextPreprocessor


class SentimentAnalysisPipeline:
    def __init__(self,
                use_lemmatization=True,
                feature_method='tfidf',
                max_features=5000,
                model_type="logistic_regression"):
        self.use_lemmatization = use_lemmatization
        self.feature_method = feature_method
        self.max_features = max_features
        self.model_type = model_type
        self.preprocessor = TextPreprocessor(use_lemmatization=use_lemmatization)
        self.feature_extractor = FeatureExtractor(
            method=feature_method,
            max_features=max_features
        )
        self.model = SentimentModel(model_type=model_type)
        self.is_trained = False

    def run_complete_pipeline(self, sample_size=5000, test_size=0.2, model_path="sentiment_model.pkl"):
        try:
            from backend.data_ingestion import load_imdb_data
        except ModuleNotFoundError:
            from data_ingestion import load_imdb_data

        train_df, test_df = load_imdb_data(sample_size=sample_size)
        df = pd.concat([train_df, test_df], ignore_index=True)
        df = self.preprocessor.preprocess_dataframe(df)
        X = self.feature_extractor.fit_transform(
            df['cleaned_text'].tolist()
        )
        y = df['label'].values
        X_train, X_test, y_train, y_test = train_test_split(
            X,
            y,
            test_size=test_size,
            random_state=42,
            stratify=y
        )
        self.model.train(X_train, y_train)
        metrics = self.model.evaluate(X_test, y_test)
        self.is_trained = True
        self.save_pipeline(model_path)
        return metrics

    def predict_sentiment(self, text):
        if not self.is_trained:
            raise ValueError("Model Not Trained Yet So Run the pipeline")
        cleaned_text = self.preprocessor.preprocess_text(text)
        features = self.feature_extractor.transform([cleaned_text])
        prediction = self.model.predict(features)[0]

        try:
            probabilities = self.model.predict_proba(features)[0]
            confidence = float(probabilities[int(prediction)])
        except Exception:
            confidence = None

        return prediction, confidence

    def save_pipeline(self, filepath):
        pipeline_data = {
            'preprocessor': self.preprocessor,
            'feature_extractor':self.feature_extractor,
            'model': self.model,
            'is_trained': self.is_trained,
            'config': {
                'use_lemmatization': self.use_lemmatization,
                'feature_method': self.feature_method,
                'max_features': self.max_features,
                'model_type': self.model_type,
            }
        }

        with open(filepath, "wb") as f:
            pickle.dump(pipeline_data, f)

    def load_pipeline(self, filepath):
        with open(filepath, 'rb') as f:
            pipeline_data = pickle.load(f)
        self.preprocessor = pipeline_data['preprocessor']
        self.feature_extractor = pipeline_data['feature_extractor']
        self.model = pipeline_data['model']
        self.is_trained = pipeline_data['is_trained']
        config = pipeline_data.get('config', {})
        self.use_lemmatization = config.get('use_lemmatization', self.use_lemmatization)
        self.feature_method = config.get('feature_method', self.feature_method)
        self.max_features = config.get('max_features', self.max_features)
        self.model_type = config.get('model_type', self.model_type)

    def predict_batch(self, texts):
        if not self.is_trained:
            raise ValueError("Model Not Trained Yet So Run the pipeline")
        cleaned_text = [self.preprocessor.preprocess_text(text) for text in texts]
        features = self.feature_extractor.transform(cleaned_text)
        predictions = self.model.predict(features)

        try:
            probabilities = self.model.predict_proba(features)
        except Exception:
            probabilities = None

        return predictions, probabilities

