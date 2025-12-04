import streamlit as st
from PIL import Image
import numpy as np
import cv2
from streamlit_image_comparison import image_comparison

# utils
from utils.io import load_image, pil_to_cv, cv_to_pil
from utils.transforms import (
    make_translation, make_scaling, make_rotation,
    make_shear, make_reflection, apply_transform_pil
)
from utils.convolution import apply_kernel_cv, kernel_blur, kernel_sharpen

# ================================================================
#            LANGUAGE SYSTEM (INDONESIA / ENGLISH)
# ================================================================
st.sidebar.header("Settings")
language = st.sidebar.radio("Language / Bahasa", ["English", "Indonesia"])

# === TEXT DICTIONARY ===
T = {
    "en": {
        "title": "Image Processing Tools",
        "upload": "Upload image",
        "choose_tool": "Choose Tool",
        "geo": "Geometric Transform",
        "filter": "Filters",
        "bgremove": "Background Removal",
        "choose_transform": "Choose transform",
        "interp": "Interpolation",
        "size_w": "Output width",
        "size_h": "Output height",
        "translation": "Translation",
        "scaling": "Scaling",
        "rotation": "Rotation",
        "shear": "Shear",
        "reflection": "Reflection",
        "compare": "Before–After Comparison",
        "download": "Download Result",
        "blur": "Blur",
        "sharpen": "Sharpen",
        "kernel": "Kernel used",
        "hsv": "HSV Threshold",
        "download_png": "Download PNG",
        "download_jpg": "Download JPG",
        "reset": "Reset All",
        "original": "Original",
    },
    "id": {
        "title": "Alat Pemrosesan Gambar",
        "upload": "Unggah gambar",
        "choose_tool": "Pilih Fitur",
        "geo": "Transformasi Geometris",
        "filter": "Filter",
        "bgremove": "Penghapusan Background",
        "choose_transform": "Pilih transformasi",
        "interp": "Interpolasi",
        "size_w": "Lebar output",
        "size_h": "Tinggi output",
        "translation": "Translasi",
        "scaling": "Scaling",
        "rotation": "Rotasi",
        "shear": "Shear",
        "reflection": "Refleksi",
        "compare": "Perbandingan Sebelum–Sesudah",
        "download": "Unduh Hasil",
        "blur": "Blur",
        "sharpen": "Sharpen",
        "kernel": "Kernel yang digunakan",
        "hsv": "Batas HSV",
        "download_png": "Unduh PNG",
        "download_jpg": "Unduh JPG",
        "reset": "Reset Semua",
        "original": "Asli",
    }
}

L = T["en"] if language == "English" else T["id"]

# ================================================================
#                      UI THEME
# ================================================================
st.markdown("""
<style>
.card {
    background: #f4f6f9;
    padding: 20px;
    border-radius: 16px;
    box-shadow: 0 4px 16px rgba(0,0,0,0.08);
    margin-bottom: 20px;
}
.section-title {
    font-size: 26px;
    font-weight: 700;
    margin-bottom: 12px;
    color: #1d3557;
}
</style>
""", unsafe_allow_html=True)

# ================================================================
#                 SIDEBAR — Upload
# ================================================================
uploaded = st.sidebar.file_uploader(L["upload"], ["jpg","jpeg","png"])

if st.sidebar.button("🔄 " + L["reset"]):
    st.rerun()

if uploaded is None:
    st.info("Please upload an image first." if language=="English" else "Silakan unggah gambar terlebih dahulu.")
    st.stop()

img_pil = load_image(uploaded)
st.sidebar.image(img_pil, caption=L["original"], use_column_width=True)

# ================================================================
#                 MAIN TITLE
# ================================================================
st.markdown(f'<div class="section-title">{L["title"]}</div>', unsafe_allow_html=True)

# ================================================================
#               CHOOSE MODE
# ================================================================
mode = st.sidebar.radio(L["choose_tool"], 
                        [L["geo"], L["filter"], L["bgremove"]])

