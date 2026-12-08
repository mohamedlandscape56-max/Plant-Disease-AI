---
title: Plant Clinic Diagnosis API
emoji: 🌿
colorFrom: green
colorTo: lime
sdk: docker
app_port: 7860
pinned: false
---

# Plant Clinic | عيادة النبات

Multilingual AI-assisted plant image classification prototype and Android client.

## API deployment (Hugging Face Spaces)

This repository includes a Docker-based FastAPI service for the Android client. Create a **new Docker Space** on Hugging Face, then select **Import from GitHub** and connect this repository. The Space builds from the root `Dockerfile` and exposes port `7860`.

After the Space finishes building, open its **Logs** and wait for the model to download and load. Verify:
- `https://YOUR-SPACE.hf.space/health` returns JSON with status `ok`.
- `https://YOUR-SPACE.hf.space/docs` displays the API documentation.

The first model download can take several minutes. Keep the Space storage persistent if that option is available. CPU inference may be slow, and free hardware may sleep or have resource limits.

## Connect the Android debug build

In GitHub, open **Settings → Secrets and variables → Actions → New repository secret**:
- Name: `API_BASE_URL`
- Value: the Space base URL, for example `https://YOUR-SPACE.hf.space` (no trailing slash)

Then run **Actions → Android build → Run workflow**. The workflow injects this URL into the Flutter build using `--dart-define`. If the secret is empty, the app will report that the API is not configured.

## API contract

- `GET /health`
- `POST /api/v1/diagnose` with multipart field `image`
- Accepted formats: JPEG, PNG, WebP
- Maximum upload: 8 MB
- Returns top-three model labels and raw model scores.

**Security and cost note:** this prototype API is public and currently has no user authentication or abuse protection. Use it only for controlled testing; do not publish the app broadly or attach paid infrastructure until authentication, quotas, monitoring, and privacy controls are added. Do not upload confidential images.

## Existing Streamlit prototype

The original Streamlit web app remains available separately. Its entry point is `app.py`; it is not the Android REST API.

## Model limitations

The model uses a limited PlantVillage label set and may not recognize many crops, diseases, nutrient problems, pests, or real field conditions. Scores are not calibrated probabilities. Treat results as preliminary screening—not a confirmed diagnosis or pesticide recommendation. Confirm important findings with a qualified local agricultural specialist.

## Android project

The Flutter client is in `mobile/flutter_app`. See `mobile/ANDROID_NEXT_STEPS.md` for remaining release work. The current workflow creates a debug APK for testing, not a signed Google Play release.

## License

No license has been selected yet. Until one is added, reuse and redistribution permissions are not granted by an open-source license.
