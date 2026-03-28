import os
import logging
from datetime import datetime
from io import BytesIO

from django.conf import settings
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    Image,
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT

logger = logging.getLogger(__name__)


class ReportGenerator:
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._setup_styles()

    def _setup_styles(self):
        self.styles.add(
            ParagraphStyle(
                name="Title_Custom",
                parent=self.styles["Title"],
                fontSize=24,
                textColor=colors.HexColor("#2C3E50"),
                spaceAfter=30,
            )
        )

        self.styles.add(
            ParagraphStyle(
                name="Heading_Custom",
                parent=self.styles["Heading1"],
                fontSize=16,
                textColor=colors.HexColor("#3498DB"),
                spaceBefore=20,
                spaceAfter=10,
            )
        )

        self.styles.add(
            ParagraphStyle(
                name="SubHeading",
                parent=self.styles["Heading2"],
                fontSize=14,
                textColor=colors.HexColor("#2C3E50"),
                spaceBefore=15,
                spaceAfter=8,
            )
        )

    def generate(self, analysis) -> str:
        filename = (
            f"ats_report_{analysis.id}_{datetime.now().strftime('%Y%m%d%H%M%S')}.pdf"
        )
        reports_dir = os.path.join(
            settings.MEDIA_ROOT, "reports", datetime.now().strftime("%Y/%m/%d")
        )
        os.makedirs(reports_dir, exist_ok=True)

        filepath = os.path.join(reports_dir, filename)

        doc = SimpleDocTemplate(
            filepath, pagesize=A4, topMargin=0.75 * inch, bottomMargin=0.75 * inch
        )

        story = []

        story.extend(self._build_header(analysis))
        story.extend(self._build_score_overview(analysis))
        story.extend(self._build_detailed_scores(analysis))
        story.extend(self._build_skills_section(analysis))
        story.extend(self._build_suggestions(analysis))
        story.extend(self._build_footer())

        doc.build(story)

        return f"reports/{datetime.now().strftime('%Y/%m/%d')}/{filename}"

    def _build_header(self, analysis):
        elements = []

        elements.append(Paragraph("AI Resume Analyzer", self.styles["Title_Custom"]))
        elements.append(Paragraph("ATS Score Report", self.styles["Heading_Custom"]))
        elements.append(Spacer(1, 10))

        info_data = [
            ["Resume:", analysis.resume.original_filename],
            ["Analysis Date:", analysis.created_at.strftime("%Y-%m-%d %H:%M:%S")],
            [
                "Job Description:",
                analysis.job_description[:100] + "..."
                if len(analysis.job_description) > 100
                else analysis.job_description,
            ],
        ]

        info_table = Table(info_data, colWidths=[1.5 * inch, 4.5 * inch])
        info_table.setStyle(
            TableStyle(
                [
                    ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                    ("FONTNAME", (1, 0), (1, -1), "Helvetica"),
                    ("FONTSIZE", (0, 0), (-1, -1), 10),
                    ("TEXTCOLOR", (0, 0), (0, -1), colors.HexColor("#555555")),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ]
            )
        )

        elements.append(info_table)
        elements.append(Spacer(1, 30))

        return elements

    def _build_score_overview(self, analysis):
        elements = []

        elements.append(Paragraph("Overall ATS Score", self.styles["Heading_Custom"]))

        score_data = [["Score", "Grade", "Status"]]

        grade = self._get_grade(analysis.ats_score)
        status = (
            "Highly Recommended"
            if analysis.ats_score >= 80
            else "Recommended"
            if analysis.ats_score >= 60
            else "Needs Improvement"
        )

        score_data.append([f"{analysis.ats_score:.1f}", grade, status])

        score_table = Table(score_data, colWidths=[2 * inch, 2 * inch, 2 * inch])
        score_table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#3498DB")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, -1), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, -1), 12),
                    ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                    ("GRID", (0, 0), (-1, -1), 1, colors.HexColor("#DDDDDD")),
                    ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#F8F9FA")),
                    ("TOPPADDING", (0, 0), (-1, -1), 15),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 15),
                ]
            )
        )

        elements.append(score_table)
        elements.append(Spacer(1, 20))

        return elements

    def _build_detailed_scores(self, analysis):
        elements = []

        elements.append(Paragraph("Score Breakdown", self.styles["Heading_Custom"]))

        score_details = [
            ["Category", "Score", "Weight"],
            ["Skill Match", f"{analysis.skill_match_score:.1f}%", "40%"],
            ["Keyword Match", f"{analysis.keyword_match_score:.1f}%", "30%"],
            ["Experience Relevance", f"{analysis.experience_score:.1f}%", "20%"],
            ["Resume Structure", f"{analysis.structure_score:.1f}%", "10%"],
        ]

        details_table = Table(
            score_details, colWidths=[2.5 * inch, 1.5 * inch, 1.5 * inch]
        )
        details_table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2C3E50")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
                    ("FONTSIZE", (0, 0), (-1, -1), 10),
                    ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                    ("GRID", (0, 0), (-1, -1), 1, colors.HexColor("#DDDDDD")),
                    (
                        "ROWBACKGROUNDS",
                        (0, 1),
                        (-1, -1),
                        [colors.white, colors.HexColor("#F8F9FA")],
                    ),
                    ("TOPPADDING", (0, 0), (-1, -1), 10),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
                ]
            )
        )

        elements.append(details_table)
        elements.append(Spacer(1, 20))

        return elements

    def _build_skills_section(self, analysis):
        elements = []

        elements.append(Paragraph("Skills Analysis", self.styles["Heading_Custom"]))

        if analysis.matched_skills:
            elements.append(Paragraph("Matched Skills", self.styles["SubHeading"]))
            skills_text = ", ".join(analysis.matched_skills[:20])
            elements.append(Paragraph(skills_text, self.styles["Normal"]))

        if analysis.missing_skills:
            elements.append(Spacer(1, 10))
            elements.append(Paragraph("Missing Skills", self.styles["SubHeading"]))
            missing_text = ", ".join(analysis.missing_skills[:20])
            elements.append(Paragraph(missing_text, self.styles["Normal"]))

        elements.append(Spacer(1, 20))

        return elements

    def _build_suggestions(self, analysis):
        elements = []

        if analysis.suggestions:
            elements.append(
                Paragraph("Improvement Suggestions", self.styles["Heading_Custom"])
            )

            for i, suggestion in enumerate(analysis.suggestions[:10], 1):
                title = suggestion.get("title", "Suggestion")
                description = suggestion.get("description", "")
                priority = suggestion.get("priority", 5)

                priority_label = (
                    "High" if priority >= 8 else "Medium" if priority >= 5 else "Low"
                )

                elements.append(
                    Paragraph(
                        f"<b>{i}. {title}</b> <font color='gray'>({priority_label})</font>",
                        self.styles["Normal"],
                    )
                )
                elements.append(Paragraph(description, self.styles["Normal"]))
                elements.append(Spacer(1, 5))

        return elements

    def _build_footer(self):
        return [
            Spacer(1, 30),
            Paragraph(
                f"Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} by AI Resume Analyzer",
                ParagraphStyle(name="Footer", fontSize=8, textColor=colors.gray),
            ),
        ]

    def _get_grade(self, score):
        if score >= 90:
            return "A+"
        elif score >= 80:
            return "A"
        elif score >= 70:
            return "B+"
        elif score >= 60:
            return "B"
        elif score >= 50:
            return "C"
        elif score >= 40:
            return "D"
        else:
            return "F"
