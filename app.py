import streamlit as st
from PIL import Image, ImageOps
from transformers import pipeline

MODEL_ID = "neghani/plantvillage-mobilenetv2"
MODEL_REVISION = "v1.0"
CONFIDENCE_THRESHOLD = 0.50

st.set_page_config(page_title="Global Plant Doctor", page_icon="🌿", layout="centered")

LANGS = ["العربية", "English", "Español", "Français", "Português"]
LANG = st.sidebar.selectbox("🌐 Language / اللغة", LANGS, index=0)
AR = LANG == "العربية"

TEXT = {
"العربية": {
"title":"🌍 الطبيب النباتي العالمي", "subtitle":"فحص أولي لصورة النبات باستخدام نموذج تصنيف آلي.",
"scope":"النموذج الحالي مدرّب على فئات محدودة من PlantVillage؛ لا يغطي كل المحاصيل أو الأمراض أو ظروف الحقول.",
"upload":"📷 ارفع صورة ورقة نبات", "caption":"الصورة التي رفعتها", "loading":"جارٍ تحميل النموذج وتحليل الصورة… قد يستغرق التشغيل الأول عدة دقائق.",
"result":"النتيجة الأقرب", "pred":"الفئة المتوقعة", "confidence":"درجة ثقة النموذج", "top":"عرض أفضل 3 احتمالات",
"low":"درجة الثقة منخفضة. النتيجة غير حاسمة؛ التقط صورة أوضح لورقة واحدة وأعد المحاولة.",
"prob":"هذه نتيجة تصنيف آلي وليست تشخيصًا مؤكدًا. قارنها بالأعراض الفعلية وبمعلومات المحصول.",
"error":"تعذر تشغيل النموذج أو تحليل الصورة. تحقق من الاتصال ثم أعد المحاولة.",
"warning":"لا تستخدم النتيجة وحدها لاتخاذ قرار علاج أو رش مبيد. قد يخطئ النموذج في صور الحقول أو النباتات غير الموجودة في بيانات التدريب.",
"coverage":"الهدف دعم مستخدمين من دول متعددة؛ التغطية التشخيصية العالمية تتطلب بيانات متنوعة واختبارات ميدانية مستقلة.",
"symptoms":"الأعراض/الوصف العام", "care":"خطوات أولية آمنة", "unknown":"لم تتوفر معلومات موثقة خاصة بهذه الفئة داخل التطبيق.",
"healthy":"يشير تصنيف النموذج إلى فئة سليمة. استمر في المراقبة؛ هذا لا يستبعد إصابة غير ظاهرة.",
"generic":"اعزل النبات أو الأوراق المشتبه بها عند الإمكان، تجنب نقلها بين النباتات، نظّف الأدوات، وصوّر الأعراض وتطورها. اطلب رأي مختص محلي قبل أي معالجة.",
"disclaimer":"الإرشادات عامة وليست توصية علاجية أو وصفًا لمبيد.",
},
"English": {
"title":"🌍 Global Plant Doctor", "subtitle":"An initial image-based assessment powered by an image-classification model.",
"scope":"The current model recognizes a limited set of PlantVillage classes; it does not cover every crop, disease, or field condition.",
"upload":"📷 Upload a plant leaf image", "caption":"Uploaded image", "loading":"Loading model and analyzing… first run may take several minutes.",
"result":"Closest prediction", "pred":"Predicted class", "confidence":"Model confidence", "top":"Show top 3 predictions",
"low":"Confidence is low and the result is inconclusive. Take a clearer photo of one leaf and retry.",
"prob":"This is an automated classification, not a confirmed diagnosis. Compare it with visible symptoms and crop context.",
"error":"The model could not be loaded or the image analyzed. Check your connection and retry.",
"warning":"Do not use this result alone to decide on treatment or pesticide application. The model may fail on field photos or plants absent from training data.",
"coverage":"The project aims to serve multiple regions; global diagnostic coverage requires diverse datasets and independent field validation.",
"symptoms":"Symptoms / general description", "care":"Safe first steps", "unknown":"No class-specific reviewed information is available in this app.",
"healthy":"The model predicts a healthy class. Continue monitoring; this does not rule out an unseen or early-stage problem.",
"generic":"Where practical, separate suspect material, avoid moving it between plants, clean tools, and document symptoms over time. Consult a local qualified expert before treatment.",
"disclaimer":"General guidance only—not a treatment recommendation or pesticide prescription.",
},
"Español": {
"title":"🌍 Doctor Global de Plantas","subtitle":"Evaluación inicial de una imagen mediante clasificación automática.",
"scope":"El modelo reconoce clases limitadas de PlantVillage; no cubre todos los cultivos, enfermedades ni condiciones de campo.",
"upload":"📷 Subir imagen de una hoja","caption":"Imagen subida","loading":"Cargando y analizando… la primera ejecución puede tardar varios minutos.",
"result":"Predicción más cercana","pred":"Clase prevista","confidence":"Confianza del modelo","top":"Ver las 3 principales",
"low":"Confianza baja; resultado no concluyente. Pruebe una foto más clara de una sola hoja.",
"prob":"Es una clasificación automática, no un diagnóstico confirmado. Compare con síntomas y contexto.",
"error":"No se pudo cargar el modelo o analizar la imagen. Compruebe la conexión e inténtelo de nuevo.",
"warning":"No use este resultado por sí solo para decidir tratamientos o pesticidas. Puede fallar con fotos de campo o plantas no incluidas en los datos.",
"coverage":"La cobertura mundial requiere conjuntos de datos diversos y validación de campo independiente.",
"symptoms":"Síntomas / descripción","care":"Primeros pasos seguros","unknown":"No hay información revisada específica para esta clase.",
"healthy":"El modelo predice una clase sana. Continúe observando; no descarta problemas no visibles.",
"generic":"Separe material sospechoso si es posible, no lo traslade entre plantas, limpie herramientas y documente los síntomas. Consulte a un especialista local antes de tratar.",
"disclaimer":"Orientación general; no es una recomendación de tratamiento ni de pesticidas.",
},
"Français": {
"title":"🌍 Docteur mondial des plantes","subtitle":"Évaluation préliminaire d’image par classification automatique.",
"scope":"Le modèle reconnaît un nombre limité de classes PlantVillage et ne couvre pas toutes les cultures, maladies ou conditions de terrain.",
"upload":"📷 Importer une photo de feuille","caption":"Image importée","loading":"Chargement et analyse… la première exécution peut prendre plusieurs minutes.",
"result":"Prédiction la plus proche","pred":"Classe prédite","confidence":"Confiance du modèle","top":"Afficher les 3 principales",
"low":"Confiance faible; résultat non concluant. Essayez une photo plus nette d’une seule feuille.",
"prob":"Classification automatique, pas diagnostic confirmé. Comparez aux symptômes et au contexte.",
"error":"Impossible de charger le modèle ou d’analyser l’image. Vérifiez la connexion et réessayez.",
"warning":"N’utilisez pas ce résultat seul pour choisir un traitement ou pesticide. Le modèle peut échouer sur des photos de terrain ou espèces absentes des données.",
"coverage":"Une couverture mondiale exige des données variées et une validation indépendante sur le terrain.",
"symptoms":"Symptômes / description","care":"Premières mesures sûres","unknown":"Aucune information spécifique validée pour cette classe dans l’application.",
"healthy":"Le modèle prédit une classe saine. Continuez la surveillance; cela n’exclut pas un problème invisible.",
"generic":"Si possible, isolez les parties suspectes, évitez leur transfert, nettoyez les outils et documentez l’évolution. Consultez un spécialiste local avant tout traitement.",
"disclaimer":"Conseils généraux, pas une prescription de traitement ou de pesticide.",
},
"Português": {
"title":"🌍 Doutor Global das Plantas","subtitle":"Avaliação inicial de imagem com classificação automatizada.",
"scope":"O modelo reconhece classes limitadas do PlantVillage; não abrange todas as culturas, doenças ou condições de campo.",
"upload":"📷 Enviar imagem de uma folha","caption":"Imagem enviada","loading":"Carregando e analisando… a primeira execução pode demorar alguns minutos.",
"result":"Previsão mais próxima","pred":"Classe prevista","confidence":"Confiança do modelo","top":"Ver as 3 principais",
"low":"Confiança baixa; resultado inconclusivo. Tente uma foto mais nítida de uma única folha.",
"prob":"Classificação automática, não diagnóstico confirmado. Compare com sintomas e contexto.",
"error":"Não foi possível carregar o modelo ou analisar a imagem. Verifique a conexão e tente novamente.",
"warning":"Não use o resultado sozinho para decidir tratamentos ou pesticidas. O modelo pode falhar em fotos de campo ou plantas ausentes dos dados.",
"coverage":"Cobertura global exige dados diversos e validação independente em campo.",
"symptoms":"Sintomas / descrição","care":"Primeiros passos seguros","unknown":"Não há informação específica revisada para esta classe no aplicativo.",
"healthy":"O modelo prevê uma classe saudável. Continue monitorando; isso não exclui problemas invisíveis.",
"generic":"Se possível, separe material suspeito, evite transferi-lo, limpe ferramentas e registre os sintomas. Consulte um especialista local antes de tratar.",
"disclaimer":"Orientação geral; não é recomendação de tratamento ou pesticida.",
}
}
T = TEXT[LANG]

