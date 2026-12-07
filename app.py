
from cloud_runtime import configure_runtime
configure_runtime()


# Ensure local application modules are importable
import sys
from pathlib import Path

_APP_ROOT = Path(__file__).resolve().parent

if str(_APP_ROOT) not in sys.path:
    sys.path.insert(0, str(_APP_ROOT))

import streamlit as st
from pathlib import Path
from tempfile import TemporaryDirectory
from PIL import Image, ImageOps
import pandas as pd
import io
import time

from inference_engine import EzhuthuAIEngine

# ==========================================================
# PAGE CONFIGURATION
# ==========================================================


from report_generator import (
    generate_recognition_pdf,
    generate_learning_pdf,
    generate_progress_pdf,
    generate_paragraph_pdf,
    generate_analytics_pdf
)

st.set_page_config(
    page_title="EzhuthuAI | Tamil Handwriting Recognition",
    page_icon="✍️",
    layout="wide",
    initial_sidebar_state="expanded"
)

APP_DIR = Path(__file__).resolve().parent
RESULTS_DIR = APP_DIR / "results"
GRAPH_DIR = APP_DIR / "assets" / "performance_graphs"

# ==========================================================
# CUSTOM STYLING
# ==========================================================

st.html("""
<style>

.block-container {
    max-width: 1250px;
    padding-top: 2rem;
    padding-bottom: 2rem;
}

.hero {
    background: linear-gradient(120deg, #10283c, #0d9488);
    padding: 36px;
    border-radius: 20px;
    margin-bottom: 24px;
    color: white;
}

.hero h1 {
    color: white !important;
    font-size: 42px;
    margin-bottom: 8px;
}

.hero p {
    color: #d1fae5;
    font-size: 17px;
}

.eyebrow {
    color: #99f6e4;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 2px;
}

div[data-testid="stMetric"] {
    border: 1px solid #94a3b855;
    border-radius: 14px;
    padding: 18px;
}

.stButton > button {
    background: #0d9488;
    color: white;
    border: none;
    border-radius: 10px;
    font-weight: 600;
    min-height: 46px;
}

.stButton > button:hover {
    background: #0f766e;
    color: white;
}

.footer {
    text-align: center;
    opacity: 0.7;
    font-size: 13px;
    padding: 24px;
}

</style>
""")

# ==========================================================
# MODEL CACHING
# ==========================================================

def get_engine():
    from shared_model_cache import get_shared_engine
    return get_shared_engine()


# ==========================================================
# HELPER FUNCTIONS
# ==========================================================

def validate_upload(uploaded_file):

    data = uploaded_file.getvalue()

    if len(data) > 10 * 1024 * 1024:
        raise ValueError(
            "Please upload an image smaller than 10 MB."
        )

    with Image.open(io.BytesIO(data)) as image:

        if image.format not in ("JPEG", "PNG"):
            raise ValueError(
                "Only JPEG and PNG images are supported."
            )

        if image.width * image.height > 25_000_000:
            raise ValueError("Image dimensions are too large.")

        image.verify()

    with Image.open(io.BytesIO(data)) as image:

        image = ImageOps.exif_transpose(image)

        if image.mode in ("RGBA", "LA") or "transparency" in image.info:

            rgba = image.convert("RGBA")
            background = Image.new(
                "RGBA", rgba.size, "white"
            )
            image = Image.alpha_composite(
                background, rgba
            ).convert("RGB")

        else:
            image = image.convert("RGB")

        grayscale = image.convert("L")
        minimum, maximum = grayscale.getextrema()

        if maximum - minimum < 5:
            raise ValueError(
                "The image appears blank. Upload visible handwriting."
            )

        return image.copy()


def run_recognition(image, model):

    engine = get_engine()

    with TemporaryDirectory() as temp_dir:

        path = Path(temp_dir) / "handwriting.png"

        image.save(path, format="PNG")

        return engine.recognize(
            path,
            model=model
        )


