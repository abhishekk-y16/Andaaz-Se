"""
AWS Transcribe service for converting audio to text.
"""

import json
import time
import boto3
from config import AWS_REGION, S3_BUCKET


class TranscribeService:
    def __init__(self):
        self.transcribe_client = boto3.client('transcribe', region_name=AWS_REGION)
        self.s3_client = boto3.client('s3', region_name=AWS_REGION)
    
    def start_transcription_job(self, s3_key, language_code, media_format, job_name):
        """
        Start a Transcribe job for the uploaded audio.
        
        Args:
            s3_key: The S3 key of the uploaded audio file
            language_code: The language code (e.g., 'bn-IN')
            media_format: The media format (mp3, wav, mp4)
            job_name: Unique job name (andaaz-<uuid>)
        
        Returns:
            The job name
        """
        media_file_uri = f"s3://{S3_BUCKET}/{s3_key}"
        output_key = f"transcripts/{job_name}.json"
        
        response = self.transcribe_client.start_transcription_job(
            TranscriptionJobName=job_name,
            Media={'MediaFileUri': media_file_uri},
            MediaFormat=media_format,
            LanguageCode=language_code,
            OutputBucketName=S3_BUCKET,
            OutputKey=output_key,
        )
        
        return job_name
    
    def poll_transcription_job(self, job_name, max_wait_seconds=300, poll_interval=3):
        """
        Poll the status of a Transcribe job until it completes or times out.
        
        Args:
            job_name: The job name
            max_wait_seconds: Maximum time to wait (default 5 minutes)
            poll_interval: Seconds between polls (default 3)
        
        Returns:
            Tuple of (success: bool, job_status: dict or error_msg: str)
        """
        start_time = time.time()
        
        while time.time() - start_time < max_wait_seconds:
            response = self.transcribe_client.get_transcription_job(
                TranscriptionJobName=job_name
            )
            
            job = response['TranscriptionJob']
            status = job['TranscriptionJobStatus']
            
            if status == 'COMPLETED':
                return True, job
            elif status == 'FAILED':
                failure_reason = job.get('FailureReason', 'Unknown error')
                return False, f"Transcription failed: {failure_reason}"
            
            time.sleep(poll_interval)
        
        return False, f"Transcription job timed out after {max_wait_seconds} seconds"
    
    def get_transcript_from_s3(self, job_name):
        """
        Download and parse the transcript JSON from S3.
        
        Args:
            job_name: The job name
        
        Returns:
            The parsed transcript JSON object
        """
        output_key = f"transcripts/{job_name}.json"
        
        response = self.s3_client.get_object(Bucket=S3_BUCKET, Key=output_key)
        content = response['Body'].read()
        transcript_data = json.loads(content)
        
        return transcript_data
    
    def extract_transcript_and_low_confidence(self, transcript_data):
        """
        Extract the full transcript text and low-confidence words from Transcribe output.
        
        Args:
            transcript_data: The parsed transcript JSON from S3
        
        Returns:
            Tuple of (transcript_text: str, low_confidence_words: list)
            
        Each item in low_confidence_words is a dict: {'word': str, 'confidence': float}
        """
        # Get the full transcript
        transcript_text = transcript_data.get('results', {}).get('transcripts', [{}])[0].get('transcript', '')
        
        # Get low-confidence words
        items = transcript_data.get('results', {}).get('items', [])
        low_confidence_words = []
        
        for item in items:
            # Skip punctuation items
            if item.get('type') == 'punctuation':
                continue
            
            # Check confidence
            alternatives = item.get('alternatives', [])
            if alternatives:
                confidence = alternatives[0].get('confidence', 1.0)
                if confidence and float(confidence) < 0.5:
                    word = alternatives[0].get('content', '')
                    low_confidence_words.append({
                        'word': word,
                        'confidence': float(confidence)
                    })
        
        return transcript_text, low_confidence_words
    
    def transcribe_and_review(self, s3_key, language_code, media_format, job_name):
        """
        Start a transcription job, poll until complete, and extract results.
        
        Args:
            s3_key: The S3 key of the uploaded audio file
            language_code: The language code
            media_format: The media format
            job_name: Unique job name
        
        Returns:
            Tuple of (success: bool, transcript_text: str, low_confidence_words: list) or
                     (False, error_message: str, [])
        """
        # Start the job
        self.start_transcription_job(s3_key, language_code, media_format, job_name)
        
        # Poll until complete
        success, result = self.poll_transcription_job(job_name)
        
        if not success:
            return False, result, []
        
        # Get the transcript from S3
        transcript_data = self.get_transcript_from_s3(job_name)
        
        # Extract transcript and low-confidence words
        transcript_text, low_confidence_words = self.extract_transcript_and_low_confidence(transcript_data)
        
        return True, transcript_text, low_confidence_words
