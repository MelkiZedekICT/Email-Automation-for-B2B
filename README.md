# Export Automation System (API 3)

A complete, end-to-end automation pipeline for discovering B2B export buyers (specifically for "Singing Bowls"), classifying them using Gemini AI, and executing automated Gmail outreach campaigns.

This project fulfills the requirements for the API 3 Export Automation internship assessment, providing a professional, well-organized, and highly capable system.

## 🌟 Features

1. **Buyer Discovery Module**: Multi-source scraping adapters (Google, Facebook, LinkedIn, B2B Directories) to find target buyers.
2. **AI Classification**: Integrates Google's Gemini 2.0 Flash to automatically segment emails into "Business" and "Individual" lists, ensuring high-quality B2B outreach.
3. **Automated Outreach**: Gmail-based SMTP dispatch with auto-reconnection, MIME attachments (for company presentations), and strict deduplication (preventing duplicate sends).
4. **Professional Dashboard**: A clean, high-density SaaS interface built with Flask to manage leads, launch campaigns, and monitor analytics.
5. **Detailed Analytics**: Track delivery rates, failed sends, and export logs via interactive reports and downloadable CSVs.

## 📂 Navigation Guide for Judges

To quickly evaluate the codebase, please refer to the following key modules:

```text
export-automation/
├── main.py                 # Core routing & application entry point
├── config.py               # Global environment configuration
├── classification/         
│   └── ai_classifier.py    # → The AI API Integration (Gemini segmenting logic)
├── outreach/               
│   └── gmail_sender.py     # → The Automated Email Dispatcher (SMTP, Attachments)
├── search/                 
│   └── google_search.py    # → The Buyer Discovery Scrapers (Part 1 requirements)
├── logging_module/         # CSV database layer & file I/O operations
├── validation/             # Regex & email quality gating
├── templates/              # HTML views (dashboard, upload, send, etc.)
└── static/                 # Clean, minimal CSS architecture
```

## 🚀 Quickstart

### 1. Installation

Requires Python 3.10+.

```bash
git clone <your-repo-url>
cd export-automation
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configuration

Copy the example environment file and fill in your keys:

```bash
cp .env.example .env
```

Alternatively, you can configure your **Gmail App Password** and **Gemini API Key** directly in the app's Settings page via the UI.

### 3. Run the App

```bash
python main.py
```

The app will be available at `http://127.0.0.1:5000`.

## 💼 How to Use

1. **Upload Leads**: Navigate to the **Upload Leads** page and upload a CSV of raw buyer data.
2. **AI Classify**: Navigate to the **AI Classify** page and run the classification engine. Gemini will intelligently split your leads into Business and Individual cohorts.
3. **Send Campaign**: Navigate to the **Send Campaign** page, draft your email, select your audience (e.g., Business Only), and launch the campaign. The system will auto-attach the company presentation and ensure no duplicates are emailed.
4. **View Reports**: Check the **Reports** page to monitor delivery success rates and export campaign logs.

## 🎨 Design System

The user interface was built to emulate professional enterprise software (e.g., Stripe, Linear):
- **Aesthetic**: Matte Dark theme with high-contrast data presentation.
- **Typography**: Clean, readable `Inter` font for UI elements and `JetBrains Mono` for data points.
- **Responsiveness**: Fully functional on both desktop and mobile devices without sacrificing data density.

## 📄 License

This project is open-source and available under the MIT License.
