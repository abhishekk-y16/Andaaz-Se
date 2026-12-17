# Andaaz Se

**Andaaz Se** turns short Indian language cooking audio clips into structured recipes. Upload a Bengali, Hindi, Tamil, or other Indian language recording of someone describing a recipe, and the app transcribes it, lets you correct errors, and converts it into a step-by-step recipe with ingredients and estimated amounts.

## How It Works

1. **Upload** an audio file (Bengali, Hindi, Tamil, Telugu, Kannada, Marathi, Gujarati, Malayalam, or Indian English)
2. **Transcribe** using Amazon Transcribe (automatically converts speech to text in the chosen language)
3. **Review** the transcript in an editable box and correct any transcription errors
4. **Extract** the recipe using Claude on Amazon Bedrock (AI understands cooking context and handles vague measurements)
5. **Display** the structured recipe with ingredients, steps, and a list of words to verify

## Features

- Multi-language support for Indian languages
- Editable transcript review before recipe extraction
- Automatic measurement conversion (e.g., "एक चम्मच" → 15g)
- Low-confidence word highlighting during review
- Mobile-friendly interface with Noto Sans Bengali fonts
- Copy recipe as plain text
- Simple, single-session workflow (no database required)

## Requirements

- Python 3.11 or later
- AWS Account with:
  - S3 bucket created
  - Transcribe service access
  - Bedrock service access with Claude model enabled
  - IAM user or role with appropriate permissions

## Setup

### 1. Clone the Repository

```bash
git clone <repository-url>
cd andaaz-se
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
venv\Scripts\activate  # On Windows
# or
source venv/bin/activate  # On macOS/Linux
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure AWS Credentials

Set up AWS credentials using one of these methods:
- AWS CLI: `aws configure`
- Environment variables: `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY`
- IAM role (if running on EC2)

### 5. Create `.env` File

Copy `.env.example` to `.env` and fill in your values:

```bash
cp .env.example .env
```

Edit `.env`:

```env
AWS_REGION=ap-south-1
S3_BUCKET=andaaz-se-audio-yourname
BEDROCK_MODEL_ID=google.gemma-3-27b-it
MAX_UPLOAD_MB=10
```

**Required variables:**
- `S3_BUCKET`: Name of your S3 bucket for audio uploads and transcripts
- `BEDROCK_MODEL_ID`: Claude model ID on Bedrock (e.g., `anthropic.claude-3-5-sonnet-20241022`)

**Optional variables:**
- `AWS_REGION`: Defaults to `ap-south-1` (Asia Pacific - Mumbai)
- `MAX_UPLOAD_MB`: Defaults to `10`

### 6. Create S3 Bucket

```bash
aws s3 mb s3://andaaz-se-audio-yourname --region ap-south-1
```

### 7. Enable Bedrock Model Access

1. Go to AWS Console → Bedrock → Model Access
2. Request access to Claude model (if not already available)

## Running Locally

```bash
python app.py
```

The app will start at `http://localhost:5000`

**Commands to test each step:**

### Step 1: Test Upload Page
```bash
curl http://localhost:5000/
```

### Step 2: Test Transcription (requires audio file)
```bash
curl -X POST http://localhost:5000/upload \
  -F "file=@your-audio.mp3" \
  -F "language=bn-IN"
```

### Step 3: Test Review Page
(Automatically rendered after transcription completes)

### Step 4: Test Recipe Generation
```bash
curl -X POST http://localhost:5000/recipe \
  -d "job_name=andaaz-test&transcript=এক কাপ গাজর নিন&language_code=bn-IN"
```

## Running Tests

```bash
pytest tests/
```

Expected output:
```
tests/test_measurements.py .......... [ 50%]
tests/test_bedrock_service.py ....... [ 83%]
tests/test_transcribe_service.py .... [100%]

======================== 25 passed in 0.50s ========================
```

## Project Structure

```
andaaz-se/
├── app.py                      # Flask application and routes
├── config.py                   # Configuration and language settings
├── measurements.py             # Measurement conversion table
├── prompts.py                  # Bedrock prompt templates
├── services/
│   ├── __init__.py
│   ├── transcribe_service.py   # AWS Transcribe integration
│   └── bedrock_service.py      # AWS Bedrock/Claude integration
├── templates/
│   ├── index.html              # Upload form
│   ├── review.html             # Transcript review
│   ├── recipe.html             # Recipe display
│   └── error.html              # Error page
├── static/
│   └── style.css               # Styling
├── tests/
│   ├── __init__.py
│   ├── test_measurements.py
│   ├── test_bedrock_service.py
│   └── test_transcribe_service.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## AWS Services Used

- **S3**: Store audio files and transcripts
- **Transcribe**: Convert speech to text in Indian languages
- **Bedrock**: Claude API for recipe extraction
- **IAM**: Permission management

## Configuration Files

### config.py
Defines AWS settings, language codes, and file upload rules.

### measurements.py
Contains the measurement conversion table with entries for Bengali, Hindi, and Tamil measurements.

### prompts.py
Template for the Bedrock prompt that extracts recipes from transcripts.

## Limitations

- Audio files are limited to 10 MB (configurable)
- Maximum 5 minutes of audio per Transcribe job (default)
- Measurement table covers common Indian cooking terms only
- No multi-language mixing in a single upload
- Results depend on transcription and AI accuracy

## Troubleshooting

### "S3 bucket not found"
- Check that `S3_BUCKET` in `.env` matches your actual bucket name
- Verify bucket is in the same region as `AWS_REGION`

### "Transcribe job failed"
- Ensure audio is under 3 minutes for best results
- Check audio quality and language code matches the audio
- Review Transcribe job logs in AWS Console

### "Bedrock API error"
- Verify `BEDROCK_MODEL_ID` is correct and model access is enabled
- Check IAM permissions for Bedrock

### "Invalid JSON from Bedrock"
- Error page will show raw response; check the transcript is clear
- Review the low-confidence words during transcript review

## License

MIT (or your chosen license)

## Contributing

For the hackathon, focus on core features. After submission, contributions are welcome.

## Next Steps (Post-Hackathon)

- Add audio playback with transcript timestamps
- Save recipe collection to database
- Add recipe search and filtering
- Text-to-speech for recipe instructions (where language is supported)
- Export recipes as PDF or in other formats
- Collaborative recipe editing
