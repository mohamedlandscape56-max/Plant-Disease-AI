# Plant Disease AI — Android app roadmap

Product decision: no advertising. Prepare optional subscriptions for a future release.

## Monetization
- Launch with a useful free tier and no ads.
- Premium subscription may later unlock higher diagnosis quotas, history, PDF reports, and advanced analysis.
- Do not implement billing until entitlement rules, pricing, refund/cancellation handling, and privacy terms are defined.
- For Android digital features, integrate Google Play Billing and validate purchase tokens server-side; never trust client-only entitlement flags.

## Native client prerequisites
The existing Streamlit app is a web interface, not a stable REST API. Build a Flutter Android client and expose a secure inference API first.

## Privacy by design
- Clearly disclose when images are uploaded and how long they are retained.
- Avoid retaining uploaded plant images by default unless the user explicitly opts in.
- Do not embed private API keys in the APK.
- Provide a privacy policy and accurate Google Play Data safety declarations.

## Planned tiers (illustrative; not final pricing)
- Free: modest daily image diagnosis quota, camera/gallery, basic result.
- Premium: larger quota, saved history, exportable reports, enhanced analysis.
- No ads in either tier.

## Release checklist
- Flutter app, Arabic RTL and English localization
- Camera/gallery permissions and device testing
- Secure API, upload validation, rate limiting
- Google Play Billing integration and server-side purchase validation when subscriptions launch
- Privacy policy, Data safety, signed AAB, internal/closed testing, store listing
