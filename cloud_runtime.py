
"""Runtime configuration for EzhuthuAI."""

import os
from pathlib import Path


def configure_runtime():

    cloud_environment = (
        Path("/mount/src").exists()
        or Path("/home/adminuser/venv").exists()
        or os.environ.get("EZHUTHUAI_CPU_ONLY") == "1"
    )

    if cloud_environment:

        os.environ["CUDA_VISIBLE_DEVICES"] = "-1"

        os.environ.setdefault("OMP_NUM_THREADS", "2")
        os.environ.setdefault("MKL_NUM_THREADS", "2")
        os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")

        os.environ.setdefault(
            "TF_NUM_INTRAOP_THREADS", "2"
        )

        os.environ.setdefault(
            "TF_NUM_INTEROP_THREADS", "2"
        )

        os.environ.setdefault(
            "TOKENIZERS_PARALLELISM", "false"
        )

        os.environ.setdefault(
            "TF_CPP_MIN_LOG_LEVEL", "2"
        )

    return cloud_environment


CPU_ONLY = configure_runtime()
