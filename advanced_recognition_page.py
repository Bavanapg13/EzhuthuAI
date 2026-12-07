
from cloud_runtime import configure_runtime
configure_runtime()


from pathlib import Path
from PIL import Image, ImageOps
from io import BytesIO

import streamlit as st
import tempfile
import hashlib
import json
import numpy as np

from advanced_paragraph_engine import (
    recognize_advanced
)

from inference_engine import EzhuthuAIEngine
from learning_engine import analyze

from report_generator import (
    generate_learning_pdf,
    generate_paragraph_pdf
)

APP_DIR = Path(__file__).resolve().parent


def get_advanced_engine():
    from shared_model_cache import get_shared_engine
    return get_shared_engine()


def confirmation_signature(image_hash, text, reference):

    payload = json.dumps(
        [image_hash, text, reference],
        ensure_ascii=False
    )

    return hashlib.sha256(
        payload.encode("utf-8")
    ).hexdigest()


def render_advanced_page():

    st.title("Advanced Tamil Recognition")

    st.caption(
        "EzhuthuAI v1.3 | Adaptive Hybrid Recognition"
    )

    st.info(
        "Experimental beta: combines adaptive image "
        "segmentation, CRNN-BiLSTM, TrOCR and "
        "word-level recognition."
    )

    st.warning(
        "AI predictions may contain errors. "
        "Review the original handwriting before "
        "confirming or assessing student writing."
    )

    upload = st.file_uploader(

        "Upload handwritten Tamil paragraph or poem",

        type=["jpg", "jpeg", "png"],

        key="advanced_upload"
    )

    image_hash = (
        hashlib.sha256(
            upload.getvalue()
        ).hexdigest()
        if upload is not None else None
    )

    if (
        st.session_state.get("advanced_image_hash")
        != image_hash
    ):

        for key in [

            "advanced_result",
            "advanced_text",
            "advanced_confirmation",
            "advanced_assessment",
            "advanced_assessment_signature"
        ]:

            st.session_state.pop(key, None)

        st.session_state[
            "advanced_image_hash"
        ] = image_hash

    if upload is None:

        st.caption(
            "Upload a clear notebook photograph "
            "with visible handwritten lines."
        )

        return

    try:

        raw = upload.getvalue()

        if len(raw) > 10 * 1024 * 1024:

            raise ValueError(
                "Maximum file size is 10 MB."
            )

        with Image.open(BytesIO(raw)) as check:

            if check.format not in ["JPEG", "PNG"]:

                raise ValueError(
                    "Only JPEG and PNG are supported."
                )

            if check.width * check.height > 25000000:

                raise ValueError(
                    "Image resolution exceeds limit."
                )

            check.verify()

        with Image.open(BytesIO(raw)) as opened:

            image = ImageOps.exif_transpose(
                opened
            ).convert("RGB")

        gray = np.asarray(
            image.convert("L")
        )

        if float(gray.std()) < 5:

            raise ValueError(
                "Blank or low-contrast image detected."
            )

    except Exception as error:

        st.error(str(error))
        return

    st.image(
        image,
        caption="Original handwritten image",
        width=450
    )

    if st.button(

        "Recognize Tamil Paragraph",

        type="primary",

        key="advanced_recognize"
    ):

        for key in [

            "advanced_result",
            "advanced_text",
            "advanced_confirmation",
            "advanced_assessment",
            "advanced_assessment_signature"
        ]:

            st.session_state.pop(key, None)

        try:

            with st.spinner(
                "Analyzing handwritten Tamil text..."
            ):

                with tempfile.TemporaryDirectory() as folder:

                    path = Path(folder) / "input.png"

                    image.save(path)

                    result = recognize_advanced(

                        path,

                        get_advanced_engine()
                    )

            st.session_state[
                "advanced_result"
            ] = result

            st.session_state[
                "advanced_text"
            ] = result["text"]

        except Exception as error:

            st.error(
                f"Recognition failed: {error}"
            )

    result = st.session_state.get(
        "advanced_result"
    )

    if result is None:
        return

    a, b, c = st.columns(3)

    a.metric(
        "Candidate lines",
        result["detected_lines"]
    )

    b.metric(
        "Review flags",
        result["review_lines"]
    )

    c.metric(
        "Processing time",
        f"{result['processing_time']:.1f}s"
    )

    st.caption(
        f"Ink mode: {result['ink_mode']} | "
        f"Deskew: {result['deskew_angle']:.1f} degrees"
    )

    st.subheader("Line-by-line verification")

    for row in result["lines"]:

        label = (
            "Review recommended"
            if row["needs_review"]
            else "Models agree - still verify"
        )

        with st.expander(

            f"Line {row['line_number']} - {label}"
        ):

            st.image(row["image"])

            st.markdown("**CRNN-BiLSTM**")
            st.write(row["crnn"])

            st.markdown("**TrOCR Transformer**")
            st.write(row["trocr"])

            st.markdown("**Word-level TrOCR**")
            st.write(row["words"])

            st.markdown("**Hybrid selection**")
            st.write(row["hybrid"])

            st.caption(
                "Model agreement: "
                f"{row['agreement_score'] * 100:.1f}%"
                " — not a calibrated confidence score."
            )

    st.subheader("Review recognized Tamil text")

    transcription = st.text_area(

        "Edit the transcription to match "
        "what is actually handwritten.",

        key="advanced_text",

        height=220
    )

    st.caption(
        "Preserve the student's actual spelling. "
        "Correct OCR mistakes only; do not correct "
        "student mistakes before assessment."
    )

    st.download_button(

        "Download draft text",

        data=transcription.encode("utf-8"),

        file_name="EzhuthuAI_draft.txt",

        mime="text/plain",

        key="advanced_txt_download"
    )

    st.divider()

    st.subheader("Personalized writing assessment")

    reference = st.text_area(

        "Enter the intended poem or reference text",

        key="advanced_reference",

        height=180
    )

    signature = confirmation_signature(

        image_hash,

        transcription,

        reference
    )

    if (
        st.session_state.get(
            "advanced_confirmation"
        ) != signature
    ):

        st.session_state.pop(
            "advanced_assessment", None
        )

        st.session_state.pop(
            "advanced_assessment_signature", None
        )

    confirmed = st.checkbox(

        "I have checked the original handwriting "
        "and verified that this transcription "
        "accurately represents what was written.",

        key=f"advanced_confirm_{signature}"
    )

    if confirmed:

        st.session_state[
            "advanced_confirmation"
        ] = signature

    else:

        st.session_state.pop(
            "advanced_confirmation", None
        )

        st.session_state.pop(
            "advanced_assessment", None
        )

        st.session_state.pop(
            "advanced_assessment_signature", None
        )

    if confirmed and transcription.strip():

        try:

            paragraph_pdf = generate_paragraph_pdf(

                transcription,

                model_name="Advanced Hybrid Recognition"
            )

            st.download_button(

                "Download verified paragraph PDF",

                data=paragraph_pdf,

                file_name="EzhuthuAI_verified_paragraph.pdf",

                mime="application/pdf",

                key="advanced_paragraph_pdf"
            )

        except Exception as error:

            st.warning(
                f"PDF generation unavailable: {error}"
            )

    can_assess = (

        confirmed

        and bool(reference.strip())

        and bool(transcription.strip())

        and st.session_state.get(
            "advanced_confirmation"
        ) == signature
    )

    if st.button(

        "Generate Personalized Assessment",

        disabled=not can_assess,

        key="advanced_assess",

        type="primary"
    ):

        if not can_assess:

            st.error(
                "Transcription confirmation required."
            )

            return

        try:

            assessment = analyze(

                reference,

                transcription
            )

            st.session_state[
                "advanced_assessment"
            ] = assessment

            st.session_state[
                "advanced_assessment_signature"
            ] = signature

        except Exception as error:

            st.error(str(error))

    assessment = st.session_state.get(
        "advanced_assessment"
    )

    if (

        can_assess

        and assessment is not None

        and st.session_state.get(
            "advanced_assessment_signature"
        ) == signature
    ):

        st.success(
            "Assessment based on verified transcription."
        )

        accuracy = float(
            assessment.get("accuracy", 0)
        )

        a, b = st.columns(2)

        a.metric(
            "Writing accuracy",
            f"{accuracy:.2f}%"
        )

        b.metric(
            "Total errors",
            assessment.get("total_errors", 0)
        )

        st.subheader("Identified writing errors")

        errors = assessment.get("errors", [])

        if errors:

            st.dataframe(
                errors,
                use_container_width=True
            )

        else:

            st.success(
                "No transcription differences detected."
            )

        st.subheader("Personalized recommendations")

        recommendations = assessment.get(
            "recommendations", []
        )

        st.write(recommendations)

        try:

            learning_pdf = generate_learning_pdf(
                assessment
            )

            st.download_button(

                "Download personalized learning PDF",

                data=learning_pdf,

                file_name="EzhuthuAI_learning_report.pdf",

                mime="application/pdf",

                key="advanced_learning_pdf"
            )

        except Exception as error:

            st.warning(
                f"PDF generation unavailable: {error}"
            )

    st.caption(
        "This assessment measures verified text "
        "differences, not handwriting neatness or "
        "a student's overall Tamil proficiency."
    )