# Curated symptom summaries for a few frequently encountered PlantVillage labels.
DISEASE_INFO = {
"early blight":("Brown target-like spots, often with concentric rings; older leaves may yellow.","قد تظهر بقع بنية حلقية على الأوراق الأكبر عمرًا وقد يصاحبها اصفرار."),
"late blight":("Water-soaked, rapidly enlarging dark lesions; high humidity can favor spread.","بقع داكنة مائية سريعة الاتساع، وقد تزيد الرطوبة من انتشارها."),
"bacterial spot":("Small dark lesions that may develop yellow halos; appearance varies by host.","بقع داكنة صغيرة قد تحيط بها هالة صفراء، وتختلف حسب العائل."),
"powdery mildew":("A pale, powder-like coating may develop on leaf surfaces.","قد تظهر طبقة مسحوقية فاتحة على سطح الأوراق."),
"leaf mold":("Yellow areas on upper leaf surfaces may correspond to olive or gray growth beneath.","قد يظهر اصفرار أعلى الورقة مع نمو زيتوني أو رمادي أسفلها."),
"septoria":("Numerous small spots, sometimes with pale centers and dark margins.","بقع عديدة صغيرة قد يكون وسطها فاتحًا وحوافها داكنة."),
"yellow leaf curl":("Leaf curling and yellowing can occur; symptoms alone are not definitive.","قد يحدث التفاف واصفرار للأوراق، ولا تكفي الأعراض وحدها للتأكيد."),
"spider mites":("Fine stippling or bronzing may be visible; webbing can occur in heavier infestations.","قد يظهر تنقيط دقيق أو برونزي على الأوراق وقد تتكون خيوط عند اشتداد الإصابة."),
"healthy":("The model assigned the image to a healthy class.","صنّف النموذج الصورة ضمن فئة سليمة.")
}
CROP_AR={"Apple":"التفاح","Blueberry":"التوت الأزرق","Cherry":"الكرز","Corn":"الذرة","Grape":"العنب","Orange":"البرتقال","Peach":"الخوخ","Pepper":"الفلفل","Potato":"البطاطس","Raspberry":"التوت","Soybean":"فول الصويا","Squash":"القرع","Strawberry":"الفراولة","Tomato":"الطماطم"}
DISEASE_AR={"healthy":"سليم","Early blight":"اللفحة المبكرة","Late blight":"اللفحة المتأخرة","Bacterial spot":"التبقع البكتيري","Leaf Mold":"عفن الأوراق","Septoria leaf spot":"تبقع سبتوريا","Target Spot":"التبقع الهدفِي","Yellow Leaf Curl Virus":"فيروس تجعد واصفرار الأوراق","Mosaic Virus":"فيروس موزاييك","Spider mites":"العنكبوت الأحمر","Powdery mildew":"البياض الدقيقي","Rust":"الصدأ","Northern Leaf Blight":"لفحة الأوراق الشمالية","Gray leaf spot":"تبقع الأوراق الرمادي","Black rot":"العفن الأسود","Esca":"مرض إسكا","Leaf scorch":"احتراق الأوراق","Haunglongbing":"اخضرار الحمضيات"}

