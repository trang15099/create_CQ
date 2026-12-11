import streamlit as st
from docxtpl import DocxTemplate
from datetime import date, datetime
from io import BytesIO
import pandas as pd
import re
import os


# =========================
# PAGE CONFIG
# =========================

st.set_page_config(
    page_title="Document Generator",
    page_icon="📄",
    layout="wide"
)

st.title("Tạo CQ - Xác nhận hàng hóa")


# =========================
# SESSION STATE
# =========================

if "generated_cq" not in st.session_state:
    st.session_state.generated_cq = None


# =========================
# GENERAL FUNCTIONS
# =========================

def parse_serials(raw_text):

    if not raw_text:
        return []

    serials = re.split(
        r"[\n,\t; ]+",
        raw_text.strip()
    )

    return [
        x.strip()
        for x in serials
        if x.strip()
    ]


def serial_to_rows(
    serials,
    columns=4
):

    rows = []

    for i in range(
        0,
        len(serials),
        columns
    ):

        row = serials[
            i:i + columns
        ]

        while len(row) < columns:
            row.append("")

        rows.append(row)

    return rows


# =========================
# 1. CHỌN FORM
# =========================

st.subheader(
    "1. Chọn form"
)

form_type = st.radio(
    "Chọn Form",
    [
        "CQ ASUS",
        "CQ DGW"
    ],
    horizontal=True
)


# =========================
# 2. THÔNG TIN CQ
