import streamlit as st
import json
import os
import uuid
import qrcode
from PIL import Image, ImageDraw, ImageFont
import io
from datetime import datetime
from pyzbar import pyzbar
import numpy as np

# ──────────────────────────────────────────────
#  CONFIGURATION
# ──────────────────────────────────────────────
ADMIN_PASSWORD     = "admin123"          # ← Change this before going live
DATA_DIR           = "data"
IMAGES_DIR         = os.path.join(DATA_DIR, "images")
REGISTRATIONS_FILE = os.path.join(DATA_DIR, "registrations.json")
COMPLAINTS_FILE    = os.path.join(DATA_DIR, "complaints.json")

os.makedirs(IMAGES_DIR, exist_ok=True)


# ──────────────────────────────────────────────
#  DARK THEME CSS
# ──────────────────────────────────────────────
def inject_css():
    st.markdown("""
    <style>
        /* ── Base / Background ── */
        html, body,
        [data-testid="stAppViewContainer"],
        [data-testid="stAppViewBlockContainer"],
        section.main > div {
            background-color: #0e1117 !important;
            color: #e8eaed !important;
        }
        [data-testid="stHeader"]  { background: #0e1117 !important; }
        [data-testid="stToolbar"] { background: #0e1117 !important; }
        [data-testid="stSidebar"] { background: #161b22 !important; }

        /* ── ALL text visible ── */
        p, span, div, li, label, h1, h2, h3, h4, h5, h6,
        .stMarkdown, .stText, [class*="css"] {
            color: #e8eaed !important;
        }

        /* ── Form field LABELS ── */
        [data-testid="stForm"] label,
        .stTextInput label,
        .stTextArea label,
        .stNumberInput label,
        .stSelectbox label,
        .stFileUploader label,
        label[data-testid],
        div[data-testid="stFormSubmitButton"] label {
            color: #93c5fd !important;
            font-size: 0.95rem !important;
            font-weight: 600 !important;
            letter-spacing: 0.2px;
        }

        /* ── Input fields ── */
        input[type="text"],
        input[type="number"],
        input[type="password"],
        textarea,
        select {
            background-color: #1e2433 !important;
            color: #f1f5f9 !important;
            border: 1px solid #334155 !important;
            border-radius: 8px !important;
        }
        input[type="text"]:focus,
        input[type="number"]:focus,
        textarea:focus {
            border-color: #3b82f6 !important;
            box-shadow: 0 0 0 2px rgba(59,130,246,0.25) !important;
        }
        input::placeholder, textarea::placeholder { color: #64748b !important; }

        /* ── Streamlit widget containers ── */
        [data-testid="stTextInput"] > div > div,
        [data-testid="stTextArea"]  > div > div,
        [data-testid="stNumberInput"] > div > div {
            background-color: #1e2433 !important;
            border: 1px solid #334155 !important;
            border-radius: 8px !important;
        }

        /* ── Selectbox ── */
        [data-testid="stSelectbox"] > div > div {
            background-color: #1e2433 !important;
            border: 1px solid #334155 !important;
            color: #f1f5f9 !important;
            border-radius: 8px !important;
        }
        [data-testid="stSelectbox"] svg { fill: #93c5fd !important; }

        /* ── Dropdown menu items ── */
        [data-baseweb="menu"] {
            background-color: #1e2433 !important;
            border: 1px solid #334155 !important;
        }
        [data-baseweb="menu"] li {
            background-color: #1e2433 !important;
            color: #f1f5f9 !important;
        }
        [data-baseweb="menu"] li:hover { background-color: #2d3748 !important; }

        /* ── File uploader ── */
        [data-testid="stFileUploaderDropzone"] {
            background-color: #1e2433 !important;
            border: 2px dashed #334155 !important;
            border-radius: 10px !important;
        }
        [data-testid="stFileUploaderDropzone"]:hover {
            border-color: #3b82f6 !important;
        }
        [data-testid="stFileUploaderDropzone"] p,
        [data-testid="stFileUploaderDropzone"] span {
            color: #94a3b8 !important;
        }

        /* ── Form container ── */
        [data-testid="stForm"] {
            background: #161b22 !important;
            border: 1px solid #21262d !important;
            border-radius: 14px !important;
            padding: 1.8rem !important;
        }

        /* ── Buttons ── */
        [data-testid="baseButton-primary"],
        .stButton > button[kind="primary"] {
            background: linear-gradient(135deg, #1d4ed8, #3b82f6) !important;
            color: #ffffff !important;
            border: none !important;
            border-radius: 8px !important;
            font-weight: 700 !important;
            font-size: 0.95rem !important;
            padding: 0.5rem 1.2rem !important;
            transition: all 0.2s ease !important;
        }
        [data-testid="baseButton-primary"]:hover {
            background: linear-gradient(135deg, #1e40af, #2563eb) !important;
            transform: translateY(-1px) !important;
            box-shadow: 0 4px 15px rgba(59,130,246,0.4) !important;
        }
        .stButton > button[kind="secondary"],
        [data-testid="baseButton-secondary"] {
            background: #1e2433 !important;
            color: #93c5fd !important;
            border: 1px solid #334155 !important;
            border-radius: 8px !important;
            font-weight: 600 !important;
        }
        .stButton > button[kind="secondary"]:hover {
            background: #2d3748 !important;
            border-color: #3b82f6 !important;
        }

        /* ── Tabs ── */
        [data-testid="stTabs"] [data-baseweb="tab-list"] {
            background: #161b22 !important;
            border-bottom: 1px solid #21262d !important;
            gap: 0.3rem;
        }
        [data-testid="stTabs"] [data-baseweb="tab"] {
            background: transparent !important;
            color: #94a3b8 !important;
            border-radius: 8px 8px 0 0 !important;
            font-weight: 600 !important;
        }
        [data-testid="stTabs"] [aria-selected="true"] {
            background: #1e2433 !important;
            color: #60a5fa !important;
            border-bottom: 2px solid #3b82f6 !important;
        }
        [data-testid="stTabsContent"] {
            background: #161b22 !important;
            border: 1px solid #21262d !important;
            border-radius: 0 8px 8px 8px !important;
            padding: 1.2rem !important;
        }

        /* ── Expander ── */
        [data-testid="stExpander"] {
            background: #161b22 !important;
            border: 1px solid #21262d !important;
            border-radius: 10px !important;
            margin-bottom: 0.6rem !important;
        }
        [data-testid="stExpander"] summary {
            color: #93c5fd !important;
            font-weight: 600 !important;
        }
        [data-testid="stExpander"] svg { fill: #93c5fd !important; }

        /* ── Alerts ── */
        [data-testid="stAlert"] {
            background: #1e2433 !important;
            border-radius: 8px !important;
        }
        div[data-baseweb="notification"] {
            background: #1e2433 !important;
            color: #e8eaed !important;
        }

        /* ── Horizontal rule ── */
        hr { border-color: #21262d !important; }

        /* ── Caption / small text ── */
        .stCaption, [data-testid="stCaptionContainer"] {
            color: #64748b !important;
        }

        /* ── Number input +/- buttons ── */
        [data-testid="stNumberInput"] button {
            background: #2d3748 !important;
            border: 1px solid #334155 !important;
            color: #93c5fd !important;
            border-radius: 6px !important;
        }

        /* ────────────────────────────────────── */
        /*  CUSTOM COMPONENTS                     */
        /* ────────────────────────────────────── */

        /* Hero banner */
        .hero-wrap {
            background: linear-gradient(135deg, #0f172a 0%, #1e3a5f 50%, #1d4ed8 100%);
            border: 1px solid #1e40af;
            border-radius: 18px;
            padding: 2.5rem 2rem 2rem;
            text-align: center;
            margin-bottom: 2rem;
            box-shadow: 0 8px 40px rgba(29,78,216,0.35);
        }
        .hero-title {
            font-size: 2.6rem;
            font-weight: 900;
            color: #ffffff !important;
            letter-spacing: -0.5px;
            margin: 0;
        }
        .hero-sub {
            font-size: 1.05rem;
            color: #93c5fd !important;
            margin-top: 0.5rem;
        }
        .hero-badge {
            display: inline-block;
            background: #fbbf24;
            color: #0f172a !important;
            font-weight: 700;
            font-size: 0.78rem;
            padding: 4px 14px;
            border-radius: 20px;
            margin-top: 0.8rem;
            letter-spacing: 1px;
        }

        /* Action cards */
        .action-card {
            background: #161b22;
            border: 1px solid #21262d;
            border-radius: 16px;
            padding: 2rem 1.5rem;
            text-align: center;
            transition: all 0.2s ease;
        }
        .action-card:hover {
            border-color: #3b82f6;
            transform: translateY(-3px);
            box-shadow: 0 6px 25px rgba(59,130,246,0.2);
        }
        .card-icon  { font-size: 2.8rem; }
        .card-title { font-weight: 700; font-size: 1.15rem; color: #60a5fa !important; margin: 0.5rem 0 0.3rem; }
        .card-desc  { font-size: 0.88rem; color: #94a3b8 !important; }

        /* Section header */
        .section-header {
            background: linear-gradient(90deg, #1e3a5f, #1d4ed8);
            border: 1px solid #1e40af;
            color: #ffffff !important;
            padding: 0.85rem 1.4rem;
            border-radius: 10px;
            font-size: 1.3rem;
            font-weight: 700;
            margin-bottom: 1.2rem;
        }

        /* Info card */
        .info-card {
            background: #161b22;
            border: 1px solid #21262d;
            border-left: 5px solid #3b82f6;
            border-radius: 10px;
            padding: 1.2rem 1.5rem;
            margin-bottom: 1rem;
        }
        .info-row   { margin: 0.35rem 0; font-size: 0.97rem; color: #e2e8f0 !important; }
        .info-label { font-weight: 600; color: #60a5fa !important; }

        /* Stat boxes */
        .stat-box {
            background: linear-gradient(135deg, #0f172a, #1e293b);
            border: 1px solid #334155;
            border-radius: 12px;
            padding: 1.2rem;
            text-align: center;
        }
        .stat-num   { font-size: 2.2rem; font-weight: 800; color: #60a5fa !important; }
        .stat-label { font-size: 0.85rem; color: #94a3b8 !important; font-weight: 600; }

        /* Success box */
        .custom-success {
            background: #0f2818;
            border: 1px solid #166534;
            border-left: 5px solid #22c55e;
            border-radius: 8px;
            padding: 0.9rem 1.2rem;
            color: #86efac !important;
            font-weight: 600;
        }

        /* Footer */
        .footer {
            text-align: center;
            color: #475569 !important;
            font-size: 0.8rem;
            margin-top: 3rem;
            padding-top: 1rem;
            border-top: 1px solid #21262d;
        }

        /* Scrollbar */
        ::-webkit-scrollbar { width: 6px; height: 6px; }
        ::-webkit-scrollbar-track { background: #0e1117; }
        ::-webkit-scrollbar-thumb { background: #334155; border-radius: 3px; }
        ::-webkit-scrollbar-thumb:hover { background: #475569; }
    </style>
    """, unsafe_allow_html=True)


