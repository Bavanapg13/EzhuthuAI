
from pathlib import Path
from datetime import datetime, timezone, timedelta
from collections import Counter

from fpdf import FPDF
from fpdf.enums import XPos, YPos

from practice_planner import generate_practice_plan


APP_DIR = Path(__file__).resolve().parent

FONT_PATH = (
    APP_DIR / "assets" / "fonts" / "NotoSansTamil.ttf"
)

TEAL = (13, 148, 136)
NAVY = (16, 40, 60)
MUTED = (100, 116, 139)
LIGHT = (240, 248, 247)
BORDER = (205, 220, 224)
WHITE = (255, 255, 255)

IST = timezone(timedelta(hours=5, minutes=30))


class EzhuthuPDF(FPDF):

    def __init__(self, report_title):

        super().__init__(
            orientation="P",
            unit="mm",
            format="A4"
        )

        self.report_title = report_title

        self.set_margins(16, 16, 16)
        self.set_auto_page_break(True, margin=19)

        self.add_font(
            "Tamil",
            fname=str(FONT_PATH)
        )

        self.set_font("Tamil", size=11)
        self.set_text_shaping(True)

        self.set_title(report_title)
        self.set_author("EzhuthuAI")
        self.alias_nb_pages()

    def header(self):

        self.set_fill_color(*NAVY)
        self.rect(0, 0, 210, 35, "F")

        self.set_xy(16, 7)
        self.set_text_color(*WHITE)
        self.set_font("Tamil", size=21)

        self.cell(
            0, 12,
            "எழுத்துAI - EzhuthuAI",
            new_x=XPos.LMARGIN,
            new_y=YPos.NEXT
        )

        self.set_font("Tamil", size=10)

        self.cell(
            0, 7,
            self.report_title,
            new_x=XPos.LMARGIN,
            new_y=YPos.NEXT
        )

        self.set_y(43)
        self.set_text_color(*NAVY)

    def footer(self):

        self.set_y(-15)
        self.set_draw_color(*BORDER)

        self.line(
            16, self.get_y(),
            194, self.get_y()
        )

        self.ln(2)

        self.set_font("Tamil", size=8)
        self.set_text_color(*MUTED)

        self.cell(
            145, 6,
            "EzhuthuAI v1.2 | Tamil Learning Assistant"
        )

        self.cell(
            33, 6,
            f"Page {self.page_no()}/{{nb}}",
            align="R"
        )

    def ensure_space(self, height):

        if self.get_y() + height > self.page_break_trigger:
            self.add_page()

    def heading(self, text):

        self.ensure_space(20)

        self.ln(3)
        self.set_font("Tamil", size=15)
        self.set_text_color(*TEAL)

        self.multi_cell(
            0, 9, str(text),
            new_x=XPos.LMARGIN,
            new_y=YPos.NEXT
        )

        self.set_draw_color(*BORDER)

        self.line(
            16, self.get_y(),
            194, self.get_y()
        )

        self.ln(4)

    def paragraph(self, text, size=11):

        self.set_font("Tamil", size=size)
        self.set_text_color(*NAVY)

        self.multi_cell(
            0, 7, str(text),
            new_x=XPos.LMARGIN,
            new_y=YPos.NEXT
        )

        self.ln(2)

    def information_box(self, title, text):

        self.ensure_space(25)

        self.set_fill_color(*LIGHT)
        self.set_text_color(*TEAL)
        self.set_font("Tamil", size=11)

        self.multi_cell(
            0, 8, str(title),
            fill=True,
            new_x=XPos.LMARGIN,
            new_y=YPos.NEXT
        )

        self.set_font("Tamil", size=13)
        self.set_text_color(*NAVY)

        self.multi_cell(
            0, 9, str(text),
            fill=True,
            new_x=XPos.LMARGIN,
            new_y=YPos.NEXT
        )

        self.ln(4)

    def metrics(self, items):

        self.ensure_space(29)

        width = (
            self.epw - (len(items) - 1) * 3
        ) / len(items)

        x = self.l_margin
        y = self.get_y()

        for label, value in items:

            self.set_fill_color(*LIGHT)
            self.set_draw_color(*BORDER)

            self.rect(
                x, y, width, 25,
                style="DF"
            )

            self.set_xy(x + 3, y + 3)
            self.set_font("Tamil", size=9)
            self.set_text_color(*MUTED)

            self.cell(
                width - 6, 6,
                str(label)
            )

            self.set_xy(x + 3, y + 11)
            self.set_font("Tamil", size=17)
            self.set_text_color(*TEAL)

            self.cell(
                width - 6, 10,
                str(value)
            )

            x += width + 3

        self.set_xy(
            self.l_margin,
            y + 30
        )

    def writing_lines(self, count=3):

        for _ in range(count):

            self.ensure_space(13)

            y = self.get_y() + 9

            self.set_draw_color(*BORDER)

            self.line(
                self.l_margin,
                y,
                self.w - self.r_margin,
                y
            )

            self.ln(13)

    def checklist(self, text):

        self.ensure_space(15)

        x = self.l_margin
        y = self.get_y()

        self.set_draw_color(*TEAL)
        self.rect(x, y + 1, 4, 4)

        self.set_x(x + 8)

        self.set_font("Tamil", size=10)
        self.set_text_color(*NAVY)

        self.multi_cell(
            self.epw - 8,
            6,
            str(text),
            new_x=XPos.LMARGIN,
            new_y=YPos.NEXT
        )

        self.ln(3)

    def to_bytes(self):

        return bytes(self.output())


