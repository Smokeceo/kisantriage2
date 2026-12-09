# KisanTriage
Updated source: light editorial design, browser speech recognition for crop selection, and optional existing voice API for browsers without native recognition. Native recognition may require internet and microphone permission. Crop assessment remains a mock demo by default.

## Deploy
Copy these files into your repository (including .github), commit and push to main. In GitHub Settings > Pages, select GitHub Actions as the source. The workflow builds and deploys the app. The old docs build is intentionally omitted to avoid deploying stale code.

## Local
cd apps/web; npm ci; npm run dev. Open localhost in Chrome or Edge. Select a language, open Scan, tap Talk instead, allow microphone and say a crop name. Test manual selection too. For an optional backend set VITE_API_URL before building; use HTTPS and configure CORS. No API keys in frontend.

Build and live microphone testing were not completed in the editing environment because npm dependencies could not be retrieved. Verify the Actions build and test on your device.
