"""
Tests for bedrock_service.py
"""

import json
import pytest
from unittest.mock import Mock, patch, MagicMock
from services.bedrock_service import BedrockService


@pytest.fixture
def bedrock_service():
    """Create a BedrockService instance with mocked boto3 client."""
    with patch('services.bedrock_service.boto3.client'):
        service = BedrockService()
        return service


def test_extract_recipe_with_valid_json_response(bedrock_service):
    """Test that valid JSON response is parsed correctly."""
    # Mock the Bedrock invoke_model response
    recipe_data = {
        'dish': 'Gajar Ka Halwa',
        'ingredients': [
            {'item': 'Carrots', 'quantity': '500', 'unit': 'g', 'note': 'peeled'},
            {'item': 'Milk', 'quantity': '500', 'unit': 'ml', 'note': 'full fat'},
        ],
        'steps': [
            'Grate the carrots',
            'Heat ghee in a pan',
        ],
        'check': []
    }
    
    response_body = {
        'output': {
            'message': {
                'role': 'assistant',
                'content': [{'text': json.dumps(recipe_data)}]
            }
        },
        'stopReason': 'end_turn'
    }
    
    bedrock_service.bedrock_client.invoke_model = Mock(return_value={
        'body': MagicMock(read=Mock(return_value=json.dumps(response_body).encode('utf-8')))
    })
    
    success, result = bedrock_service.extract_recipe('test transcript', 'bn-IN', 'Bengali')
    
    assert success is True
    assert result['dish'] == 'Gajar Ka Halwa'
    assert len(result['ingredients']) == 2
    assert len(result['steps']) == 2


def test_extract_recipe_with_markdown_fenced_json(bedrock_service):
    """Test that JSON with markdown code fences is parsed correctly."""
    recipe_data = {
        'dish': 'Biryani',
        'ingredients': [
            {'item': 'Rice', 'quantity': '2', 'unit': 'cups', 'note': 'basmati'},
        ],
        'steps': [
            'Soak rice for 30 minutes',
        ],
        'check': ['Biryani spelling']
    }
    
    # Response with markdown fences
    fenced_response = f'```json\n{json.dumps(recipe_data)}\n```'
    
    response_body = {
        'output': {
            'message': {
                'role': 'assistant',
                'content': [{'text': fenced_response}]
            }
        },
        'stopReason': 'end_turn'
    }
    
    bedrock_service.bedrock_client.invoke_model = Mock(return_value={
        'body': MagicMock(read=Mock(return_value=json.dumps(response_body).encode('utf-8')))
    })
    
    success, result = bedrock_service.extract_recipe('test transcript', 'hi-IN', 'Hindi')
    
    assert success is True
    assert result['dish'] == 'Biryani'
    assert len(result['ingredients']) == 1


def test_extract_recipe_with_missing_required_keys(bedrock_service):
    """Test that missing required keys raises an error."""
    # JSON missing 'check' key
    incomplete_recipe = {
        'dish': 'Khichdi',
        'ingredients': [],
        'steps': []
    }
    
    response_body = {
        'output': {
            'message': {
                'role': 'assistant',
                'content': [{'text': json.dumps(incomplete_recipe)}]
            }
        },
        'stopReason': 'end_turn'
    }
    
    bedrock_service.bedrock_client.invoke_model = Mock(return_value={
        'body': MagicMock(read=Mock(return_value=json.dumps(response_body).encode('utf-8')))
    })
    
    success, result = bedrock_service.extract_recipe('test transcript', 'bn-IN', 'Bengali')
    
    assert success is False
    assert 'missing required keys' in result.lower()


def test_extract_recipe_with_invalid_json(bedrock_service):
    """Test that invalid JSON raises an appropriate error."""
    invalid_json = "{ dish: 'test', invalid json }"
    
    response_body = {
        'output': {
            'message': {
                'role': 'assistant',
                'content': [{'text': invalid_json}]
            }
        },
        'stopReason': 'end_turn'
    }
    
    bedrock_service.bedrock_client.invoke_model = Mock(return_value={
        'body': MagicMock(read=Mock(return_value=json.dumps(response_body).encode('utf-8')))
    })
    
    success, result = bedrock_service.extract_recipe('test transcript', 'bn-IN', 'Bengali')
    
    assert success is False
    assert 'Failed to parse recipe JSON' in result
    assert 'Raw response' in result


