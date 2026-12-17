"""
Tests for measurements.py
"""

import pytest
from measurements import MEASUREMENTS, measurement_table_text


def test_measurement_table_text_contains_bengali_entries():
    """Test that measurement table includes Bengali measurement terms."""
    table_text = measurement_table_text()
    
    # Check for Bengali terms
    assert 'এক মুঠো' in table_text
    assert 'এক চিমটি' in table_text
    assert 'এক চা-চামচ' in table_text
    assert 'এক ডেসার্ট চামচ' in table_text
    assert 'এক বাটি' in table_text
    assert 'এক কাপ' in table_text
    assert 'একটু' in table_text


def test_measurement_table_text_contains_hindi_entries():
    """Test that measurement table includes Hindi measurement terms."""
    table_text = measurement_table_text()
    
    # Check for Hindi terms
    assert 'एक मुट्ठी' in table_text
    assert 'एक चुटकी' in table_text
    assert 'एक चम्मच' in table_text
    assert 'एक कप' in table_text


def test_measurement_table_text_contains_tamil_entries():
    """Test that measurement table includes Tamil measurement terms."""
    table_text = measurement_table_text()
    
    # Check for Tamil terms
    assert 'ஒரு பிடி' in table_text
    assert 'ஒரு சிட்டிகை' in table_text
    assert 'ஒரு கைப்பூண்டு' in table_text
    assert 'ஒரு கப்' in table_text


def test_measurement_table_text_contains_values():
    """Test that measurement table includes numeric values."""
    table_text = measurement_table_text()
    
    # Check for some key values
    assert '30 g' in table_text
    assert '1 g' in table_text
    assert '5 g' in table_text
    assert '15 g' in table_text
    assert '150 ml' in table_text
    assert '240 ml' in table_text


def test_measurements_dict_structure():
    """Test that MEASUREMENTS dictionary has correct structure."""
    for key, value in MEASUREMENTS.items():
        assert 'english' in value
        assert 'value' in value
        assert 'unit' in value
        assert 'note' in value
        assert isinstance(value['value'], (int, float))
        assert isinstance(value['unit'], str)


def test_bengali_measurements_accessible():
    """Test that Bengali measurements can be accessed."""
    assert 'এক মুঠো' in MEASUREMENTS
    assert MEASUREMENTS['এক মুঠো']['english'] == 'a handful'
    assert MEASUREMENTS['এক মুঠো']['value'] == 30


def test_hindi_measurements_accessible():
    """Test that Hindi measurements can be accessed."""
    assert 'एक मुट्ठी' in MEASUREMENTS
    assert MEASUREMENTS['एक मुट्ठी']['english'] == 'a handful'


def test_tamil_measurements_accessible():
    """Test that Tamil measurements can be accessed."""
    assert 'ஒரு பிடி' in MEASUREMENTS
    assert MEASUREMENTS['ஒரு பிடி']['english'] == 'a handful'
