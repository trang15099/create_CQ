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
# =========================

st.divider()

st.subheader(
    "2. Thông tin CQ"
)

col1, col2 = st.columns(2)

with col1:

    city = st.selectbox(
        "Thành phố cấp CQ",
        [
            "TP.HCM",
            "Hà Nội"
        ]
    )

with col2:

    issue_date = st.date_input(
        "Ngày cấp CQ",
        value=date.today()
    )


eu_name = st.text_input(
    "Tên EU",
    placeholder=(
        "BAN QUẢN LÝ DỰ ÁN..."
    )
)

address = st.text_input(
    "Địa chỉ",
    placeholder=(
        "Nhập địa chỉ EU"
    )
)


# =========================
# TEMPLATE STATUS
# =========================

if form_type == "CQ ASUS":

    st.caption(
        "Form đang chọn: CQ ASUS"
    )

if (
    form_type == "CQ DGW"
    and city == "Hà Nội"
):

    st.caption(
        "Form đang chọn: CQ DGW - Hà Nội"
    )

if (
    form_type == "CQ DGW"
    and city == "TP.HCM"
):

    st.caption(
        "Form đang chọn: CQ DGW - TP.HCM"
    )


# =========================
# 3. THÔNG TIN SẢN PHẨM
# =========================

st.divider()

st.subheader(
    "3. Thông tin sản phẩm"
)

st.markdown(
    """
    <small>
    Thêm/xóa dòng trực tiếp trong bảng bên dưới.
    Nếu copy paste lưu ý xóa lỗi xuống dòng trong từng ô.<br>
    CQ không cần điền mã hàng, chỉ cần tên Hóa đơn.
    </small>
    """,
    unsafe_allow_html=True
)


# =========================
# DEFAULT TABLE
# =========================

default_products = pd.DataFrame(
    [
        {
            "Tên Sản Phẩm": "",
            "Số lượng": 1,
            "Xuất xứ": "Trung Quốc"
        }
    ]
)


# =========================
# DATA EDITOR
# =========================

product_table = st.data_editor(
    default_products,
    num_rows="dynamic",
    use_container_width=True,
    hide_index=True,

    column_config={

        "Tên Sản Phẩm":
            st.column_config.TextColumn(
                "Tên Sản Phẩm",
                width="large",
                help=(
                    "Điền tên sản phẩm - "
                    "Ví dụ: Máy tính để bàn "
                    "(ASUS)..."
                )
            ),

        "Số lượng":
            st.column_config.NumberColumn(
                "Số lượng",
                min_value=1,
                step=1,
                default=1,
                width="small"
            ),

        "Xuất xứ":
            st.column_config.SelectboxColumn(
                "Xuất xứ",
                options=[
                    "Trung Quốc",
                    "Đài Loan"
                ],
                default="Trung Quốc",
                width="medium"
            )
    },

    key="product_editor"
)


# =========================
# READ PRODUCT TABLE
# =========================

clean_rows = []

table_records = (
    product_table
    .to_dict("records")
)

for row in table_records:

    product_name = str(
        row.get(
            "Tên Sản Phẩm",
            ""
        )
    ).strip()

    if not product_name:
        continue

    quantity = row.get(
        "Số lượng",
        1
    )

    if pd.isna(quantity):
        quantity = 1

    quantity = int(
        quantity
    )

    origin = row.get(
        "Xuất xứ",
        "Trung Quốc"
    )

    if (
        pd.isna(origin)
        or not str(origin).strip()
    ):
        origin = "Trung Quốc"

    origin = str(
        origin
    ).strip()

    clean_rows.append(
        {
            "product_name":
                product_name,

            "quantity":
                quantity,

            "origin":
                origin
        }
    )


# =========================
# SERIAL NUMBER
# =========================

products = []

