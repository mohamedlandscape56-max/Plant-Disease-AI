import streamlit as st
from PIL import Image, ImageOps
from transformers import pipeline

MODEL_ID = "neghani/plantvillage-mobilenetv2"
MODEL_REVISION = "v1.0"
CONFIDENCE_THRESHOLD = 0.50

st.set_page_config(page_title="Global Plant Doctor", page_icon="🌿", layout="centered")

LANGS = ["العربية", "English", "Español", "Français", "Português"]
LANG_CODE = {"العربية":"ar", "English":"en", "Español":"es", "Français":"fr", "Português":"pt"}
LANG = st.selectbox("🌐 Language / اللغة", LANGS, index=0)
AR = LANG == "العربية"

UI = {
"العربية": {
"title":"🌍 الطبيب النباتي العالمي", "subtitle":"أداة أولية لمساعدة المزارعين والهواة على استكشاف احتمالات أمراض النبات من صورة.",
"scope":"النموذج الحالي يغطي مجموعة محددة من فئات PlantVillage، وليس جميع النباتات أو الأمراض في العالم.",
"upload":"📷 ارفع صورة ورقة نبات", "caption":"الصورة المرفوعة", "loading":"جارٍ تحليل الصورة… قد يستغرق التحميل الأول دقائق.",
"result":"النتيجة الأقرب", "pred":"الفئة المتوقعة", "confidence":"ثقة النموذج", "top":"أفضل 3 احتمالات",
"low":"الثقة منخفضة؛ النتيجة غير مؤكدة. جرّب صورة أوضح وصورة لورقة واحدة.",
"prob":"هذا تنبؤ آلي وليس تشخيصًا مؤكدًا. افحص النبات والسياق قبل اتخاذ إجراء.",
"error":"تعذر تحميل النموذج أو تحليل الصورة. تحقق من الإنترنت ثم أعد المحاولة.",
"warning":"النموذج الحالي محدود ببيانات تدريبه وقد يخطئ مع صور الحقول أو الأنواع غير الممثلة. لا تعتمد عليه وحده لاختيار علاج أو مبيد.",
"coverage":"التغطية العالمية: واجهة متعددة اللغات ومشروع قابل للتوسع؛ التغطية التشخيصية العالمية تحتاج بيانات متنوعة واختبارات مستقلة.",
},
"English": {
"title":"🌍 Global Plant Doctor", "subtitle":"An early-stage assistant to explore possible plant disease classes from an image.",
"scope":"The current model covers a limited set of PlantVillage classes—not all plants or diseases worldwide.",
"upload":"📷 Upload a plant leaf image", "caption":"Uploaded image", "loading":"Analyzing image… first model load may take several minutes.",
"result":"Closest prediction", "pred":"Predicted class", "confidence":"Model confidence", "top":"Top 3 predictions",
"low":"Confidence is low; this prediction is uncertain. Try a clearer photo showing one leaf.",
"prob":"This is an AI prediction, not a confirmed diagnosis. Consider the plant and field context before acting.",
"error":"Could not load the model or analyze the image. Check your connection and retry.",
"warning":"The current model is limited by its training data and may fail on field images or unrepresented species. Do not use it alone to choose a treatment or pesticide.",
"coverage":"Global ambition: multilingual interface and extensible project; global diagnostic coverage requires diverse datasets and independent validation.",
},
"Español": {
"title":"🌍 Doctor Mundial de Plantas", "subtitle":"Asistente inicial para explorar posibles enfermedades de plantas a partir de una imagen.",
"scope":"El modelo actual cubre un conjunto limitado de clases de PlantVillage, no todas las plantas ni enfermedades del mundo.",
"upload":"📷 Subir imagen de una hoja", "caption":"Imagen subida", "loading":"Analizando… la primera carga puede tardar varios minutos.",
"result":"Predicción más probable", "pred":"Clase prevista", "confidence":"Confianza del modelo", "top":"3 predicciones principales",
"low":"La confianza es baja; el resultado es incierto. Pruebe una foto más clara de una sola hoja.",
"prob":"Es una predicción de IA, no un diagnóstico confirmado. Considere la planta y el contexto antes de actuar.",
"error":"No se pudo cargar el modelo o analizar la imagen. Compruebe la conexión e inténtelo de nuevo.",
"warning":"El modelo está limitado por sus datos de entrenamiento y puede fallar con fotos de campo o especies no representadas. No lo use por sí solo para elegir tratamientos o pesticidas.",
"coverage":"Objetivo global: interfaz multilingüe y ampliable; la cobertura diagnóstica mundial requiere datos diversos y validación independiente.",
},
"Français": {
"title":"🌍 Docteur mondial des plantes", "subtitle":"Assistant préliminaire pour explorer les maladies possibles à partir d’une image.",
"scope":"Le modèle actuel couvre un ensemble limité de classes PlantVillage, pas toutes les plantes ni maladies du monde.",
"upload":"📷 Importer une photo de feuille", "caption":"Image importée", "loading":"Analyse en cours… le premier chargement peut prendre plusieurs minutes.",
"result":"Prédiction la plus probable", "pred":"Classe prédite", "confidence":"Confiance du modèle", "top":"Top 3 des prédictions",
"low":"La confiance est faible; le résultat est incertain. Essayez une photo plus nette d’une seule feuille.",
"prob":"Il s’agit d’une prédiction IA, pas d’un diagnostic confirmé. Tenez compte de la plante et du contexte.",
"error":"Impossible de charger le modèle ou d’analyser l’image. Vérifiez la connexion et réessayez.",
"warning":"Le modèle est limité par ses données d’entraînement et peut échouer sur des photos de terrain ou des espèces absentes. Ne l’utilisez pas seul pour choisir un traitement ou pesticide.",
"coverage":"Ambition mondiale : interface multilingue et extensible; une couverture diagnostique mondiale exige des données variées et une validation indépendante.",
},
"Português": {
"title":"🌍 Doutor Global das Plantas", "subtitle":"Assistente inicial para explorar possíveis doenças vegetais a partir de uma imagem.",
"scope":"O modelo atual cobre um conjunto limitado de classes PlantVillage, não todas as plantas ou doenças do mundo.",
"upload":"📷 Enviar imagem de uma folha", "caption":"Imagem enviada", "loading":"Analisando… o primeiro carregamento pode levar alguns minutos.",
"result":"Previsão mais provável", "pred":"Classe prevista", "confidence":"Confiança do modelo", "top":"3 principais previsões",
"low":"A confiança é baixa; o resultado é incerto. Tente uma foto mais nítida de uma única folha.",
"prob":"É uma previsão de IA, não um diagnóstico confirmado. Considere a planta e o contexto antes de agir.",
"error":"Não foi possível carregar o modelo ou analisar a imagem. Verifique a conexão e tente novamente.",
"warning":"O modelo é limitado pelos dados de treino e pode falhar em fotos de campo ou espécies não representadas. Não o use sozinho para escolher tratamento ou pesticida.",
"coverage":"Objetivo global: interface multilíngue e extensível; cobertura diagnóstica mundial exige dados diversos e validação independente.",
}
}
T = UI[LANG]
st.title(T["title"])
st.write(T["subtitle"])
st.info(T["scope"])
st.caption(T["coverage"])

