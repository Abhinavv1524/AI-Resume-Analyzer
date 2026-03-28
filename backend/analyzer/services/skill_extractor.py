import json
import os
import logging
from typing import List, Dict, Set

import spacy
from spacy.matcher import PhraseMatcher, Matcher

logger = logging.getLogger(__name__)


class SkillExtractor:
    def __init__(self):
        self.nlp = None
        self.phrase_matcher = None
        self.matcher = None
        self.skills_database = self._load_skills_database()
        self._initialize_nlp()

    def _load_skills_database(self) -> Dict[str, List[str]]:
        skills = {
            "programming_languages": [
                "python",
                "java",
                "javascript",
                "typescript",
                "c++",
                "c#",
                "ruby",
                "go",
                "rust",
                "kotlin",
                "swift",
                "php",
                "scala",
                "perl",
                "r",
                "matlab",
                "dart",
                "haskell",
                "elixir",
                "clojure",
                "groovy",
                "lua",
                "powershell",
                "bash",
            ],
            "frameworks": [
                "react",
                "angular",
                "vue",
                "django",
                "flask",
                "fastapi",
                "spring",
                "node.js",
                "express",
                "rails",
                "laravel",
                "asp.net",
                "next.js",
                "nuxt",
                "gatsby",
                "spring boot",
                "play framework",
                "fiber",
                "gin",
                "svelte",
            ],
            "databases": [
                "sql",
                "mysql",
                "postgresql",
                "mongodb",
                "redis",
                "elasticsearch",
                "cassandra",
                "dynamodb",
                "firebase",
                "sqlite",
                "oracle",
                "mariadb",
                "couchdb",
                "neo4j",
                "snowflake",
                "bigquery",
                "redshift",
            ],
            "cloud": [
                "aws",
                "azure",
                "gcp",
                "google cloud",
                "docker",
                "kubernetes",
                "terraform",
                "ansible",
                "jenkins",
                "github actions",
                "gitlab ci",
                "circleci",
                "datadog",
            ],
            "ml_ai": [
                "machine learning",
                "deep learning",
                "tensorflow",
                "pytorch",
                "keras",
                "scikit-learn",
                "pandas",
                "numpy",
                "opencv",
                "nlp",
                "computer vision",
                "natural language processing",
                "neural networks",
                "reinforcement learning",
                "xgboost",
                "lightgbm",
                "catboost",
                "hugging face",
                "spacy",
                "nltk",
            ],
            "web_technologies": [
                "html",
                "css",
                "sass",
                "less",
                "webpack",
                "vite",
                "rest api",
                "graphql",
                "websocket",
                "oauth",
                "jwt",
                "ssl",
                "nginx",
                "apache",
                "cors",
                "ajax",
            ],
            "tools": [
                "git",
                "github",
                "gitlab",
                "bitbucket",
                "jira",
                "confluence",
                "slack",
                "postman",
                "insomnia",
                "swagger",
                "linux",
                "unix",
                "vim",
                "emacs",
                "vs code",
                "intellij",
                "pycharm",
                "webstorm",
                "datagrip",
            ],
            "soft_skills": [
                "communication",
                "teamwork",
                "leadership",
                "problem solving",
                "critical thinking",
                "time management",
                "adaptability",
                "creativity",
                "collaboration",
                "analytical",
            ],
            "certifications": [
                "aws certified",
                "azure certified",
                "gcp certified",
                "cisco ccna",
                "comptia",
                "oracle certified",
                "microsoft certified",
                "google certified",
                "scrum master",
                "pmp",
                "agile",
                "six sigma",
            ],
            "methodologies": [
                "agile",
                "scrum",
                "kanban",
                "waterfall",
                "devops",
                "ci/cd",
                "tdd",
                "bdd",
                "microservices",
                "soa",
                "restful",
                "clean code",
                "solid principles",
            ],
        }

        base_dir = os.path.dirname(
            os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
        )
        skills_file = os.path.join(base_dir, "data", "skills_database.json")

        if os.path.exists(skills_file):
            try:
                with open(skills_file, "r") as f:
                    custom_skills = json.load(f)
                    for category, skills_list in custom_skills.items():
                        if category in skills:
                            skills[category].extend(skills_list)
                        else:
                            skills[category] = skills_list
            except Exception as e:
                logger.warning(f"Could not load custom skills database: {e}")

        return skills

    def _initialize_nlp(self):
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            logger.info("Downloading spaCy model...")
            import subprocess

            subprocess.run(["python", "-m", "spacy", "download", "en_core_web_sm"])
            self.nlp = spacy.load("en_core_web_sm")

        all_skills = []
        for skills_list in self.skills_database.values():
            all_skills.extend(skills_list)

        self.phrase_matcher = PhraseMatcher(self.nlp.vocab, attr="LOWER")
        phrases = [self.nlp(skill) for skill in all_skills]
        self.phrase_matcher.add("SKILLS", phrases)

        self.matcher = Matcher(self.nlp.vocab)

        tech_patterns = [
            [
                {
                    "IS_TITLE": True,
                    "IS_SENT_START": False,
                    "POS": {"NOT_IN": ["VERB", "ADP", "CONJ", "DET"]},
                }
            ],
            [{"SHAPE": {"IN": ["X.X", "X.X.X"]}}],
        ]
        self.matcher.add("VERSION_PATTERN", tech_patterns)

    def extract_skills(self, text: str) -> Dict[str, List[str]]:
        doc = self.nlp(text.lower())

        matched_skills = set()
        for match_id, start, end in self.phrase_matcher(doc):
            skill = doc[start:end].text
            matched_skills.add(skill)

        seen = set()
        for token in doc:
            if token.pos_ in ["PROPN", "NOUN"] and len(token.text) > 2:
                token_lower = token.text.lower()
                if token_lower not in seen:
                    for category, skills_list in self.skills_database.items():
                        if token_lower in [s.lower() for s in skills_list]:
                            matched_skills.add(token_lower)
                            seen.add(token_lower)
                            break

        skills_by_category = {cat: [] for cat in self.skills_database.keys()}
        skills_by_category["other"] = []

        for skill in matched_skills:
            found = False
            for category, skills_list in self.skills_database.items():
                if skill.lower() in [s.lower() for s in skills_list]:
                    skills_by_category[category].append(skill)
                    found = True
                    break
            if not found:
                skills_by_category["other"].append(skill)

        return skills_by_category

    def extract_experience(self, text: str) -> List[Dict[str, str]]:
        import re

        experiences = []

        year_patterns = [
            r"(\d{4})\s*[-–—]\s*(\d{4}|present|current)",
            r"(\d{4})\s*[-–—]\s*(\w+\s+\d{4})",
            r"(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s+(\d{4})\s*[-–—]\s*(present|current|\w+\s+\d{4})",
        ]

        for pattern in year_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                experiences.append(
                    {
                        "start_date": match.group(1) or match.group(2),
                        "end_date": match.group(len(match.groups())),
                        "raw_match": match.group(0),
                    }
                )

        exp_patterns = [
            r"(\d+)\+?\s*(?:years?|yrs?)\s+(?:of\s+)?(?:experience|exp)",
            r"(?:experience|exp)\s*(?:of|:)?\s*(\d+)\+?\s*(?:years?|yrs?)",
        ]

        for pattern in exp_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                years = int(match.group(1))
                experiences.append({"years": years, "raw_match": match.group(0)})

        return experiences[:10]

    def extract_education(self, text: str) -> List[Dict[str, str]]:
        education = []

        degrees = [
            "phd",
            "doctorate",
            "ph.d",
            "d.phil",
            "masters",
            "master's",
            "m.s",
            "m.sc",
            "mba",
            "mca",
            "bachelors",
            "bachelor's",
            "b.s",
            "b.sc",
            "b.tech",
            "b.e",
            "associate",
            "diploma",
            "certificate",
        ]

        import re

        for degree in degrees:
            pattern = rf"{degree}[\s\w]*(?:in|of)?\s*([\w\s]+)?"
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                education.append(
                    {
                        "degree": match.group(0).strip(),
                        "field": match.group(1).strip() if match.group(1) else None,
                    }
                )

        institutions = ["university", "college", "institute", "school", "academy"]

        doc = self.nlp(text)
        for ent in doc.ents:
            if ent.label_ == "ORG":
                for inst in institutions:
                    if inst in ent.text.lower():
                        education.append(
                            {"institution": ent.text, "type": "Institution"}
                        )
                        break

        return education[:10]

    def extract_ner(self, text: str) -> Dict[str, List[str]]:
        doc = self.nlp(text)

        entities = {
            "PERSON": [],
            "ORG": [],
            "GPE": [],
            "DATE": [],
            "SKILL": [],
        }

        for ent in doc.ents:
            if ent.label_ in entities:
                entities[ent.label_].append(ent.text)

        return entities
