# Publish the KisanTriage demo on Netlify

## Important scope
This is a **public presentation demo**, not a farmer-facing diagnostic service. It uses mock analysis and does not deploy the experimental research models, the backend, or unreviewed question bank. Weather is fetched separately from Open-Meteo when available. No claims of diagnosis, treatment, actual expert referral, voice assistance, or verified scheme decisions should be made about this version.

## Publish
1. Download `kisantriage-public-demo.zip` and extract it to a folder on your computer. The folder must contain `index.html` directly, alongside `assets`, `img`, `manifest.webmanifest` and `sw.js`.
2. Sign in to your Netlify account and open the **Sites / Projects** dashboard. Choose the option to deploy a site by dragging and dropping a folder. Netlify's interface wording may change.
3. Drag the extracted folder containing `index.html` to the deployment area. Wait until Netlify confirms deployment, then open the generated HTTPS URL. You may change the site name in Netlify's settings.
4. Verify the welcome screen and demo badge. Select a crop, confirm it, choose a growth stage and select a photo; confirm that questions appear and the result says assessment is unavailable. Open Weather and check the source and timestamp, or the unavailable message when offline.
5. Share the URL as a **demonstration only**. Do not enter confidential information or use the result for crop-treatment or insurance decisions.

## Updating
Changes to the source require a new build. From `apps/web`, run `npm ci`, then `VITE_MOCK=true npm run build`. Upload the contents of `dist` as a new deployment. `dist` is generated and is not saved in the workspace snapshot; the ZIP is the preserved deployable artifact. Existing clients may need a refresh after a service worker update.

## Boundaries
- No account, credentials or API key is included in the ZIP. Never add an API key to frontend files.
- The demo is not connected to the experimental session backend or model. There is no real diagnosis or expert handoff.
- Open-Meteo is an external service; check its applicable terms before real deployment. Weather uses approximate pilot coordinates and is not an IMD advisory.
- Offline operation requires an initial online visit to install cached assets. Weather requires connectivity.
- Accessibility, localisation, voice-only completion and Lighthouse performance targets have not been formally verified.
- Public hosting is not yet complete: the owner must upload the package and supply the resulting URL.