# ================================================================
#               GEOMETRIC TRANSFORM
# ================================================================
if mode == L["geo"]:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.subheader(L["geo"])

    st.sidebar.subheader(L["choose_transform"])
    transform = st.sidebar.selectbox("Transform", 
                                     [L["translation"], L["scaling"], L["rotation"], L["shear"], L["reflection"]])

    interp = st.sidebar.radio(L["interp"], ["bilinear", "nearest"])

    out_w = st.sidebar.number_input(L["size_w"], 64, 4000, img_pil.width)
    out_h = st.sidebar.number_input(L["size_h"], 64, 4000, img_pil.height)

    # === Transform parameter ===
    if transform == L["translation"]:
        tx = st.sidebar.slider("X", -800, 800, 0)
        ty = st.sidebar.slider("Y", -800, 800, 0)
        M = make_translation(tx, ty)

    elif transform == L["scaling"]:
        sx = st.sidebar.slider("Scale X", 0.1, 4.0, 1.0)
        sy = st.sidebar.slider("Scale Y", 0.1, 4.0, 1.0)
        M = make_scaling(sx, sy)

    elif transform == L["rotation"]:
        angle = st.sidebar.slider("Angle (°)", -360, 360, 0)
        M = make_rotation(angle)

    elif transform == L["shear"]:
        shx = st.sidebar.slider("Shear X", -1.0, 1.0, 0.0)
        shy = st.sidebar.slider("Shear Y", -1.0, 1.0, 0.0)
        M = make_shear(shx, shy)

    else:
        axis = st.sidebar.selectbox("Axis", ["x","y","y=x"])
        M = make_reflection(axis)

    st.markdown("### Matrix")
    st.write(M)

    transformed = apply_transform_pil(img_pil, M, output_shape=(out_h, out_w), interp=interp)

    # === Before/After slider ===
    st.markdown("### " + L["compare"])
    image_comparison(
        img1=img_pil,
        img2=transformed,
        label1=L["original"],
        label2="Transformed",
        width=700,
    )

    # === Download ===
    st.markdown("### " + L["download"])
    data = cv2.imencode(".png", cv2.cvtColor(np.array(transformed), cv2.COLOR_RGB2BGR))[1].tobytes()

    col1, col2 = st.columns(2)
    col1.download_button(L["download_png"], data, "result.png")
    col2.download_button(L["download_jpg"], data, "result.jpg")

    st.markdown("</div>", unsafe_allow_html=True)

# ================================================================
#                         FILTERS
# ================================================================
elif mode == L["filter"]:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.subheader(L["filter"])

    filt = st.sidebar.radio("Filter", [L["blur"], L["sharpen"]])

    if filt == L["blur"]:
        k = st.sidebar.slider("Kernel size (odd)", 3, 15, 3, step=2)
        kernel = kernel_blur(k)
    else:
        kernel = kernel_sharpen()

    img_cv = pil_to_cv(img_pil)
    out_cv = apply_kernel_cv(img_cv, kernel)
    out_pil = cv_to_pil(out_cv)

    st.markdown("### " + L["compare"])
    image_comparison(
        img1=img_pil,
        img2=out_pil,
        label1=L["original"],
        label2=filt,
        width=700,
    )

    st.markdown("### " + L["download"])
    data = cv2.imencode(".png", out_cv)[1].tobytes()
    st.download_button(L["download_png"], data, "filtered.png")

    st.markdown("### " + L["kernel"])
    st.write(kernel)

    st.markdown("</div>", unsafe_allow_html=True)

# ================================================================
#                 BACKGROUND REMOVAL
# ================================================================
else:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.subheader(L["bgremove"])

    img_cv = pil_to_cv(img_pil)
    hsv = cv2.cvtColor(img_cv, cv2.COLOR_BGR2HSV)

    st.sidebar.subheader(L["hsv"])
    h_min = st.sidebar.slider("H min", 0, 179, 0)
    h_max = st.sidebar.slider("H max", 0, 179, 179)
    s_min = st.sidebar.slider("S min", 0, 255, 0)
    s_max = st.sidebar.slider("S max", 0, 255, 255)
    v_min = st.sidebar.slider("V min", 0, 255, 0)
    v_max = st.sidebar.slider("V max", 0, 255, 255)

    lower = np.array([h_min, s_min, v_min])
    upper = np.array([h_max, s_max, v_max])

    mask = cv2.inRange(hsv, lower, upper)
    mask = cv2.bitwise_not(mask)

    fg = cv2.bitwise_and(img_cv, img_cv, mask=mask)
    fg_pil = cv_to_pil(fg)

    st.markdown("### " + L["compare"])
    image_comparison(
        img1=img_pil,
        img2=fg_pil,
        label1=L["original"],
        label2="Removed",
        width=700,
    )

    st.markdown("### " + L["download"])
    data = cv2.imencode(".png", fg)[1].tobytes()
    st.download_button(L["download_png"], data, "no_bg.png")

    st.markdown("</div>", unsafe_allow_html=True)