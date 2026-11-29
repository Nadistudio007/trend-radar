# Trend Radar — publish package

## Included
- `app.py`: Streamlit dashboard
- `pages/1_Terms_of_Service.py`: Terms page
- `pages/2_Privacy_Policy.py`: Privacy page
- `requirements.txt`: dependencies

## Publish
1. Create a GitHub account and a **public** repository named `trend-radar`.
2. Upload all files and folders from this package to the repository root.
3. Sign in at https://share.streamlit.io/ and connect GitHub.
4. Create app → select repository `trend-radar`, branch `main`, file `app.py`.
5. Deploy. Streamlit will assign a `*.streamlit.app` URL.
6. Open the deployed app and click the Terms of Service and Privacy Policy links to verify both pages work.

## Important
The current app analyzes user-supplied CSV datasets. It does not automatically fetch TikTok trends. Do not describe it as a live TikTok data collector until an authorized data provider/API has actually been integrated and tested.

The legal pages are starter templates, not legal advice. Replace the contact section with a real service-operator contact method and update the policy if data practices change. TikTok's app review requires a fully developed externally-facing website with active policy links; deployment alone does not guarantee approval.
