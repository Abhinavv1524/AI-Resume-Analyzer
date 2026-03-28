import re
import logging
from typing import Dict, List, Set

from .skill_extractor import SkillExtractor

logger = logging.getLogger(__name__)


class JobDescriptionParser:
    def __init__(self):
        self.skill_extractor = SkillExtractor()

    def parse(self, job_description: str) -> Dict:
        return {
            "required_skills": self.extract_required_skills(job_description),
            "experience_requirements": self.extract_experience_requirements(
                job_description
            ),
            "education_requirements": self.extract_education_requirements(
                job_description
            ),
            "role_keywords": self.extract_role_keywords(job_description),
            "soft_skills": self.extract_soft_skills(job_description),
            "preferred_qualifications": self.extract_preferred_qualifications(
                job_description
            ),
        }

    def extract_required_skills(self, text: str) -> Dict[str, List[str]]:
        required_section = self._extract_section(
            text, ["required", "must have", "required skills", "minimum requirements"]
        )

        if required_section:
            skills = self.skill_extractor.extract_skills(required_section)
        else:
            skills = self.skill_extractor.extract_skills(text)

        required_keywords = self._extract_required_keywords(text)

        return {
            "technical_skills": skills.get("programming_languages", [])
            + skills.get("frameworks", [])
            + skills.get("databases", [])
            + skills.get("ml_ai", []),
            "tools": skills.get("tools", []) + skills.get("cloud", []),
            "web_technologies": skills.get("web_technologies", []),
            "methodologies": skills.get("methodologies", []),
            "required_keywords": required_keywords,
        }

    def extract_experience_requirements(self, text: str) -> Dict:
        experience_info = {
            "min_years": None,
            "max_years": None,
            "range_text": None,
        }

        patterns = [
            r"(\d+)\+?\s*(?:years?|yrs?)\s+(?:of\s+)?(?:experience|exp)",
            r"(\d+)\s*[-–—to]+\s*(\d+)\s*(?:years?|yrs?)\s+(?:of\s+)?experience",
            r"(?:minimum|min)\s+(?:of\s+)?(\d+)\s*(?:years?|yrs?)",
            r"(?:maximum|max)\s+(?:of\s+)?(\d+)\s*(?:years?|yrs?)",
        ]

        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                groups = match.groups()
                if len(groups) == 1:
                    experience_info["min_years"] = int(groups[0])
                elif len(groups) == 2:
                    experience_info["min_years"] = int(groups[0])
                    experience_info["max_years"] = int(groups[1])
                experience_info["range_text"] = match.group(0)
                break

        return experience_info

    def extract_education_requirements(self, text: str) -> List[str]:
        education_keywords = [
            "phd",
            "ph.d",
            "doctorate",
            "doctoral",
            "master",
            "master's",
            "m.s",
            "m.sc",
            "mba",
            "mca",
            "bachelor",
            "bachelor's",
            "b.s",
            "b.sc",
            "b.tech",
            "b.e",
            "undergraduate",
            "associate",
            "diploma",
            "certificate",
            "certification",
        ]

        education_levels = []
        for keyword in education_keywords:
            pattern = rf"\b{keyword}[\'s]?(?:\s+degree|\s+in)?"
            if re.search(pattern, text, re.IGNORECASE):
                education_levels.append(keyword.upper())

        return list(set(education_levels))

    def extract_role_keywords(self, text: str) -> List[str]:
        important_words = []

        strong_keywords = [
            "expert",
            "advanced",
            "proficient",
            "intermediate",
            "beginner",
            "lead",
            "senior",
            "junior",
            "principal",
            "staff",
            "architect",
            "manager",
            "director",
            "head",
            "chief",
            "vp",
            "vice president",
            "specialist",
            "consultant",
            "analyst",
            "engineer",
            "developer",
            "designer",
            "scientist",
            "researcher",
            "administrator",
        ]

        for keyword in strong_keywords:
            if keyword.lower() in text.lower():
                important_words.append(keyword)

        section = self._extract_section(text, ["responsibilities", "duties", "role"])
        if section:
            doc = self.skill_extractor.nlp(section)
            for token in doc:
                if token.pos_ in ["NOUN", "VERB"] and len(token.text) > 3:
                    if not token.is_stop:
                        important_words.append(token.text)

        return list(set(important_words))[:20]

    def extract_soft_skills(self, text: str) -> List[str]:
        soft_skills_extracted = self.skill_extractor.extract_skills(text)
        return soft_skills_extracted.get("soft_skills", [])

    def extract_preferred_qualifications(self, text: str) -> List[str]:
        preferred_section = self._extract_section(
            text, ["preferred", "nice to have", "plus", "bonus"]
        )

        if preferred_section:
            return [
                line.strip() for line in preferred_section.split("\n") if line.strip()
            ]

        plus_patterns = re.findall(
            r"(?:plus|bonus|advantage)\s+[:\-]?\s*([^\.]+)", text, re.IGNORECASE
        )
        return [p.strip() for p in plus_patterns]

    def _extract_section(self, text: str, section_names: List[str]) -> str:
        for name in section_names:
            patterns = [
                rf"{name}[\s:]*([^\n]+(?:\n(?!\w+:)[^\n]+)*)",
                rf"{name}[\s:]*\n((?:[^\n]+\n)*)",
            ]

            for pattern in patterns:
                match = re.search(pattern, text, re.IGNORECASE | re.DOTALL)
                if match:
                    return match.group(1).strip()

        return ""

    def _extract_required_keywords(self, text: str) -> List[str]:
        keywords = []

        patterns = [
            r"(?:must|required|essential|necessary)[\s\w]*?(?=should|will|you|we|$)([^\.]+)",
        ]

        for pattern in patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                words = match.split()
                keywords.extend([w for w in words if len(w) > 3])

        return list(set(keywords))[:30]
