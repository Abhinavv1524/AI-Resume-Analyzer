import logging
import os
from typing import Dict, Optional

from .pdf_processor import PDFProcessor
from .text_extractor import TextExtractor
from .skill_extractor import SkillExtractor
from .job_desc_parser import JobDescriptionParser
from .similarity_engine import SimilarityEngine
from .ats_scorer import ATSScorer
from .suggestion_engine import SuggestionEngine

logger = logging.getLogger(__name__)


class ResumeAnalyzer:
    def __init__(self):
        self.pdf_processor = PDFProcessor()
        self.text_extractor = TextExtractor()
        self.skill_extractor = SkillExtractor()
        self.job_parser = JobDescriptionParser()
        self.similarity_engine = SimilarityEngine()
        self.ats_scorer = ATSScorer()
        self.suggestion_engine = SuggestionEngine()

    def analyze(self, resume_path: str, file_type: str, job_description: str) -> Dict:
        try:
            resume_data = self._process_resume(resume_path, file_type)

            job_data = self._process_job_description(job_description)

            score_data = self.ats_scorer.calculate_ats_score(resume_data, job_data)

            suggestions = self.suggestion_engine.generate_suggestions(
                resume_data, job_data, score_data
            )

            summary_report = self.suggestion_engine.generate_summary_report(
                score_data, suggestions
            )

            return {
                "status": "success",
                "resume_analysis": resume_data,
                "job_requirements": job_data,
                "score": score_data,
                "suggestions": suggestions,
                "summary": summary_report,
            }

        except Exception as e:
            logger.error(f"Error during analysis: {e}", exc_info=True)
            return {"status": "error", "error": str(e)}

    def _process_resume(self, resume_path: str, file_type: str) -> Dict:
        extracted_text = self.text_extractor.extract_text(resume_path, file_type)
        cleaned_text = self.text_extractor.clean_text(extracted_text)

        skills = self.skill_extractor.extract_skills(cleaned_text)
        experience = self.skill_extractor.extract_experience(cleaned_text)
        education = self.skill_extractor.extract_education(cleaned_text)
        entities = self.skill_extractor.extract_ner(cleaned_text)

        sections = self._extract_sections(cleaned_text)

        all_skills_list = []
        for category_skills in skills.values():
            if isinstance(category_skills, list):
                all_skills_list.extend(category_skills)

        return {
            "text": cleaned_text,
            "skills": skills,
            "all_skills": all_skills_list,
            "experience": experience,
            "education": education,
            "entities": entities,
            "sections": sections,
            "has_bullets": self._check_bullets(cleaned_text),
            "has_quantification": self._check_quantification(cleaned_text),
            "proper_formatting": self._check_formatting(cleaned_text),
        }

    def _process_job_description(self, job_description: str) -> Dict:
        parsed = self.job_parser.parse(job_description)
        parsed["raw_text"] = job_description
        return parsed

    def _extract_sections(self, text: str) -> Dict[str, str]:
        import re

        section_patterns = {
            "summary": r"(?:summary|objective|profile|about)(?:\s*:)?\s*([^\n]+(?:\n(?!\w+\s*:)[^\n]+)*)",
            "experience": r"(?:experience|work history|employment|professional experience)(?:\s*:)?\s*([^\n]+(?:\n(?!\w+\s*:)[^\n]+)*)",
            "education": r"(?:education|academic|qualifications)(?:\s*:)?\s*([^\n]+(?:\n(?!\w+\s*:)[^\n]+)*)",
            "skills": r"(?:skills|technical skills|competencies|technologies)(?:\s*:)?\s*([^\n]+(?:\n(?!\w+\s*:)[^\n]+)*)",
            "projects": r"(?:projects|portfolio)(?:\s*:)?\s*([^\n]+(?:\n(?!\w+\s*:)[^\n]+)*)",
            "certifications": r"(?:certifications?|certificates?)(?:\s*:)?\s*([^\n]+(?:\n(?!\w+\s*:)[^\n]+)*)",
        }

        sections = {}
        for section_name, pattern in section_patterns.items():
            match = re.search(pattern, text, re.IGNORECASE | re.DOTALL)
            if match:
                sections[section_name] = match.group(1).strip()

        return sections

    def _check_bullets(self, text: str) -> bool:
        bullet_chars = ["•", "◦", "○", "♦", "▸", "-", "*", "›"]
        for char in bullet_chars:
            if char in text:
                return True
        return False

    def _check_quantification(self, text: str) -> bool:
        import re

        patterns = [
            r"\d+%",
            r"\$[\d,]+",
            r"\d+x",
            r"\d+\s*(?:people|team|members|clients)",
            r"\d+\s*(?:years?|months?)",
        ]

        for pattern in patterns:
            if re.search(pattern, text, re.IGNORECASE):
                return True
        return False

    def _check_formatting(self, text: str) -> bool:
        lines = text.split("\n")
        if len(lines) < 5:
            return False

        non_empty_lines = [l for l in lines if l.strip()]
        if len(non_empty_lines) < 3:
            return False

        avg_line_length = sum(len(l) for l in non_empty_lines) / len(non_empty_lines)
        if avg_line_length < 10 or avg_line_length > 150:
            return False

        return True

    def get_quick_score(
        self, resume_path: str, job_description: str
    ) -> Optional[float]:
        try:
            resume_data = self._process_resume(resume_path, "pdf")
            job_data = self._process_job_description(job_description)
            score_data = self.ats_scorer.calculate_ats_score(resume_data, job_data)
            return score_data["overall_score"]
        except Exception as e:
            logger.error(f"Error in quick score: {e}")
            return None