# Expanded symptom notes (general, non-diagnostic)
DISEASE_INFO.update({
"bacterial":("Bacterial diseases may cause water-soaked lesions, spots, or blight; visual overlap with fungal and abiotic injury is common.","قد تسبب الأمراض البكتيرية بقعًا أو نخرًا مائيًا، وتتداخل أعراضها بصريًا مع الفطريات والإجهاد غير الحيوي."),
"rust":("Rust diseases often produce orange, brown, or reddish pustules, commonly on leaf undersides.","غالبًا ما تظهر أمراض الصدأ كبثرات برتقالية أو بنية أو محمرة، خاصة أسفل الأوراق."),
"mosaic":("Mosaic-like mottling and distortion can be virus-associated but are not diagnostic by themselves.","قد يرتبط التبرقش والتشوه بالفيروسات، لكنه لا يكفي وحده للتشخيص."),
"black rot":("Dark necrotic lesions may occur; confirm the host and pattern before attributing a cause.","قد تظهر بقع نخرية داكنة؛ يلزم تأكيد نوع النبات ونمط الأعراض قبل تحديد السبب."),
"scorch":("Leaf-edge browning can have infectious or noninfectious causes, including heat, salts, or water stress.","قد ينتج احتراق حواف الأوراق عن أسباب مرضية أو غير مرضية مثل الحرارة والملوحة والإجهاد المائي.")
})

