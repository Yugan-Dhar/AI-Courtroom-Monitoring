# Legal Audio Analysis System - Setup Instructions

## 📋 Overview

This system provides three different ways to use the Legal Audio Analysis frontend:

1. **`index.html`** - Full functionality with real backend API integration
2. **`live.html`** - Standalone with 10-minute loading simulation (no backend required)
3. **`demo.html`** - Instant demo with pre-loaded sample data (no backend required)

---

## 🚀 Option 1: Full Functionality (index.html + backend_api.py)

This option processes **real audio files** and generates **actual results**.

### Prerequisites

1. **Python 3.8+** installed
2. **Flask and Flask-CORS** installed
3. **All pipeline dependencies** (AssemblyAI, Groq, NLTK, etc.)

### Installation Steps

#### Step 1: Install Flask Dependencies

```bash
pip install flask flask-cors
```

#### Step 2: Verify Pipeline Dependencies

Make sure you have all the required packages from the main pipeline:

```bash
pip install openai nltk sounddevice scipy assemblyai numpy
```

#### Step 3: Set Up API Keys

Ensure your API keys are configured:
- **AssemblyAI API Key** in `Speech_to_Text/speech_text.py`
- **Groq API Key** in `Summary/diarized_summarizer.py`

### Running the System

#### Step 1: Start the Backend API

Open a terminal in the `Frontend` folder and run:

```bash
python backend_api.py
```

You should see:
```
Starting Legal Audio Analysis API on http://localhost:5000
 * Running on http://0.0.0.0:5000
```

#### Step 2: Open the Frontend

Open `index.html` in your web browser:
- **Windows**: Double-click `index.html` or right-click → Open with → Browser
- **Mac/Linux**: Open with your preferred browser

Or use a local server:
```bash
# Python 3
python -m http.server 8000

# Then open: http://localhost:8000/index.html
```

#### Step 3: Upload and Analyze

1. **Upload Audio**: Drag & drop or click to select an audio file (MP3, WAV, M4A, FLAC)
2. **Map Speakers**: Assign names/roles to detected speakers (e.g., Judge, Lawyer, Witness)
3. **Wait for Processing**: The system will:
   - Transcribe audio with speaker diarization (~2-5 minutes)
   - Generate legal summary (~1-2 minutes)
   - Detect bias (~30 seconds)
4. **View Results**: Browse through Summary, Transcript, and Bias tabs

---

## ⏱️ Option 2: 10-Minute Simulation (live.html)

This option shows the **same interface** with a **10-minute loading simulation** and displays **pre-loaded sample results**.

### No Backend Required!

Simply open `live.html` in your browser:

```bash
# Just double-click the file or open with browser
Frontend/live.html
```

### Features

- ✅ Full upload interface
- ✅ 10-minute progress bar (1% per minute)
- ✅ Real-time countdown timer
- ✅ Displays actual Audio3 results after loading
- ✅ No API keys or backend needed

### Use Case

Perfect for **demonstrations** or **testing the UI** without waiting for real processing.

---

## 🎯 Option 3: Instant Demo (demo.html)

This option shows **instant results** with **no loading time**.

### No Backend Required!

Simply open `demo.html` in your browser:

```bash
# Just double-click the file or open with browser
Frontend/demo.html
```

### Features

- ✅ Upload interface (simulated)
- ✅ Click "Start Analysis" → Instant results
- ✅ Displays actual Audio3 results
- ✅ Demo mode disclaimer shown
- ✅ No API keys or backend needed

### Use Case

Perfect for **quick previews** or **showing the interface** without any wait time.

---

## 📁 File Structure

```
Frontend/
├── index.html              # Full functionality (requires backend)
├── live.html               # 10-minute simulation (standalone)
├── demo.html               # Instant demo (standalone)
├── script.js               # JavaScript for index.html
├── styles.css              # Shared CSS for all pages
├── backend_api.py          # Flask API server
├── uploads/                # Uploaded audio files (created automatically)
└── SETUP_INSTRUCTIONS.md   # This file
```

---

## 🔧 Troubleshooting

### Backend API Issues

**Problem**: `Connection refused` or `Failed to fetch`

**Solution**:
1. Make sure `backend_api.py` is running
2. Check that it's running on `http://localhost:5000`
3. Check browser console for CORS errors

**Problem**: `Transcription failed`

**Solution**:
1. Verify AssemblyAI API key is set
2. Check audio file format (MP3, WAV, M4A, FLAC)
3. Check file size (max 500MB)

**Problem**: `Summarization failed`

**Solution**:
1. Verify Groq API key is set
2. Check that transcript was generated successfully

### Frontend Issues

**Problem**: Styles not loading

**Solution**:
- Make sure `styles.css` is in the same folder
- Check browser console for 404 errors

**Problem**: JavaScript not working

**Solution**:
- For `index.html`: Make sure `script.js` is in the same folder
- For `live.html` and `demo.html`: JavaScript is embedded, should work automatically

---

## 🎨 Customization

### Changing Colors

Edit `styles.css` and modify the CSS variables:

```css
:root {
    --primary-color: #7c3aed;  /* Purple theme */
    --success-color: #10b981;
    --danger-color: #ef4444;
    /* ... */
}
```

### Changing Loading Time (live.html)

Edit `live.html` line ~520:

```javascript
const totalDuration = 600; // 10 minutes in seconds
const updateInterval = 6000; // Update every 6 seconds
```

---

## 📊 API Endpoints (for developers)

If you want to integrate with the backend API:

- `POST /api/transcribe` - Upload and transcribe audio
- `POST /api/map-speakers` - Map speaker labels to names
- `POST /api/summarize` - Generate legal summary
- `POST /api/detect-bias` - Detect bias in transcript
- `POST /api/analyze-complete` - Run complete pipeline
- `GET /api/health` - Health check

---

## ✅ Summary

| Feature | index.html | live.html | demo.html |
|---------|-----------|-----------|-----------|
| Real Processing | ✅ Yes | ❌ No | ❌ No |
| Backend Required | ✅ Yes | ❌ No | ❌ No |
| API Keys Required | ✅ Yes | ❌ No | ❌ No |
| Loading Time | Real (~5-10 min) | Simulated (10 min) | Instant |
| Results | Real | Sample | Sample |
| Use Case | Production | Demo/Testing | Quick Preview |

---

## 🆘 Support

For issues or questions:
1. Check the troubleshooting section above
2. Verify all dependencies are installed
3. Check the browser console for errors
4. Check the backend terminal for error messages

