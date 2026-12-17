"""
Tests for transcribe_service.py
"""

import json
import pytest
from unittest.mock import Mock, patch, MagicMock
from services.transcribe_service import TranscribeService


@pytest.fixture
def transcribe_service():
    """Create a TranscribeService instance with mocked boto3 clients."""
    with patch('services.transcribe_service.boto3.client'):
        service = TranscribeService()
        return service


def test_extract_transcript_and_low_confidence_bengali():
    """Test extraction of transcript and low-confidence words from Bengali audio."""
    transcript_data = {
        'results': {
            'transcripts': [
                {'transcript': 'এক কাপ গাজর নিন এবং কাটুন'}
            ],
            'items': [
                {
                    'type': 'pronunciation',
                    'alternatives': [{'content': 'এক', 'confidence': 0.95}]
                },
                {
                    'type': 'pronunciation',
                    'alternatives': [{'content': 'কাপ', 'confidence': 0.98}]
                },
                {
                    'type': 'pronunciation',
                    'alternatives': [{'content': 'গাজর', 'confidence': 0.45}]  # Low confidence
                },
                {
                    'type': 'punctuation',  # This should be ignored
                    'alternatives': [{'content': ' '}]
                },
            ]
        }
    }
    
    service = TranscribeService()
    transcript_text, low_confidence_words = service.extract_transcript_and_low_confidence(transcript_data)
    
    assert transcript_text == 'এক কাপ গাজর নিন এবং কাটুন'
    assert len(low_confidence_words) == 1
    assert low_confidence_words[0]['word'] == 'গাজর'
    assert low_confidence_words[0]['confidence'] == 0.45


def test_extract_transcript_and_low_confidence_hindi():
    """Test extraction of transcript and low-confidence words from Hindi audio."""
    transcript_data = {
        'results': {
            'transcripts': [
                {'transcript': 'एक कप गाजर लें'}
            ],
            'items': [
                {
                    'type': 'pronunciation',
                    'alternatives': [{'content': 'एक', 'confidence': 0.9}]
                },
                {
                    'type': 'pronunciation',
                    'alternatives': [{'content': 'कप', 'confidence': 0.35}]  # Low confidence
                },
                {
                    'type': 'pronunciation',
                    'alternatives': [{'content': 'गाजर', 'confidence': 0.88}]
                },
            ]
        }
    }
    
    service = TranscribeService()
    transcript_text, low_confidence_words = service.extract_transcript_and_low_confidence(transcript_data)
    
    assert transcript_text == 'एक कप गाजर लें'
    assert len(low_confidence_words) == 1
    assert low_confidence_words[0]['word'] == 'कप'
    assert low_confidence_words[0]['confidence'] == 0.35


def test_extract_transcript_and_low_confidence_tamil():
    """Test extraction of transcript and low-confidence words from Tamil audio."""
    transcript_data = {
        'results': {
            'transcripts': [
                {'transcript': 'ஒரு கப் கேரட் எடுத்துக்கோ'}
            ],
            'items': [
                {
                    'type': 'pronunciation',
                    'alternatives': [{'content': 'ஒரு', 'confidence': 0.92}]
                },
                {
                    'type': 'pronunciation',
                    'alternatives': [{'content': 'கப்', 'confidence': 0.48}]  # Low confidence
                },
                {
                    'type': 'pronunciation',
                    'alternatives': [{'content': 'கேரட்', 'confidence': 0.91}]
                },
            ]
        }
    }
    
    service = TranscribeService()
    transcript_text, low_confidence_words = service.extract_transcript_and_low_confidence(transcript_data)
    
    assert transcript_text == 'ஒரு கப் கேரட் எடுத்துக்கோ'
    assert len(low_confidence_words) == 1
    assert low_confidence_words[0]['word'] == 'கப்'


def test_extract_transcript_no_low_confidence_words():
    """Test that no low-confidence words are returned when all are above threshold."""
    transcript_data = {
        'results': {
            'transcripts': [
                {'transcript': 'clear audio transcript'}
            ],
            'items': [
                {'type': 'pronunciation', 'alternatives': [{'content': 'clear', 'confidence': 0.99}]},
                {'type': 'pronunciation', 'alternatives': [{'content': 'audio', 'confidence': 0.95}]},
                {'type': 'pronunciation', 'alternatives': [{'content': 'transcript', 'confidence': 0.98}]},
            ]
        }
    }
    
    service = TranscribeService()
    transcript_text, low_confidence_words = service.extract_transcript_and_low_confidence(transcript_data)
    
    assert transcript_text == 'clear audio transcript'
    assert len(low_confidence_words) == 0


def test_extract_transcript_ignores_punctuation():
    """Test that punctuation items are ignored in low-confidence detection."""
    transcript_data = {
        'results': {
            'transcripts': [
                {'transcript': 'hello world'}
            ],
            'items': [
                {'type': 'pronunciation', 'alternatives': [{'content': 'hello', 'confidence': 0.9}]},
                {'type': 'punctuation', 'alternatives': [{'content': '.'}]},  # Should be ignored
                {'type': 'pronunciation', 'alternatives': [{'content': 'world', 'confidence': 0.9}]},
            ]
        }
    }
    
    service = TranscribeService()
    transcript_text, low_confidence_words = service.extract_transcript_and_low_confidence(transcript_data)
    
    # Punctuation should not appear in low_confidence_words
    assert len(low_confidence_words) == 0


def test_extract_transcript_with_multiple_low_confidence():
    """Test that multiple low-confidence words are all captured."""
    transcript_data = {
        'results': {
            'transcripts': [
                {'transcript': 'garbled noisy audio'}
            ],
            'items': [
                {'type': 'pronunciation', 'alternatives': [{'content': 'garbled', 'confidence': 0.3}]},
                {'type': 'pronunciation', 'alternatives': [{'content': 'noisy', 'confidence': 0.45}]},
                {'type': 'pronunciation', 'alternatives': [{'content': 'audio', 'confidence': 0.2}]},
            ]
        }
    }
    
    service = TranscribeService()
    transcript_text, low_confidence_words = service.extract_transcript_and_low_confidence(transcript_data)
    
    assert len(low_confidence_words) == 3
    confidences = [w['confidence'] for w in low_confidence_words]
    assert all(c < 0.5 for c in confidences)


def test_start_transcription_job(transcribe_service):
    """Test that transcription job is started with correct parameters."""
    transcribe_service.transcribe_client.start_transcription_job = Mock(
        return_value={'TranscriptionJob': {'TranscriptionJobName': 'andaaz-test-123'}}
    )
    
    job_name = transcribe_service.start_transcription_job(
        s3_key='uploads/test-audio.mp3',
        language_code='bn-IN',
        media_format='mp3',
        job_name='andaaz-test-123'
    )
    
    assert job_name == 'andaaz-test-123'
    transcribe_service.transcribe_client.start_transcription_job.assert_called_once()
