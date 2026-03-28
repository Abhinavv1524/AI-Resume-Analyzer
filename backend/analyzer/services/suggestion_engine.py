import logging
from typing import Dict, List

logger = logging.getLogger(__name__)


class SuggestionEngine:
    def __init__(self):
        self.structure_tips = {
            "summary": {
                "title": "Add Professional Summary",
                "description": "Write a compelling 2-3 sentence professional summary highlighting your most relevant experience and career goals.",
                "example": '"Results-driven software engineer with 5+ years of experience in full-stack development, specializing in cloud-native applications and microservices architecture."',
                "template": """[Name] is a [adjective] [job title] with [X] years of experience in [key skills]. Proven track record of [key achievement]. Seeking to leverage expertise in [specific area] at [company type].""",
            },
            "contact": {
                "title": "Complete Contact Information",
                "description": "Include your full name, professional email, phone number, and LinkedIn profile. Location is optional but helpful.",
                "template": """John Smith
john.smith@email.com | (555) 123-4567
linkedin.com/in/johnsmith | github.com/johnsmith
New York, NY""",
            },
            "experience": {
                "title": "Enhance Experience Section",
                "description": "Use the STAR method (Situation, Task, Action, Result) for each bullet point. Start with strong action verbs.",
                "example": '"Led a team of 5 developers to redesign the payment processing system, reducing transaction time by 40% and increasing reliability to 99.9%"',
                "bullet_template": """• [ACTION VERB] [WHAT YOU DID] resulting in [QUANTIFIABLE METRIC]
• [ACTION VERB] [SPECIFIC PROJECT/TASK] using [TECHNOLOGIES]
• [ACTION VERB] [ACHIEVEMENT] which led to [IMPACT]""",
            },
            "education": {
                "title": "Include Education Details",
                "description": "List your degrees, institutions, graduation dates, and relevant coursework or academic projects.",
                "template": """B.S. Computer Science, [University Name], [Year]
• GPA: [X.X]/4.0 | Dean\'s List [Semesters]
• Relevant Coursework: [Courses separated by commas]
• [Academic Projects or Thesis]""",
            },
            "skills": {
                "title": "Create Technical Skills Section",
                "description": "Organize skills into categories: Technical Skills, Tools, and Soft Skills. Keep it scannable.",
                "template": """Technical Skills: [Languages], [Frameworks], [Databases]
Tools & Technologies: [DevOps], [Cloud], [IDEs], [Version Control]
Soft Skills: [Communication], [Leadership], [Problem Solving]""",
            },
        }

        self.action_verbs = {
            "leadership": [
                "Led",
                "Managed",
                "Directed",
                "Coordinated",
                "Mentored",
                "Spearheaded",
                "Chaired",
            ],
            "achievement": [
                "Achieved",
                "Exceeded",
                "Improved",
                "Increased",
                "Reduced",
                "Delivered",
                "Generated",
            ],
            "development": [
                "Developed",
                "Built",
                "Designed",
                "Created",
                "Implemented",
                "Architected",
                "Engineered",
            ],
            "analysis": [
                "Analyzed",
                "Evaluated",
                "Assessed",
                "Identified",
                "Investigated",
                "Reviewed",
            ],
            "collaboration": [
                "Collaborated",
                "Partnered",
                "Aligned",
                "Facilitated",
                "Worked with",
            ],
        }

        self.formatting_tips = [
            {
                "title": "Use Consistent Formatting",
                "description": "Maintain consistent font sizes, margins, and spacing throughout. Use the same bullet style.",
                "priority": 7,
            },
            {
                "title": "Keep Length Appropriate",
                "description": "Aim for 1-2 pages. Remove outdated or irrelevant experience. Focus on recent, relevant achievements.",
                "priority": 6,
            },
            {
                "title": "Optimize for ATS",
                "description": "Use standard section headers (Experience, Education, Skills) that ATS systems recognize. Avoid tables or graphics.",
                "priority": 8,
            },
            {
                "title": "Quantify Your Achievements",
                "description": 'Use numbers, percentages, and concrete metrics. Instead of "Improved sales", say "Increased sales by 35% in Q3".',
                "priority": 9,
            },
            {
                "title": "Tailor for Each Application",
                "description": "Customize your resume for each job. Mirror the language and keywords from the job description.",
                "priority": 10,
            },
        ]

    def generate_suggestions(
        self, resume_data: Dict, job_data: Dict, score_data: Dict
    ) -> List[Dict]:
        suggestions = []

        suggestions.extend(self._skill_suggestions(score_data))
        suggestions.extend(self._keyword_suggestions(score_data))
        suggestions.extend(self._experience_suggestions(score_data, job_data))
        suggestions.extend(self._education_suggestions(score_data, job_data))
        suggestions.extend(self._structure_suggestions(score_data))
        suggestions.extend(self._content_suggestions(score_data, resume_data))
        suggestions.extend(self._role_specific_suggestions(job_data))
        suggestions.extend(self._quick_wins(score_data))

        suggestions.sort(key=lambda x: x["priority"], reverse=True)

        return suggestions[:25]

    def generate_cv_additions(
        self, resume_data: Dict, job_data: Dict, score_data: Dict
    ) -> Dict:
        additions = {
            "summary_additions": self._generate_summary_additions(
                resume_data, job_data, score_data
            ),
            "skill_additions": self._generate_skill_additions(score_data, job_data),
            "keyword_phrases": self._generate_keyword_phrases(score_data, job_data),
            "bullet_suggestions": self._generate_bullet_suggestions(
                score_data, job_data
            ),
            "achievement_templates": self._generate_achievement_templates(
                score_data, job_data
            ),
            "complete_summary": self._generate_complete_summary(
                resume_data, job_data, score_data
            ),
        }
        return additions

    def _generate_complete_summary(
        self, resume_data: Dict, job_data: Dict, score_data: Dict
    ) -> str:
        skills = score_data.get("skill_match", {}).get("matched", [])[:3]
        years_exp = score_data.get("experience", {}).get("resume_years", "5+")
        job_title = self._infer_job_title(job_data)

        templates = [
            f"Results-driven professional with {years_exp} years of experience specializing in {', '.join(skills) if skills else 'technology solutions'}. Demonstrated expertise in delivering high-impact projects with measurable outcomes.",
            f"Dynamic {job_title} with {years_exp} years of hands-on experience in {', '.join(skills[:2]) if skills else 'the field'}. Proven ability to drive innovation and achieve business objectives through technical excellence.",
            f"Accomplished professional offering {years_exp} years of experience in {', '.join(skills[:2]) if skills else 'relevant domains'}. Track record of exceeding targets and implementing solutions that deliver measurable value.",
        ]

        return templates

    def _generate_summary_additions(
        self, resume_data: Dict, job_data: Dict, score_data: Dict
    ) -> List[Dict]:
        suggestions = []
        job_level = score_data.get("experience", {}).get("job_level", "mid")

        if job_level == "senior":
            suggestions.append(
                {
                    "type": "summary",
                    "title": "Add Leadership-Focused Summary",
                    "current": "Your summary should emphasize strategic leadership",
                    "suggestion": """[Name] is a strategic technology leader with [X]+ years of experience leading high-performing teams and driving digital transformation. Expert in [key technologies], with a proven track record of delivering scalable solutions that generate [specific outcomes]. Led initiatives resulting in [quantifiable achievement]. Passionate about mentoring teams and implementing best practices.""",
                    "why": "Senior roles require demonstrated leadership and strategic thinking",
                }
            )
        elif job_level == "junior":
            suggestions.append(
                {
                    "type": "summary",
                    "title": "Add Entry-Level Summary",
                    "current": "Your summary should highlight growth potential",
                    "suggestion": """Motivated recent graduate with [Degree] and hands-on experience in [relevant skills]. Proficient in [technologies] with a strong foundation in [concepts]. Seeking to leverage academic projects and internship experience to contribute to [company type]. Quick learner with excellent problem-solving abilities.""",
                    "why": "Entry-level positions value potential, eagerness to learn, and foundational skills",
                }
            )
        else:
            suggestions.append(
                {
                    "type": "summary",
                    "title": "Add Mid-Level Professional Summary",
                    "current": "Your summary should highlight expertise",
                    "suggestion": """Results-oriented professional with [X]+ years of experience in [domain]. Skilled in [top 3 skills from JD], with demonstrated success in [relevant achievement area]. Strong background in [technical area] complemented by excellent [soft skills]. Committed to delivering high-quality results that drive business value.""",
                    "why": "Mid-level roles focus on demonstrated expertise and consistent delivery",
                }
            )

        return suggestions

    def _generate_skill_additions(self, score_data: Dict, job_data: Dict) -> List[Dict]:
        additions = []
        missing_skills = score_data.get("skill_match", {}).get("missing", [])[:10]
        job_skills = job_data.get("required_skills", {})

        skill_categories = {
            "programming": [
                "Python",
                "Java",
                "JavaScript",
                "TypeScript",
                "Go",
                "Rust",
                "C++",
                "C#",
                "Ruby",
                "PHP",
                "Swift",
                "Kotlin",
            ],
            "frameworks": [
                "React",
                "Angular",
                "Vue.js",
                "Django",
                "Flask",
                "Spring Boot",
                "Node.js",
                "Express",
                "FastAPI",
                "Next.js",
            ],
            "databases": [
                "PostgreSQL",
                "MySQL",
                "MongoDB",
                "Redis",
                "Elasticsearch",
                "DynamoDB",
                "Cassandra",
                "Neo4j",
            ],
            "cloud": [
                "AWS",
                "Azure",
                "Google Cloud",
                "Docker",
                "Kubernetes",
                "Terraform",
                "Jenkins",
                "GitLab CI",
            ],
            "ml_ai": [
                "Machine Learning",
                "Deep Learning",
                "TensorFlow",
                "PyTorch",
                "NLP",
                "Computer Vision",
                "Data Science",
            ],
        }

        for skill in missing_skills[:5]:
            skill_lower = skill.lower()
            category = "General"
            for cat, skills in skill_categories.items():
                if any(s.lower() in skill_lower for s in skills):
                    category = cat.replace("_", " ").title()
                    break

            additions.append(
                {
                    "skill": skill,
                    "category": category,
                    "how_to_add": self._get_skill_context(skill),
                    "example": self._get_skill_example(skill, job_skills),
                    "priority": "High"
                    if any(
                        s.lower() in skill_lower
                        for s in ["python", "java", "sql", "aws", "docker"]
                    )
                    else "Medium",
                }
            )

        return additions

    def _get_skill_context(self, skill: str) -> str:
        contexts = {
            "python": "Add under Technical Skills. Mention Python projects, libraries used (pandas, NumPy, Django, Flask).",
            "java": "List Java experience. Include Spring Boot, Hibernate, or Maven/Gradle if applicable.",
            "javascript": "Specify JS frameworks (React, Node.js, Express). Mention ES6+ features.",
            "sql": "Note specific databases (MySQL, PostgreSQL). Include query optimization experience.",
            "aws": "List specific services: EC2, S3, Lambda, CloudFormation, RDS.",
            "docker": "Mention containerization experience. Include Docker Compose and orchestration.",
            "react": "Specify React experience. Include Hooks, Redux, Context API knowledge.",
            "kubernetes": "Note K8s experience. Include service mesh, ingress controllers.",
            "machine learning": "Mention ML frameworks. Include specific projects and algorithms.",
        }

        skill_lower = skill.lower()
        for key, context in contexts.items():
            if key in skill_lower:
                return context

        return (
            'Add "' + skill + '" to your skills section. Include where/how you used it.'
        )

    def _get_skill_example(self, skill: str, job_skills: Dict) -> str:
        return (
            "Developed [project] using "
            + skill
            + " resulting in [metric]\nImplemented [feature] with "
            + skill
            + " for [use case]"
        )

    def _generate_keyword_phrases(self, score_data: Dict, job_data: Dict) -> List[Dict]:
        phrases = []
        job_text = job_data.get("raw_text", "")
        at_risk = score_data.get("keyword_match", {}).get("at_risk_keywords", [])

        important_phrases = [
            "end-to-end development",
            "cross-functional collaboration",
            "stakeholder management",
            "agile/scrum methodology",
            "code review best practices",
            "system design patterns",
            "performance optimization",
            "scalable architecture",
            "CI/CD pipeline",
            "test-driven development",
        ]

        for phrase in important_phrases:
            if phrase.lower() in job_text.lower() and phrase not in at_risk:
                phrases.append(
                    {
                        "phrase": phrase,
                        "where_to_use": "Experience bullets or skills section",
                        "example": self._get_phrase_example(phrase),
                        "importance": "High"
                        if any(
                            k in phrase
                            for k in ["agile", "scrum", "ci/cd", "performance"]
                        )
                        else "Medium",
                    }
                )

        return phrases[:10]

    def _get_phrase_example(self, phrase: str) -> str:
        examples = {
            "end-to-end development": "• Led end-to-end development of [feature], from requirements to deployment",
            "cross-functional collaboration": "• Collaborated cross-functionally with product, design, and QA teams",
            "stakeholder management": "• Managed stakeholder expectations through regular updates and demos",
            "agile/scrum methodology": "• Practiced Agile/Scrum methodologies, participating in sprint planning",
            "ci/cd pipeline": "• Established CI/CD pipeline reducing deployment time by X%",
        }
        return examples.get(phrase, f"• Demonstrated expertise in {phrase}")

    def _generate_bullet_suggestions(
        self, score_data: Dict, job_data: Dict
    ) -> List[Dict]:
        suggestions = []
        job_level = score_data.get("experience", {}).get("job_level", "mid")
        matched_skills = score_data.get("skill_match", {}).get("matched", [])[:3]

        if job_level == "senior":
            suggestions.append(
                {
                    "type": "leadership_bullet",
                    "title": "Add Leadership Achievement",
                    "template": """• Led team of [X] [roles] in delivering [project/system], achieving [specific metric]
• Directed architecture redesign resulting in [X]% improvement in [performance metric]
• Mentored [X] junior developers, with [X] receiving promotions""",
                    "context": "Senior roles require demonstrated people leadership and strategic impact",
                }
            )
            suggestions.append(
                {
                    "type": "strategy_bullet",
                    "title": "Add Strategic Impact Bullet",
                    "template": """• Defined technical strategy for [area], aligning with business objectives
• Partnered with [stakeholders] to deliver solutions valued at $[amount]
• Influenced product roadmap through data-driven recommendations""",
                    "context": "Show strategic thinking beyond individual contributor work",
                }
            )

        if matched_skills:
            suggestions.append(
                {
                    "type": "skill_bullet",
                    "title": f"Add Bullet Using Matched Skills: {', '.join(matched_skills[:2])}",
                    "template": f"""• Leveraged {matched_skills[0] if len(matched_skills) > 0 else "[skill]"} and {matched_skills[1] if len(matched_skills) > 1 else "[skill]"} to [verb] [specific outcome]
• Built [component/system] using {matched_skills[0] if matched_skills else "[skill]"}, [quantifiable result]""",
                    "context": "Use matched skills in your achievement bullets",
                }
            )

        suggestions.append(
            {
                "type": "quantified_bullet",
                "title": "Add Quantified Achievement",
                "template": """• [Action verb] [what] resulting in [X]% improvement in [metric]
• [Action verb] [system/process], achieving [specific number] [unit]
• Reduced [problem] by [X]% through implementation of [solution]""",
                "context": "Quantify your achievements with specific numbers",
            }
        )

        return suggestions

    def _generate_achievement_templates(
        self, score_data: Dict, job_data: Dict
    ) -> List[Dict]:
        templates = []
        skills = score_data.get("skill_match", {}).get("matched", [])[:3]

        for skill in skills:
            templates.append(
                {
                    "skill": skill,
                    "templates": [
                        f"• Designed and implemented [feature] using {skill}, improving [metric] by [X]%",
                        f"• Built [component] with {skill} that reduced [problem] by [X]%",
                        f"• Developed {skill} solution for [use case], serving [X] users",
                        f"• Optimized {skill} implementation, achieving [X]x performance improvement",
                    ],
                }
            )

        return templates

    def _infer_job_title(self, job_data: Dict) -> str:
        job_text = job_data.get("raw_text", "").lower()

        titles = {
            "software engineer": ["software engineer", "software developer", "swe"],
            "data scientist": ["data scientist", "data analyst", "ml engineer"],
            "devops engineer": ["devops", "site reliability", "sre"],
            "full stack developer": ["full stack", "full-stack", "frontend", "backend"],
            "product manager": ["product manager", "pm", "product owner"],
        }

        for title, keywords in titles.items():
            if any(kw in job_text for kw in keywords):
                return title.replace("_", " ").title()

        return "Professional"

    def _skill_suggestions(self, score_data: Dict) -> List[Dict]:
        suggestions = []

        skill_match = score_data.get("skill_match", {})
        missing_skills = skill_match.get("skill_gaps", [])

        for gap in missing_skills[:5]:
            skill = gap.get("skill", "")
            importance = gap.get("importance", "Medium")
            suggestion_text = gap.get("suggestion", "")

            suggestions.append(
                {
                    "type": "skill",
                    "title": f"Add {skill}",
                    "description": f"[{importance}] {suggestion_text}",
                    "priority": 10 if importance == "High" else 7,
                    "category": "Skills",
                    "action": f"Add {skill}",
                    "impact": importance,
                    "specific_help": self._get_skill_context(skill),
                }
            )

        skill_score = skill_match.get("score", 0)
        if skill_score < 40:
            suggestions.append(
                {
                    "type": "skill_improvement",
                    "title": "Strengthen Technical Skillset",
                    "description": f"Your skill match is {skill_score:.0f}%. Focus on the critical missing skills.",
                    "priority": 9,
                    "category": "Skills",
                    "action": "Review required skills",
                    "impact": "High",
                }
            )

        if skill_match.get("critical_missing"):
            suggestions.append(
                {
                    "type": "critical_skills",
                    "title": "Address Critical Missing Skills",
                    "description": f"Core required skills: {', '.join(skill_match['critical_missing'][:3])}",
                    "priority": 10,
                    "category": "Skills",
                    "action": "Add critical skills",
                    "impact": "High",
                }
            )

        return suggestions

    def _keyword_suggestions(self, score_data: Dict) -> List[Dict]:
        suggestions = []

        keyword_match = score_data.get("keyword_match", {})
        missing_keywords = keyword_match.get("missing", [])
        at_risk = keyword_match.get("at_risk_keywords", [])

        if missing_keywords:
            suggestions.append(
                {
                    "type": "keyword",
                    "title": "Add Missing Keywords",
                    "description": f"Include naturally: {', '.join(missing_keywords[:5])}. ATS systems scan for these.",
                    "priority": 9,
                    "category": "Keywords",
                    "action": "Add keywords",
                    "impact": "High",
                }
            )

        action_verbs_found = keyword_match.get("action_verbs_found", 0)
        if action_verbs_found < 5:
            suggestions.append(
                {
                    "type": "action_verbs",
                    "title": "Use More Action Verbs",
                    "description": f"Found {action_verbs_found} action verbs. Use: managed, developed, implemented, led, created, designed, optimized",
                    "priority": 7,
                    "category": "Keywords",
                    "action": "Add action verbs",
                    "impact": "Medium",
                }
            )

        if at_risk:
            suggestions.append(
                {
                    "type": "at_risk",
                    "title": "Critical Keywords Missing",
                    "description": f"Missing: {', '.join(at_risk[:3])}. May affect ATS ranking.",
                    "priority": 8,
                    "category": "Keywords",
                    "action": "Review critical keywords",
                    "impact": "High",
                }
            )

        return suggestions

    def _experience_suggestions(self, score_data: Dict, job_data: Dict) -> List[Dict]:
        suggestions = []

        experience = score_data.get("experience", {})
        if not experience.get("requirement_met", True):
            suggestions.append(
                {
                    "type": "experience",
                    "title": "Meet Experience Requirements",
                    "description": f"{experience.get('message', '')}. Highlight relevant project work or freelance experience.",
                    "priority": 10,
                    "category": "Experience",
                    "action": "Review experience",
                    "impact": "High",
                }
            )

        job_level = experience.get("job_level", "mid")
        if job_level == "senior":
            suggestions.append(
                {
                    "type": "experience_level",
                    "title": "Demonstrate Leadership",
                    "description": "For senior positions, emphasize leadership, strategic thinking, and cross-functional work.",
                    "priority": 8,
                    "category": "Experience",
                    "action": "Add leadership examples",
                    "impact": "High",
                }
            )

        suggestions.append(
            {
                "type": "experience_detail",
                "title": "Quantify Your Impact",
                "description": 'Use: "Reduced API response time by 60%" not "Improved performance". Include percentages, dollar amounts.',
                "priority": 8,
                "category": "Experience",
                "action": "Add metrics",
                "impact": "High",
            }
        )

        return suggestions

    def _education_suggestions(self, score_data: Dict, job_data: Dict) -> List[Dict]:
        suggestions = []

        education = score_data.get("education", {})
        required = education.get("required_degrees", [])
        matched = education.get("matched_degrees", [])

        missing_degrees = [d for d in required if d not in matched]
        if missing_degrees:
            suggestions.append(
                {
                    "type": "education",
                    "title": f"Required: {', '.join(missing_degrees)}",
                    "description": "Add degree or equivalent certifications to meet requirements.",
                    "priority": 10,
                    "category": "Education",
                    "action": "Add degree or equivalent",
                    "impact": "Critical",
                }
            )

        certs = education.get("certifications", [])
        if len(certs) < 2:
            suggestions.append(
                {
                    "type": "certifications",
                    "title": "Add Relevant Certifications",
                    "description": "Certifications boost credibility: AWS, Azure, PMP, Scrum Master, or industry certs.",
                    "priority": 6,
                    "category": "Education",
                    "action": "Add certifications",
                    "impact": "Medium",
                }
            )

        return suggestions

    def _structure_suggestions(self, score_data: Dict) -> List[Dict]:
        suggestions = []

        content_quality = score_data.get("content_quality", {})
        word_count = content_quality.get("word_count", 0)

        if word_count < 300:
            suggestions.append(
                {
                    "type": "content_length",
                    "title": "Expand Your Content",
                    "description": f"Current: {word_count} words. Add more details about responsibilities and achievements.",
                    "priority": 7,
                    "category": "Content",
                    "action": "Expand content",
                    "impact": "Medium",
                }
            )

        return suggestions

    def _content_suggestions(self, score_data: Dict, resume_data: Dict) -> List[Dict]:
        suggestions = []

        content_quality = score_data.get("content_quality", {})
        factors = content_quality.get("factors", [])

        if "Too many personal pronouns" in factors:
            suggestions.append(
                {
                    "type": "tone",
                    "title": "Remove Personal Pronouns",
                    "description": 'Avoid "I", "me", "my". Start bullets with action verbs.',
                    "priority": 5,
                    "category": "Content",
                    "action": "Remove pronouns",
                    "impact": "Low",
                }
            )

        return suggestions

    def _role_specific_suggestions(self, job_data: Dict) -> List[Dict]:
        suggestions = []

        role_keywords = job_data.get("role_keywords", [])
        if role_keywords:
            suggestions.append(
                {
                    "type": "role_keywords",
                    "title": "Use Industry Terminology",
                    "description": f"Incorporate: {', '.join(role_keywords[:5])}",
                    "priority": 6,
                    "category": "Role Fit",
                    "action": "Add industry terms",
                    "impact": "Medium",
                }
            )

        return suggestions

    def _quick_wins(self, score_data: Dict) -> List[Dict]:
        suggestions = []

        suggestions.append(
            {
                "type": "quick_win",
                "title": "Customize Your Summary",
                "description": "Rewrite your professional summary to directly address job requirements.",
                "priority": 8,
                "category": "Quick Wins",
                "action": "Update summary",
                "impact": "High",
            }
        )

        suggestions.append(
            {
                "type": "quick_win",
                "title": "Mirror JD Language",
                "description": "Replace generic terms with exact keywords from the job posting.",
                "priority": 7,
                "category": "Quick Wins",
                "action": "Mirror JD language",
                "impact": "High",
            }
        )

        return suggestions

    def generate_summary_report(
        self, score_data: Dict, suggestions: List[Dict]
    ) -> Dict:
        summary = {
            "overall_assessment": score_data.get("recommendation", ""),
            "grade": score_data.get("grade", "N/A"),
            "total_suggestions": len(suggestions),
            "high_priority_count": len([s for s in suggestions if s["priority"] >= 8]),
            "category_breakdown": {},
            "quick_wins": [s for s in suggestions if s["category"] == "Quick Wins"][:3],
            "critical_actions": [s for s in suggestions if s.get("impact") == "High"][
                :5
            ],
            "action_items": self._generate_action_items(suggestions),
            "strengths": score_data.get("strengths", []),
            "gaps": score_data.get("gaps", []),
        }

        for suggestion in suggestions:
            category = suggestion.get("category", "Other")
            if category not in summary["category_breakdown"]:
                summary["category_breakdown"][category] = 0
            summary["category_breakdown"][category] += 1

        return summary

    def _generate_action_items(self, suggestions: List[Dict]) -> List[Dict]:
        action_items = []
        priority_actions = [s for s in suggestions if s["priority"] >= 8]

        for action in priority_actions[:7]:
            action_items.append(
                {
                    "title": action["title"],
                    "action": action.get("action", ""),
                    "priority": action["priority"],
                    "impact": action.get("impact", "Medium"),
                }
            )

        return action_items