# Additional class-level notes; these describe patterns, not definitive diagnoses.
DISEASE_INFO.update({
"anthracnose":("Anthracnose can produce sunken dark lesions on leaves, stems, or fruit; signs differ by host and pathogen.","قد يسبب الأنثراكنوز بقعًا داكنة غائرة على الأوراق أو السيقان أو الثمار، وتختلف العلامات حسب العائل والمسبب."),
"cercospora":("Cercospora-like leaf spots may be circular with pale centers and darker margins; confirmation requires context.","قد تكون بقع السيركوسبورا دائرية بوسط فاتح وحواف داكنة؛ ويلزم سياق النبات لتأكيد السبب."),
"scab":("Scab symptoms may include rough, corky, or dark lesions on leaves or fruit depending on host.","قد تشمل أعراض الجرب بقعًا خشنة أو فلينية أو داكنة على الأوراق أو الثمار بحسب النبات."),
"canker":("Canker-like lesions are localized damaged areas on woody tissue; inspect bark, branches, and progression.","تظهر التقرحات كمواضع تلف محددة في الأنسجة الخشبية؛ افحص القلف والأفرع وتطور الإصابة."),
"leaf blight":("Blight generally describes rapidly expanding tissue death and can have fungal, bacterial, or environmental causes.","يشير اللفح عادةً إلى موت نسيجي متسع، وقد تكون أسبابه فطرية أو بكتيرية أو بيئية."),
"downy mildew":("Downy mildew may show angular yellow patches above and downy growth beneath in humid conditions; lookalikes occur.","قد يظهر البياض الزغبي كبقع صفراء محددة مع نمو زغبي أسفل الورقة في الرطوبة، وله أعراض مشابهة لأسباب أخرى.")
})