def report_date():

    return datetime.now(IST).strftime(
        "%d %B %Y, %I:%M %p IST"
    )


def generate_learning_pdf(report):

    plan = generate_practice_plan(report)

    accuracy = float(report.get("accuracy", 0))
    errors = report.get("errors", [])

    error_count = report.get(
        "total_errors", len(errors)
    )

    error_rate = float(
        report.get(
            "grapheme_error_rate",
            100 - accuracy
        )
    )

    reference = report.get(
        "reference",
        report.get("reference_text", "")
    )

    written = report.get(
        "transcription",
        report.get(
            "confirmed_text",
            report.get("written_text", "")
        )
    )

    pdf = EzhuthuPDF(
        "Personalized Tamil Learning Report"
    )

    # PAGE 1 - ASSESSMENT

    pdf.add_page()

    pdf.paragraph(
        f"Generated: {report_date()}",
        size=9
    )

    pdf.heading("01. Your learning assessment")

    pdf.metrics([
        ("Practice accuracy", f"{accuracy:.2f}%"),
        ("Writing errors", error_count),
        ("Error rate", f"{error_rate:.2f}%")
    ])

    pdf.information_box(
        "Expected text",
        reference
    )

    pdf.information_box(
        "Confirmed written text",
        written
    )

    pdf.heading("Areas for improvement")

    if errors:

        for i, error in enumerate(errors, 1):

            pdf.paragraph(
                f"{i}. {error.get('type', 'Difference')}"
                f" - {error.get('category', '')}"
            )

            expected = error.get("expected") or "(none)"
            observed = error.get("observed") or "(none)"

            if expected == " ":
                expected = "(space)"

            if observed == " ":
                observed = "(space)"

            pdf.paragraph(
                f"Expected: {expected}    "
                f"Written: {observed}",
                size=13
            )

    else:

        pdf.paragraph(
            "No writing differences detected. "
            "Continue practising regularly."
        )

    pdf.heading("Personalized feedback")

    for feedback in report.get("feedback", []):

        pdf.paragraph("- " + str(feedback))

    pdf.information_box(
        "Recommended practice stage",
        plan["level"]
    )

    # PAGE 2 - LETTER AND WORD PRACTICE

    pdf.add_page()

    pdf.heading("02. Targeted letter practice")

    for focus in plan["focus"]:

        pdf.paragraph(focus)

    if plan["letters"]:

        pdf.information_box(
            "Letters to practise",
            "   ".join(plan["letters"])
        )

        pdf.paragraph(
            f"Write each letter "
            f"{plan['letter_repetitions']} times."
        )

        pdf.writing_lines(4)

    else:

        pdf.paragraph(
            "Focus on maintaining clear word spacing."
        )

    pdf.heading("03. Word practice")

    pdf.paragraph(
        f"Write each word "
        f"{plan['word_repetitions']} times."
    )

    for i, word in enumerate(plan["words"], 1):

        pdf.ensure_space(24)

        pdf.paragraph(
            f"{i}. {word}",
            size=14
        )

        pdf.writing_lines(1)

    # SENTENCE PRACTICE

    pdf.add_page()

    pdf.heading("04. Sentence practice")

    pdf.paragraph(
        f"Write each sentence "
        f"{plan['sentence_repetitions']} times."
    )

    for sentence in plan["sentences"]:

        pdf.paragraph(sentence, size=13)

        pdf.writing_lines(
            plan["sentence_repetitions"]
        )

    # PARAGRAPH PRACTICE

    pdf.add_page()

    pdf.heading("05. Paragraph practice")

    pdf.paragraph(
        "Read the paragraph slowly. "
        "Observe the letters, vowel signs "
        "and spaces between words."
    )

    for paragraph in plan["paragraphs"]:

        pdf.information_box(
            "Practice paragraph",
            paragraph
        )

        pdf.paragraph(
            f"Write this paragraph "
            f"{plan['paragraph_repetitions']} times."
        )

        pdf.writing_lines(6)

    # SEVEN-DAY PLAN

    pdf.add_page()

    pdf.heading("06. Your seven-day learning plan")

    for day in plan["weekly_plan"]:

        pdf.checklist(
            f"Day {day['day']} - "
            f"{day['activity']} "
            f"({day['minutes']} minutes)"
        )

    pdf.heading("07. Before your next assessment")

    for item in [
        "Practise the recommended letters.",
        "Complete the assigned word repetitions.",
        "Write the practice sentences.",
        "Complete the paragraph exercise.",
        "Review similar Tamil letters carefully.",
        "Upload a new handwritten answer."
    ]:

        pdf.checklist(item)

    pdf.information_box(
        "Next learning goal",
        "Achieve at least 90% practice accuracy "
        "in three consecutive assessments."
    )

    pdf.paragraph(
        "Assessment is based on the confirmed "
        "transcription, not handwriting appearance. "
        "Practice recommendations are rule-based "
        "and may be adjusted by the learner or teacher.",
        size=9
    )

    return pdf.to_bytes()


