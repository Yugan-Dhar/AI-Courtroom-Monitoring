"""
Flask Backend API for Legal Audio Analysis System
Connects the frontend with the existing pipeline modules
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import sys
import subprocess
import json
import re
import csv
from werkzeug.utils import secure_filename

# Add parent directory to path to import pipeline modules
parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(parent_dir)

app = Flask(__name__)
CORS(app)  # Enable CORS for frontend communication

# Configuration
UPLOAD_FOLDER = os.path.join(parent_dir, 'Frontend', 'uploads')
OUTPUT_FOLDER = os.path.join(parent_dir, 'Speech_to_Text')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Paths to pipeline scripts
SPEECH_TO_TEXT_SCRIPT = os.path.join(parent_dir, 'Speech_to_Text', 'speech_text.py')
SUMMARY_SCRIPT = os.path.join(parent_dir, 'Summary', 'diarized_summarizer.py')
BIAS_SCRIPT = os.path.join(parent_dir, 'Bias', 'refined_bias_detector.py')
SUMMARIES_CSV = os.path.join(parent_dir, 'Speech_to_Text', 'summaries_output.csv')


@app.route('/api/transcribe', methods=['POST'])
def transcribe_audio():
    """
    Endpoint to transcribe audio file with speaker diarization
    """
    try:
        if 'audio' not in request.files:
            return jsonify({'error': 'No audio file provided'}), 400

        audio_file = request.files['audio']
        if audio_file.filename == '':
            return jsonify({'error': 'No file selected'}), 400

        # Save uploaded file
        audio_filename = secure_filename(audio_file.filename)
        audio_path = os.path.join(UPLOAD_FOLDER, audio_filename)
        audio_file.save(audio_path)

        # Generate output transcript path (save in Speech_to_Text folder)
        base_name = os.path.splitext(audio_filename)[0]
        transcript_filename = f"diarized_transcript_{base_name}.txt"
        transcript_path = os.path.join(OUTPUT_FOLDER, transcript_filename)

        # Run speech-to-text script
        print(f"Running transcription: {SPEECH_TO_TEXT_SCRIPT} {audio_path}")
        result = subprocess.run(
            [sys.executable, SPEECH_TO_TEXT_SCRIPT, audio_path],
            capture_output=True,
            text=True,
            encoding='utf-8',
            errors='replace',
            cwd=parent_dir
        )

        print(f"Transcription stdout: {result.stdout}")
        print(f"Transcription stderr: {result.stderr}")

        if result.returncode != 0:
            return jsonify({'error': f'Transcription failed: {result.stderr}'}), 500

        # The script generates the file automatically, find it
        # Look for the most recent diarized_transcript file
        if not os.path.exists(transcript_path):
            # Try to find any diarized transcript file
            for file in os.listdir(OUTPUT_FOLDER):
                if file.startswith('diarized_transcript_') and file.endswith('.txt'):
                    transcript_path = os.path.join(OUTPUT_FOLDER, file)
                    break

        if not os.path.exists(transcript_path):
            return jsonify({'error': 'Transcript file not generated'}), 500

        # Read transcript and extract speakers
        speakers = set()
        transcript_lines = []

        with open(transcript_path, 'r', encoding='utf-8', errors='replace') as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                # Match pattern <spk:X> text
                match = re.match(r'<spk:([A-Z])>\s*(.*)', line)
                if match:
                    speaker = match.group(1)
                    text = match.group(2)
                    speakers.add(speaker)
                    transcript_lines.append({
                        'speaker': f'Speaker {speaker}',
                        'text': text
                    })

        return jsonify({
            'success': True,
            'transcript_file': transcript_path,
            'speakers': sorted(list(speakers)),
            'transcript': transcript_lines
        })

    except Exception as e:
        print(f"Error in transcribe_audio: {str(e)}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/map-speakers', methods=['POST'])
def map_speakers():
    """
    Apply speaker mappings to transcript
    """
    try:
        data = request.json
        transcript_file = data.get('transcript_file')
        mappings = data.get('speaker_mappings', {})

        if not transcript_file or not os.path.exists(transcript_file):
            return jsonify({'error': 'Transcript file not found'}), 400

        # Create mapped transcript
        mapped_filename = transcript_file.replace('.txt', '_mapped.txt')

        print(f"Mapping speakers: {mappings}")
        print(f"Input file: {transcript_file}")
        print(f"Output file: {mapped_filename}")

        with open(transcript_file, 'r', encoding='utf-8', errors='replace') as fin, \
             open(mapped_filename, 'w', encoding='utf-8', errors='replace') as fout:
            for line in fin:
                modified_line = line
                # Replace speaker labels with mapped names
                for speaker, role in mappings.items():
                    # Handle both "Speaker X" and just "X" formats
                    speaker_letter = speaker.replace('Speaker ', '').strip()
                    modified_line = re.sub(
                        rf'<spk:{speaker_letter}>',
                        f'<spk:{role}>',
                        modified_line
                    )
                fout.write(modified_line)

        return jsonify({
            'success': True,
            'mapped_file': mapped_filename
        })

    except Exception as e:
        print(f"Error in map_speakers: {str(e)}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/summarize', methods=['POST'])
def summarize_transcript():
    """
    Generate legal summary from transcript
    """
    try:
        data = request.json
        transcript_file = data.get('transcript_file')
        speaker_mappings = data.get('speaker_mappings', {})

        if not transcript_file:
            return jsonify({'error': 'No transcript file provided'}), 400

        # Apply speaker mappings if provided
        if speaker_mappings:
            # Create mapped file
            mapped_filename = transcript_file.replace('.txt', '_mapped.txt')

            with open(transcript_file, 'r', encoding='utf-8', errors='replace') as fin, \
                 open(mapped_filename, 'w', encoding='utf-8', errors='replace') as fout:
                for line in fin:
                    modified_line = line
                    for speaker, role in speaker_mappings.items():
                        speaker_letter = speaker.replace('Speaker ', '').strip()
                        modified_line = re.sub(
                            rf'<spk:{speaker_letter}>',
                            f'<spk:{role}>',
                            modified_line
                        )
                    fout.write(modified_line)

            transcript_file = mapped_filename

        print(f"Running summarization on: {transcript_file}")

        # Run summarization script
        result = subprocess.run(
            [sys.executable, SUMMARY_SCRIPT, transcript_file],
            capture_output=True,
            text=True,
            encoding='utf-8',
            errors='replace',
            cwd=parent_dir
        )

        print(f"Summarization stdout: {result.stdout}")
        print(f"Summarization stderr: {result.stderr}")

        if result.returncode != 0:
            return jsonify({'error': f'Summarization failed: {result.stderr}'}), 500

        # Read summary from CSV
        if not os.path.exists(SUMMARIES_CSV):
            return jsonify({'error': 'Summary file not found'}), 500

        # Parse summary
        summary_data = parse_summary_csv(SUMMARIES_CSV)

        return jsonify({
            'success': True,
            'summary': summary_data
        })

    except Exception as e:
        print(f"Error in summarize_transcript: {str(e)}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/detect-bias', methods=['POST'])
def detect_bias():
    """
    Detect bias in transcript
    """
    try:
        data = request.json
        transcript_file = data.get('transcript_file')

        # Use mapped file if it exists
        if transcript_file and '_mapped.txt' not in transcript_file:
            mapped_file = transcript_file.replace('.txt', '_mapped.txt')
            if os.path.exists(mapped_file):
                transcript_file = mapped_file

        if not transcript_file or not os.path.exists(transcript_file):
            return jsonify({'error': 'Transcript file not found'}), 400

        # Generate bias report path in Bias folder
        bias_folder = os.path.join(parent_dir, 'Bias')
        bias_report_path = os.path.join(bias_folder, 'bias_report.txt')

        print(f"Running bias detection on: {transcript_file}")
        print(f"Output will be saved to: {bias_report_path}")

        # Run bias detection script
        result = subprocess.run(
            [sys.executable, BIAS_SCRIPT, transcript_file, bias_report_path],
            capture_output=True,
            text=True,
            encoding='utf-8',
            errors='replace',
            cwd=parent_dir
        )

        print(f"Bias detection stdout: {result.stdout}")
        print(f"Bias detection stderr: {result.stderr}")

        if result.returncode != 0:
            return jsonify({'error': f'Bias detection failed: {result.stderr}'}), 500

        # Parse bias report
        bias_data = parse_bias_report(bias_report_path)

        return jsonify({
            'success': True,
            **bias_data
        })

    except Exception as e:
        print(f"Error in detect_bias: {str(e)}")
        return jsonify({'error': str(e)}), 500


def parse_summary_csv(csv_path):
    """
    Parse the summary CSV and extract structured data
    """
    try:
        with open(csv_path, 'r', encoding='utf-8', errors='replace') as f:
            reader = csv.DictReader(f)
            row = next(reader)  # Get first row (latest summary)

            rr_summary = row.get('rr_summary', '')
            full_summary = row.get('full_summary', '')

            print(f"RR Summary length: {len(rr_summary)}")
            print(f"Full Summary length: {len(full_summary)}")

            # Extract sections from RR summary
            facts_match = re.search(r'### Facts\s+(.*?)(?=###|====)', rr_summary, re.DOTALL)
            issues_match = re.search(r'### Issues\s+(.*?)(?=###|====)', rr_summary, re.DOTALL)
            decision_match = re.search(r'### Decision\s+(.*?)(?=====|$)', rr_summary, re.DOTALL)

            # Extract overview from full summary - remove the header markers
            overview_text = full_summary
            # Remove the ==== markers
            overview_text = re.sub(r'={4,}.*?={4,}\s*', '', overview_text, flags=re.DOTALL)
            overview_text = overview_text.strip()

            # If still has markers, try another pattern
            if '====' in overview_text:
                overview_match = re.search(r'====.*?====\s+(.*?)(?=====|$)', full_summary, re.DOTALL)
                if overview_match:
                    overview_text = overview_match.group(1).strip()

            # Extract key points for arguments
            arguments = extract_arguments(rr_summary + '\n' + full_summary)

            return {
                'overview': overview_text if overview_text else full_summary.strip(),
                'facts': facts_match.group(1).strip() if facts_match else rr_summary,
                'issues': issues_match.group(1).strip() if issues_match else '',
                'decision': decision_match.group(1).strip() if decision_match else '',
                'arguments': arguments
            }
    except Exception as e:
        print(f"Error parsing summary: {e}")
        import traceback
        traceback.print_exc()
        return {
            'overview': 'Error parsing summary',
            'facts': '',
            'issues': '',
            'decision': '',
            'arguments': []
        }


def extract_arguments(summary_text):
    """
    Extract key arguments from summary
    """
    # Look for bullet points or numbered lists
    bullet_pattern = r'[•\-\*]\s+(.+?)(?=\n|$)'
    matches = re.findall(bullet_pattern, summary_text)

    # If no bullet points, extract sentences with key legal terms
    if not matches:
        key_terms = ['court', 'judge', 'lawyer', 'evidence', 'testimony', 'ruling', 'decision', 'case']
        sentences = re.split(r'[.!?]+', summary_text)
        matches = [s.strip() for s in sentences if any(term in s.lower() for term in key_terms) and len(s.strip()) > 20]

    return matches[:5]  # Return top 5 arguments


def parse_bias_report(report_path):
    """
    Parse the bias detection report
    """
    try:
        with open(report_path, 'r', encoding='utf-8', errors='replace') as f:
            content = f.read()

        print(f"Bias report content length: {len(content)}")

        # Extract total detections
        total_match = re.search(r'Total Detections:\s+(\d+)', content)
        total_detections = int(total_match.group(1)) if total_match else 0

        # Extract priority breakdown
        priority_match = re.search(r"Priority Breakdown:\s+\{([^}]+)\}", content)
        priorities = {'high': 0, 'medium': 0, 'low': 0}
        if priority_match:
            priority_str = priority_match.group(1)
            high_match = re.search(r"'high':\s+(\d+)", priority_str)
            medium_match = re.search(r"'medium':\s+(\d+)", priority_str)
            low_match = re.search(r"'low':\s+(\d+)", priority_str)

            if high_match:
                priorities['high'] = int(high_match.group(1))
            if medium_match:
                priorities['medium'] = int(medium_match.group(1))
            if low_match:
                priorities['low'] = int(low_match.group(1))

        # Extract individual detections
        detections = []
        detection_pattern = r'Detection #(\d+):(.*?)(?=Detection #|\Z)'
        detection_matches = re.findall(detection_pattern, content, re.DOTALL)

        for det_num, det_content in detection_matches:
            # Extract details from each detection
            text_match = re.search(r'Text:\s*"([^"]+)"', det_content)
            speaker_match = re.search(r'Speaker:\s*([^\n]+)', det_content)
            bias_type_match = re.search(r'Bias Type:\s*([^\n]+)', det_content)
            confidence_match = re.search(r'Confidence:\s*([\d.]+)', det_content)
            priority_match = re.search(r'Priority:\s*(\w+)', det_content)

            if text_match:
                detections.append({
                    'number': int(det_num),
                    'text': text_match.group(1).strip(),
                    'speaker': speaker_match.group(1).strip() if speaker_match else 'Unknown',
                    'bias_type': bias_type_match.group(1).strip() if bias_type_match else 'Unknown',
                    'confidence': float(confidence_match.group(1)) if confidence_match else 0.0,
                    'severity': priority_match.group(1).lower() if priority_match else 'low',
                    'recommendation': 'Review recommended'
                })

        return {
            'total_detections': total_detections,
            'high_priority': priorities['high'],
            'medium_priority': priorities['medium'],
            'low_priority': priorities['low'],
            'detections': detections
        }

    except Exception as e:
        print(f"Error parsing bias report: {e}")
        import traceback
        traceback.print_exc()
        return {
            'total_detections': 0,
            'high_priority': 0,
            'medium_priority': 0,
            'low_priority': 0,
            'detections': []
        }


@app.route('/api/health', methods=['GET'])
def health_check():
    """
    Health check endpoint
    """
    return jsonify({
        'status': 'ok',
        'message': 'Legal Audio Analysis API is running'
    })


@app.route('/api/analyze-complete', methods=['POST'])
def analyze_complete():
    """
    Complete analysis pipeline - transcribe, map speakers, summarize, and detect bias
    """
    try:
        if 'audio' not in request.files:
            return jsonify({'error': 'No audio file provided'}), 400

        audio_file = request.files['audio']
        speaker_mappings = request.form.get('speaker_mappings', '{}')
        speaker_mappings = json.loads(speaker_mappings) if speaker_mappings else {}

        # Step 1: Transcribe
        print("Step 1: Transcribing audio...")
        transcript_result = transcribe_audio()
        if isinstance(transcript_result, tuple) and transcript_result[1] != 200:
            return transcript_result

        transcript_data = transcript_result.json if hasattr(transcript_result, 'json') else transcript_result
        transcript_file = transcript_data.get('transcript_file')

        # Step 2: Map speakers if provided
        if speaker_mappings:
            print(f"Step 2: Mapping speakers: {speaker_mappings}")
            mapped_file = transcript_file.replace('.txt', '_mapped.txt')
            with open(transcript_file, 'r', encoding='utf-8', errors='replace') as fin, \
                 open(mapped_file, 'w', encoding='utf-8', errors='replace') as fout:
                for line in fin:
                    modified_line = line
                    for speaker, role in speaker_mappings.items():
                        speaker_letter = speaker.replace('Speaker ', '').strip()
                        modified_line = re.sub(
                            rf'<spk:{speaker_letter}>',
                            f'<spk:{role}>',
                            modified_line
                        )
                    fout.write(modified_line)
            transcript_file = mapped_file

        # Step 3: Summarize
        print("Step 3: Generating summary...")
        summary_result = subprocess.run(
            [sys.executable, SUMMARY_SCRIPT, transcript_file],
            capture_output=True,
            text=True,
            encoding='utf-8',
            errors='replace',
            cwd=parent_dir
        )

        if summary_result.returncode != 0:
            return jsonify({'error': f'Summarization failed: {summary_result.stderr}'}), 500

        summary_data = parse_summary_csv(SUMMARIES_CSV)

        # Step 4: Detect bias
        print("Step 4: Detecting bias...")
        bias_folder = os.path.join(parent_dir, 'Bias')
        bias_report_path = os.path.join(bias_folder, 'bias_report.txt')

        bias_result = subprocess.run(
            [sys.executable, BIAS_SCRIPT, transcript_file, bias_report_path],
            capture_output=True,
            text=True,
            encoding='utf-8',
            errors='replace',
            cwd=parent_dir
        )

        if bias_result.returncode != 0:
            return jsonify({'error': f'Bias detection failed: {bias_result.stderr}'}), 500

        bias_data = parse_bias_report(bias_report_path)

        return jsonify({
            'success': True,
            'transcript': transcript_data.get('transcript', []),
            'summary': summary_data,
            'bias': bias_data
        })

    except Exception as e:
        print(f"Error in analyze_complete: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    print("Starting Legal Audio Analysis API on http://localhost:5000")
    print(f"Parent directory: {parent_dir}")
    print(f"Upload folder: {UPLOAD_FOLDER}")
    print(f"Output folder: {OUTPUT_FOLDER}")
    app.run(debug=True, port=5000, host='0.0.0.0')

