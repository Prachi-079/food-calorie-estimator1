# FoodCal AI — Food Calorie Estimation Using Images

A Streamlit web app that accepts a food photo and calls the Gemini vision REST API directly using requests to estimate visible food items, portions, calories, protein, carbohydrates, fat and fibre.

## Requirements
- Python 3.10 or 3.11 recommended
- Internet connection
- Gemini API key from https://aistudio.google.com/
- GitHub account for deployment

The app uses the Gemini REST API via requests (not the google-genai Python SDK), which avoids importing the SDK's cryptography dependency. No separate food image dataset is required. Gemini analyses the uploaded image. The application does not train a custom model.

## 1. Extract the ZIP
Extract `food_calorie_estimator.zip` to a folder such as `C:\FoodCalAI`.

## 2. Open Windows Terminal
Open the extracted folder in File Explorer. Click the address bar, type `wt`, and press Enter.
Alternatively:
```powershell
cd C:\FoodCalAI
```

## 3. Create and activate a virtual environment
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
```
If PowerShell blocks activation, run this once in the current terminal:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```
If `py -3.11` is unavailable, install Python 3.11 from https://www.python.org/downloads/ and enable the PATH option, or use `py -m venv .venv`.

## 4. Install packages
Run from the project folder:
```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```
Wait for installation to finish.

## 5. Get your Gemini API key
1. Visit https://aistudio.google.com/
2. Sign in and create an API key.
3. Copy the key. Do not share it or commit it to GitHub.

## 6. Add the API key locally
Open `.streamlit/secrets.toml` in Notepad and replace `PASTE_YOUR_GEMINI_API_KEY_HERE` with your actual key:
```toml
GEMINI_API_KEY = "PASTE_YOUR_GEMINI_API_KEY_HERE"
```
Save the file. Do not upload `secrets.toml` to GitHub.

## 7. Run the website
```powershell
python -m streamlit run app.py
```
The app should open in your browser, usually at `http://localhost:8501`.
Upload a clear food image and click **Estimate nutrition**.

## 8. Deploy online using GitHub + Streamlit Community Cloud
1. Create a GitHub repository, for example `food-calorie-estimator`.
2. Upload the project files and folders from this ZIP.
3. IMPORTANT: Do NOT upload `.streamlit/secrets.toml`. `.gitignore` is configured to exclude it.
4. Open https://share.streamlit.io/ and sign in with GitHub.
5. Select **Create app**.
6. Choose your repository, branch (`main`) and main file path (`app.py`).
7. Open **Advanced settings** or the Secrets section.
8. Paste the following into Streamlit Cloud Secrets, replacing the placeholder with your real key:
```toml
GEMINI_API_KEY = "YOUR_ACTUAL_GEMINI_API_KEY"
```
9. Click **Deploy** and wait for the app to build.
10. Streamlit will provide a public `*.streamlit.app` link that you can share.

Official deployment guide: https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy

## Troubleshooting
- **`streamlit` not recognized:** use `python -m streamlit run app.py`.
- **Package installation error:** confirm the virtual environment is active and run `python -m pip install -r requirements.txt` again.
- **API key not found:** check the spelling `GEMINI_API_KEY` and the file location `.streamlit/secrets.toml`; on Streamlit Cloud, add it in app Secrets.
- **Invalid API key / permission error:** create or verify the key in Google AI Studio.
- **Quota / rate limit error:** check your API usage and limits in Google AI Studio.
- **Model not found:** confirm the model is available to your API key/project and update the model name in `app.py` if Google's model catalogue changes.
- **Image upload issue:** use JPG, JPEG, PNG or WEBP and keep the image reasonably small.

## Project limitations
- The calorie and nutrient values are visual estimates, not exact measurements.
- Image analysis cannot reliably determine hidden ingredients, exact weight, oil, sauces or cooking methods.
- Do not use the output for medical treatment, diabetes dosing, eating-disorder management or clinical nutrition decisions.
- Uploaded images are sent to the Gemini API for analysis. Review Google's current API data-use terms before uploading private images.

## Project structure
```text
food_calorie_estimator/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── .streamlit/
│   ├── config.toml
│   └── secrets.toml
└── assets/
    └── README.txt
```
