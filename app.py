import streamlit as st
from PIL import Image, ImageOps
from transformers import pipeline

MODEL_ID = "neghani/plantvillage-mobilenetv2"
CONFIDENCE_THRESHOLD = 0.50

st.set_page_config(page_title="Plant Disease AI | تشخيص أمراض النباتات", page_icon="🌿", layout="centered")

LANG = st.selectbox("🌐 Language / اللغة", ["العربية", "English"], index=0)
AR = LANG == "العربية"

TXT = {
    "title": "🌿 الذكاء الاصطناعي لتشخيص أمراض النباتات" if AR else "🌿 AI Plant Disease Detection",
    "intro": "ارفع صورة واضحة لورقة النبات، وسيحاول النموذج تحديد الفئة الأقرب من الأمراض التي تدرب عليها." if AR else "Upload a clear leaf photo. The model will predict the closest class among the diseases it was trained on.",
    "upload": "📷 اختر صورة ورقة النبات" if AR else "📷 Upload a plant leaf image",
    "image_caption": "الصورة التي رفعتها" if AR else "Uploaded image",
    "loading": "🔍 جارٍ تحليل الصورة… قد يستغرق التحميل الأول بضع دقائق" if AR else "🔍 Analyzing image… first load may take a few minutes",
    "result": "🧪 النتيجة الأقرب" if AR else "🧪 Closest prediction",
    "predicted": "الفئة المتوقعة" if AR else "Predicted class",
    "confidence": "درجة ثقة النموذج" if AR else "Model confidence",
    "low": "درجة الثقة أقل من 50٪؛ النتيجة غير مؤكدة. حاول رفع صورة أوضح." if AR else "Confidence is below 50%; this result is uncertain. Try a clearer image.",
    "not_diag": "هذه نتيجة احتمالية من النموذج وليست تشخيصًا زراعيًا مؤكدًا." if AR else "This is a model prediction, not a confirmed agronomic diagnosis.",
    "top3": "عرض أفضل 3 احتمالات" if AR else "Show top 3 predictions",
    "error": "تعذر تحميل النموذج أو تحليل الصورة. تحقق من اتصال الإنترنت ثم حاول مرة أخرى." if AR else "Could not load the model or analyze the image. Check your internet connection and try again.",
    "logs": "إذا استمرت المشكلة، راجع سجلات التطبيق في Streamlit Cloud." if AR else "If the issue persists, check the app logs in Streamlit Cloud.",
    "warning_title": "تنبيه" if AR else "Important notice",
    "warning": "النموذج مدرّب على فئات PlantVillage وصور بخلفيات مضبوطة؛ قد تقل دقته في صور الحقول الواقعية أو النباتات غير الموجودة ضمن فئاته. لا تعتمد على النتيجة وحدها لاختيار مبيد أو علاج." if AR else "This model was trained on PlantVillage classes and controlled-background images. Accuracy may be lower on real field photos or plants outside its classes. Do not rely on it alone to select pesticides or treatments.",
}

st.title(TXT["title"])
st.write(TXT["intro"])

@st.cache_resource(show_spinner=False)
def load_classifier():
    return pipeline("image-classification", model=MODEL_ID, revision="v1.0", device=-1)

def arabic_label(label):
    translations = {
        "Apple": "التفاح", "Blueberry": "التوت الأزرق", "Cherry": "الكرز",
        "Corn": "الذرة", "Grape": "العنب", "Orange": "البرتقال",
        "Peach": "الخوخ", "Pepper": "الفلفل", "Potato": "البطاطس",
        "Raspberry": "التوت", "Soybean": "فول الصويا", "Squash": "القرع",
        "Strawberry": "الفراولة", "Tomato": "الطماطم", "healthy": "سليم",
        "Early blight": "اللفحة المبكرة", "Late blight": "اللفحة المتأخرة",
        "Bacterial spot": "التبقع البكتيري", "Leaf Mold": "عفن الأوراق",
        "Septoria leaf spot": "تبقع أوراق سبتوريا", "Target Spot": "التبقع الهدفِي",
        "Yellow Leaf Curl Virus": "فيروس تجعد واصفرار الأوراق", "Mosaic Virus": "فيروس موزاييك",
        "Spider mites": "أضرار العنكبوت الأحمر", "Powdery mildew": "البياض الدقيقي",
        "Rust": "الصدأ", "Cercospora": "سيركوسبورا", "Common rust": "الصدأ الشائع",
        "Northern Leaf Blight": "لفحة الأوراق الشمالية", "Gray leaf spot": "تبقع الأوراق الرمادي",
        "Black rot": "العفن الأسود", "Esca": "مرض إسكا", "Leaf scorch": "احتراق الأوراق",
        "Haunglongbing": "اخضرار الحمضيات"
    }
    raw = label.replace("___", " — ").replace("_", " ")
    for en, ar in translations.items():
        raw = raw.replace(en, ar)
    if "healthy" in label.lower():
        raw = raw.replace("healthy", "سليم")
    return raw

def display_label(label):
    return arabic_label(label) if AR else label.replace("___", " — ").replace("_", " ")

uploaded = st.file_uploader(TXT["upload"], type=["jpg", "jpeg", "png", "webp"])
if uploaded:
    try:
        image = ImageOps.exif_transpose(Image.open(uploaded)).convert("RGB")
        st.image(image, caption=TXT["image_caption"], use_container_width=True)
        with st.spinner(TXT["loading"]):
            classifier = load_classifier()
            predictions = classifier(image, top_k=3)

        top = predictions[0]
        score = float(top["score"])
        st.subheader(TXT["result"])
        st.markdown(f"**{TXT['predicted']}:** {display_label(top['label'])}")
        st.metric(TXT["confidence"], f"{score:.1%}")
        if score < CONFIDENCE_THRESHOLD:
            st.warning(TXT["low"])
        else:
            st.info(TXT["not_diag"])

        with st.expander(TXT["top3"]):
            for item in predictions:
                st.write(f"{display_label(item['label'])}: {float(item['score']):.1%}")
                st.progress(min(max(float(item["score"]), 0.0), 1.0))
    except Exception:
        st.error(TXT["error"])
        st.caption(TXT["logs"])

st.divider()
st.markdown(f"**{TXT['warning_title']}:** {TXT['warning']}")
