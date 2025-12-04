import streamlit as st

st.set_page_config(page_title="Matrix Transformations", page_icon="🟢", layout="wide")

css = '''
<style>
:root{
    --brand-green: #2E8B57;
    --light-green: #E9F6EF;
    --text-dark: #0b2a1a;
    --muted: #4b6b5a;
}
/* Header */
.app-header{
    background: linear-gradient(90deg, var(--brand-green), #3aa674);
    color: white;
    padding: 28px;
    border-radius: 8px;
    margin-bottom: 18px;
}
.app-title { font-size: 28px; font-weight:700; margin:0; }
.app-sub { color: rgba(255,255,255,0.9); margin-top:4px; }

/* Cards */
.card {
    background: var(--light-green);
    padding: 18px;
    border-radius: 12px;
    box-shadow: 0 4px 12px rgba(0,0,0,0.06);
    color: var(--text-dark);
}
.btn-green {
    background: var(--brand-green);
    color: white;
    padding: 8px 14px;
    border-radius: 8px;
    border: none;
    font-weight:600;
}
/* Sidebar tweaks */
.stSidebar .sidebar-content {
    background: white;
}
/* Small helpers */
.muted { color: var(--muted); }
</style>
'''
st.markdown(css, unsafe_allow_html=True)

st.markdown('<div class="app-header"><h1 class="app-title">Matrix Transformations in Image Processing</h1>' +
            '<div class="app-sub">Apply translation, scaling, rotation, shear, reflection, blur & sharpen</div></div>',
            unsafe_allow_html=True)

st.markdown("Use the **Pages** menu (left) to go to *Home*, *Image Tools*, or *Team*.")
