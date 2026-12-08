# Plant Disease AI inference API

The Flutter client expects `POST /api/v1/diagnose` with multipart field `image`, returning JSON:
`{"predictions":[{"label":"...","score":0.0}],"model_version":"...","disclaimer":"..."}`.

This endpoint is a separate service from the Streamlit UI. It must be deployed to a Python hosting service before the Android client can diagnose images. Set `API_BASE_URL` at Flutter build/run time. The model currently used by Streamlit may be reused, but this API has not yet been deployed or load-tested.

Security requirements before public release: HTTPS, strict upload size/type validation, rate limiting, no image retention by default, monitoring, and a privacy policy.