def generate_recognition_pdf(
    text,
    model_name="Tamil OCR",
    inference_time=None
):

    pdf = EzhuthuPDF(
        "Tamil Handwriting Recognition Report"
    )

    pdf.add_page()

    pdf.paragraph(
        f"Generated: {report_date()}",
        size=9
    )

    pdf.heading("Recognition summary")

    pdf.paragraph(f"Model: {model_name}")

    metrics = [
        ("Code points", len(text)),
        ("Words", len(text.split()))
    ]

    if inference_time is not None:

        metrics.append(
            ("Inference", f"{inference_time:.2f}s")
        )

    pdf.metrics(metrics)

    pdf.heading("Recognized Tamil text")

    pdf.paragraph(text, size=15)

    pdf.paragraph(
        "AI-generated transcription may contain errors. "
        "Review the recognized text before using it.",
        size=9
    )

    return pdf.to_bytes()


def generate_progress_pdf(history):

    pdf = EzhuthuPDF(
        "Personalized Learning Progress Report"
    )

    pdf.add_page()

    pdf.paragraph(
        f"Generated: {report_date()}",
        size=9
    )

    if not history:

        pdf.paragraph(
            "No learning attempts recorded yet."
        )

        return pdf.to_bytes()

    scores = [
        float(item.get("accuracy", 0))
        for item in history
    ]

    all_errors = [
        error
        for item in history
        for error in item.get("errors", [])
    ]

    pdf.heading("01. Progress overview")

    pdf.metrics([
        ("Attempts", len(history)),
        ("Average", f"{sum(scores)/len(scores):.1f}%"),
        ("Best score", f"{max(scores):.1f}%")
    ])

    pdf.paragraph(
        f"First attempt: {scores[0]:.2f}%"
    )

    pdf.paragraph(
        f"Latest attempt: {scores[-1]:.2f}%"
    )

    pdf.paragraph(
        f"Change: {scores[-1]-scores[0]:+.2f} "
        "percentage points"
    )

    pdf.heading("02. Practice history")

    for i, item in enumerate(history, 1):

        pdf.paragraph(
            f"Attempt {i}: "
            f"{float(item.get('accuracy', 0)):.2f}%"
            f" | Errors: {len(item.get('errors', []))}"
        )

    pdf.heading("03. Recurring areas for improvement")

    counts = Counter(
        error.get("category", "General")
        for error in all_errors
    )

    if counts:

        for category, count in counts.most_common():

            pdf.paragraph(
                f"{category}: {count} occurrence(s)"
            )

    else:

        pdf.paragraph(
            "No writing differences recorded."
        )

    combined_report = {
        "accuracy": sum(scores) / len(scores),
        "errors": all_errors,
        "recommendations": []
    }

    plan = generate_practice_plan(combined_report)

    pdf.add_page()

    pdf.heading("04. Recommended practice")

    for focus in plan["focus"]:

        pdf.paragraph(focus)

    pdf.information_box(
        "Practice words",
        "   ".join(plan["words"])
    )

    pdf.paragraph(
        f"Write each word "
        f"{plan['word_repetitions']} times."
    )

    pdf.heading("Sentence practice")

    for sentence in plan["sentences"]:

        pdf.paragraph(sentence, size=13)

    pdf.heading("Paragraph practice")

    for paragraph in plan["paragraphs"]:

        pdf.paragraph(paragraph, size=13)

    pdf.add_page()

    pdf.heading("05. Seven-day improvement schedule")

    for day in plan["weekly_plan"]:

        pdf.checklist(
            f"Day {day['day']} - "
            f"{day['activity']} "
            f"({day['minutes']} minutes)"
        )

    pdf.paragraph(
        "Progress reflects recorded practice attempts. "
        "It is not a validated measure of educational "
        "improvement. Session history may reset.",
        size=9
    )

    return pdf.to_bytes()