def display_result(result, key):

    st.subheader(result["model"])

    if result["status"] != "success":
        st.warning("No text was recognized.")
        return

    text = st.text_area(
        "Recognized Tamil text",
        value=result["recognized_text"],
        height=160,
        key=f"text_{key}"
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Unicode characters",
        len(text)
    )

    col2.metric(
        "Words",
        len(text.split())
    )

    col3.metric(
        "Inference time",
        f'{result["inference_time_seconds"]:.2f}s'
    )

    st.download_button(
        "Download recognition report (PDF)",
        data=generate_recognition_pdf(
            text,
            model_name=result.get("model", "Tamil OCR"),
            inference_time=result.get("inference_time_seconds")
        ),
        file_name=f"ezhuthuai_{key}.pdf",
        mime="application/pdf",
        key=f"download_{key}",
        width="stretch"
    )

    with st.expander("View original model prediction"):

        st.code(
            result["original_prediction"],
            language=None
        )

        st.caption(
            "Repeated whitespace is normalized for display. "
            "The original model prediction is preserved."
        )


# ==========================================================
# SIDEBAR
# ==========================================================

with st.sidebar:

    st.title("✍️ EzhuthuAI")

    st.caption(
        "Tamil Handwriting Recognition System"
    )

    st.divider()

    page = st.radio(
        "Navigation",
        ['Handwriting Recognition', 'Personalized Learning', 'Model Analytics', 'About Project']
    )

    st.divider()

    st.subheader("Available Models")

    st.success("Fine-Tuned TrOCR")

    st.info("CRNN-BiLSTM")

    st.caption(
        "Two deep learning architectures. "
        "One unified recognition system."
    )

    st.divider()

    st.markdown("**Project Version:** 1.0")

    st.markdown("**Language:** Tamil")

    st.markdown("**Framework:** Streamlit")

    st.caption("AI & ML Internship Project")


# ==========================================================
# HERO SECTION
# ==========================================================

st.html("""
<div class="hero">

    <div class="eyebrow">
        INTELLIGENT HANDWRITING RECOGNITION
    </div>

    <h1>எழுத்துAI — EzhuthuAI</h1>

    <p>
        Preserving language. Digitizing handwriting.
    </p>

    <p>
        Convert handwritten Tamil into editable digital text
        using deep learning.
    </p>

</div>
""")


# ==========================================================
# SESSION STATE
# ==========================================================

if "recognition_result" not in st.session_state:
    st.session_state.recognition_result = None

if "result_version" not in st.session_state:
    st.session_state.result_version = 0

if "input_signature" not in st.session_state:
    st.session_state.input_signature = None


# ==========================================================
# PAGE 1 - HANDWRITING RECOGNITION
# ==========================================================

if page == "Personalized Learning":
    from personalized_learning import render_personalized_learning
    render_personalized_learning(get_engine)