@st.cache_resource(show_spinner=False)
def load_classifier():
    return pipeline("image-classification", model=MODEL_ID, revision=MODEL_REVISION, device=-1)

AR_LABELS = {
"Apple":"التفاح","Blueberry":"التوت الأزرق","Cherry":"الكرز","Corn":"الذرة",
"Grape":"العنب","Orange":"البرتقال","Peach":"الخوخ","Pepper":"الفلفل",
"Potato":"البطاطس","Raspberry":"التوت","Soybean":"فول الصويا","Squash":"القرع",
"Strawberry":"الفراولة","Tomato":"الطماطم","healthy":"سليم",
"Early blight":"اللفحة المبكرة","Late blight":"اللفحة المتأخرة",
"Bacterial spot":"التبقع البكتيري","Leaf Mold":"عفن الأوراق",
"Septoria leaf spot":"تبقع أوراق سبتوريا","Target Spot":"التبقع الهدفِي",
"Yellow Leaf Curl Virus":"فيروس تجعد واصفرار الأوراق","Mosaic Virus":"فيروس موزاييك",
"Spider mites":"أضرار العنكبوت الأحمر","Powdery mildew":"البياض الدقيقي",
"Rust":"الصدأ","Cercospora":"سيركوسبورا","Common rust":"الصدأ الشائع",
"Northern Leaf Blight":"لفحة الأوراق الشمالية","Gray leaf spot":"تبقع الأوراق الرمادي",
"Black rot":"العفن الأسود","Esca":"مرض إسكا","Leaf scorch":"احتراق الأوراق",
"Haunglongbing":"اخضرار الحمضيات"
}
def pretty_label(label):
    cleaned = label.replace("___", " — ").replace("_", " ")
    if AR:
        for en, ar in AR_LABELS.items():
            cleaned = cleaned.replace(en, ar)
        if "healthy" in label.lower():
            cleaned = cleaned.replace("healthy", "سليم")
    return cleaned

uploaded = st.file_uploader(T["upload"], type=["jpg","jpeg","png","webp"])
if uploaded:
    try:
        img = ImageOps.exif_transpose(Image.open(uploaded)).convert("RGB")
        st.image(img, caption=T["caption"], use_container_width=True)
        with st.spinner(T["loading"]):
            classifier = load_classifier()
            predictions = classifier(img, top_k=3)
        top = predictions[0]
        score = float(top["score"])
        st.subheader(T["result"])
        st.markdown(f"**{T['pred']}:** {pretty_label(top['label'])}")
        st.metric(T["confidence"], f"{score:.1%}")
        if score < CONFIDENCE_THRESHOLD:
            st.warning(T["low"])
        else:
            st.info(T["prob"])
        with st.expander(T["top"]):
            for p in predictions:
                st.write(f"{pretty_label(p['label'])}: {float(p['score']):.1%}")
                st.progress(min(max(float(p["score"]),0.0),1.0))
    except Exception:
        st.error(T["error"])

st.divider()
st.warning(T["warning"])
