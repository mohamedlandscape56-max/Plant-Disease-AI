import streamlit as st
from PIL import Image, ImageOps
from transformers import pipeline

MODEL_ID = "neghani/plantvillage-mobilenetv2"
CONFIDENCE_THRESHOLD = 0.50

st.set_page_config(page_title="تشخيص أمراض النباتات", page_icon="🌿", layout="centered")
st.title("🌿 الذكاء الاصطناعي لتشخيص أمراض النباتات")
st.markdown("""
<div dir="rtl" style="text-align:right">
ارفع صورة واضحة لورقة النبات، وسيحاول النموذج تحديد الفئة الأقرب من الأمراض التي تدرب عليها.
</div>
""", unsafe_allow_html=True)

@st.cache_resource(show_spinner="يتم تحميل نموذج الذكاء الاصطناعي لأول مرة…")
def load_classifier():
    return pipeline("image-classification", model=MODEL_ID, revision="v1.0", device=-1)

uploaded = st.file_uploader("📷 اختر صورة ورقة النبات", type=["jpg", "jpeg", "png", "webp"])

def arabic_label(label):
    # Translate common PlantVillage labels; unknown labels remain readable in English.
    translations = {
        "Apple": "التفاح", "Blueberry": "التوت الأزرق", "Cherry": "الكرز",
        "Corn": "الذرة", "Grape": "العنب", "Orange": "البرتقال",
        "Peach": "الخوخ", "Pepper": "الفلفل", "Potato": "البطاطس",
        "Raspberry": "التوت", "Soybean": "فول الصويا", "Squash": "القرع",
        "Strawberry": "الفراولة", "Tomato": "الطماطم",
        "healthy": "سليم", "Healthy": "سليم", "Early blight": "اللفحة المبكرة",
        "Late blight": "اللفحة المتأخرة", "Bacterial spot": "التبقع البكتيري",
        "Leaf Mold": "عفن الأوراق", "Septoria leaf spot": "تبقع أوراق سبتوريا",
        "Target Spot": "التبقع الهدفِي", "Yellow Leaf Curl Virus": "فيروس تجعد واصفرار الأوراق",
        "Mosaic Virus": "فيروس موزاييك", "Spider mites": "أضرار العنكبوت الأحمر",
        "Powdery mildew": "البياض الدقيقي", "Rust": "الصدأ",
        "Cercospora": "سيركوسبورا", "Common rust": "الصدأ الشائع",
        "Northern Leaf Blight": "لفحة الأوراق الشمالية", "Gray leaf spot": "تبقع الأوراق الرمادي",
        "Black rot": "العفن الأسود", "Esca": "مرض إسكا",
        "Leaf scorch": "احتراق الأوراق", "Haunglongbing": "اخضرار الحمضيات"
    }
    raw = label.replace("___", " — ").replace("_", " ")
    for en, ar in translations.items():
        raw = raw.replace(en, ar)
    if "healthy" in label.lower():
        raw = raw.replace("healthy", "سليم")
    return raw

if uploaded:
    try:
        image = ImageOps.exif_transpose(Image.open(uploaded)).convert("RGB")
        st.image(image, caption="الصورة التي رفعتها", use_container_width=True)
        with st.spinner("🔍 جارٍ تحليل الصورة… قد يستغرق التحميل الأول بضع دقائق"):
            classifier = load_classifier()
            predictions = classifier(image, top_k=3)

        top = predictions[0]
        score = float(top["score"])
        st.subheader("🧪 النتيجة الأقرب")
        st.markdown(f"**الفئة المتوقعة:** {arabic_label(top['label'])}")
        st.metric("درجة ثقة النموذج", f"{score:.1%}")

        if score < CONFIDENCE_THRESHOLD:
            st.warning("درجة الثقة أقل من 50٪؛ النتيجة غير مؤكدة. حاول رفع صورة أوضح.")
        else:
            st.info("هذه نتيجة احتمالية من النموذج وليست تشخيصًا زراعيًا مؤكدًا.")

        with st.expander("عرض أفضل 3 احتمالات"):
            for item in predictions:
                st.write(f"{arabic_label(item['label'])}: {float(item['score']):.1%}")
                st.progress(min(max(float(item["score"]), 0.0), 1.0))
    except Exception:
        st.error("تعذر تحميل النموذج أو تحليل الصورة. تحقق من اتصال الإنترنت ثم حاول مرة أخرى.")
        st.caption("إذا استمرت المشكلة، راجع سجلات التطبيق في Streamlit Cloud.")

st.divider()
st.markdown("""
<div dir="rtl" style="text-align:right">
<strong>تنبيه:</strong> النموذج مدرّب على فئات PlantVillage وصور بخلفيات مضبوطة؛ قد تقل دقته في صور الحقول الواقعية أو النباتات غير الموجودة ضمن فئاته. لا تعتمد على النتيجة وحدها لاختيار مبيد أو علاج.
</div>
""", unsafe_allow_html=True)