elif page == "Handwriting Recognition":

    st.header("Handwriting Recognition")

    st.caption(
        "கையெழுத்தை டிஜிட்டல் உரையாக மாற்றுங்கள்"
    )

    metric1, metric2, metric3 = st.columns(3)

    metric1.metric("Recognition models", "2")

    metric2.metric("Benchmark images", "20")

    metric3.metric("Best strict accuracy", "65%")

    st.caption(
        "Accuracy is measured on our 20-image handwriting "
        "benchmark, not on every possible handwriting style."
    )

    st.divider()

    left, right = st.columns([1, 1])

    with left:

        st.subheader("1. Upload handwriting")

        uploaded_file = st.file_uploader(
            "Choose a Tamil handwriting image",
            type=["jpg", "jpeg", "png"],
            accept_multiple_files=False
        )

        st.caption(
            "Supported formats: JPG, JPEG, PNG | Maximum: 10 MB"
        )

        image = None

        if uploaded_file is not None:

            try:

                image = validate_upload(uploaded_file)

                st.image(
                    image,
                    caption="Uploaded handwriting",
                    width="stretch"
                )

                st.caption(
                    f"Image size: {image.width} × {image.height}"
                )

            except Exception as error:

                st.error(str(error))

    with right:

        st.subheader("2. Select recognition model")

        model_option = st.radio(
            "Choose a model",
            [
                "Fine-Tuned TrOCR",
                "CRNN-BiLSTM",
                "Compare Both Models"
            ]
        )

        model_mapping = {
            "Fine-Tuned TrOCR": "trocr",
            "CRNN-BiLSTM": "crnn",
            "Compare Both Models": "both"
        }

        selected_model = model_mapping[model_option]

        if selected_model == "trocr":

            st.success(
                "Recommended: Transformer-based recognition "
                "with stronger handwriting benchmark performance."
            )

        elif selected_model == "crnn":

            st.info(
                "Lightweight CNN and Bidirectional LSTM model "
                "with CTC decoding."
            )

        else:

            st.info(
                "Run both models and compare their outputs "
                "side by side."
            )

        st.markdown("**Tips for better recognition**")

        st.html("""
        - Use clear, well-lit handwriting.
        - Upload a single word or single line.
        - Avoid excessive shadows and blur.
        - Keep the text horizontally aligned.
        """)

        import hashlib

        signature = (
            hashlib.sha256(
                uploaded_file.getvalue()
            ).hexdigest(),
            selected_model
        ) if uploaded_file is not None else None

        if signature != st.session_state.input_signature:

            st.session_state.recognition_result = None
            st.session_state.input_signature = signature

        recognize_button = st.button(
            "Recognize Handwriting",
            type="primary",
            width="stretch",
            disabled=image is None
        )

        if recognize_button and image is not None:

            st.session_state.recognition_result = None

            try:

                start = time.perf_counter()

                with st.spinner(
                    "Loading model and recognizing Tamil text..."
                ):

                    result = run_recognition(
                        image,
                        selected_model
                    )

                st.session_state.recognition_result = result

                st.session_state.result_version += 1

                st.success(
                    f"Recognition finished in "
                    f"{time.perf_counter() - start:.2f} seconds."
                )

            except Exception as error:

                st.error(
                    "Recognition failed. Check the model files, "
                    "available memory and internet connection."
                )

                with st.expander("Technical error details"):

                    st.code(str(error), language=None)

    result = st.session_state.recognition_result

    if result is not None:

        st.divider()

        st.header("3. Recognition Results")

        version = st.session_state.result_version

        if "crnn" in result and "trocr" in result:

            col1, col2 = st.columns(2)

            with col1:

                display_result(
                    result["crnn"],
                    f"crnn_{version}"
                )

            with col2:

                display_result(
                    result["trocr"],
                    f"trocr_{version}"
                )

        else:

            display_result(
                result,
                f"single_{version}"
            )

        st.caption(
            "AI-generated transcription may contain errors. "
            "Review the recognized text before using it."
        )


# ==========================================================
# PAGE 2 - MODEL ANALYTICS
# ==========================================================

elif page == "Model Analytics":

    st.header("Model Performance Dashboard")

    st.caption(
        "Evaluation results from the EzhuthuAI handwriting benchmark."
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "TrOCR accuracy",
        "65%",
        "+30 percentage points"
    )

    col2.metric(
        "Character error rate",
        "6.48%",
        "-17.41 percentage points",
        delta_color="inverse"
    )

    col3.metric(
        "Word error rate",
        "35.14%",
        "-29.73 percentage points",
        delta_color="inverse"
    )

    col4.metric(
        "Single-word accuracy",
        "100%",
        help="9 correct predictions out of 9 single-word images."
    )

    st.info(
        "All displayed metrics refer to the 20-image benchmark "
        "unless otherwise specified. Lower CER and WER are better."
    )

    tab1, tab2, tab3, tab4 = st.tabs([
        "Accuracy",
        "Error Rates",
        "Error Analysis",
        "Evaluation Data"
    ])

    with tab1:

        st.subheader("Recognition Accuracy Comparison")

        st.image(
            str(GRAPH_DIR / "accuracy_comparison.png"),
            width="stretch"
        )

    with tab2:

        st.subheader("Character and Word Error Rates")

        st.image(
            str(GRAPH_DIR / "error_rate_comparison.png"),
            width="stretch"
        )

    with tab3:

        st.subheader("Recognition Error Distribution")

        st.image(
            str(GRAPH_DIR / "error_analysis.png"),
            width="stretch"
        )

        st.markdown("""
        Fine-tuned TrOCR produced:

        - 13 exact matches.
        - 4 character recognition errors.
        - 2 word boundary errors.
        - 1 extra whitespace error.
        """)

    with tab4:

        st.subheader("Complete Model Comparison")

        comparison = pd.read_csv(
            RESULTS_DIR / "final_model_comparison.csv"
        )

        st.dataframe(
            comparison,
            width="stretch",
            hide_index=True
        )

        st.subheader("Whitespace Normalization Analysis")

        normalized = pd.read_csv(
            RESULTS_DIR / "normalized_metrics.csv"
        )

        st.dataframe(
            normalized,
            width="stretch",
            hide_index=True
        )

        st.download_button(
            "Download model evaluation report (PDF)",
            data=generate_analytics_pdf(comparison),
            file_name="ezhuthuai_model_evaluation.pdf",
            mime="application/pdf"
        )

        st.caption(
            "Space-independent accuracy is a diagnostic metric "
            "and should not be confused with strict accuracy."
        )


