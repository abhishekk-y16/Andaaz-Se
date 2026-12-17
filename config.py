import os
from dotenv import load_dotenv

load_dotenv()

AWS_REGION = os.getenv('AWS_REGION', 'ap-south-1')
S3_BUCKET = os.getenv('S3_BUCKET')
BEDROCK_MODEL_ID = os.getenv('BEDROCK_MODEL_ID')
MAX_UPLOAD_MB = int(os.getenv('MAX_UPLOAD_MB', 10))
MAX_UPLOAD_BYTES = MAX_UPLOAD_MB * 1024 * 1024
SERPAPI_KEY = os.getenv('SERPAPI_KEY')

# Language codes and display names
LANGUAGES = {
    'bn-IN': 'Bengali',
    'hi-IN': 'Hindi',
    'ta-IN': 'Tamil',
    'te-IN': 'Telugu',
    'kn-IN': 'Kannada',
    'mr-IN': 'Marathi',
    'gu-IN': 'Gujarati',
    'ml-IN': 'Malayalam',
    'en-IN': 'Indian English',
}

ALLOWED_AUDIO_EXTENSIONS = {'mp3', 'wav', 'm4a'}

def get_media_format(filename):
    """Get MediaFormat for Transcribe based on file extension."""
    ext = filename.rsplit('.', 1)[1].lower()
    format_map = {
        'mp3': 'mp3',
        'wav': 'wav',
        'm4a': 'mp4',  # Transcribe expects 'mp4' for m4a files
    }
    return format_map.get(ext, 'mp3')
