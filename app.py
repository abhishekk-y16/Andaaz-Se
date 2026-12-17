"""
Andaaz Se - Convert Bengali cooking audio to structured recipes.
"""

import os
import uuid
from werkzeug.utils import secure_filename
import boto3
from flask import Flask, render_template, request, redirect, url_for, flash

from config import (
    AWS_REGION, S3_BUCKET, BEDROCK_MODEL_ID, MAX_UPLOAD_BYTES,
    ALLOWED_AUDIO_EXTENSIONS, LANGUAGES, get_media_format
)
from services.transcribe_service import TranscribeService
from services.bedrock_service import BedrockService
from services.image_search_service import ImageSearchService


app = Flask(__name__)
app.secret_key = os.getenv('FLASK_SECRET_KEY', 'dev-key-change-in-production')

# Initialize services
transcribe_service = TranscribeService()
bedrock_service = BedrockService()
image_search_service = ImageSearchService()
s3_client = boto3.client('s3', region_name=AWS_REGION)


@app.route('/')
def index():
    """Upload page with file input and language selector."""
    return render_template('index.html', languages=LANGUAGES)


@app.route('/upload', methods=['POST'])
def upload():
    """Handle audio file upload and start transcription."""
    # Validate file is present
    if 'file' not in request.files:
        flash('No file part', 'error')
        return redirect(url_for('index'))
    
    file = request.files['file']
    if file.filename == '':
        flash('No selected file', 'error')
        return redirect(url_for('index'))
    
    # Validate language
    language_code = request.form.get('language', 'bn-IN')
    if language_code not in LANGUAGES:
        flash('Invalid language selected', 'error')
        return redirect(url_for('index'))
    
    # Validate file type
    file_ext = file.filename.rsplit('.', 1)[1].lower() if '.' in file.filename else ''
    if file_ext not in ALLOWED_AUDIO_EXTENSIONS:
        flash(f'File type not allowed. Use: {", ".join(ALLOWED_AUDIO_EXTENSIONS)}', 'error')
        return redirect(url_for('index'))
    
    # Validate file size
    file.seek(0, os.SEEK_END)
    file_size = file.tell()
    file.seek(0)
    
    if file_size > MAX_UPLOAD_BYTES:
        flash(f'File too large. Maximum size: {MAX_UPLOAD_BYTES / 1024 / 1024}MB', 'error')
        return redirect(url_for('index'))
    
    # Generate unique S3 key
    file_id = str(uuid.uuid4())
    s3_key = f"uploads/{file_id}-{secure_filename(file.filename)}"
    
    # Upload to S3
    try:
        s3_client.upload_fileobj(
            file,
            S3_BUCKET,
            s3_key,
            ExtraArgs={'ContentType': f'audio/{file_ext}'}
        )
    except Exception as e:
        flash(f'Upload to S3 failed: {str(e)}', 'error')
        return redirect(url_for('index'))
    
    # Start transcription job
    job_name = f"andaaz-{file_id}"
    media_format = get_media_format(file.filename)
    
    try:
        transcribe_service.start_transcription_job(s3_key, language_code, media_format, job_name)
    except Exception as e:
        flash(f'Failed to start transcription: {str(e)}', 'error')
        return redirect(url_for('index'))
    
    # Poll for transcription completion
    success, result = transcribe_service.poll_transcription_job(job_name)
    
    if not success:
        flash(result, 'error')
        return redirect(url_for('index'))
    
    # Get transcript from S3
    try:
        transcript_data = transcribe_service.get_transcript_from_s3(job_name)
        transcript_text, low_confidence_words = transcribe_service.extract_transcript_and_low_confidence(transcript_data)
    except Exception as e:
        flash(f'Failed to retrieve transcript: {str(e)}', 'error')
        return redirect(url_for('index'))
    
    # Redirect to review page with transcript
    return redirect(url_for('review', job_name=job_name, transcript=transcript_text,
                           language_code=language_code, low_confidence=low_confidence_words))


@app.route('/review/<job_name>')
def review(job_name):
    """Show transcript for user to review and edit."""
    transcript = request.args.get('transcript', '')
    language_code = request.args.get('language_code', 'bn-IN')
    low_confidence_str = request.args.get('low_confidence', '[]')
    
    try:
        import json
        low_confidence_words = json.loads(low_confidence_str)
    except:
        low_confidence_words = []
    
    return render_template('review.html', 
                          job_name=job_name, 
                          transcript=transcript,
                          language_code=language_code,
                          language_name=LANGUAGES.get(language_code, 'Bengali'),
                          low_confidence_words=low_confidence_words)


@app.route('/recipe', methods=['POST'])
def recipe():
    """Generate recipe from corrected transcript."""
    job_name = request.form.get('job_name')
    transcript = request.form.get('transcript', '')
    language_code = request.form.get('language_code', 'bn-IN')
    language_name = LANGUAGES.get(language_code, 'Bengali')
    
    if not transcript:
        flash('Transcript is empty', 'error')
        return redirect(url_for('index'))
    
    # Call Bedrock to extract recipe
    success, result = bedrock_service.extract_recipe(transcript, language_code, language_name)
    
    if not success:
        # result is an error message
        return render_template('error.html', error=result)
    
    # result is the recipe JSON
    recipe_json = result
    
    # Search for a dish photo
    dish_name = recipe_json.get('dish', '')
    dish_photo_url = None
    print(f"[recipe route] Extracted dish_name from recipe: '{dish_name}'")
    if dish_name:
        print(f"[recipe route] Calling image_search_service.get_first_dish_photo()")
        dish_photo_url = image_search_service.get_first_dish_photo(dish_name)
        print(f"[recipe route] Got dish_photo_url: {dish_photo_url}")
    else:
        print(f"[recipe route] No dish name found in recipe JSON")
    
    return render_template('recipe.html', recipe=recipe_json, dish_photo_url=dish_photo_url)


@app.errorhandler(404)
def not_found(error):
    return render_template('error.html', error='Page not found'), 404


@app.errorhandler(500)
def server_error(error):
    return render_template('error.html', error='Server error'), 500


if __name__ == '__main__':
    app.run(debug=True, host='localhost', port=5000)