# ==========================================================
# PAGE 3 - ABOUT PROJECT
# ==========================================================

elif page == "About Project":

    st.header("About EzhuthuAI")

    st.markdown("""
    ### Project Overview

    EzhuthuAI is a deep learning-based Tamil handwriting
    recognition system that converts handwritten Tamil
    words and single-line text into digital Unicode text.

    ### Problem Statement

    Tamil handwritten documents can be difficult to digitize
    due to variations in writing styles, complex character
    structures and limited labeled handwriting datasets.

    ### Proposed Solution

    EzhuthuAI integrates two deep learning architectures
    through a unified inference engine.
    """)

    col1, col2 = st.columns(2)

    with col1:

        st.subheader("Model 1 — CRNN-BiLSTM")

        st.markdown("""
        - Convolutional feature extraction
        - Bidirectional LSTM sequence modeling
        - Connectionist Temporal Classification
        - Lightweight model package
        - TensorFlow and Keras
        """)

    with col2:

        st.subheader("Model 2 — Fine-Tuned TrOCR")

        st.markdown("""
        - Vision Transformer encoder
        - Autoregressive Transformer decoder
        - Extended Tamil tokenizer
        - Beam-search text generation
        - PyTorch and Hugging Face Transformers
        """)

    st.subheader("System Architecture")

    st.graphviz_chart("""
    digraph {
        rankdir=TB;
        node [shape=box, style="rounded,filled",
              fillcolor="#e0f2f1", color="#0d9488",
              fontcolor="#10283c"];

        A [label="Handwritten Tamil Image"];
        B [label="Image Validation"];
        C [label="Unified Inference Engine"];
        D [label="CRNN-BiLSTM"];
        E [label="Fine-Tuned TrOCR"];
        F [label="Unicode and Whitespace Normalization"];
        G [label="Digital Tamil Text"];

        A -> B;
        B -> C;
        C -> D;
        C -> E;
        D -> F;
        E -> F;
        F -> G;
    }
    """)

    st.subheader("Technology Stack")

    st.markdown("""
    Python · TensorFlow · Keras · PyTorch · Transformers ·
    OpenCV · NumPy · Pandas · Streamlit · Google Colab
    """)

    st.subheader("Current Limitations")

    st.markdown("""
    - Designed primarily for words and single-line handwriting.
    - Complex handwriting and poor image quality may reduce accuracy.
    - Multi-word spacing remains a recognition challenge.
    - The 20-image benchmark is limited in size.
    - TrOCR requires substantial memory and an initial base-model
      download when the model is not cached.
    - Full-page document recognition is not yet supported.
    """)

    st.subheader("Future Enhancements")

    st.markdown("""
    - Larger and more diverse handwriting datasets.
    - Improved Tamil word segmentation.
    - Multi-line document recognition.
    - Mobile-friendly deployment.
    - Further model compression and optimization.
    """)

    st.divider()

    st.markdown("""
    **Developed by:** Bavana P G

    **Department:** Information Technology

    **Institution:** Sri Sairam Engineering College

    **Project:** AI & ML Internship — EzhuthuAI
    """)

# ==========================================================
# FOOTER
# ==========================================================

st.caption("EzhuthuAI v1.2.1 · Tamil Handwriting Recognition · AI & ML Internship Project")
