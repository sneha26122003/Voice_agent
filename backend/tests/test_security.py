import pytest
import asyncio
from app.security.risk_classifier import RiskClassifier, RiskLevel

classifier = RiskClassifier()

def test_low_risk_screenshot():
    result = classifier.classify_fast("take a screenshot")
    assert result is not None
    assert result.level == RiskLevel.LOW
    assert result.can_auto_execute == True

def test_low_risk_search():
    result = classifier.classify_fast("search for python tutorials")
    assert result is not None
    assert result.level == RiskLevel.LOW

def test_medium_risk_type():
    result = classifier.classify_fast("type hello world")
    assert result is not None
    assert result.level == RiskLevel.MEDIUM

def test_high_risk_delete():
    result = classifier.classify_fast("delete all files on desktop")
    assert result is not None
    assert result.level == RiskLevel.HIGH
    assert result.requires_approval == True

def test_critical_risk_format():
    result = classifier.classify_fast("format c drive")
    assert result is not None
    assert result.level == RiskLevel.CRITICAL
    assert result.requires_confirmation == True

def test_high_risk_install():
    result = classifier.classify_fast("install software")
    assert result is not None
    assert result.level == RiskLevel.HIGH

@pytest.mark.asyncio
async def test_gemini_fallback():
    result = await classifier.classify("open notepad and write a note")
    assert result is not None
    assert result.level in [RiskLevel.LOW, RiskLevel.MEDIUM]