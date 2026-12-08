import streamlit as st
from PIL import Image, ImageOps
from transformers import pipeline

MODEL_ID = "neghani/plantvillage-mobilenetv2"
CONFIDENCE_THRESHOLD = 0.50

st.set_page_config(page_title="Plant Disease AI", page_icon="🌿", layout="centered")
st.title("🌿 Plant Disease AI")
st.write("ارفع صورة واضحة لورقة واحدة، وسيحاول النموذج تحديد الفئة الأقرب من الأمراض التي تدرب عليها.")

@st.cache_resource(show_spinner="يتم تحميل نموذج الذكاء الاصطناعي لأول مرة…")
def load_classifier():
    return pipeline("image-classification", model=MODEL_ID, revision="v1.0", device=-1)

uploaded = st.file_uploader("اختر صورة ورقة نبات", type=["jpg", "jpeg", "png", "webp"])

if uploaded:
    try:
        image = ImageOps.exif_transpose(Image.open(uploaded)).convert("RGB")
        st.image(image, caption="الصورة المرفوعة", use_container_width=True)
        with st.spinner("جارٍ تحليل الصورة… قد يستغرق التحميل الأول بعض الوقت"):
            classifier = load_classifier()
            predictions = classifier(image, top_k=3)

        top = predictions[0]
        label = top["label"].replace("___", " — ").replace("_", " ")
        score = float(top["score"])
        st.subheader("النتيجة الأقرب")
        st.write(f"**{label}**")
        st.metric("درجة ثقة النموذج", f"{score:.1%}")

        if score < CONFIDENCE_THRESHOLD:
            st.warning("الثقة أقل من 50%؛ النتيجة غير مؤكدة. جرّب صورة أوضح أو استشر مختصًا.")
        else:
            st.info("هذه فئة متوقعة من النموذج وليست تشخيصًا زراعيًا مؤكدًا.")

        with st.expander("عرض أفضل 3 احتمالات"):
            for item in predictions:
                readable = item["label"].replace("___", " — ").replace("_", " ")
                st.write(f"{readable}: {float(item['score']):.1%}")
                st.progress(min(max(float(item["score"]), 0.0), 1.0))
    except Exception as exc:
        st.error("تعذر تحميل النموذج أو تحليل الصورة. تحقق من اتصال الإنترنت ثم أعد المحاولة.")
        st.caption(f"تفاصيل تقنية: {exc}")

st.divider()
st.caption("تنبيه: النموذج مدرّب على فئات PlantVillage وصور أوراق بخلفيات مضبوطة؛ قد تنخفض الدقة كثيرًا في صور الحقول والبحرين أو للنباتات غير الموجودة ضمن فئاته. لا تستخدم النتيجة وحدها لاختيار مبيد أو علاج.")
