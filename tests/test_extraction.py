import pytest
from app.models import ClassificationMessage, ClassificationResult
from app.extraction_service import extraction_service
from app.extraction_schemas import (
    FinancialReportingExtraction,
    TaxationExtraction,
    ExtractionField,
    get_extraction_model,
    has_extraction_model
)


def test_should_extract_high_confidence():
    """Test that high confidence non-Other categories should extract"""
    msg = ClassificationMessage(
        input_text="Sample tax document",
        classification=ClassificationResult(
            category="Taxation",
            confidence=85.0,
            reasoning="Clear tax content"
        ),
        status="success"
    )
    assert extraction_service.should_extract(msg) == True


def test_should_not_extract_low_confidence():
    """Test that low confidence should go to HITL"""
    msg = ClassificationMessage(
        input_text="Sample document",
        classification=ClassificationResult(
            category="Taxation",
            confidence=60.0,
            reasoning="Unclear"
        ),
        status="success"
    )
    assert extraction_service.should_extract(msg) == False


def test_should_not_extract_other_category():
    """Test that 'Other' category should go to HITL"""
    msg = ClassificationMessage(
        input_text="Random document",
        classification=ClassificationResult(
            category="Other",
            confidence=95.0,
            reasoning="Does not fit categories"
        ),
        status="success"
    )
    assert extraction_service.should_extract(msg) == False


def test_extraction_schema_exists():
    """Test that extraction schemas exist for valid categories"""
    assert has_extraction_model("Financial Reporting") == True
    assert has_extraction_model("Taxation") == True
    assert has_extraction_model("Invalid Category") == False


def test_get_extraction_model():
    """Test getting extraction model for a category"""
    model = get_extraction_model("Financial Reporting")
    assert model == FinancialReportingExtraction
    
    model = get_extraction_model("Taxation")
    assert model == TaxationExtraction


def test_financial_reporting_extraction_validation():
    """Test Pydantic validation for Financial Reporting extraction"""
    extraction_data = {
        "reporting_period": {
            "value": "Q1 2023",
            "confidence": 90.0,
            "reasoning": "Clearly stated"
        },
        "total_revenue": {
            "value": "25000 euros",
            "confidence": 95.0,
            "reasoning": "Explicitly mentioned"
        },
        "report_type": {
            "value": "Income Statement",
            "confidence": 85.0,
            "reasoning": "Inferred from context"
        }
    }
    
    validated = FinancialReportingExtraction(**extraction_data)
    assert validated.reporting_period.value == "Q1 2023"
    assert validated.total_revenue.confidence == 95.0


def test_extraction_field_with_null_value():
    """Test ExtractionField with null value"""
    field = ExtractionField(
        value=None,
        confidence=20.0,
        reasoning="Information not found in document"
    )
    assert field.value is None
    assert field.confidence == 20.0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])