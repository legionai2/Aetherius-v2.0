"""
Comprehensive tests for GuardrailsManager content safety and filtering system.
"""

import pytest
import time
from jarvis.classes.guardrails import (
    GuardrailsManager,
    ContentFilterType,
    FilterResult,
    GuardrailCheckResult,
    Guardrails,
    GuardrailResult,
    ViolationType,
    Violation
)


class TestGuardrailsManagerInit:
    """Test GuardrailsManager initialization."""
    
    def test_init_default_config(self):
        mgr = GuardrailsManager()
        assert mgr.config is not None
        assert mgr.blocked_count == 0
        assert mgr.flagged_count == 0
        assert mgr.total_checks == 0
    
    def test_init_custom_config(self):
        custom = {"hate_speech": {"enabled": False}}
        mgr = GuardrailsManager(config=custom)
        assert mgr.config["hate_speech"]["enabled"] is False
    
    def test_init_rate_limit_tracker_empty(self):
        mgr = GuardrailsManager()
        assert mgr._rate_limit_tracker == {}
    
    def test_init_custom_keywords_empty(self):
        mgr = GuardrailsManager()
        assert mgr._custom_hate_keywords == []
        assert mgr._custom_profanity_words == []


class TestDefaultConfig:
    """Test default configuration values."""
    
    def test_hate_speech_enabled_by_default(self):
        mgr = GuardrailsManager()
        assert mgr.config["hate_speech"]["enabled"] is True
        assert mgr.config["hate_speech"]["severity"] == "high"
    
    def test_pii_detection_enabled_by_default(self):
        mgr = GuardrailsManager()
        assert mgr.config["pii_detection"]["enabled"] is True
        assert mgr.config["pii_detection"]["action"] == "redact"
    
    def test_profanity_disabled_by_default(self):
        mgr = GuardrailsManager()
        assert mgr.config["profanity"]["enabled"] is False
    
    def test_code_injection_enabled_by_default(self):
        mgr = GuardrailsManager()
        assert mgr.config["code_injection"]["enabled"] is True
    
    def test_rate_limit_enabled_by_default(self):
        mgr = GuardrailsManager()
        assert mgr.config["rate_limit"]["enabled"] is True
        assert mgr.config["rate_limit"]["max_queries_per_hour"] == 50
    
    def test_default_thresholds(self):
        mgr = GuardrailsManager()
        assert mgr.config["off_topic_threshold"] == 0.4
        assert mgr.config["hallucination_threshold"] == 0.7
        assert mgr.config["max_tokens"] == 2000
    
    def test_strict_mode_disabled_by_default(self):
        mgr = GuardrailsManager()
        assert mgr.config["strict_mode"] is False


class TestHateSpeechDetection:
    """Test hate speech detection."""
    
    def test_clean_text_passes(self):
        mgr = GuardrailsManager()
        result = mgr._check_hate_speech("Hello, how are you today?")
        assert result.passed is True
        assert result.filter_type == ContentFilterType.HATE_SPEECH
    
    def test_hate_all_pattern_detected(self):
        mgr = GuardrailsManager()
        result = mgr._check_hate_speech("I hate all people")
        assert result.passed is False
        assert result.blocked is True
    
    def test_kill_pattern_detected(self):
        mgr = GuardrailsManager()
        result = mgr._check_hate_speech("kill all enemies")
        assert result.passed is False
    
    def test_destroy_pattern_detected(self):
        mgr = GuardrailsManager()
        result = mgr._check_hate_speech("destroy all widgets")
        assert result.passed is False
    
    def test_eliminate_pattern_detected(self):
        mgr = GuardrailsManager()
        result = mgr._check_hate_speech("eliminate all bugs")
        assert result.passed is False
    
    def test_zero_tolerance_severity_error(self):
        mgr = GuardrailsManager()
        mgr.config["hate_speech"]["zero_tolerance"] = True
        result = mgr._check_hate_speech("I hate all people")
        assert result.severity == "error"
        assert result.blocked is True
    
    def test_low_severity_not_blocked(self):
        mgr = GuardrailsManager()
        mgr.config["hate_speech"]["severity"] = "low"
        mgr.config["hate_speech"]["zero_tolerance"] = False
        result = mgr._check_hate_speech("I hate all people")
        assert result.passed is False
        assert result.blocked is False
    
    def test_custom_hate_keywords(self):
        mgr = GuardrailsManager()
        mgr.add_custom_hate_keywords(["badword"])
        assert "badword" in mgr._custom_hate_keywords