def generate_analytics_pdf(comparison):

    pdf = EzhuthuPDF(
        "AI Model Performance Report"
    )

    pdf.add_page()

    pdf.heading("Model evaluation results")

    pdf.paragraph(
        f"Generated: {report_date()}",
        size=9
    )

    for _, row in comparison.iterrows():

        pdf.ensure_space(30)

        for column, value in row.items():

            pdf.paragraph(
                f"{column}: {value}"
            )

        pdf.ln(4)

    pdf.heading("Evaluation limitations")

    pdf.paragraph(
        "Benchmark results are specific to the "
        "evaluated handwriting samples. They do not "
        "guarantee equivalent accuracy on every "
        "handwriting style."
    )

    return pdf.to_bytes()



# ==========================================================
# ENHANCED REPORTS - EZHUTHUAI V1.1
# ==========================================================

from io import BytesIO
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt



def add_progress_chart(pdf, scores):

    attempts = list(range(1, len(scores) + 1))

    fig, ax = plt.subplots(figsize=(8, 3.2))

    ax.plot(
        attempts,
        scores,
        color="#0D9488",
        marker="o",
        markersize=7,
        linewidth=2.5
    )

    ax.axhline(
        90,
        color="#64748B",
        linestyle="--",
        label="Practice target (90%)"
    )

    ax.set_ylim(-5, 110)

    ax.set_yticks([0, 25, 50, 75, 100])

    ax.set_xlim(0.5, len(scores) + 0.5)

    from matplotlib.ticker import MaxNLocator

    ax.xaxis.set_major_locator(
        MaxNLocator(integer=True)
    )

    if len(scores) <= 15:

        ax.set_xticks(attempts)

        for attempt, score in zip(attempts, scores):

            ax.annotate(
                f"{score:.1f}%",
                (attempt, score),
                xytext=(0, 10),
                textcoords="offset points",
                ha="center",
                fontsize=9
            )

    ax.set_xlabel("Practice attempt")
    ax.set_ylabel("Accuracy (%)")
    ax.set_title("Learning accuracy trend")

    ax.grid(alpha=0.2)
    ax.legend(loc="lower right")

    fig.tight_layout()

    buffer = BytesIO()

    fig.savefig(
        buffer,
        format="png",
        dpi=180,
        bbox_inches="tight"
    )

    plt.close(fig)
    buffer.seek(0)

    pdf.ensure_space(85)
    pdf.image(buffer, w=pdf.epw)
    pdf.ln(5)



