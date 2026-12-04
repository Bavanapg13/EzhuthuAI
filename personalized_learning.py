
import streamlit as st
import pandas as pd
import hashlib
import json

from pathlib import Path
from tempfile import TemporaryDirectory
from PIL import Image, ImageOps

from learning_engine import (
    analyze,
    next_exercise,
    progress_summary,
    EXERCISES
)

from paragraph_engine import segment_lines



from report_generator import (
    generate_recognition_pdf,
    generate_learning_pdf,
    generate_progress_pdf,
    generate_paragraph_pdf,
    generate_analytics_pdf
)

def render_personalized_learning(get_engine):

    st.title("Personalized Learning")

    st.caption(
        "தனிப்பயன் தமிழ் கற்றல் | "
        "Learn, practise and improve your Tamil writing."
    )

    if "learning_history" not in st.session_state:
        st.session_state.learning_history = []

    history = st.session_state.learning_history

    summary = progress_summary(history)

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Practice attempts", summary["attempts"])

    c2.metric(
        "Average accuracy",
        f'{summary["average_accuracy"]:.1f}%'
    )

    c3.metric(
        "Best accuracy",
        f'{summary["best_accuracy"]:.1f}%'
    )

    c4.metric("Suggested level", summary["level"])

    st.info(
        "OCR can make mistakes. Confirm or correct the "
        "recognized transcription before submitting "
        "a learning assessment."
    )

    practice_tab, progress_tab, paragraph_tab = st.tabs([
        "Adaptive Practice",
        "My Progress",
        "Paragraph Recognition"
    ])

    # --------------------------------------------------------
    # ADAPTIVE PRACTICE
    # --------------------------------------------------------

    with practice_tab:

        level, exercise = next_exercise(history)

        st.subheader("Recommended practice")

        st.caption(f"Suggested difficulty: {level}")

        selected_level = st.selectbox(
            "Choose difficulty",
            list(EXERCISES),
            index=list(EXERCISES).index(level),
            key="learning_level"
        )

        choices = EXERCISES[selected_level]

        default_index = (
            choices.index(exercise)
            if exercise in choices else 0
        )

        selected_exercise = st.selectbox(
            "Choose practice exercise",
            choices,
            index=default_index
        )

        reference = st.text_area(
            "Reference text",
            value=selected_exercise,
            key="reference_" + selected_exercise
        )

        st.subheader("Write this text on paper")

        st.markdown(f"**{selected_exercise}**")

        upload = st.file_uploader(
            "Upload your handwritten answer",
            type=["jpg", "jpeg", "png"],
            key="learning_upload"
        )

        signature = (
            hashlib.sha256(upload.getvalue()).hexdigest()
            if upload is not None else None
        )

        if st.session_state.get(
            "learning_signature"
        ) != signature:

            st.session_state.learning_signature = signature
            st.session_state.pop("learning_ocr", None)
            st.session_state.pop("learning_transcription", None)
            st.session_state.pop("learning_result", None)
            st.session_state.pop("learning_confirm", None)

        if upload is not None:

            st.image(
                upload,
                caption="Your handwritten answer",
                width=350
            )

            if st.button(
                "Recognize my handwriting",
                key="learning_recognize",
                type="primary"
            ):

                try:

                    if upload.size > 10 * 1024 * 1024:
                        raise ValueError("Image exceeds 10 MB.")

                    with TemporaryDirectory() as temp:

                        path = Path(temp) / "practice.png"

                        with Image.open(upload) as image:

                            if image.width * image.height > 25_000_000:
                                raise ValueError("Image is too large.")

                            image = ImageOps.exif_transpose(
                                image
                            ).convert("RGB")

                            low, high = image.convert("L").getextrema()

                            if high - low < 5:
                                raise ValueError("Blank image.")

                            image.save(path)

                        with st.spinner("Recognizing handwriting..."):

                            result = get_engine().recognize(
                                path, model="trocr"
                            )

                        text = result["recognized_text"]

                        st.session_state.learning_ocr = text
                        st.session_state.learning_transcription = text
                        st.session_state.pop("learning_result", None)
                        st.session_state.learning_confirm = False

                except Exception as error:

                    st.error(f"Recognition failed: {error}")

        if "learning_ocr" in st.session_state:

            st.subheader("Verify recognized text")

            st.caption(
                "Original OCR prediction: "
                + st.session_state.learning_ocr
            )

        transcription = st.text_area(
            "Confirmed transcription",
            key="learning_transcription",
            help=(
                "Enter exactly what you wrote, correcting "
                "only OCR mistakes. Do not correct your "
                "original writing mistakes here."
            )
        )

        confirmed = st.checkbox(
            "I confirm this transcription accurately "
            "represents my handwriting.",
            key="learning_confirm"
        )

        if st.button(
            "Generate personalized feedback",
            key="learning_assess",
            disabled=not confirmed
        ):

            try:

                if not transcription.strip():
                    raise ValueError(
                        "Enter a confirmed transcription."
                    )

                report = analyze(
                    reference, transcription
                )

                report["level"] = selected_level

                st.session_state.learning_history.append(
                    report
                )

                st.session_state.learning_result = report

            except Exception as error:
                st.error(str(error))

        report = st.session_state.get("learning_result")

        if report:

            st.divider()

            st.subheader("Your learning assessment")

            a, b, c = st.columns(3)

            a.metric(
                "Practice accuracy",
                f'{report["accuracy"]:.1f}%'
            )

            b.metric(
                "Writing differences",
                report["total_errors"]
            )

            c.metric(
                "Grapheme error rate",
                f'{report["grapheme_error_rate"]:.1f}%'
            )

            st.progress(
                min(1.0, report["accuracy"] / 100)
            )

            st.write("**Expected text**")
            st.write(report["reference"])

            st.write("**Confirmed written text**")
            st.write(report["transcription"])

            if report["errors"]:

                st.subheader("Areas for improvement")

                st.dataframe(
                    pd.DataFrame(report["errors"]),
                    hide_index=True,
                    width="stretch"
                )

            else:
                st.success("No writing differences detected.")

            st.subheader("Personalized feedback")

            for feedback in report["feedback"]:
                st.write("• " + feedback)

            st.subheader("Recommended practice words")

            st.write(
                "  ·  ".join(report["recommendations"])
            )

            st.download_button(
                "Download personalized learning report (PDF)",
                data=generate_learning_pdf(report),
                file_name="ezhuthuai_learning_report.pdf",
                mime="application/pdf"
            )

    # --------------------------------------------------------
    # PROGRESS TRACKING
    # --------------------------------------------------------

    with progress_tab:

        st.subheader("Your learning journey")

        history = st.session_state.learning_history

        st.caption(
            "Progress is stored in this browser session. "
            "Download your history before closing it."
        )

        if not history:

            st.info(
                "Complete a practice exercise to "
                "start tracking your progress."
            )

        else:

            summary = progress_summary(history)

            st.metric(
                "Accuracy improvement",
                f'{summary["improvement"]:+.1f} percentage points'
            )

            rows = []

            for index, item in enumerate(history, 1):

                rows.append({
                    "Attempt": index,
                    "Accuracy (%)": item["accuracy"],
                    "Errors": item["total_errors"],
                    "Level": item.get("level", "Not recorded"),
                    "Reference": item["reference"],
                    "Date": item["timestamp"]
                })

            df = pd.DataFrame(rows)

            st.subheader("Accuracy over time")

            import altair as alt

            chart_data = df.copy()

            chart_data["Attempt"] = (
                chart_data["Attempt"].astype(int)
            )

            base = alt.Chart(chart_data).encode(
                x=alt.X(
                    "Attempt:O",
                    title="Practice attempt",
                    sort="ascending"
                ),
                y=alt.Y(
                    "Accuracy (%):Q",
                    title="Accuracy (%)",
                    scale=alt.Scale(domain=[0, 100])
                ),
                tooltip=[
                    alt.Tooltip("Attempt:O"),
                    alt.Tooltip(
                        "Accuracy (%):Q",
                        format=".2f"
                    )
                ]
            )

            trend = base.mark_line(
                color="#0D9488",
                strokeWidth=3
            )

            points = base.mark_circle(
                color="#0D9488",
                size=120,
                opacity=1
            )

            labels = base.mark_text(
                dy=-14,
                fontSize=12,
                color="#0D9488"
            ).encode(
                text=alt.Text(
                    "Accuracy (%):Q",
                    format=".1f"
                )
            )

            target = alt.Chart(
                pd.DataFrame({"Target": [90]})
            ).mark_rule(
                color="#64748B",
                strokeDash=[6, 4]
            ).encode(
                y="Target:Q"
            )

            chart = (
                target + trend + points + labels
            ).properties(height=320)

            st.altair_chart(
                chart,
                width="stretch"
            )

            st.caption(
                "Dashed line: 90% practice target."
            )

            if len(chart_data) == 1:
                st.info(
                    "Your first assessment is recorded. "
                    "Complete more exercises to track "
                    "your learning progress."
                )

            st.subheader("Error trend")

            st.bar_chart(
                df.set_index("Attempt")[["Errors"]]
            )

            st.subheader("Practice history")

            st.dataframe(
                df,
                hide_index=True,
                width="stretch"
            )

            st.download_button(
                "Download progress report (PDF)",
                data=generate_progress_pdf(
                    st.session_state.learning_history
                ),
                file_name="ezhuthuai_progress_report.pdf",
                mime="application/pdf"
            )

            if st.button("Clear session progress"):

                st.session_state.learning_history = []
                st.session_state.pop("learning_result", None)

                st.rerun()

    # --------------------------------------------------------
    # PARAGRAPH RECOGNITION
    # --------------------------------------------------------

    with paragraph_tab:

        st.subheader("Multi-line Tamil recognition")

        st.caption(
            "Upload a clear, single-column handwritten "
            "paragraph with horizontal text lines."
        )

        paragraph = st.file_uploader(
            "Upload handwritten paragraph",
            type=["jpg", "jpeg", "png"],
            key="paragraph_upload"
        )

        ink_selection = st.selectbox(
            "Handwriting ink colour",
            [
                "Automatic Detection",
                "Blue / Violet Ink",
                "Black / Grayscale Ink"
            ],
            key="paragraph_ink_selection"
        )

        ink_mode = {
            "Automatic Detection": "auto",
            "Blue / Violet Ink": "blue",
            "Black / Grayscale Ink": "grayscale"
        }[ink_selection]

        paragraph_model = st.radio(
            "Recognition model",
            ["Fine-Tuned TrOCR", "CRNN-BiLSTM"],
            key="paragraph_model"
        )

        model = (
            "trocr"
            if paragraph_model == "Fine-Tuned TrOCR"
            else "crnn"
        )

        import hashlib

        paragraph_signature = (
            hashlib.sha256(
                paragraph.getvalue()
            ).hexdigest()
            if paragraph is not None
            else None,
            paragraph_model,
            ink_mode
        )

        if (
            st.session_state.get(
                "paragraph_input_signature"
            ) != paragraph_signature
        ):

            st.session_state.pop(
                "paragraph_text", None
            )

            st.session_state.pop(
                "paragraph_result_model", None
            )

            st.session_state[
                "paragraph_input_signature"
            ] = paragraph_signature

        if paragraph is not None:

            st.image(
                paragraph,
                caption="Original paragraph",
                width=500
            )

            if st.button(
                "Segment and recognize paragraph",
                key="paragraph_recognize"
            ):

                try:

                    if paragraph.size > 10 * 1024 * 1024:
                        raise ValueError("Image exceeds 10 MB.")

                    with Image.open(paragraph) as image:

                        if image.width * image.height > 25_000_000:
                            raise ValueError("Image is too large.")

                        image = ImageOps.exif_transpose(
                            image
                        ).convert("RGB")

                    lines, details = segment_lines(
                        image,
                        return_details=True,
                        ink_mode=ink_mode
                    )

                    st.caption(
                        f"Detected ink: {details.get('ink_type', 'Unknown')} | "
                        f"Deskew angle: {details.get('deskew_angle', 0)}°"
                    )

                    if not lines:
                        raise ValueError(
                            "No handwriting lines detected."
                        )

                    if len(lines) > 30:
                        raise ValueError(
                            "Use a paragraph with up to 30 lines."
                        )

                    st.success(
                        f"Detected {len(lines)} candidate lines."
                    )

                    predictions = []

                    with TemporaryDirectory() as temp:

                        for index, line in enumerate(lines, 1):

                            path = (
                                Path(temp) / f"line_{index}.png"
                            )

                            line.save(path)

                            with st.spinner(
                                f"Recognizing line {index}/{len(lines)}"
                            ):

                                result = get_engine().recognize(
                                    path, model=model
                                )

                            text = result["recognized_text"]

                            predictions.append(text)

                            with st.expander(
                                f"Line {index}: {text}"
                            ):
                                st.image(line, width="stretch")

                    st.session_state.paragraph_text = (
                        "\n".join(predictions)
                    )

                    st.session_state.paragraph_result_model = paragraph_model

                except Exception as error:
                    st.error(str(error))

        if "paragraph_text" in st.session_state:

            text = st.text_area(
                "Recognized paragraph",
                key="paragraph_text",
                height=200
            )

            st.download_button(
                "Download paragraph report (PDF)",
                data=generate_paragraph_pdf(
                    text,
                    model_name=st.session_state.get(
                        "paragraph_result_model",
                        "Paragraph Recognition"
                    )
                ),
                file_name="ezhuthuai_paragraph.pdf",
                mime="application/pdf"
            )
