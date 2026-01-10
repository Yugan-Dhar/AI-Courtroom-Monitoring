// DOM Elements
const uploadArea = document.getElementById('uploadArea');
const fileInput = document.getElementById('fileInput');
const chooseFileBtn = document.getElementById('chooseFileBtn');
const fileName = document.getElementById('fileName');
const startAnalysisBtn = document.getElementById('startAnalysisBtn');
const uploadSection = document.getElementById('uploadSection');
const resultsSection = document.getElementById('resultsSection');
const progressSection = document.getElementById('progressSection');
const progressFill = document.getElementById('progressFill');
const progressText = document.getElementById('progressText');
const speakerMapping = document.getElementById('speakerMapping');
const speakerInputs = document.getElementById('speakerInputs');

let selectedFile = null;
let speakerMappings = {};

// File Upload Handlers
chooseFileBtn.addEventListener('click', () => {
    fileInput.click();
});

fileInput.addEventListener('change', (e) => {
    handleFileSelect(e.target.files[0]);
});

uploadArea.addEventListener('dragover', (e) => {
    e.preventDefault();
    uploadArea.classList.add('dragover');
});

uploadArea.addEventListener('dragleave', () => {
    uploadArea.classList.remove('dragover');
});

uploadArea.addEventListener('drop', (e) => {
    e.preventDefault();
    uploadArea.classList.remove('dragover');
    handleFileSelect(e.dataTransfer.files[0]);
});

function handleFileSelect(file) {
    if (!file) return;
    
    const validTypes = ['audio/mpeg', 'audio/wav', 'audio/x-m4a', 'audio/flac'];
    const maxSize = 500 * 1024 * 1024; // 500MB
    
    if (!validTypes.includes(file.type) && !file.name.match(/\.(mp3|wav|m4a|flac)$/i)) {
        alert('Please select a valid audio file (MP3, WAV, M4A, or FLAC)');
        return;
    }
    
    if (file.size > maxSize) {
        alert('File size exceeds 500MB limit');
        return;
    }
    
    selectedFile = file;
    fileName.textContent = file.name;
    startAnalysisBtn.disabled = false;
}

// Start Analysis
startAnalysisBtn.addEventListener('click', async () => {
    if (!selectedFile) return;
    
    // Show progress
    progressSection.style.display = 'block';
    startAnalysisBtn.disabled = true;
    
    try {
        await runAnalysis();
    } catch (error) {
        console.error('Analysis failed:', error);
        alert('Analysis failed: ' + error.message);
        progressSection.style.display = 'none';
        startAnalysisBtn.disabled = false;
    }
});

async function runAnalysis() {
    // Step 1: Upload and transcribe
    updateProgress(10, 'Uploading audio file...');
    
    const formData = new FormData();
    formData.append('audio', selectedFile);
    
    try {
        // Call backend API for transcription
        updateProgress(30, 'Transcribing audio with speaker diarization...');
        
        const transcriptResponse = await fetch('http://localhost:5000/api/transcribe', {
            method: 'POST',
            body: formData
        });
        
        if (!transcriptResponse.ok) {
            throw new Error('Transcription failed');
        }
        
        const transcriptData = await transcriptResponse.json();
        
        // Step 2: Show speaker mapping
        if (transcriptData.speakers && transcriptData.speakers.length > 0) {
            showSpeakerMapping(transcriptData.speakers);
            updateProgress(40, 'Please map speakers to their roles...');
            
            // Wait for user to complete speaker mapping
            await waitForSpeakerMapping();
        }
        
        // Step 3: Generate summary
        updateProgress(60, 'Generating legal summary...');
        
        const summaryResponse = await fetch('http://localhost:5000/api/summarize', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                transcript_file: transcriptData.transcript_file,
                speaker_mappings: speakerMappings
            })
        });
        
        if (!summaryResponse.ok) {
            throw new Error('Summarization failed');
        }
        
        const summaryData = await summaryResponse.json();
        
        // Step 4: Detect bias
        updateProgress(80, 'Analyzing for bias...');
        
        const biasResponse = await fetch('http://localhost:5000/api/detect-bias', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                transcript_file: transcriptData.transcript_file
            })
        });
        
        if (!biasResponse.ok) {
            throw new Error('Bias detection failed');
        }
        
        const biasData = await biasResponse.json();
        
        // Step 5: Display results
        updateProgress(100, 'Analysis complete!');
        
        setTimeout(() => {
            displayResults(transcriptData, summaryData, biasData);
        }, 500);
        
    } catch (error) {
        throw error;
    }
}