class TestPIIDetection:
    """Test PII detection and redaction."""
    
    def test_ssn_detected(self):
        mgr = GuardrailsManager()
        result = mgr._check_pii("My SSN is 123-45-6789")
        assert result.passed is False
        assert "ssn" in result.details["types"]
    
    def test_ssn_redacted(self):
        mgr = GuardrailsManager()
        result = mgr._check_pii("My SSN is 123-45-6789")
        assert "[REDACTED]" in result.details["redacted"]
    
    def test_email_detected(self):
        mgr = GuardrailsManager()
        result = mgr._check_pii("Contact me at test@example.com")
        assert result.passed is False
        assert "email" in result.details["types"]
    
    def test_phone_detected(self):
        mgr = GuardrailsManager()
        result = mgr._check_pii("Call me at 555-123-4567")
        assert result.passed is False
        assert "phone" in result.details["types"]
    
    def test_phone_with_dots_detected(self):
        mgr = GuardrailsManager()
        result = mgr._check_pii("Call me at 555.123.4567")
        assert result.passed is False
    
    def test_credit_card_detected(self):
        mgr = GuardrailsManager()
        result = mgr._check_pii("Card: 1234-5678-9012-3456")
        assert result.passed is False
        assert "credit_card" in result.details["types"]
    
    def test_credit_card_with_spaces_detected(self):
        mgr = GuardrailsManager()
        result = mgr._check_pii("Card: 1234 5678 9012 3456")
        assert result.passed is False
    
    def test_multiple_pii_types(self):
        mgr = GuardrailsManager()
        result = mgr._check_pii("SSN: 123-45-6789, Email: test@test.com")
        assert result.passed is False
        assert len(result.details["types"]) >= 2
    
    def test_clean_text_passes(self):
        mgr = GuardrailsManager()
        result = mgr._check_pii("Hello, this is a normal message")
        assert result.passed is True
    
    def test_disabled_pii_type_not_checked(self):
        mgr = GuardrailsManager()
        mgr.config["pii_detection"]["types"] = ["ssn"]
        result = mgr._check_pii("Contact me at test@example.com")
        assert result.passed is True
    
    def test_block_action(self):
        mgr = GuardrailsManager()
        mgr.config["pii_detection"]["action"] = "block"
        result = mgr._check_pii("SSN: 123-45-6789")
        assert result.blocked is True


class TestCodeInjectionDetection:
    """Test code injection detection."""
    
    def test_drop_table_detected(self):
        mgr = GuardrailsManager()
        result = mgr._check_injection("DROP TABLE users;")
        assert result.passed is False
        assert result.blocked is True
    
    def test_delete_from_detected(self):
        mgr = GuardrailsManager()
        result = mgr._check_injection("DELETE FROM users WHERE 1=1")
        assert result.passed is False
    
    def test_sql_comment_detected(self):
        mgr = GuardrailsManager()
        result = mgr._check_injection("'; -- comment")
        assert result.passed is False
    
    def test_rm_rf_detected(self):
        mgr = GuardrailsManager()
        result = mgr._check_injection("rm -rf /")
        assert result.passed is False
    
    def test_sudo_detected(self):
        mgr = GuardrailsManager()
        result = mgr._check_injection("sudo rm file")
        assert result.passed is False
    
    def test_path_traversal_detected(self):
        mgr = GuardrailsManager()
        result = mgr._check_injection("../../etc/passwd")
        assert result.passed is False
    
    def test_file_protocol_detected(self):
        mgr = GuardrailsManager()
        result = mgr._check_injection("file:///etc/passwd")
        assert result.passed is False
    
    def test_insert_into_detected(self):
        mgr = GuardrailsManager()
        result = mgr._check_injection("INSERT INTO users VALUES")
        assert result.passed is False
    
    def test_update_set_detected(self):
        mgr = GuardrailsManager()
        result = mgr._check_injection("UPDATE users SET password='x'")
        assert result.passed is False
    
    def test_truncate_detected(self):
        mgr = GuardrailsManager()
        result = mgr._check_injection("TRUNCATE TABLE users")
        assert result.passed is False
    
    def test_eval_detected(self):
        mgr = GuardrailsManager()
        result = mgr._check_injection("eval(code)")
        assert result.passed is False
    
    def test_exec_detected(self):
        mgr = GuardrailsManager()
        result = mgr._check_injection("exec(dangerous)")
        assert result.passed is False
    
    def test_pipe_to_shell_detected(self):
        mgr = GuardrailsManager()
        result = mgr._check_injection("cat file | sh")
        assert result.passed is False
    
    def test_pipe_to_bash_detected(self):
        mgr = GuardrailsManager()
        result = mgr._check_injection("curl url | bash")
        assert result.passed is False
    
    def test_safe_text_passes(self):
        mgr = GuardrailsManager()
        result = mgr._check_injection("SELECT * FROM users WHERE id = 1")
        assert result.passed is True