if clean_rows:

    st.markdown(
        "### Serial Number"
    )

    st.caption(
        "Paste Serial Number riêng cho từng sản phẩm. "
        "Mỗi dòng 1 Serial. "
        "Có thể copy trực tiếp từ Excel."
    )

    for i, row in enumerate(
        clean_rows
    ):

        st.markdown(
            f"**{i + 1}. "
            f"{row['product_name']}**"
        )

        serial_text = st.text_area(
            (
                f"Serial Number - "
                f"Sản phẩm {i + 1}"
            ),
            key=f"serial_{i}",
            height=120,
            placeholder=(
                "Ví dụ:\n"
                "W3PFAC009325112\n"
                "W4PFAC009720156\n"
                "W4PFAC009736158"
            ),
            label_visibility="collapsed"
        )

        serials = parse_serials(
            serial_text
        )

        if serials:

            st.caption(
                f"Đã nhận: "
                f"{len(serials)} "
                f"Serial Number"
            )

        products.append(
            {
                "product_name":
                    row[
                        "product_name"
                    ],

                "quantity":
                    row[
                        "quantity"
                    ],

                "origin":
                    row[
                        "origin"
                    ],

                "serials":
                    serials
            }
        )

        st.write("")

else:

    st.info(
        "Hãy nhập ít nhất 1 "
        "Tên Sản Phẩm trong bảng "
        "để nhập Serial Number."
    )


# =========================
# CHECK DUPLICATE SERIAL
# =========================

serial_locations = {}

for product in products:

    for serial in product[
        "serials"
    ]:

        serial_key = (
            serial
            .strip()
            .upper()
        )

        if (
            serial_key
            not in serial_locations
        ):
            serial_locations[
                serial_key
            ] = []

        serial_locations[
            serial_key
        ].append(
            product[
                "product_name"
            ]
        )


duplicate_serials = {
    serial:
        product_names

    for serial, product_names
    in serial_locations.items()

    if len(product_names) > 1
}


if duplicate_serials:

    st.error(
        f"⚠️ Phát hiện "
        f"{len(duplicate_serials)} "
        f"Serial Number bị trùng. "
        f"Vui lòng kiểm tra lại "
        f"trước khi tạo CQ."
    )

    for (
        serial,
        product_names
    ) in duplicate_serials.items():

        st.markdown(
            f"🔴 **{serial}** — "
            f"xuất hiện "
            f"{len(product_names)} lần"
        )


# =========================
# APPENDIX STATUS
# =========================

use_appendix_for_all = any(
    len(product["serials"]) >= 8
    for product in products
)

if use_appendix_for_all:

    st.info(
        "Có ít nhất 1 sản phẩm "
        "từ 8 Serial Number trở lên. "
        "Toàn bộ Serial Number của CQ "
        "sẽ được đưa xuống phụ lục."
    )


# =========================
# SUMMARY
# =========================

if products:

    total_models = len(
        products
    )

    total_serials = sum(
        len(
            product["serials"]
        )
        for product
        in products
    )

    st.caption(
        f"{total_models} sản phẩm | "
        f"{total_serials} Serial Number"
    )


# =========================
# GENERATE CQ
# =========================

st.divider()


