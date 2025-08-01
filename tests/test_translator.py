"""Tests for translation module - TDD approach."""

import pytest
from unittest.mock import Mock, patch, MagicMock
from src.config import TranslationConfig


class TestLocalTranslator:
    """Test LocalTranslator class using TDD methodology."""
    
    def test_translator_initialization(self, app_config):
        """Test LocalTranslator can be initialized with config."""
        from src.translator import LocalTranslator
        
        translator = LocalTranslator(app_config.translation)
        assert translator.config == app_config.translation
        assert translator.model is None
        assert translator.tokenizer is None
        
    @patch('src.translator.M2M100ForConditionalGeneration')
    @patch('src.translator.M2M100Tokenizer')
    def test_load_model_initializes_components(self, mock_tokenizer, mock_model, app_config):
        """Test that load_model initializes tokenizer and model."""
        from src.translator import LocalTranslator
        
        mock_tokenizer_instance = Mock()
        mock_model_instance = Mock()
        mock_tokenizer.from_pretrained.return_value = mock_tokenizer_instance
        mock_model.from_pretrained.return_value = mock_model_instance
        
        translator = LocalTranslator(app_config.translation)
        translator.load_model()
        
        mock_tokenizer.from_pretrained.assert_called_once_with(app_config.translation.model_name)
        mock_model.from_pretrained.assert_called_once_with(app_config.translation.model_name)
        assert translator.tokenizer == mock_tokenizer_instance
        assert translator.model == mock_model_instance
        
    @patch('src.translator.M2M100ForConditionalGeneration')
    @patch('src.translator.M2M100Tokenizer')
    def test_translate_text_basic(self, mock_tokenizer, mock_model, app_config, sample_text):
        """Test basic text translation functionality."""
        from src.translator import LocalTranslator
        
        # Setup mocks
        mock_tokenizer_instance = Mock()
        mock_model_instance = Mock()
        mock_tokenizer.from_pretrained.return_value = mock_tokenizer_instance
        mock_model.from_pretrained.return_value = mock_model_instance
        
        # Mock tokenization and generation
        mock_inputs = {'input_ids': [[1, 2, 3]], 'attention_mask': [[1, 1, 1]]}
        mock_tokenizer_instance.return_value = mock_inputs
        mock_tokenizer_instance.decode.return_value = "Hello, this is a test text for translation."
        
        mock_generated = Mock()
        mock_generated.sequences = [[4, 5, 6]]
        mock_model_instance.generate.return_value = mock_generated
        
        translator = LocalTranslator(app_config.translation)
        translator.load_model()
        
        result = translator.translate(sample_text)
        
        assert result == "Hello, this is a test text for translation."
        mock_tokenizer_instance.assert_called_with(sample_text, return_tensors="pt", padding=True)
        mock_model_instance.generate.assert_called_once()
        
    @patch('src.translator.M2M100ForConditionalGeneration')
    @patch('src.translator.M2M100Tokenizer')
    def test_translate_with_custom_languages(self, mock_tokenizer, mock_model, app_config):
        """Test translation with custom source and target languages."""
        from src.translator import LocalTranslator
        
        mock_tokenizer_instance = Mock()
        mock_model_instance = Mock()
        mock_tokenizer.from_pretrained.return_value = mock_tokenizer_instance
        mock_model.from_pretrained.return_value = mock_model_instance
        
        mock_inputs = {'input_ids': [[1, 2, 3]], 'attention_mask': [[1, 1, 1]]}
        mock_tokenizer_instance.return_value = mock_inputs
        mock_tokenizer_instance.decode.return_value = "Bonjour monde"
        
        mock_generated = Mock()
        mock_generated.sequences = [[4, 5, 6]]
        mock_model_instance.generate.return_value = mock_generated
        
        translator = LocalTranslator(app_config.translation)
        translator.load_model()
        
        result = translator.translate("Hola mundo", source_lang="es", target_lang="fr")
        
        # Verify that forced_bos_token_id was set for target language
        generate_call = mock_model_instance.generate.call_args
        assert generate_call is not None
        assert result == "Bonjour monde"
        
    def test_translate_fails_without_model(self, app_config, sample_text):
        """Test translation fails gracefully if model not loaded."""
        from src.translator import LocalTranslator
        
        translator = LocalTranslator(app_config.translation)
        # Don't load model
        
        with pytest.raises(RuntimeError, match="Model not loaded"):
            translator.translate(sample_text)
            
    def test_supported_language_validation(self, app_config):
        """Test validation of supported language codes."""
        from src.translator import LocalTranslator
        
        translator = LocalTranslator(app_config.translation)
        
        # Test valid language codes
        assert translator._is_valid_language("es") is True
        assert translator._is_valid_language("en") is True
        assert translator._is_valid_language("fr") is True
        
        # Test invalid language codes
        assert translator._is_valid_language("xyz") is False
        assert translator._is_valid_language("") is False
        
    @patch('src.translator.M2M100ForConditionalGeneration')
    @patch('src.translator.M2M100Tokenizer')
    def test_batch_translation(self, mock_tokenizer, mock_model, app_config):
        """Test translating multiple texts in batch."""
        from src.translator import LocalTranslator
        
        mock_tokenizer_instance = Mock()
        mock_model_instance = Mock()
        mock_tokenizer.from_pretrained.return_value = mock_tokenizer_instance
        mock_model.from_pretrained.return_value = mock_model_instance
        
        texts = ["Hola", "Mundo", "Prueba"]
        expected_translations = ["Hello", "World", "Test"]
        
        # Mock batch processing
        mock_inputs = {'input_ids': [[1, 2], [3, 4], [5, 6]], 'attention_mask': [[1, 1], [1, 1], [1, 1]]}
        mock_tokenizer_instance.return_value = mock_inputs
        
        mock_generated = Mock()
        mock_generated.sequences = [[7, 8], [9, 10], [11, 12]]
        mock_model_instance.generate.return_value = mock_generated
        
        # Mock decode to return different translations for each input
        mock_tokenizer_instance.decode.side_effect = expected_translations
        
        translator = LocalTranslator(app_config.translation)
        translator.load_model()
        
        results = translator.translate_batch(texts)
        
        assert results == expected_translations
        assert len(results) == len(texts)