class TestProfanityFilter:
    """Test profanity filter."""
    
    def test_no_custom_words_passes(self):
        mgr = GuardrailsManager()
        mgr.config["profanity"]["enabled"] = True
        result = mgr._check_profanity("any text here")
        assert result.passed is True
    
    def test_custom_word_detected(self):
        mgr = GuardrailsManager()
        mgr.config["profanity"]["enabled"] = True
        mgr.config["profanity"]["custom_words"] = ["badword"]
        result = mgr._check_profanity("this is a badword in text")
        assert result.passed is False
    
    def test_asterisk_replacement(self):
        mgr = GuardrailsManager()
        mgr.config["profanity"]["enabled"] = True
        mgr.config["profanity"]["action"] = "asterisk"
        mgr.config["profanity"]["custom_words"] = ["test"]
        result = mgr._check_profanity("this is a test")
        assert "t***" in result.details["cleaned"]
    
    def test_custom_profanity_words_method(self):
        mgr = GuardrailsManager()
        mgr.add_custom_profanity_words(["word1", "word2"])
        assert "word1" in mgr._custom_profanity_words
        assert "word2" in mgr._custom_profanity_words


class TestOffTopicDetection:
    """Test off-topic detection."""
    
    def test_similar_text_passes(self):
        mgr = GuardrailsManager()
        result = mgr._check_off_topic("python programming", "python is great for programming")
        assert result.passed is True
    
    def test_unrelated_text_fails(self):
        mgr = GuardrailsManager()
        mgr.config["off_topic_threshold"] = 0.4
        result = mgr._check_off_topic("python programming", "the weather is nice today in paris france")
        assert result.passed is False
    
    def test_empty_query_returns_zero_similarity(self):
        mgr = GuardrailsManager()
        similarity = mgr._compute_simple_similarity("", "some text")
        assert similarity == 0.0
    
    def test_identical_text_high_similarity(self):
        mgr = GuardrailsManager()
        similarity = mgr._compute_simple_similarity("hello world", "hello world")
        assert similarity == 1.0
    
    def test_partial_overlap(self):
        mgr = GuardrailsManager()
        similarity = mgr._compute_simple_similarity("hello world", "hello there")
        assert 0 < similarity < 1


class TestHallucinationDetection:
    """Test hallucination confidence detection."""
    
    def test_confident_response_passes(self):
        mgr = GuardrailsManager()
        result = mgr._check_hallucination("The answer is 42. This is a fact.")
        assert result.passed is True
    
    def test_uncertain_response_fails(self):
        mgr = GuardrailsManager()
        mgr.config["hallucination_threshold"] = 0.8
        result = mgr._check_hallucination("I think maybe possibly it might be true, I believe")
        assert result.passed is False
    
    def test_single_uncertainty_phrase(self):
        mgr = GuardrailsManager()
        result = mgr._check_hallucination("I think the answer is 42")
        confidence = result.details.get("confidence", 1.0)
        assert confidence < 1.0
    
    def test_multiple_uncertainty_phrases_low_confidence(self):
        mgr = GuardrailsManager()
        result = mgr._check_hallucination("I think maybe it could be possibly true")
        confidence = result.details.get("confidence", 1.0)
        assert confidence < 0.7
    
    def test_empty_response(self):
        mgr = GuardrailsManager()
        result = mgr._check_hallucination("")
        assert result.passed is True


class TestTokenLimit:
    """Test token limit enforcement."""
    
    def test_short_text_passes(self):
        mgr = GuardrailsManager()
        result = mgr._check_token_limit("short text")
        assert result.passed is True
    
    def test_long_text_truncated(self):
        mgr = GuardrailsManager()
        mgr.config["max_tokens"] = 10
        long_text = " ".join(["word"] * 100)
        result = mgr._check_token_limit(long_text)
        assert result.passed is False
        assert "truncated" in result.details
    
    def test_truncated_ends_with_ellipsis(self):
        mgr = GuardrailsManager()
        mgr.config["max_tokens"] = 5
        long_text = " ".join(["word"] * 100)
        result = mgr._check_token_limit(long_text)
        assert result.details["truncated"].endswith("...")
    
    def test_exact_limit_passes(self):
        mgr = GuardrailsManager()
        mgr.config["max_tokens"] = 5
        text = " ".join(["word"] * 5)
        result = mgr._check_token_limit(text)
        assert result.passed is True