# ──────────────────────────────────────────────
#  DATA HELPERS
# ──────────────────────────────────────────────
def load_json(filepath: str, default=None):
    if default is None:
        default = []
    if os.path.exists(filepath):
        with open(filepath, "r", encoding="utf-8") as f:
            return json.load(f)
    return default

def save_json(filepath: str, data):
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def load_registrations():  return load_json(REGISTRATIONS_FILE)
def save_registrations(d): save_json(REGISTRATIONS_FILE, d)
def load_complaints():     return load_json(COMPLAINTS_FILE)
def save_complaints(d):    save_json(COMPLAINTS_FILE, d)


# ──────────────────────────────────────────────
#  QR CODE HELPERS
# ──────────────────────────────────────────────
def _get_font(size: int):
    paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "C:/Windows/Fonts/arial.ttf",
    ]
    for p in paths:
        try:
            return ImageFont.truetype(p, size)
        except Exception:
            continue
    return ImageFont.load_default()

def generate_qr_image(data: str) -> Image.Image:
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=10,
        border=4,
    )
    qr.add_data(data)
    qr.make(fit=True)
    return qr.make_image(fill_color="#1d4ed8", back_color="white").convert("RGB")

def generate_wristband(qr_img: Image.Image, child_name: str, child_id: str) -> Image.Image:
    W, H = 750, 270
    img  = Image.new("RGB", (W, H), "#0f172a")
    draw = ImageDraw.Draw(img)

    draw.rectangle([3, 3, W-4, H-4], outline="#fbbf24", width=4)
    draw.rectangle([9, 9, W-10, H-10], outline="#f59e0b", width=1)

    qr_size   = 220
    qr_resized = qr_img.resize((qr_size, qr_size), Image.LANCZOS)
    img.paste(qr_resized, (25, 25))

    f_title = _get_font(22)
    f_name  = _get_font(20)
    f_body  = _get_font(16)
    f_small = _get_font(13)

    rx, ry = 270, 28

    draw.rectangle([rx-5, ry, W-18, ry+38], fill="#1e3a5f", outline="#3b82f6", width=1)
    draw.text((rx+5, ry+8), "ID  MISSING CHILD IDENTIFICATION", font=f_body, fill="#fbbf24")

    ry += 52
    draw.text((rx, ry),      "Child Name :",  font=f_body, fill="#93c5fd")
    draw.text((rx+150, ry),  child_name,      font=f_name, fill="#ffffff")
    ry += 36
    draw.text((rx, ry),      "Unique ID   :",  font=f_body, fill="#93c5fd")
    draw.text((rx+150, ry),  child_id[:16].upper(), font=f_body, fill="#bfdbfe")
    ry += 36
    draw.line([rx, ry, W-20, ry], fill="#1e40af", width=1)
    ry += 10
    draw.text((rx, ry),      "If you found this child, please:", font=f_body, fill="#e2e8f0")
    ry += 26
    draw.text((rx, ry),      "  • Call the nearest police station",    font=f_small, fill="#fcd34d")
    ry += 20
    draw.text((rx, ry),      "  • Scan the QR code to view details",   font=f_small, fill="#fcd34d")
    ry += 20
    draw.text((rx, ry),      "  • Contact the parents directly",       font=f_small, fill="#fcd34d")

    draw.rectangle([10, H-30, W-10, H-10], fill="#1e3a5f")
    draw.text((W//2-115, H-24), "Missing Child Registry  •  Scan QR for Info", font=f_small, fill="#93c5fd")
    return img

def pil_to_bytes(img: Image.Image, fmt: str = "PNG") -> bytes:
    buf = io.BytesIO()
    img.save(buf, format=fmt)
    return buf.getvalue()

def decode_qr(pil_image: Image.Image) -> str | None:
    try:
        img_array = np.array(pil_image.convert("RGB"))
        results   = pyzbar.decode(img_array)
        if results:
            return results[0].data.decode("utf-8")
    except Exception:
        pass
    return None


# ──────────────────────────────────────────────
#  NAVIGATION
# ──────────────────────────────────────────────
def go(page: str):
    st.session_state.page = page
    st.rerun()


# ──────────────────────────────────────────────
#  PAGE: HOME
# ──────────────────────────────────────────────
def page_home():
    st.markdown("""
    <div class="hero-wrap">
        <div class="hero-title">🔍 Missing Child Registry</div>
        <div class="hero-sub">A secure platform to register, track, and recover missing children safely.</div>
        <span class="hero-badge">🛡️ SAFE · SECURE · FAST</span>
    </div>
    """, unsafe_allow_html=True)

    c1, c2 = st.columns(2, gap="large")
    with c1:
        st.markdown("""
        <div class="action-card">
            <div class="card-icon">📝</div>
            <div class="card-title">Register a Child</div>
            <div class="card-desc">Create a child profile and generate a unique QR wristband / pendant for easy identification.</div>
        </div>
        """, unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("📝  Go to Registration →", use_container_width=True, type="primary", key="home_reg"):
            go("register")

    with c2:
        st.markdown("""
        <div class="action-card">
            <div class="card-icon">🔎</div>
            <div class="card-title">Report / Complaint</div>
            <div class="card-desc">Scan a child's QR code to view their details and file a complaint report with notes.</div>
        </div>
        """, unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("🔎  Go to Complaint →", use_container_width=True, key="home_comp"):
            go("complaint")

    st.markdown("""
    <div class="footer">
        Missing Child Registry &nbsp;|&nbsp; Built with ❤️ to help bring children home safely.
    </div>
    """, unsafe_allow_html=True)


# ──────────────────────────────────────────────
#  PAGE: REGISTER
# ──────────────────────────────────────────────
def page_register():
    st.markdown('<div class="section-header">📝 Child Registration</div>', unsafe_allow_html=True)
    st.caption("Fill in all details below. A unique QR wristband will be generated after submission.")

    with st.form("reg_form", clear_on_submit=False):
        col1, col2 = st.columns(2, gap="medium")

        with col1:
            child_name  = st.text_input("👶 Child's Full Name *",        placeholder="e.g. Arjun Kumar")
            parent_name = st.text_input("👨‍👩‍👧 Parent / Guardian Name *", placeholder="e.g. Ramesh Kumar")
            contact1    = st.text_input("📞 Contact Number 1 *",         placeholder="+91 9876543210")
            contact2    = st.text_input("📞 Contact Number 2 (Optional)", placeholder="+91 9876543211")

        with col2:
            address = st.text_area("🏠 Home Address *",
                                   placeholder="Door No, Street, City, State, PIN",
                                   height=130)
            age     = st.number_input("🎂 Child's Age *", min_value=0, max_value=17, value=5)
            gender  = st.selectbox("⚥ Gender *", ["Select", "Male", "Female", "Other"])

        child_image = st.file_uploader(
            "📷 Child's Photo *  (JPG, PNG, JPEG, BMP, WEBP, GIF)",
            type=["jpg", "jpeg", "png", "bmp", "gif", "webp"],
        )

        if child_image:
            prev_col, _ = st.columns([1, 3])
            with prev_col:
                st.image(child_image, caption="Preview", width=160)

        st.markdown("---")
        submitted = st.form_submit_button(
            "✅  Register & Generate QR Code",
            use_container_width=True,
            type="primary",
        )

    if submitted:
        errors = []
        if not child_name.strip():  errors.append("Child's full name is required.")
        if not parent_name.strip(): errors.append("Parent / Guardian name is required.")
        if not contact1.strip():    errors.append("Contact Number 1 is required.")
        if not address.strip():     errors.append("Home address is required.")
        if gender == "Select":      errors.append("Please select the child's gender.")
        if child_image is None:     errors.append("Child's photo is required.")

        if errors:
            for e in errors:
                st.error(f"⚠️ {e}")
        else:
            child_id  = str(uuid.uuid4())
            ext       = child_image.name.rsplit(".", 1)[-1].lower()
            img_path  = os.path.join(IMAGES_DIR, f"{child_id}.{ext}")
            with open(img_path, "wb") as f:
                f.write(child_image.getbuffer())

            record = {
                "id":            child_id,
                "child_name":    child_name.strip(),
                "parent_name":   parent_name.strip(),
                "contact1":      contact1.strip(),
                "contact2":      contact2.strip(),
                "address":       address.strip(),
                "age":           age,
                "gender":        gender,
                "image_path":    img_path,
                "registered_at": datetime.now().isoformat(),
            }
            records = load_registrations()
            records.append(record)
            save_registrations(records)
            st.session_state["reg_result"] = record

    if "reg_result" in st.session_state:
        r = st.session_state["reg_result"]
        st.markdown("---")
        st.markdown('<div class="custom-success">✅ Registration successful! Download the QR wristband below.</div>', unsafe_allow_html=True)
        st.markdown(f"**Unique ID:** `{r['id']}`")
        st.markdown("")

        qr_img    = generate_qr_image(r["id"])
        wristband = generate_wristband(qr_img, r["child_name"], r["id"])

        c1, c2 = st.columns(2, gap="large")
        with c1:
            st.image(qr_img, caption="📱 QR Code — scan to view details", width=220)
            st.download_button(
                "⬇️  Download QR Code",
                data=pil_to_bytes(qr_img),
                file_name=f"QR_{r['child_name'].replace(' ','_')}.png",
                mime="image/png",
                use_container_width=True,
                key="dl_qr",
            )
        with c2:
            st.image(wristband, caption="🏷️ Wristband / Pendant — print & wear")
            st.download_button(
                "⬇️  Download Wristband / Pendant",
                data=pil_to_bytes(wristband),
                file_name=f"Wristband_{r['child_name'].replace(' ','_')}.png",
                mime="image/png",
                use_container_width=True,
                key="dl_wb",
            )

        st.info("💡 **Tip:** Print the wristband, laminate it, and attach it to the child's wrist or neck chain for easy identification.")
        if st.button("➕  Register Another Child", use_container_width=True):
            del st.session_state["reg_result"]
            st.rerun()


# ──────────────────────────────────────────────
#  PAGE: COMPLAINT REGISTRATION
# ──────────────────────────────────────────────
def page_complaint():
    st.markdown('<div class="section-header">🔎 Complaint Registration</div>', unsafe_allow_html=True)
    st.caption("Scan the QR code on the child's wristband to retrieve their details and file a report.")

    child_id = None
    tab_scan, tab_manual = st.tabs(["📷 Upload QR Code Image", "🔑 Enter Unique ID Manually"])

    with tab_scan:
        st.markdown("Take a clear photo of the child's QR code and upload it below.")
        uploaded_qr = st.file_uploader(
            "Upload QR Code Image",
            type=["jpg", "jpeg", "png", "bmp", "webp"],
            key="qr_upload",
        )
        if uploaded_qr:
            qr_pil  = Image.open(uploaded_qr)
            decoded = decode_qr(qr_pil)
            if decoded:
                child_id = decoded
                st.success("✅ QR Code decoded successfully.")
            else:
                st.error("❌ Could not read QR code. Please upload a clearer image or use the manual ID tab.")

    with tab_manual:
        manual_id = st.text_input(
            "Enter the child's Unique ID",
            placeholder="e.g. a1b2c3d4-e5f6-7890-abcd-ef1234567890",
        )
        if manual_id.strip():
            child_id = manual_id.strip()

    if child_id:
        records = load_registrations()
        record  = next((r for r in records if r["id"] == child_id), None)

        if not record:
            st.error("❌ No child found with this ID. Please verify the QR code or ID.")
        else:
            st.markdown("---")
            st.markdown("### 👶 Child Details")

            info_col, photo_col = st.columns([3, 1])
            with info_col:
                st.markdown(f"""
                <div class="info-card">
                    <div class="info-row"><span class="info-label">👶 Child Name :</span> {record['child_name']}</div>
                    <div class="info-row"><span class="info-label">🎂 Age / Gender :</span> {record.get('age','N/A')} yrs / {record.get('gender','N/A')}</div>
                    <div class="info-row"><span class="info-label">👨‍👩‍👧 Parent / Guardian :</span> {record['parent_name']}</div>
                    <div class="info-row"><span class="info-label">📞 Contact 1 :</span> {record['contact1']}</div>
                    <div class="info-row"><span class="info-label">📞 Contact 2 :</span> {record.get('contact2') or 'N/A'}</div>
                    <div class="info-row"><span class="info-label">🏠 Address :</span> {record['address']}</div>
                    <div class="info-row"><span class="info-label">📅 Registered On :</span> {record['registered_at'][:10]}</div>
                </div>
                """, unsafe_allow_html=True)
            with photo_col:
                ip = record.get("image_path", "")
                if ip and os.path.exists(ip):
                    st.image(ip, caption="Child's Photo", width=160)
                else:
                    st.markdown("🖼️ *No photo*")

            st.markdown("---")
            st.markdown("### 📋 File a Complaint Report")

            with st.form("complaint_form"):
                reporter_name  = st.text_input("👤 Your Name (Reporter)",        placeholder="Your full name")
                reporter_phone = st.text_input("📞 Your Contact Number",          placeholder="+91 XXXXXXXXXX")
                location_found = st.text_input("📍 Location Where Child Was Seen / Found *",
                                               placeholder="e.g. Main Bazaar, Hyderabad")
                note = st.text_area("📝 Additional Notes / Message",
                                    placeholder="Describe what you saw, child's condition, any other relevant info...",
                                    height=120)
                file_complaint = st.form_submit_button(
                    "📤  Submit Complaint Report",
                    type="primary",
                    use_container_width=True,
                )

            if file_complaint:
                if not location_found.strip():
                    st.error("⚠️ Please enter the location where the child was seen.")
                else:
                    complaint = {
                        "complaint_id":   str(uuid.uuid4()),
                        "child_id":       child_id,
                        "child_name":     record["child_name"],
                        "reporter_name":  reporter_name.strip(),
                        "reporter_phone": reporter_phone.strip(),
                        "location_found": location_found.strip(),
                        "note":           note.strip(),
                        "filed_at":       datetime.now().isoformat(),
                    }
                    complaints = load_complaints()
                    complaints.append(complaint)
                    save_complaints(complaints)
                    st.success("✅ Complaint report submitted successfully!")
                    st.markdown(f"""
                    <div class="info-card">
                        <div class="info-row"><span class="info-label">📋 Complaint ID :</span> {complaint['complaint_id'][:12].upper()}</div>
                        <div class="info-row"><span class="info-label">🕐 Filed At :</span> {complaint['filed_at'].replace('T',' ')[:19]}</div>
                        <div class="info-row"><span class="info-label">📍 Location :</span> {complaint['location_found']}</div>
                    </div>
                    """, unsafe_allow_html=True)
                    st.info("📞 Please also contact the nearest police station and inform the family directly.")
                    st.balloons()


# ──────────────────────────────────────────────
#  PAGE: ADMIN PANEL
# ──────────────────────────────────────────────
def page_admin():
    st.markdown('<div class="section-header">🔐 Admin Panel</div>', unsafe_allow_html=True)

    if "admin_auth" not in st.session_state:
        st.session_state.admin_auth = False

    if not st.session_state.admin_auth:
        st.markdown("This area is restricted to administrators only.")
        with st.form("admin_login"):
            pwd       = st.text_input("🔑 Enter Admin Password", type="password", placeholder="••••••••")
            login_btn = st.form_submit_button("🔓  Login", type="primary", use_container_width=True)
        if login_btn:
            if pwd == ADMIN_PASSWORD:
                st.session_state.admin_auth = True
                st.rerun()
            else:
                st.error("❌ Incorrect password. Please try again.")
        return

    c1, c2 = st.columns([8, 1])
    with c2:
        if st.button("🔒 Logout"):
            st.session_state.admin_auth = False
            st.rerun()

    records    = load_registrations()
    complaints = load_complaints()

    s1, s2, s3 = st.columns(3)
    with s1:
        st.markdown(f'<div class="stat-box"><div class="stat-num">{len(records)}</div><div class="stat-label">Total Registrations</div></div>', unsafe_allow_html=True)
    with s2:
        st.markdown(f'<div class="stat-box"><div class="stat-num">{len(complaints)}</div><div class="stat-label">Total Complaints</div></div>', unsafe_allow_html=True)
    with s3:
        today   = datetime.now().date().isoformat()
        today_c = sum(1 for c in complaints if c["filed_at"][:10] == today)
        st.markdown(f'<div class="stat-box"><div class="stat-num">{today_c}</div><div class="stat-label">Complaints Today</div></div>', unsafe_allow_html=True)

    st.markdown("---")
    tab1, tab2 = st.tabs(["👶 Child Registrations", "📋 Complaint Reports"])

    with tab1:
        if not records:
            st.info("No registrations yet.")
        else:
            search = st.text_input("🔍 Search by child or parent name", placeholder="Type to filter...")
            filtered = [
                r for r in records
                if search.lower() in r["child_name"].lower()
                or search.lower() in r["parent_name"].lower()
            ] if search else records

            st.caption(f"Showing {len(filtered)} of {len(records)} records")
            for r in reversed(filtered):
                label = f"👶  {r['child_name']}   |   Age: {r.get('age','?')}   |   Parent: {r['parent_name']}   |   Registered: {r['registered_at'][:10]}"
                with st.expander(label):
                    col_img, col_info, col_qr = st.columns([1, 2, 1])
                    with col_img:
                        ip = r.get("image_path", "")
                        if ip and os.path.exists(ip):
                            st.image(ip, width=130, caption="Child Photo")
                        else:
                            st.markdown("🖼️ *No photo*")
                    with col_info:
                        st.markdown(f"**👶 Child Name:** {r['child_name']}")
                        st.markdown(f"**🎂 Age / Gender:** {r.get('age','N/A')} yrs / {r.get('gender','N/A')}")
                        st.markdown(f"**👨‍👩‍👧 Parent/Guardian:** {r['parent_name']}")
                        st.markdown(f"**📞 Contact 1:** {r['contact1']}")
                        st.markdown(f"**📞 Contact 2:** {r.get('contact2') or 'N/A'}")
                        st.markdown(f"**🏠 Address:** {r['address']}")
                        st.markdown(f"**📅 Registered:** {r['registered_at'].replace('T',' ')[:19]}")
                        st.markdown(f"**🆔 Unique ID:** `{r['id']}`")
                    with col_qr:
                        qr_img = generate_qr_image(r["id"])
                        st.image(qr_img, width=120, caption="QR Code")
                        st.download_button(
                            "⬇️ QR",
                            data=pil_to_bytes(qr_img),
                            file_name=f"QR_{r['child_name'].replace(' ','_')}.png",
                            mime="image/png",
                            key=f"adm_qr_{r['id']}",
                        )
                    linked = [c for c in complaints if c["child_id"] == r["id"]]
                    if linked:
                        st.markdown(f"**📋 Linked Complaints: {len(linked)}**")
                        for c in linked:
                            st.markdown(f"- `{c['filed_at'][:16]}` — {c.get('location_found','?')} — *{c.get('note','')[:60]}*")

    with tab2:
        if not complaints:
            st.info("No complaints filed yet.")
        else:
            search_c = st.text_input("🔍 Search by child name or location", placeholder="Type to filter...", key="comp_search")
            filtered_c = [
                c for c in complaints
                if search_c.lower() in c["child_name"].lower()
                or search_c.lower() in c.get("location_found","").lower()
            ] if search_c else complaints

            st.caption(f"Showing {len(filtered_c)} of {len(complaints)} complaints")
            for c in reversed(filtered_c):
                label = f"📋  {c['child_name']}   |   Filed: {c['filed_at'][:16].replace('T',' ')}   |   Location: {c.get('location_found','N/A')}"
                with st.expander(label):
                    st.markdown(f"**🆔 Complaint ID:** `{c['complaint_id']}`")
                    st.markdown(f"**👶 Child Name:** {c['child_name']}")
                    st.markdown(f"**🆔 Child ID:** `{c['child_id']}`")
                    st.markdown(f"**👤 Reporter Name:** {c.get('reporter_name') or 'N/A'}")
                    st.markdown(f"**📞 Reporter Phone:** {c.get('reporter_phone') or 'N/A'}")
                    st.markdown(f"**📍 Location Found:** {c.get('location_found') or 'N/A'}")
                    st.markdown(f"**📝 Notes:** {c.get('note') or 'N/A'}")
                    st.markdown(f"**🕐 Filed At:** {c['filed_at'].replace('T',' ')[:19]}")


# ──────────────────────────────────────────────
#  MAIN
# ──────────────────────────────────────────────
def main():
    st.set_page_config(
        page_title="Missing Child Registry",
        page_icon="🔍",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    inject_css()

    if "page" not in st.session_state:
        st.session_state.page = "home"

    nav_left, nav_mid, nav_right = st.columns([1, 6, 1])
    with nav_left:
        if st.session_state.page != "home":
            if st.button("← Home", key="nav_back"):
                st.session_state.pop("reg_result", None)
                go("home")
    with nav_right:
        if st.button("🔐 Admin", key="nav_admin"):
            go("admin")

    page = st.session_state.page
    if   page == "home":      page_home()
    elif page == "register":  page_register()
    elif page == "complaint": page_complaint()
    elif page == "admin":     page_admin()


if __name__ == "__main__":
    main()