function showSpeakerMapping(speakers) {
    speakerMapping.style.display = 'block';
    speakerInputs.innerHTML = '';
    
    speakers.forEach(speaker => {
        const div = document.createElement('div');
        div.className = 'speaker-input-group';
        div.innerHTML = `
            <label>Speaker ${speaker}:</label>
            <input type="text" 
                   id="speaker-${speaker}" 
                   placeholder="Enter name or role (e.g., Judge, Lawyer, Witness)"
                   data-speaker="${speaker}">
        `;
        speakerInputs.appendChild(div);
    });
    
    // Add continue button
    const continueBtn = document.createElement('button');
    continueBtn.className = 'choose-file-btn';
    continueBtn.textContent = 'Continue with Analysis';
    continueBtn.style.marginTop = '1rem';
    continueBtn.onclick = () => {
        // Collect speaker mappings
        speakers.forEach(speaker => {
            const input = document.getElementById(`speaker-${speaker}`);
            speakerMappings[speaker] = input.value.trim() || speaker;
        });
        speakerMapping.style.display = 'none';
        // Resolve the promise
        if (window.speakerMappingResolve) {
            window.speakerMappingResolve();
        }
    };
    speakerInputs.appendChild(continueBtn);
}

function waitForSpeakerMapping() {
    return new Promise((resolve) => {
        window.speakerMappingResolve = resolve;
    });
}

function updateProgress(percent, text) {
    progressFill.style.width = percent + '%';
    progressText.textContent = text;
}

function displayResults(transcriptData, summaryData, biasData) {
    // Hide upload section, show results
    uploadSection.style.display = 'none';
    resultsSection.style.display = 'block';
    
    // Populate summary tab
    populateSummary(summaryData);
    
    // Populate transcript tab
    populateTranscript(transcriptData);
    
    // Populate bias tab
    populateBias(biasData);
}

function populateSummary(data) {
    // Parse the summary data
    const summary = data.summary || {};
    
    document.getElementById('caseOverview').textContent = summary.overview || 'No overview available';
    document.getElementById('factsText').textContent = summary.facts || 'No facts available';
    document.getElementById('issuesText').textContent = summary.issues || 'No issues available';
    document.getElementById('decisionText').textContent = summary.decision || 'No decision available';
    
    // Key arguments
    const argumentsList = document.getElementById('keyArguments');
    argumentsList.innerHTML = '';
    if (summary.arguments && summary.arguments.length > 0) {
        summary.arguments.forEach(arg => {
            const li = document.createElement('li');
            li.textContent = arg;
            argumentsList.appendChild(li);
        });
    }
}

function populateTranscript(data) {
    const container = document.getElementById('transcriptContent');
    container.innerHTML = '';
    
    if (data.transcript && data.transcript.length > 0) {
        data.transcript.forEach(line => {
            const div = document.createElement('div');
            div.className = 'transcript-line';
            div.innerHTML = `
                <div class="speaker-label">${line.speaker}</div>
                <div class="speaker-text">${line.text}</div>
            `;
            container.appendChild(div);
        });
    }
}

function populateBias(data) {
    // Summary stats
    const summaryDiv = document.getElementById('biasSummary');
    summaryDiv.innerHTML = `
        <div class="bias-stat">
            <div class="bias-stat-value">${data.total_detections || 0}</div>
            <div class="bias-stat-label">Total Detections</div>
        </div>
        <div class="bias-stat">
            <div class="bias-stat-value">${data.high_priority || 0}</div>
            <div class="bias-stat-label">High Priority</div>
        </div>
        <div class="bias-stat">
            <div class="bias-stat-value">${data.medium_priority || 0}</div>
            <div class="bias-stat-label">Medium Priority</div>
        </div>
        <div class="bias-stat">
            <div class="bias-stat-value">${data.low_priority || 0}</div>
            <div class="bias-stat-label">Low Priority</div>
        </div>
    `;
    
    // Detailed detections
    const detailsDiv = document.getElementById('biasDetails');
    detailsDiv.innerHTML = '';
    
    if (data.detections && data.detections.length > 0) {
        data.detections.forEach(detection => {
            const div = document.createElement('div');
            div.className = `bias-item ${detection.severity}`;
            div.innerHTML = `
                <strong>${detection.speaker}</strong> - ${detection.bias_type}<br>
                <em>"${detection.text}"</em><br>
                <small>Confidence: ${(detection.confidence * 100).toFixed(1)}% | Recommendation: ${detection.recommendation}</small>
            `;
            detailsDiv.appendChild(div);
        });
    } else {
        detailsDiv.innerHTML = '<p style="color: var(--success-color); text-align: center; padding: 2rem;">✓ No bias detected - proceedings appear neutral and professional</p>';
    }
}

// Tab switching
document.querySelectorAll('.tab-btn').forEach(btn => {
    btn.addEventListener('click', () => {
        const tabName = btn.dataset.tab;
        
        // Update active tab button
        document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        
        // Update active tab content
        document.querySelectorAll('.tab-content').forEach(content => {
            content.classList.remove('active');
        });
        document.getElementById(tabName + 'Tab').classList.add('active');
    });
});

// Download report
document.getElementById('downloadReportBtn').addEventListener('click', () => {
    // Generate and download PDF report
    alert('Download functionality will be implemented with backend support');
});

// New analysis
document.getElementById('newAnalysisBtn').addEventListener('click', () => {
    location.reload();
});

