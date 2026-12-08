import streamlit as st
from PIL import Image
import numpy as np

st.set_page_config(page_title="Plant Disease AI", page_icon="🌿", layout="centered")
st.title("🌿 Plant Disease AI")
st.write("ارفع صورة واضحة لورقة النبات. هذه النسخة الأولية تعرض الصورة فقط؛ نموذج التشخيص سيضاف في المرحلة التالية.")
uploaded = st.file_uploader("اختر صورة نبات", type=["jpg", "jpeg", "png"])

if uploaded:
    image = Image.open(uploaded).convert("RGB")
    st.image(image, caption="الصورة المرفوعة", use_container_width=True)
    st.info("لم يتم تشغيل نموذج تشخيص بعد. لا تعتمد على هذه النسخة لاتخاذ قرار علاجي.")
    st.caption("الخطوة التالية: ربط نموذج تصنيف مدرّب وموثوق مع عرض احتمالات الفئات.")
