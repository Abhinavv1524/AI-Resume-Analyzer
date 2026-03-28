import logging
from typing import List, Dict, Tuple
import numpy as np

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

logger = logging.getLogger(__name__)


class SimilarityEngine:
    def __init__(self):
        self.tfidf_vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 3),
            max_features=5000,
            min_df=1,
            max_df=0.95,
        )
        self.sentence_transformer = None
        self._initialize_sentence_transformer()

    def _initialize_sentence_transformer(self):
        try:
            from sentence_transformers import SentenceTransformer

            model_name = "all-MiniLM-L6-v2"
            self.sentence_transformer = SentenceTransformer(model_name)
            logger.info(f"Loaded Sentence Transformer model: {model_name}")
        except Exception as e:
            logger.warning(
                f"Could not load Sentence Transformer: {e}. Using TF-IDF only."
            )
            self.sentence_transformer = None

    def calculate_tfidf_similarity(self, text1: str, text2: str) -> float:
        try:
            tfidf_matrix = self.tfidf_vectorizer.fit_transform([text1, text2])
            similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
            return float(similarity)
        except Exception as e:
            logger.error(f"Error calculating TF-IDF similarity: {e}")
            return 0.0

    def calculate_sentence_similarity(self, text1: str, text2: str) -> float:
        if not self.sentence_transformer:
            return self.calculate_tfidf_similarity(text1, text2)

        try:
            embeddings = self.sentence_transformer.encode([text1, text2])
            similarity = cosine_similarity([embeddings[0]], [embeddings[1]])[0][0]
            return float(similarity)
        except Exception as e:
            logger.error(f"Error calculating sentence similarity: {e}")
            return self.calculate_tfidf_similarity(text1, text2)

    def calculate_skill_match(
        self, resume_skills: List[str], job_skills: List[str]
    ) -> Dict:
        if not resume_skills or not job_skills:
            return {
                "match_percentage": 0.0,
                "matched": [],
                "missing": job_skills,
                "extra": resume_skills,
            }

        resume_lower = {s.lower() for s in resume_skills}
        job_lower = {s.lower() for s in job_skills}

        matched = []
        for skill in job_skills:
            if skill.lower() in resume_lower:
                matched.append(skill)
            else:
                for resume_skill in resume_skills:
                    if self._skills_similar(skill.lower(), resume_skill.lower()):
                        matched.append(skill)
                        break

        missing = [s for s in job_skills if s not in [m.lower() for m in matched]]

        extra = [
            s
            for s in resume_skills
            if s.lower() not in job_lower
            and s.lower() not in [m.lower() for m in matched]
        ]

        match_percentage = (len(matched) / len(job_skills) * 100) if job_skills else 0

        return {
            "match_percentage": round(match_percentage, 2),
            "matched": matched,
            "missing": missing,
            "extra": extra,
            "match_count": len(matched),
            "total_required": len(job_skills),
        }

    def calculate_keyword_match(
        self, resume_text: str, job_keywords: List[str]
    ) -> Dict:
        if not job_keywords:
            return {"match_percentage": 0.0, "matched": [], "missing": [], "score": 0}

        resume_lower = resume_text.lower()
        matched = []

        for keyword in job_keywords:
            if keyword.lower() in resume_lower:
                matched.append(keyword)

        missing = [k for k in job_keywords if k not in matched]
        match_percentage = (
            (len(matched) / len(job_keywords) * 100) if job_keywords else 0
        )

        return {
            "match_percentage": round(match_percentage, 2),
            "matched": matched,
            "missing": missing,
            "score": len(matched),
        }

    def calculate_semantic_similarity(
        self, resume_text: str, job_description: str
    ) -> float:
        return self.calculate_sentence_similarity(resume_text, job_description)

    def calculate_section_similarity(
        self, resume_sections: Dict[str, str], job_description: str
    ) -> Dict[str, float]:
        similarities = {}

        for section_name, section_text in resume_sections.items():
            if section_text:
                similarities[section_name] = self.calculate_sentence_similarity(
                    section_text, job_description
                )

        return similarities

    def _skills_similar(self, skill1: str, skill2: str) -> bool:
        if skill1 == skill2:
            return True

        common_aliases = {
            "js": "javascript",
            "ts": "typescript",
            "py": "python",
            "node": "node.js",
            "reactjs": "react",
            "nodejs": "node.js",
            "postgres": "postgresql",
            "mongo": "mongodb",
            "ml": "machine learning",
            "ai": "artificial intelligence",
            "aws": "amazon web services",
        }

        normalized1 = common_aliases.get(skill1, skill1)
        normalized2 = common_aliases.get(skill2, skill2)

        if normalized1 == normalized2:
            return True

        if skill1 in skill2 or skill2 in skill1:
            return True

        return False

    def get_embedding(self, text: str) -> np.ndarray:
        if self.sentence_transformer:
            return self.sentence_transformer.encode(text)
        else:
            return self.tfidf_vectorizer.fit_transform([text]).toarray()[0]
