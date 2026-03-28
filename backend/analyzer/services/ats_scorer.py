import logging
import re
from typing import Dict, List, Tuple
from dataclasses import dataclass

from .similarity_engine import SimilarityEngine

logger = logging.getLogger(__name__)


@dataclass
class ScoreWeights:
    SKILL_MATCH = 0.25
    KEYWORD_MATCH = 0.20
    SEMANTIC_SIMILARITY = 0.20
    EXPERIENCE = 0.15
    EDUCATION = 0.10
    CONTENT_QUALITY = 0.10


class ATSScorer:
    def __init__(self):
        self.weights = ScoreWeights()
        self.similarity_engine = SimilarityEngine()

    def calculate_ats_score(self, resume_data: Dict, job_data: Dict) -> Dict:
        resume_text = resume_data.get("text", "")
        job_text = job_data.get("raw_text", "")

        skill_analysis = self._calculate_detailed_skill_score(
            resume_data.get("skills", {}),
            resume_data.get("all_skills", []),
            job_data.get("required_skills", {}),
        )

        keyword_analysis = self._calculate_detailed_keyword_score(resume_text, job_data)

        semantic_score = self._calculate_semantic_similarity(resume_text, job_text)

        experience_analysis = self._calculate_experience_score(
            resume_data.get("experience", []),
            resume_text,
            job_data.get("experience_requirements", {}),
            job_text,
        )

        education_analysis = self._calculate_education_score(
            resume_data.get("education", []),
            resume_text,
            job_data.get("education_requirements", []),
            job_text,
        )

        content_quality = self._calculate_content_quality(
            resume_data, resume_text, job_text
        )

        overall_score = (
            skill_analysis["weighted_score"] * self.weights.SKILL_MATCH
            + keyword_analysis["weighted_score"] * self.weights.KEYWORD_MATCH
            + semantic_score * self.weights.SEMANTIC_SIMILARITY
            + experience_analysis["weighted_score"] * self.weights.EXPERIENCE
            + education_analysis["weighted_score"] * self.weights.EDUCATION
            + content_quality["weighted_score"] * self.weights.CONTENT_QUALITY
        )

        overall_score = max(0, min(100, overall_score))

        strengths = self._identify_strengths(
            skill_analysis, keyword_analysis, experience_analysis, education_analysis
        )
        gaps = self._identify_gaps(
            skill_analysis, keyword_analysis, experience_analysis, education_analysis
        )

        return {
            "overall_score": round(overall_score, 2),
            "skill_match": skill_analysis,
            "keyword_match": keyword_analysis,
            "semantic_similarity": round(semantic_score * 100, 2),
            "experience": experience_analysis,
            "education": education_analysis,
            "content_quality": content_quality,
            "strengths": strengths,
            "gaps": gaps,
            "breakdown": {
                "skill_match_weight": self.weights.SKILL_MATCH * 100,
                "keyword_match_weight": self.weights.KEYWORD_MATCH * 100,
                "semantic_similarity_weight": self.weights.SEMANTIC_SIMILARITY * 100,
                "experience_weight": self.weights.EXPERIENCE * 100,
                "education_weight": self.weights.EDUCATION * 100,
                "content_quality_weight": self.weights.CONTENT_QUALITY * 100,
            },
            "grade": self._get_grade(overall_score),
            "recommendation": self._get_recommendation(overall_score),
            "at_risk_keywords": keyword_analysis.get("at_risk_keywords", []),
            "top_matched_skills": skill_analysis.get("top_matched", [])[:5],
            "critical_missing_skills": skill_analysis.get("critical_missing", [])[:5],
        }

    def _calculate_detailed_skill_score(
        self, resume_skills: Dict, resume_all_skills: List, job_skills: Dict
    ) -> Dict:
        all_resume_skills = list(resume_all_skills)
        for category, skills in resume_skills.items():
            if isinstance(skills, list):
                for skill in skills:
                    if skill.lower() not in [s.lower() for s in all_resume_skills]:
                        all_resume_skills.append(skill)

        job_technical = job_skills.get("technical_skills", [])
        job_tools = job_skills.get("tools", [])
        job_web = job_skills.get("web_technologies", [])
        job_methodologies = job_skills.get("methodologies", [])
        job_required_keywords = job_skills.get("required_keywords", [])

        all_job_skills = job_technical + job_tools + job_web + job_methodologies

        if not all_job_skills and job_required_keywords:
            all_job_skills = [k for k in job_required_keywords if len(k) > 3]

        if not all_job_skills:
            return {
                "score": 50.0,
                "weighted_score": 50.0,
                "matched": [],
                "missing": [],
                "match_percentage": 50.0,
                "match_count": 0,
                "total_required": 0,
                "top_matched": [],
                "critical_missing": [],
                "skill_gaps": [],
            }

        result = self.similarity_engine.calculate_skill_match(
            all_resume_skills, all_job_skills
        )

        matched = result.get("matched", [])
        missing = result.get("missing", [])

        core_tech = [
            "python",
            "java",
            "javascript",
            "sql",
            "react",
            "angular",
            "node",
            "aws",
            "docker",
            "kubernetes",
        ]
        critical_missing = [
            s for s in missing if any(ct in s.lower() for ct in core_tech)
        ]

        if not matched and not missing:
            match_pct = 50.0
        else:
            match_pct = result.get("match_percentage", 50.0)

        weighted_score = match_pct

        skill_gaps = []
        for skill in missing[:10]:
            gap_info = {
                "skill": skill,
                "importance": self._get_skill_importance(skill, job_skills),
                "suggestion": self._get_skill_suggestion(skill),
            }
            skill_gaps.append(gap_info)

        return {
            "score": round(match_pct, 2),
            "weighted_score": round(weighted_score, 2),
            "matched": matched,
            "missing": missing,
            "match_percentage": round(match_pct, 2),
            "match_count": len(matched),
            "total_required": len(all_job_skills),
            "top_matched": matched[:5],
            "critical_missing": critical_missing[:5],
            "skill_gaps": skill_gaps,
        }

    def _get_skill_importance(self, skill: str, job_skills: Dict) -> str:
        core_skills = job_skills.get("technical_skills", [])
        if skill.lower() in [s.lower() for s in core_skills]:
            return "High"

        tools = job_skills.get("tools", [])
        if skill.lower() in [s.lower() for s in tools]:
            return "Medium"

        return "Nice to have"

    def _get_skill_suggestion(self, skill: str) -> str:
        suggestions = {
            "python": "Add Python projects or mention specific libraries like pandas, Django, or Flask",
            "java": "Include Java projects, mention Spring Boot or Hibernate experience",
            "javascript": "Highlight JS frameworks like React, Vue, or Node.js",
            "sql": "Showcase database queries and mention specific databases (MySQL, PostgreSQL)",
            "react": "Include React projects and mention hooks, state management",
            "aws": "List specific AWS services: EC2, S3, Lambda, CloudFormation",
            "docker": "Mention containerization, Docker Compose, Kubernetes experience",
            "machine learning": "Add ML projects, mention frameworks like TensorFlow or PyTorch",
            "communication": "Give examples of presentations, documentation, or team collaboration",
            "leadership": "Describe instances of leading teams or mentoring colleagues",
        }

        skill_lower = skill.lower()
        for key, suggestion in suggestions.items():
            if key in skill_lower:
                return suggestion

        return f"Consider adding a project or certification demonstrating {skill}"

    def _calculate_detailed_keyword_score(
        self, resume_text: str, job_data: Dict
    ) -> Dict:
        job_text = job_data.get("raw_text", "")
        resume_lower = resume_text.lower()
        job_lower = job_text.lower()

        important_keywords = self._extract_important_keywords(job_text)
        action_verbs = [
            "managed",
            "developed",
            "implemented",
            "led",
            "created",
            "designed",
            "optimized",
            "increased",
            "reduced",
        ]
        industry_terms = self._extract_industry_terms(job_text)

        matched_important = []
        missing_important = []
        at_risk_keywords = []

        for kw in important_keywords[:15]:
            if kw.lower() in resume_lower:
                matched_important.append(kw)
            else:
                missing_important.append(kw)
                if any(verb in kw.lower() for verb in action_verbs):
                    at_risk_keywords.append(kw)

        matched_action = sum(1 for verb in action_verbs if verb in resume_lower)
        total_action = len(action_verbs)
        action_score = (matched_action / total_action) * 100

        matched_industry = sum(
            1 for term in industry_terms if term.lower() in resume_lower
        )
        total_industry = len(industry_terms) if industry_terms else 1
        industry_score = (matched_industry / total_industry) * 100

        if important_keywords:
            keyword_pct = (len(matched_important) / len(important_keywords)) * 100
        else:
            keyword_pct = 50.0

        weighted_score = (
            (keyword_pct * 0.6) + (action_score * 0.2) + (industry_score * 0.2)
        )

        return {
            "score": round(weighted_score, 2),
            "weighted_score": round(weighted_score, 2),
            "matched": matched_important,
            "missing": missing_important,
            "match_percentage": round(keyword_pct, 2),
            "action_verbs_found": matched_action,
            "action_verbs_total": total_action,
            "at_risk_keywords": at_risk_keywords,
            "industry_terms_matched": matched_industry,
            "industry_terms_total": total_industry,
        }

    def _extract_important_keywords(self, text: str) -> List[str]:
        text_lower = text.lower()

        required_section = re.search(
            r"(?:required|qualifications|skills|must have)[\s:]*([\s\S]*?)(?:\n\n|preferred|responsibilities)",
            text_lower,
        )

        if required_section:
            section_text = required_section.group(1)
        else:
            section_text = text_lower

        phrases = []

        patterns = [
            r"\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\s+(?:developer|engineer|manager|analyst|designer|scientist|architect|lead|director|consultant)\b",
            r"\b(?:python|java|javascript|react|angular|node\.?js|docker|kubernetes|aws|azure|gcp|sql|mongodb|postgresql|redis|elasticsearch)\b",
            r"\b(?:agile|scrum|devops|ci\/cd|microservices|rest\s*api|graphql|machine\s*learning|deep\s*learning)\b",
            r"\b(?:leadership|communication|problem.solving|teamwork|collaboration|analytical)\b",
        ]

        for pattern in patterns:
            matches = re.findall(pattern, text_lower)
            phrases.extend(matches)

        return list(set(phrases))[:20]

    def _extract_industry_terms(self, text: str) -> List[str]:
        text_lower = text.lower()
        terms = []

        common_industries = {
            "fintech": ["payment", "banking", "trading", "investment", "financial"],
            "healthcare": [
                "patient",
                "medical",
                "health",
                "hospital",
                "clinical",
                "ehr",
                "hipaa",
            ],
            "ecommerce": [
                "retail",
                "shopping",
                "cart",
                "checkout",
                "inventory",
                "fulfillment",
            ],
            "saas": ["subscription", "multi-tenant", "cloud-native", "scalable"],
            "gaming": ["game", "unity", "unreal", "physics", "graphics", "realtime"],
        }

        for industry, keywords in common_industries.items():
            if any(kw in text_lower for kw in keywords):
                terms.extend(keywords)

        return list(set(terms))

    def _calculate_semantic_similarity(self, resume_text: str, job_text: str) -> float:
        if not resume_text or not job_text:
            return 0.5

        try:
            score = self.similarity_engine.calculate_sentence_similarity(
                resume_text, job_text
            )
            return max(0, min(1, score))
        except Exception as e:
            logger.error(f"Error calculating semantic similarity: {e}")
            return 0.5

    def _calculate_experience_score(
        self,
        resume_experience: List[Dict],
        resume_text: str,
        job_requirements: Dict,
        job_text: str,
    ) -> Dict:
        min_years = job_requirements.get("min_years")
        max_years = job_requirements.get("max_years")

        resume_years = self._extract_total_years(resume_experience, resume_text)

        job_level = self._determine_job_level(job_text)
        required_level = self._map_level_to_years(job_level)

        if min_years is None:
            min_years = required_level

        level_match_score = self._calculate_level_match(
            resume_years, resume_text, job_level, job_text
        )

        if resume_years >= min_years:
            if max_years and resume_years > max_years * 1.5:
                score = 55
                message = f"Experience significantly exceeds requirement ({resume_years} vs {max_years} years max)"
            elif max_years and resume_years > max_years:
                score = 70
                message = f"Experience exceeds requirement ({resume_years} vs {min_years}-{max_years} years)"
            else:
                score = 100
                message = f"Meets experience requirement ({resume_years} years, {min_years}+ required)"
        elif resume_years >= min_years * 0.7:
            score = 75
            message = f"Close to requirement ({resume_years}/{min_years} years)"
        elif resume_years >= min_years * 0.5:
            score = 55
            message = f"Below requirement ({resume_years}/{min_years} years)"
        else:
            score = max(30, 45 - (min_years - resume_years) * 3)
            message = f"Below requirement ({resume_years}/{min_years} years)"

        weighted_score = (score * 0.7) + (level_match_score * 0.3)

        return {
            "score": round(score, 2),
            "weighted_score": round(weighted_score, 2),
            "resume_years": resume_years,
            "required_years": min_years,
            "requirement_met": resume_years >= min_years,
            "message": message,
            "job_level": job_level,
            "level_match_score": round(level_match_score, 2),
        }

    def _determine_job_level(self, job_text: str) -> str:
        job_lower = job_text.lower()

        senior_keywords = [
            "senior",
            "sr.",
            "sr ",
            "lead",
            "principal",
            "staff",
            "architect",
            "head",
            "director",
            "vp",
            "executive",
        ]
        junior_keywords = [
            "junior",
            "jr.",
            "jr ",
            "entry",
            "intern",
            "trainee",
            "associate",
            "assistant",
        ]

        if any(kw in job_lower for kw in senior_keywords):
            return "senior"
        elif any(kw in job_lower for kw in junior_keywords):
            return "junior"

        return "mid"

    def _map_level_to_years(self, level: str) -> int:
        mapping = {"junior": 1, "mid": 3, "senior": 5}
        return mapping.get(level, 3)

    def _calculate_level_match(
        self, years: int, resume_text: str, job_level: str, job_text: str
    ) -> float:
        expected_years = self._map_level_to_years(job_level)

        if job_level == "senior":
            if years >= 5:
                if any(
                    word in resume_text.lower()
                    for word in ["lead", "mentor", "architect", "strategic"]
                ):
                    return 100
                return 85
            elif years >= 3:
                return 70
            else:
                return max(40, 60 - (5 - years) * 10)
        elif job_level == "junior":
            if years <= 2:
                return 100
            elif years <= 3:
                return 85
            else:
                return 70
        else:
            if 2 <= years <= 5:
                return 100
            elif years < 2:
                return max(50, 70 - (2 - years) * 20)
            else:
                return max(60, 80 - (years - 5) * 10)

    def _calculate_education_score(
        self,
        resume_education: List[Dict],
        resume_text: str,
        job_education: List[str],
        job_text: str,
    ) -> Dict:
        if not job_education:
            required_degrees = self._infer_required_degree(job_text)
        else:
            required_degrees = job_education

        resume_degrees = self._extract_resume_degrees(resume_text)

        matched_degrees = []
        for req in required_degrees:
            for res_deg in resume_degrees:
                if self._degrees_match(req, res_deg):
                    matched_degrees.append(req)
                    break

        if not required_degrees:
            score = 70
            message = "No specific degree requirements mentioned"
        elif matched_degrees:
            if len(matched_degrees) == len(required_degrees):
                score = 100
                message = (
                    f"Meets all educational requirements ({', '.join(matched_degrees)})"
                )
            else:
                score = 80
                message = f"Partial match: {', '.join(matched_degrees)}"
        else:
            score = 40
            message = f"Missing required education: {', '.join(required_degrees)}"

        certifications = self._extract_certifications(resume_text)
        cert_bonus = min(10, len(certifications) * 3)
        weighted_score = min(100, score + cert_bonus)

        return {
            "score": round(score, 2),
            "weighted_score": round(weighted_score, 2),
            "resume_degrees": resume_degrees,
            "required_degrees": required_degrees,
            "matched_degrees": matched_degrees,
            "certifications": certifications[:5],
            "certification_bonus": cert_bonus,
            "message": message,
        }

    def _infer_required_degree(self, job_text: str) -> List[str]:
        text_lower = job_text.lower()
        degrees = []

        if any(kw in text_lower for kw in ["phd", "ph.d", "doctorate", "doctoral"]):
            degrees.append("PhD")
        if any(kw in text_lower for kw in ["master", "m.s", "m.sc", "mba", "mca"]):
            degrees.append("Master's")
        if any(kw in text_lower for kw in ["bachelor", "b.s", "b.sc", "b.tech", "b.e"]):
            degrees.append("Bachelor's")

        return degrees if degrees else ["Bachelor's"]

    def _extract_resume_degrees(self, text: str) -> List[str]:
        degrees = []
        text_lower = text.lower()

        degree_patterns = {
            "PhD": [r"ph\.?d\.?", r"phd", r"doctorate", r"doctoral"],
            "Master's": [r"m\.?s\.?", r"m\.?sc\.?", r"master'?s?", r"mba", r"mca"],
            "Bachelor's": [
                r"b\.?s\.?",
                r"b\.?sc\.?",
                r"bachelor'?s?",
                r"b\.?tech\.?",
                r"b\.?e\.",
            ],
            "Associate": [r"associate", r"diploma"],
        }

        for degree, patterns in degree_patterns.items():
            for pattern in patterns:
                if re.search(pattern, text_lower):
                    degrees.append(degree)
                    break

        return list(set(degrees))

    def _degrees_match(self, req: str, res: str) -> bool:
        req_lower = req.lower()
        res_lower = res.lower()

        if req_lower == res_lower:
            return True

        hierarchy = {"phd": 3, "master's": 2, "bachelor's": 1, "associate": 0}

        req_level = hierarchy.get(req_lower, 0)
        res_level = hierarchy.get(res_lower, 0)

        return res_level >= req_level

    def _extract_certifications(self, text: str) -> List[str]:
        cert_patterns = [
            r"(?:AWS|Amazon Web Services)[\s-]*(?:Certified)?",
            r"(?:Azure|GCP|Google Cloud)[\s-]*(?:Certified)?",
            r"PMP|CAPM",
            r" Scrum Master(?: Certified)?",
            r"CCNA|CCNP",
            r"Oracle[\s]*(?:Certified|SQL)",
            r"Microsoft[\s]*(?:Certified|AZ-)",
            r"CompTIA[A-Z]+",
            r"Certified[\\s](?:Data|Cloud|Security)",
        ]

        certs = []
        for pattern in cert_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            certs.extend(matches)

        return list(set(certs))

    def _calculate_content_quality(
        self, resume_data: Dict, resume_text: str, job_text: str
    ) -> Dict:
        score = 50
        factors = []

        if len(resume_text) > 500:
            score += 10
            factors.append("Good content length")
        elif len(resume_text) < 200:
            score -= 10
            factors.append("Content too short")

        if resume_data.get("has_bullets"):
            score += 8
            factors.append("Uses bullet points")

        if resume_data.get("has_quantification"):
            score += 8
            factors.append("Quantifies achievements")

        if resume_data.get("proper_formatting"):
            score += 5
            factors.append("Well formatted")

        sections = resume_data.get("sections", {})
        important_sections = ["summary", "experience", "skills", "education"]
        found_sections = [s for s in important_sections if s in sections]
        score += len(found_sections) * 4
        if found_sections:
            factors.append(f"Has {len(found_sections)}/4 key sections")

        personal_pronouns = len(
            re.findall(r"\b(i|me|my|we|our)\b", resume_text.lower())
        )
        if personal_pronouns > 10:
            score -= 5
            factors.append("Too many personal pronouns")
        elif personal_pronouns < 5:
            score += 3
            factors.append("Professional tone")

        score = min(100, max(20, score))

        return {
            "score": round(score, 2),
            "weighted_score": round(score, 2),
            "factors": factors,
            "content_length": len(resume_text),
            "word_count": len(resume_text.split()),
        }

    def _extract_total_years(self, experience: List[Dict], resume_text: str) -> int:
        total = 0

        for exp in experience:
            if "years" in exp:
                try:
                    total += int(exp["years"])
                except (ValueError, TypeError):
                    pass

        for exp in experience:
            if "start_date" in exp and "end_date" in exp:
                try:
                    start = self._parse_year(exp["start_date"])
                    end_str = exp["end_date"]
                    if (
                        "present" in str(end_str).lower()
                        or "current" in str(end_str).lower()
                    ):
                        end = 2026
                    else:
                        end = self._parse_year(end_str)

                    if start and end:
                        total += end - start
                except Exception:
                    pass

        if total == 0:
            year_patterns = [
                r"(\d+)\+?\s*(?:years?|yrs?)\s+(?:of\s+)?(?:experience|exp)",
                r"(\d+)\s*(?:years?|yrs?)\s+(?:in|at|with)",
                r"(\d+)\+?\s*(?:years?|yrs?)",
            ]
            for pattern in year_patterns:
                matches = re.findall(pattern, resume_text, re.IGNORECASE)
                for match in matches:
                    try:
                        total += int(match)
                    except (ValueError, TypeError):
                        pass

        return total

    def _parse_year(self, date_str: str) -> int:
        match = re.search(r"\d{4}", str(date_str))
        return int(match.group()) if match else None

    def _identify_strengths(self, skill, keyword, experience, education) -> List[str]:
        strengths = []

        if skill.get("match_percentage", 0) >= 70:
            strengths.append(
                f"Strong skill match ({skill['match_count']}/{skill['total_required']} skills)"
            )

        if keyword.get("action_verbs_found", 0) >= 4:
            strengths.append("Uses strong action verbs effectively")

        if experience.get("requirement_met"):
            strengths.append(
                f"Meets experience requirement ({experience['resume_years']} years)"
            )

        if education.get("certifications"):
            strengths.append(
                f"Has relevant certifications: {', '.join(education['certifications'][:2])}"
            )

        if skill.get("top_matched"):
            strengths.append(f"Key skills match: {', '.join(skill['top_matched'][:3])}")

        return strengths if strengths else ["Good overall resume structure"]

    def _identify_gaps(self, skill, keyword, experience, education) -> List[str]:
        gaps = []

        if skill.get("match_percentage", 100) < 50:
            gaps.append(
                f"Skill gap: Missing {len(skill.get('missing', []))} required skills"
            )

        if keyword.get("at_risk_keywords"):
            gaps.append(
                f"Missing important keywords: {', '.join(keyword['at_risk_keywords'][:3])}"
            )

        if not experience.get("requirement_met", True):
            gaps.append(f"Experience gap: {experience['message']}")

        if education.get("required_degrees") and not education.get("matched_degrees"):
            gaps.append(
                f"Education gap: Missing {', '.join(education['required_degrees'])}"
            )

        if keyword.get("action_verbs_found", 0) < 3:
            gaps.append("Add more action verbs to describe achievements")

        return gaps if gaps else ["Minor improvements possible"]

    def _get_grade(self, score: float) -> str:
        if score >= 90:
            return "A+"
        elif score >= 85:
            return "A"
        elif score >= 80:
            return "A-"
        elif score >= 75:
            return "B+"
        elif score >= 70:
            return "B"
        elif score >= 65:
            return "B-"
        elif score >= 60:
            return "C+"
        elif score >= 55:
            return "C"
        elif score >= 50:
            return "C-"
        elif score >= 40:
            return "D"
        else:
            return "F"

    def _get_recommendation(self, score: float) -> str:
        if score >= 85:
            return "Highly Recommended - Excellent match! Your resume strongly aligns with this position."
        elif score >= 75:
            return "Strong Candidate - Good match with minor improvements possible."
        elif score >= 65:
            return "Consider - Solid foundation, address gaps for stronger alignment."
        elif score >= 55:
            return "Borderline - Review highlighted gaps and consider revisions."
        elif score >= 45:
            return "Needs Improvement - Significant gaps to address before applying."
        else:
            return "Not Ready - Major improvements needed in skills and experience."
