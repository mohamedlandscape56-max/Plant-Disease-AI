# Plant Disease AI 🌿 | الطبيب النباتي العالمي

Multilingual AI-assisted plant image classification prototype. نموذج أولي متعدد اللغات لتصنيف صور النباتات.

## Features | المميزات
- Streamlit image-upload interface.
- Languages: العربية، English، Español، Français، Português.
- Image classification using Hugging Face Transformers model: `neghani/plantvillage-mobilenetv2`.
- Top-3 predicted classes and confidence scores.
- EXIF orientation correction and Arabic display labels for common classes.
- Confidence warning and explicit limitations.

## Run locally | التشغيل محليًا

```bash
python -m venv .venv
# Windows:
.venv\\Scripts\\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

The first inference may download model weights and can take several minutes. A working internet connection is required on first load.

## Deploy | النشر
Deploy as a Streamlit Community Cloud app:
1. Connect this GitHub repository.
2. Set the main file path to `app.py`.
3. Deploy; allow the first run to download model dependencies and weights.

## Important limitations | تنبيه مهم
This model is based on a limited PlantVillage label set. It does **not** cover every crop, cultivar, disease, region, or real-world field condition. Confidence is not a calibrated probability of disease. Treat output as an exploratory prediction—not a confirmed diagnosis—and do not choose pesticides or treatments based on it alone. Validate results with local agricultural experts and field-tested data.

## Roadmap
- Evaluate accuracy on independent field images and additional geographic datasets.
- Add crop/species selection and a robust unknown/out-of-scope response.
- Improve Arabic disease-name mapping and localized expert-reviewed guidance.
- Add tests, model-card details, and a suitable open-source license.

## Contributions
Issues, translations, evaluation datasets, and pull requests are welcome. Verify dataset licensing and avoid uploading identifiable or sensitive images.

## License
No license has been selected yet. Until one is added, reuse and redistribution permissions are not granted by an open-source license.


## Enhanced interface
The Streamlit interface now provides five language choices, image upload with EXIF orientation correction, top-three class predictions, confidence display, Arabic crop/disease labels, brief reviewed symptom descriptions for selected labels, and conservative first-step guidance. These descriptions are intentionally limited and are not treatment advice.

Run with `streamlit run app.py`. The app requires internet access on first launch to retrieve the model weights.