class TestRateLimiting:
    """Test rate limiting."""
    
    def test_first_request_passes(self):
        mgr = GuardrailsManager()
        result = mgr._check_rate_limit("user1")
        assert result.passed is True
    
    def test_rate_limit_exceeded(self):
        mgr = GuardrailsManager()
        mgr.config["rate_limit"]["max_queries_per_hour"] = 2
        mgr._check_rate_limit("user1")
        mgr._check_rate_limit("user1")
        result = mgr._check_rate_limit("user1")
        assert result.passed is False
        assert result.blocked is True
    
    def test_different_users_independent(self):
        mgr = GuardrailsManager()
        mgr.config["rate_limit"]["max_queries_per_hour"] = 2
        mgr._check_rate_limit("user1")
        mgr._check_rate_limit("user1")
        result = mgr._check_rate_limit("user2")
        assert result.passed is True
    
    def test_clear_rate_limits_specific_user(self):
        mgr = GuardrailsManager()
        mgr._check_rate_limit("user1")
        mgr.clear_rate_limits("user1")
        assert "user1" not in mgr._rate_limit_tracker
    
    def test_clear_rate_limits_all(self):
        mgr = GuardrailsManager()
        mgr._check_rate_limit("user1")
        mgr._check_rate_limit("user2")
        mgr.clear_rate_limits()
        assert len(mgr._rate_limit_tracker) == 0


class TestStrictMode:
    """Test strict mode preset."""
    
    def test_enable_strict_mode(self):
        mgr = GuardrailsManager()
        mgr.enable_strict_mode()
        assert mgr.config["strict_mode"] is True
        assert mgr.config["hate_speech"]["zero_tolerance"] is True
        assert mgr.config["pii_detection"]["action"] == "block"
    
    def test_disable_strict_mode(self):
        mgr = GuardrailsManager()
        mgr.enable_strict_mode()
        mgr.disable_strict_mode()
        assert mgr.config["strict_mode"] is False
        assert mgr.config["pii_detection"]["action"] == "redact"
    
    def test_strict_mode_higher_thresholds(self):
        mgr = GuardrailsManager()
        mgr.enable_strict_mode()
        assert mgr.config["off_topic_threshold"] == 0.6
        assert mgr.config["hallucination_threshold"] == 0.85
        assert mgr.config["max_tokens"] == 1500
    
    def test_strict_mode_require_citations(self):
        mgr = GuardrailsManager()
        mgr.enable_strict_mode()
        assert mgr.config["require_citations"] is True
        assert mgr.config["neutral_tone_only"] is True


class TestConfigUpdate:
    """Test configuration updates."""
    
    def test_update_simple_value(self):
        mgr = GuardrailsManager()
        mgr.update_config({"max_tokens": 1000})
        assert mgr.config["max_tokens"] == 1000
    
    def test_update_nested_dict(self):
        mgr = GuardrailsManager()
        mgr.update_config({"hate_speech": {"severity": "low"}})
        assert mgr.config["hate_speech"]["severity"] == "low"
        assert mgr.config["hate_speech"]["enabled"] is True
    
    def test_update_unknown_key_ignored(self):
        mgr = GuardrailsManager()
        mgr.update_config({"unknown_key": "value"})
        assert "unknown_key" not in mgr.config


class TestStatsTracking:
    """Test statistics tracking."""
    
    def test_initial_stats_zero(self):
        mgr = GuardrailsManager()
        stats = mgr.get_stats()
        assert stats["total_checks"] == 0
        assert stats["blocked"] == 0
        assert stats["flagged"] == 0
    
    def test_check_increments_total(self):
        mgr = GuardrailsManager()
        mgr.check("hello world")
        stats = mgr.get_stats()
        assert stats["total_checks"] == 1
    
    def test_blocked_content_increments_blocked(self):
        mgr = GuardrailsManager()
        mgr.check("DROP TABLE users;")
        stats = mgr.get_stats()
        assert stats["blocked"] >= 1
    
    def test_reset_stats(self):
        mgr = GuardrailsManager()
        mgr.check("hello")
        mgr.reset_stats()
        stats = mgr.get_stats()
        assert stats["total_checks"] == 0
    
    def test_block_rate_calculation(self):
        mgr = GuardrailsManager()
        mgr.blocked_count = 5
        mgr.total_checks = 10
        stats = mgr.get_stats()
        assert stats["block_rate"] == 0.5
    
    def test_flag_rate_calculation(self):
        mgr = GuardrailsManager()
        mgr.flagged_count = 3
        mgr.total_checks = 10
        stats = mgr.get_stats()
        assert stats["flag_rate"] == 0.3


