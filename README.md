# Andaaz Se

**Andaaz Se** turns short Indian language cooking audio clips into structured recipes. Upload a Bengali, Hindi, Tamil, or other Indian language recording of someone describing a recipe, and the app transcribes it, lets you correct errors, and converts it into a step-by-step recipe with ingredients and estimated amounts.

## How It Works

1. **Upload** an audio file (Bengali, Hindi, Tamil, Telugu, Kannada, Marathi, Gujarati, Malayalam, or Indian English)
2. **Transcribe** using Amazon Transcribe (automatically converts speech to text in the chosen language)
3. **Review** the transcript in an editable box and correct any transcription errors
4. **Extract** the recipe using Claude on Amazon Bedrock (AI understands cooking context and handles vague measurements)
5. **Display** the structured recipe with ingredients, steps, and dish photo from SerpAPI

## Features

- Multi-language support for 9 Indian languages
- Editable transcript review before recipe extraction
- Automatic measurement conversion (e.g., "एक चम्मच" → 15g)
- Low-confidence word highlighting during review
- Dish photo search using SerpAPI
- Modern Tailwind CSS design with animated language loop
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
- SerpAPI account for dish photo search

## Setup

### 1. Clone the Repository

```bash
git clone https://github.com/abhishekk-y16/Andaaz-Se.git
cd Andaaz-Se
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
MAX_UPLOAD_MB=50
SERPAPI_KEY=your_serpapi_api_key
FLASK_SECRET_KEY=your_secret_key
```

**Required variables:**
- `S3_BUCKET`: Name of your S3 bucket for audio uploads
- `BEDROCK_MODEL_ID`: Claude model ID on Bedrock
- `SERPAPI_KEY`: Your SerpAPI key for image search

**Optional variables:**
- `AWS_REGION`: Defaults to `ap-south-1` (Asia Pacific - Mumbai)
- `MAX_UPLOAD_MB`: Defaults to `50`
- `FLASK_SECRET_KEY`: Defaults to dev key (change for production)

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

## Running Tests

```bash
pytest tests/ -v
```

Expected output:
```
27 passed in 0.98s
```

## Project Structure

```
Andaaz-Se/
├── app.py                      # Flask application and routes
├── config.py                   # Configuration and language settings
├── measurements.py             # Measurement conversion table
├── prompts.py                  # Bedrock prompt templates
├── services/
│   ├── __init__.py
│   ├── transcribe_service.py   # AWS Transcribe integration
│   ├── bedrock_service.py      # AWS Bedrock/Claude integration
│   └── image_search_service.py # SerpAPI image search integration
├── templates/
│   ├── index.html              # Upload form with language selector
│   ├── review.html             # Transcript review
│   ├── recipe.html             # Recipe display with dish photo
│   └── error.html              # Error page
├── static/
│   └── style.css               # Tailwind CSS styles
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

## External APIs

- **SerpAPI**: Search for dish photos

## Configuration Files

### config.py
Defines AWS settings, language codes, and file upload rules.

### measurements.py
Contains the measurement conversion table with entries for Bengali, Hindi, Tamil, and other Indian languages.

### prompts.py
Template for the Bedrock prompt that extracts recipes from transcripts.

## Supported Languages

- Bengali (bn-IN)
- Hindi (hi-IN)
- Tamil (ta-IN)
- Telugu (te-IN)
- Kannada (kn-IN)
- Marathi (mr-IN)
- Gujarati (gu-IN)
- Malayalam (ml-IN)
- Indian English (en-IN)

## Limitations

- Audio files are limited to 50 MB (configurable)
- SerpAPI requires internet connection for photo search
- Measurement table covers common Indian cooking terms only
- Results depend on transcription and AI accuracy

## Troubleshooting

### "S3 bucket not found"
- Check that `S3_BUCKET` in `.env` matches your actual bucket name
- Verify bucket is in the same region as `AWS_REGION`

### "Transcribe job failed"
- Ensure audio is under 10 MB
- Check audio quality and language code matches the audio
- Review Transcribe job logs in AWS Console

### "Bedrock API error"
- Verify `BEDROCK_MODEL_ID` is correct and model access is enabled
- Check IAM permissions for Bedrock

### "SerpAPI returns 401"
- Verify `SERPAPI_KEY` is correct and has not expired
- Check that the API key has image search permissions

## License

MIT

## Contributing

This is a hackathon project. Contributions are welcome after submission.

## Author

Built for the Hackathon by Abhishek
