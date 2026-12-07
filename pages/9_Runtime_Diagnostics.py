
import os
import sys
import platform
import importlib.metadata as md
from pathlib import Path

import streamlit as st

st.set_page_config(
    page_title="Runtime Diagnostics",
    page_icon="🔧",
    layout="wide"
)

st.title("EzhuthuAI Runtime Diagnostics")

st.info(
    "Read-only diagnostics. "
    "No recognition models are loaded."
)

def read_value(path):
    try:
        return Path(path).read_text().strip()
    except Exception:
        return "Unavailable"

def format_memory(value):
    try:
        number = int(value)

        if number >= 2**60:
            return "Unlimited or unspecified"

        return f"{number / 1024**3:.2f} GiB"

    except Exception:
        return value

st.subheader("Memory limits")

paths = {
    "Memory limit (cgroup v2)":
        "/sys/fs/cgroup/memory.max",

    "Current memory (cgroup v2)":
        "/sys/fs/cgroup/memory.current",

    "Peak memory (cgroup v2)":
        "/sys/fs/cgroup/memory.peak",

    "Memory limit (cgroup v1)":
        "/sys/fs/cgroup/memory/memory.limit_in_bytes",

    "Current memory (cgroup v1)":
        "/sys/fs/cgroup/memory/memory.usage_in_bytes"
}

for label, path in paths.items():
    st.write(label, format_memory(read_value(path)))

st.subheader("Memory events")

st.code(
    read_value("/sys/fs/cgroup/memory.events")
)

st.subheader("System memory")

meminfo = read_value("/proc/meminfo")

st.code(
    "\n".join(meminfo.splitlines()[:6])
)

st.subheader("Runtime environment")

st.write("Python:", sys.version.split()[0])
st.write("Platform:", platform.machine())
st.write("CPU count:", os.cpu_count())

st.subheader("Installed dependencies")

packages = [
    "streamlit",
    "torch",
    "tensorflow",
    "transformers",
    "accelerate",
    "numpy",
    "safetensors",
    "opencv-python-headless"
]

for package in packages:
    try:
        st.write(package, md.version(package))
    except md.PackageNotFoundError:
        st.write(package, "Not installed")

st.subheader("Model memory requirements")

st.write("Measured isolated TrOCR peak: 3.12 GiB")
st.write("Measured combined inference peak: 3.93 GiB")

st.caption(
    "Measurements obtained from Colab CPU tests. "
    "Actual cloud requirements may differ."
)

if st.button("Refresh diagnostics"):
    st.rerun()
