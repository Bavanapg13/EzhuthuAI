
"""Shared model cache across all Streamlit pages."""

from cloud_runtime import configure_runtime

configure_runtime()

from pathlib import Path
import streamlit as st


@st.cache_resource(show_spinner=False)
def get_shared_engine():

    from inference_engine import EzhuthuAIEngine

    app_dir = Path(__file__).resolve().parent

    return EzhuthuAIEngine(app_dir=app_dir)