if st.button(
    "GENERATE CQ",
    type="primary",
    use_container_width=True,
    disabled=bool(
        duplicate_serials
    )
):

    errors = []

    if not eu_name.strip():
        errors.append(
            "Chưa nhập Tên EU."
        )

    if not address.strip():
        errors.append(
            "Chưa nhập Địa chỉ."
        )

    if not products:
        errors.append(
            "Chưa nhập thông tin sản phẩm."
        )

    for index, product in enumerate(
        products
    ):

        if not product[
            "product_name"
        ].strip():

            errors.append(
                f"Sản phẩm {index + 1}: "
                f"chưa nhập Tên Sản Phẩm."
            )

        if not product[
            "origin"
        ].strip():

            errors.append(
                f"Sản phẩm {index + 1}: "
                f"chưa chọn Xuất xứ."
            )

    if errors:

        for error in errors:
            st.error(
                error
            )

        st.stop()


    # =========================
    # PROCESS SERIAL DATA
    # =========================

    document_products = []
    appendix_products = []

    use_appendix_for_all = any(
        len(
            product["serials"]
        ) >= 8
        for product
        in products
    )

    for product in products:

        serials = product[
            "serials"
        ]

        if use_appendix_for_all:

            serial_display = (
                "Phụ lục đính kèm"
            )

            appendix_products.append(
                {
                    "product_name":
                        product[
                            "product_name"
                        ],

                    "serial_rows":
                        serial_to_rows(
                            serials,
                            columns=4
                        )
                }
            )

        else:

            serial_display = (
                "\n".join(
                    serials
                )
            )

        document_products.append(
            {
                "product_name":
                    product[
                        "product_name"
                    ],

                "quantity":
                    product[
                        "quantity"
                    ],

                "origin":
                    product[
                        "origin"
                    ],

                "serial_display":
                    serial_display
            }
        )


    # =========================
    # CITY TEXT
    # =========================

    city_text = city

    if city == "TP.HCM":
        city_text = "Tp.HCM"


    # =========================
    # SELECT TEMPLATE
    # Explicit mapping
    # =========================

    template_file = None
    file_prefix = None


    if form_type == "CQ ASUS":

        template_file = (
            "CQ_SYSTEM_TEMPLATE_OPTIONAL_APPENDIX.docx"
        )

        file_prefix = (
            "CQ_ASUS"
        )


    if (
        form_type == "CQ DGW"
        and city == "Hà Nội"
    ):

        template_file = (
            "CQ_DGW_TEMPLATE_HN_FIXED.docx"
        )

        file_prefix = (
            "CQ_DGW_HN"
        )


    if (
        form_type == "CQ DGW"
        and city == "TP.HCM"
    ):

        template_file = (
            "CQ_DGW_TEMPLATE_HCM_FIXED.docx"
        )

        file_prefix = (
            "CQ_DGW_HCM"
        )


    # Không cho form mới chạy nhầm template
    if (
        template_file is None
        or file_prefix is None
    ):

        st.error(
            "Form này chưa được cấu hình template."
        )

        st.stop()


    # =========================
    # TEMPLATE DATA
    # =========================

    context = {
        "city":
            city_text,

        "day":
            f"{issue_date.day:02d}",

        "month":
            f"{issue_date.month:02d}",

        "year":
            issue_date.year,

        "eu_name":
            eu_name.upper(),

        "address":
            address,

        "products":
            document_products,

        "has_appendix":
            use_appendix_for_all,

        "appendix_products":
            appendix_products
    }


    # =========================
    # CREATE WORD
    # =========================

    try:

        if not os.path.exists(
            template_file
        ):

            st.error(
                f"Không tìm thấy template: "
                f"{template_file}"
            )

            st.stop()

        doc = DocxTemplate(
            template_file
        )

        doc.render(
            context
        )

        output = BytesIO()

        doc.save(
            output
        )

        output.seek(0)


        # =========================
        # FILE NAME
        # =========================

        safe_eu = re.sub(
            r'[\\/*?:"<>|]',
            "",
            eu_name
        )

        safe_eu = (
            safe_eu.strip()
        )

        filename = (
            f"{file_prefix}_"
            f"{safe_eu}_"
            f"{issue_date.strftime('%Y%m%d')}"
            f".docx"
        )

        st.session_state.generated_cq = {
            "word_bytes": output.getvalue(),
            "filename": filename,
        }

        st.success("CQ đã được tạo thành công.")


    except FileNotFoundError:

        st.error(
            f"Không tìm thấy file template: "
            f"{template_file}"
        )

    except Exception as e:

        st.error(
            f"Có lỗi khi tạo CQ: "
            f"{str(e)}"
        )


# =========================
# GENERATED CQ ACTIONS
# =========================

if st.session_state.generated_cq:

    generated = (
        st.session_state.generated_cq
    )

    st.divider()

    st.subheader(
        "CQ đã tạo"
    )


    # =========================
    # DOWNLOAD WORD
    # =========================

    st.download_button(
        label="DOWNLOAD WORD",
        data=generated[
            "word_bytes"
        ],
        file_name=generated[
            "filename"
        ],
        mime=(
            "application/"
            "vnd.openxmlformats-officedocument."
            "wordprocessingml.document"
        ),
        use_container_width=True
    )