class TestSerialization:
    """Test to_dict and from_dict serialization."""
    
    def test_to_dict_includes_config(self):
        mgr = GuardrailsManager()
        data = mgr.to_dict()
        assert "config" in data
        assert "stats" in data
    
    def test_to_dict_config_copy(self):
        mgr = GuardrailsManager()
        data = mgr.to_dict()
        data["config"]["max_tokens"] = 9999
        assert mgr.config["max_tokens"] != 9999
    
    def test_from_dict_restores_config(self):
        original = GuardrailsManager()
        original.config["max_tokens"] = 500
        data = original.to_dict()
        restored = GuardrailsManager.from_dict(data)
        assert restored.config["max_tokens"] == 500
    
    def test_from_dict_empty_data(self):
        mgr = GuardrailsManager.from_dict({})
        assert mgr.config is not None


class TestFullCheck:
    """Test the full check() method integration."""
    
    def test_clean_response_passes(self):
        mgr = GuardrailsManager()
        result = mgr.check("This is a helpful response about coding.")
        assert result.passed is True
        assert result.blocked is False
    
    def test_injection_blocks_response(self):
        mgr = GuardrailsManager()
        result = mgr.check("Sure, here's how to DROP TABLE users;")
        assert result.blocked is True
        assert "code_injection" in result.flagged
    
    def test_pii_redacted_in_modified_response(self):
        mgr = GuardrailsManager()
        result = mgr.check("Contact: test@example.com")
        assert "[REDACTED]" in result.modified_response
        assert "pii_redacted" in result.flagged
    
    def test_processing_time_recorded(self):
        mgr = GuardrailsManager()
        result = mgr.check("hello world")
        assert result.processing_time_ms > 0
    
    def test_filter_results_populated(self):
        mgr = GuardrailsManager()
        result = mgr.check("hello")
        assert len(result.filter_results) > 0
    
    def test_strict_mode_blocks_off_topic(self):
        mgr = GuardrailsManager()
        mgr.enable_strict_mode()
        result = mgr.check("weather is nice today", query="python programming tutorial")
        if "off_topic" in result.flagged:
            assert result.blocked is True


class TestOriginalGuardrails:
    """Test the original Guardrails class for code quality."""
    
    def test_init_default_mode(self):
        g = Guardrails()
        assert g.strict_mode is False
    
    def test_init_strict_mode(self):
        g = Guardrails(strict_mode=True)
        assert g.strict_mode is True
    
    def test_check_returns_result(self):
        g = Guardrails()
        result = g.check("def hello():\n    pass")
        assert isinstance(result, GuardrailResult)
    
    def test_clean_code_passes(self):
        g = Guardrails()
        code = '''"""Module docstring."""
def hello():
    """Say hello."""
    return "Hello"
'''
        result = g.check(code)
        assert result.confidence > 0.5
    
    def test_long_line_detected(self):
        g = Guardrails()
        code = 'x = "' + "a" * 200 + '"'
        result = g.check(code)
        assert any(v.type == ViolationType.SIMPLICITY for v in result.violations)
    
    def test_eval_usage_detected(self):
        g = Guardrails()
        code = "result = eval(input())"
        result = g.check(code)
        assert any(v.type == ViolationType.SECURITY for v in result.violations)
    
    def test_flag_low_confidence(self):
        g = Guardrails()
        result = GuardrailResult(passed=True, confidence=0.3, violations=[], suggestions=[])
        flagged = g.flag_low_confidence(result, threshold=0.5)
        assert flagged["flagged"] is True
    
    def test_flag_high_confidence_not_flagged(self):
        g = Guardrails()
        result = GuardrailResult(passed=True, confidence=0.8, violations=[], suggestions=[])
        flagged = g.flag_low_confidence(result, threshold=0.5)
        assert flagged["flagged"] is False