def test_extract_recipe_with_openai_format_response(bedrock_service):
    """Test that OpenAI chat completion format is parsed correctly."""
    recipe_data = {
        'dish': 'Gajar Ka Halwa',
        'ingredients': [
            {'item': 'Carrots', 'quantity': '500', 'unit': 'g', 'note': 'peeled'},
            {'item': 'Milk', 'quantity': '500', 'unit': 'ml', 'note': 'full fat'},
        ],
        'steps': [
            'Grate the carrots',
            'Heat ghee in a pan',
        ],
        'check': []
    }
    
    # OpenAI chat completion format
    response_body = {
        'choices': [
            {
                'message': {
                    'role': 'assistant',
                    'content': json.dumps(recipe_data)
                },
                'finish_reason': 'stop'
            }
        ]
    }
    
    bedrock_service.bedrock_client.invoke_model = Mock(return_value={
        'body': MagicMock(read=Mock(return_value=json.dumps(response_body).encode('utf-8')))
    })
    
    success, result = bedrock_service.extract_recipe('test transcript', 'bn-IN', 'Bengali')
    
    assert success is True
    assert result['dish'] == 'Gajar Ka Halwa'
    assert len(result['ingredients']) == 2
    assert len(result['steps']) == 2
    """Test that markdown code fences with json tag are removed."""
    text = "```json\n{\"key\": \"value\"}\n```"
    cleaned = bedrock_service._strip_markdown_fences(text)
    assert cleaned == '{"key": "value"}'


def test_strip_markdown_fences_without_tag(bedrock_service):
    """Test that markdown code fences without json tag are removed."""
    text = "```\n{\"key\": \"value\"}\n```"
    cleaned = bedrock_service._strip_markdown_fences(text)
    assert cleaned == '{"key": "value"}'


def test_strip_markdown_fences_no_fences(bedrock_service):
    """Test that text without fences is returned as-is."""
    text = '{"key": "value"}'
    cleaned = bedrock_service._strip_markdown_fences(text)
    assert cleaned == '{"key": "value"}'


def test_extract_recipe_bedrock_api_error(bedrock_service):
    """Test that Bedrock API errors are handled gracefully."""
    bedrock_service.bedrock_client.invoke_model = Mock(
        side_effect=Exception("AWS API error")
    )
    
    success, result = bedrock_service.extract_recipe('test transcript', 'bn-IN', 'Bengali')
    
    assert success is False
    assert 'Bedrock API error' in result


def test_extract_recipe_with_max_tokens_stop_reason(bedrock_service):
    """Test that max_tokens stop reason raises an error in Bedrock format."""
    # Using Bedrock native format with stopReason
    response_body = {
        'output': {
            'message': {
                'role': 'assistant',
                'content': [{'text': '{"incomplete": "data"}'}]
            }
        },
        'stopReason': 'max_tokens'
    }
    
    bedrock_service.bedrock_client.invoke_model = Mock(return_value={
        'body': MagicMock(read=Mock(return_value=json.dumps(response_body).encode('utf-8')))
    })
    
    success, result = bedrock_service.extract_recipe('test transcript', 'bn-IN', 'Bengali')
    
    assert success is False
    assert 'max_tokens' in result


def test_extract_recipe_with_content_filtered_stop_reason(bedrock_service):
    """Test that content_filtered stop reason raises an error in Bedrock format."""
    # Using Bedrock native format with stopReason
    response_body = {
        'output': {
            'message': {
                'role': 'assistant',
                'content': [{'text': '{}'}]
            }
        },
        'stopReason': 'content_filtered'
    }
    
    bedrock_service.bedrock_client.invoke_model = Mock(return_value={
        'body': MagicMock(read=Mock(return_value=json.dumps(response_body).encode('utf-8')))
    })
    
    success, result = bedrock_service.extract_recipe('test transcript', 'bn-IN', 'Bengali')
    
    assert success is False
    assert 'content_filtered' in result


def test_extract_recipe_with_missing_output_key(bedrock_service):
    """Test that missing output key raises an error with raw response."""
    response_body = {
        'malformed': 'response'
    }
    
    bedrock_service.bedrock_client.invoke_model = Mock(return_value={
        'body': MagicMock(read=Mock(return_value=json.dumps(response_body).encode('utf-8')))
    })
    
    success, result = bedrock_service.extract_recipe('test transcript', 'bn-IN', 'Bengali')
    
    assert success is False
    assert 'Invalid Bedrock response structure' in result
    assert 'Raw response' in result


def test_extract_recipe_with_missing_message_key(bedrock_service):
    """Test that missing message key raises an error with raw response."""
    response_body = {
        'output': {
            'somethingElse': {}
        },
        'stopReason': 'end_turn'
    }
    
    bedrock_service.bedrock_client.invoke_model = Mock(return_value={
        'body': MagicMock(read=Mock(return_value=json.dumps(response_body).encode('utf-8')))
    })
    
    success, result = bedrock_service.extract_recipe('test transcript', 'bn-IN', 'Bengali')
    
    assert success is False
    assert 'Invalid Bedrock response structure' in result
    assert 'Raw response' in result