# ----------------------------------------------------------
# REPORT 3 - LEARNING PROGRESS
# ----------------------------------------------------------

def generate_progress_pdf(history):

    pdf = EzhuthuPDF(
        "Personalized Learning Progress Report"
    )

    pdf.add_page()

    pdf.paragraph(
        f"Generated: {report_date()}",
        size=9
    )

    if not history:
        pdf.paragraph("No practice attempts recorded.")
        return pdf.to_bytes()

    scores = [
        float(item.get("accuracy", 0))
        for item in history
    ]

    average = sum(scores) / len(scores)

    pdf.heading("01. Learning performance")

    pdf.metrics([
        ("Attempts", len(scores)),
        ("Average", f"{average:.1f}%"),
        ("Best score", f"{max(scores):.1f}%")
    ])

    pdf.paragraph(
        f"Latest score: {scores[-1]:.2f}%"
    )

    pdf.paragraph(
        f"First-to-latest change: "
        f"{scores[-1]-scores[0]:+.2f} percentage points"
    )

    add_progress_chart(pdf, scores)

    pdf.heading("02. Practice history")

    all_errors = []

    for i, item in enumerate(history, 1):

        errors = item.get("errors", [])
        all_errors.extend(errors)

        pdf.ensure_space(35)

        pdf.paragraph(
            f"Attempt {i} | "
            f"Accuracy: {scores[i-1]:.2f}% | "
            f"Errors: {len(errors)}"
        )

        reference = item.get(
            "reference",
            item.get("reference_text", "")
        )

        if reference:
            pdf.paragraph(
                f"Practice text: {reference}",
                size=12
            )

        pdf.paragraph(
            str(item.get("timestamp", "")),
            size=9
        )

    pdf.add_page()

    pdf.heading("03. Recurring mistakes")

    counts = Counter(
        error.get("category", "General")
        for error in all_errors
    )

    if counts:

        for category, count in counts.most_common():

            pdf.paragraph(
                f"{category}: {count} occurrence(s)"
            )

        pairs = Counter(
            (
                str(e.get("expected") or "(none)"),
                str(e.get("observed") or "(none)")
            )
            for e in all_errors
        )

        for (expected, observed), count in pairs.most_common(10):

            pdf.paragraph(
                f"Expected: {expected} | "
                f"Written: {observed} | "
                f"Occurrences: {count}"
            )

    else:
        pdf.paragraph("No writing differences recorded.")

    plan = generate_practice_plan({
        "accuracy": average,
        "errors": all_errors,
        "recommendations": []
    })

    pdf.heading("04. Improvement recommendations")

    for focus in plan["focus"]:
        pdf.paragraph(focus)

    if plan["letters"]:

        pdf.information_box(
            "Target letters",
            "  ".join(plan["letters"])
        )

        pdf.paragraph(
            f"Repeat each letter "
            f"{plan['letter_repetitions']} times."
        )

    pdf.information_box(
        "Recommended words",
        "  ".join(plan["words"])
    )

    pdf.paragraph(
        f"Repeat each word "
        f"{plan['word_repetitions']} times."
    )

    pdf.heading("Sentence practice")

    for sentence in plan["sentences"]:
        pdf.paragraph(sentence, size=13)

    pdf.paragraph(
        f"Repeat each sentence "
        f"{plan['sentence_repetitions']} times."
    )

    pdf.heading("Paragraph practice")

    for paragraph in plan["paragraphs"]:
        pdf.ensure_space(45)
        pdf.paragraph(paragraph, size=13)

    pdf.paragraph(
        f"Repeat each paragraph "
        f"{plan['paragraph_repetitions']} times."
    )

    pdf.ensure_space(35)

    pdf.heading("05. Seven-day improvement plan")

    for day in plan["weekly_plan"]:

        pdf.checklist(
            f"Day {day['day']} - "
            f"{day['activity']} "
            f"({day['minutes']} minutes)"
        )

    pdf.information_box(
        "Learning target",
        "Achieve 90% or higher in three "
        "consecutive practice assessments."
    )

    pdf.paragraph(
        "This report reflects session-based practice "
        "history. Scores across different exercises "
        "may not be directly comparable.",
        size=9
    )

    return pdf.to_bytes()


