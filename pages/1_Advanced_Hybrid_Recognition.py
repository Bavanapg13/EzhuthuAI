
import sys
from pathlib import Path
import streamlit as st

APP_DIR = Path(__file__).resolve().parent.parent

if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

st.set_page_config(
    page_title="EzhuthuAI - Advanced Recognition",
    page_icon="✍️",
    layout="wide"
)

from advanced_recognition_page import (
    render_advanced_page
)

render_advanced_page()