def display_label(raw):
    parts=raw.replace("___"," — ").replace("_"," ").split(" — ")
    if not AR: return " — ".join(parts)
    crop=parts[0]
    crop=CROP_AR.get(crop,crop)
    disease=parts[1] if len(parts)>1 else ""
    for en,ar in DISEASE_AR.items():
        disease=disease.replace(en,ar)
    return crop + (" — "+disease if disease else "")

@st.cache_resource(show_spinner=False)
def load_classifier():
    return pipeline("image-classification", model=MODEL_ID, revision=MODEL_REVISION, device=-1)

st.title(T["title"])
st.write(T["subtitle"])
st.info(T["scope"])
st.caption(T["coverage"])
camera_label = "📸 التقط صورة بالكاميرا" if AR else "📸 Capture with camera"
camera_image = st.camera_input(camera_label)
uploaded=st.file_uploader(T["upload"],type=["jpg","jpeg","png","webp"])
image_source = camera_image if camera_image is not None else uploaded

if image_source:
    try:
        image=ImageOps.exif_transpose(Image.open(image_source)).convert("RGB")
        st.image(image,caption=T["caption"],use_container_width=True)
        with st.spinner(T["loading"]):
            classifier=load_classifier()
            predictions=classifier(image,top_k=3)
        best=predictions[0]
        score=float(best["score"])
        predicted_label=display_label(best["label"])
        label_lower=best["label"].lower().replace("___"," ").replace("_"," ").replace("-", " ")
        healthy=("healthy" in label_lower)
        confidence_level=("مرتفع نسبيًا" if score >= 0.80 else "متوسط" if score >= CONFIDENCE_THRESHOLD else "منخفض — غير حاسم") if AR else ("High (model score)" if score >= 0.80 else "Moderate" if score >= CONFIDENCE_THRESHOLD else "Low — inconclusive")
        st.subheader(T["result"])
        st.markdown("**"+T["pred"]+":** "+predicted_label)
        st.metric(T["confidence"],f"{score:.1%}",help=("درجة النموذج ليست احتمالًا طبيًا معايرًا." if AR else "Model score is not a calibrated diagnostic probability."))
        st.write(("مستوى الثقة الظاهري: " if AR else "Confidence band: ")+confidence_level)
        if score < CONFIDENCE_THRESHOLD:
            st.warning(T["low"])
        else:
            st.info(T["prob"])
        st.markdown("#### "+T["symptoms"])
        if healthy:
            st.write(T["healthy"])
        else:
            matched=next((v for k,v in DISEASE_INFO.items() if k in label_lower),None)
            if matched:
                st.write(matched[1] if AR else matched[0])
            else:
                st.write(T["unknown"])
        st.markdown("#### "+T["care"])
        st.write(T["generic"])
        st.caption(T["disclaimer"])
        with st.expander(T["top"]):
            for rank,item in enumerate(predictions, start=1):
                st.write(f"{rank}. {display_label(item['label'])} — {float(item['score']):.1%}")
                st.progress(max(0.0,min(1.0,float(item["score"]))))
        report_title="تقرير فحص نباتي أولي" if AR else "Preliminary Plant Image Assessment"
        report=(f"{report_title}\n"
                f"Language: {LANG}\n"
                f"Predicted class: {predicted_label}\n"
                f"Model score: {score:.1%}\n"
                f"Confidence band: {confidence_level}\n"
                f"Top predictions: " + "; ".join(f"{display_label(p['label'])} ({float(p['score']):.1%})" for p in predictions) + "\n"
                f"Limitations: automated image classification; not a confirmed diagnosis.\n"
                f"Safe next steps: {T['generic']}\n"
                f"{T['disclaimer']}\n")
        st.download_button(("⬇️ تنزيل تقرير الفحص" if AR else "⬇️ Download assessment report"),
                          data=report, file_name="plant_assessment.txt", mime="text/plain")
    except Exception as exc:
        st.error(T["error"])
        st.caption("Technical detail: "+str(exc)[:350])

st.divider()
st.warning(T["warning"])