# ----------------------------------------------------------
# REPORT 4 - PARAGRAPH RECOGNITION
# ----------------------------------------------------------

def generate_paragraph_pdf(
    text,
    model_name="Paragraph Recognition"
):

    text = str(text).strip()

    lines = [
        line for line in text.splitlines()
        if line.strip()
    ]

    pdf = EzhuthuPDF(
        "Tamil Paragraph Recognition Report"
    )

    pdf.add_page()

    pdf.paragraph(
        f"Generated: {report_date()}",
        size=9
    )

    pdf.heading("01. Document summary")

    pdf.paragraph(f"Model: {model_name}")

    pdf.metrics([
        ("Text lines", len(lines)),
        ("Words", len(text.split())),
        ("Code points", len(text))
    ])

    pdf.heading("02. Digitized Tamil paragraph")

    for line in lines:
        pdf.paragraph(line, size=15)

    pdf.heading("03. Review instructions")

    for item in [
        "Verify the recognized Tamil text.",
        "Check vowel signs and similar letters.",
        "Review word spacing and punctuation.",
        "Correct transcription errors before reuse."
    ]:

        pdf.checklist(item)

    pdf.paragraph(
        "This document contains AI-recognized text "
        "and any user edits. Text line count reflects "
        "the exported text, not necessarily the "
        "original detected image segments.",
        size=9
    )

    return pdf.to_bytes()


# ----------------------------------------------------------
# REPORT 5 - MODEL ANALYTICS
# ----------------------------------------------------------

def generate_analytics_pdf(comparison):

    pdf = EzhuthuPDF(
        "AI Model Performance and Evaluation Report"
    )

    pdf.add_page()

    pdf.paragraph(
        f"Generated: {report_date()}",
        size=9
    )

    pdf.heading("01. Project overview")

    pdf.paragraph(
        "EzhuthuAI uses two deep learning approaches "
        "for Tamil handwriting recognition: "
        "CRNN-BiLSTM and fine-tuned TrOCR."
    )

    pdf.heading("02. Model evaluation results")

    for i, (_, row) in enumerate(
        comparison.iterrows(), 1
    ):

        pdf.ensure_space(35)

        pdf.information_box(
            f"Evaluation record {i}",
            str(row.iloc[0])
        )

        for column, value in row.items():

            from numbers import Real

            if isinstance(value, Real):

                if "(%)" in str(column):
                    value = f"{value:.2f}%"

                elif "(s)" in str(column):
                    value = f"{value:.2f} s"

                elif float(value).is_integer():
                    value = str(int(value))

                else:
                    value = f"{value:.2f}"

            pdf.paragraph(
                f"{column}: {value}",
                size=10
            )

    graph_dir = (
        APP_DIR / "assets" / "performance_graphs"
    )

    graphs = [
        (
            "Accuracy comparison",
            "accuracy_comparison.png"
        ),
        (
            "Character and word error rates",
            "error_rate_comparison.png"
        ),
        (
            "Recognition error analysis",
            "error_analysis.png"
        )
    ]

    for title, filename in graphs:

        path = graph_dir / filename

        if path.exists():

            pdf.add_page()
            pdf.heading(title)
            pdf.image(str(path), w=pdf.epw)
            pdf.ln(5)

    pdf.heading("Evaluation metric definitions")

    pdf.paragraph(
        "Exact-match accuracy: percentage of "
        "samples recognized completely correctly."
    )

    pdf.paragraph(
        "CER: Character Error Rate. Measures "
        "character-level transcription differences."
    )

    pdf.paragraph(
        "WER: Word Error Rate. Measures "
        "word-level transcription differences."
    )

    pdf.heading("Evaluation limitations")

    pdf.paragraph(
        "Results are specific to the evaluated "
        "benchmark. The 20-image handwriting "
        "benchmark is small and cannot establish "
        "general recognition accuracy."
    )

    pdf.paragraph(
        "Inference speed depends on hardware, "
        "model loading and input complexity."
    )

    return pdf.to_bytes()

