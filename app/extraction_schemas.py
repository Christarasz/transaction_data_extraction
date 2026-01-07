"""
Pydantic models for extraction schemas per category.
These models define the exact structure of extracted data for each FNOL category.
All fields use nested parent-child hierarchical structure.
"""
from typing import Optional, Union, List, Dict, Any, Type
from pydantic import BaseModel, Field


# ========================================================================
# BASE MODELS
# ========================================================================
class ExtractionField(BaseModel):
    """Base model for an extracted field with confidence and source"""
    value: Optional[Union[str, int, float, bool, List[str]]] = Field(
        None,
        description="Extracted value or null if not found"
    )
    confidence: int = Field(
        ...,
        ge=0,
        le=100,
        description="Confidence score 0-100"
    )
    source: str = Field(
        ...,
        description="Where this value was found (e.g., 'ACORD form Section 2', 'Email body')"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "value": "John Smith",
                "confidence": 95,
                "source": "ACORD form Section 1 - Insured Information"
            }
        }


# ========================================================================
# FNOL AUTO - Hierarchical Structure
# ========================================================================
class ClaimInformationAuto(BaseModel):
    """Claim information parent group for Auto FNOL"""
    claim_number: ExtractionField = Field(..., description="Chubb claim number (typically null for FNOL)")
    report_date: ExtractionField = Field(..., description="Date loss was reported (YYYY-MM-DD)")


class PolicyInformationAuto(BaseModel):
    """Policy information parent group for Auto FNOL"""
    policy_number: ExtractionField = Field(..., description="Insurance policy number")
    policy_type: ExtractionField = Field(..., description="Type of auto policy")
    effective_date: ExtractionField = Field(..., description="Policy effective date (YYYY-MM-DD)")
    expiration_date: ExtractionField = Field(..., description="Policy expiration date (YYYY-MM-DD)")


class InsuredInformationAuto(BaseModel):
    """Insured information parent group for Auto FNOL"""
    first_name: ExtractionField = Field(..., description="Insured first name")
    last_name: ExtractionField = Field(..., description="Insured last name")
    business_name: ExtractionField = Field(..., description="Business name if commercial policy")
    address_line1: ExtractionField = Field(..., description="Street address")
    address_line2: ExtractionField = Field(..., description="Apartment/suite number")
    city: ExtractionField = Field(..., description="City")
    state: ExtractionField = Field(..., description="State (2-letter code)")
    zip_code: ExtractionField = Field(..., description="ZIP code")
    phone: ExtractionField = Field(..., description="Primary phone number")
    email: ExtractionField = Field(..., description="Email address")


class LossInformationAuto(BaseModel):
    """Loss information parent group for Auto FNOL"""
    date_of_loss: ExtractionField = Field(..., description="Date incident occurred (YYYY-MM-DD)")
    time_of_loss: ExtractionField = Field(..., description="Time incident occurred (HH:MM)")
    loss_location: ExtractionField = Field(..., description="Address or description where loss occurred")
    loss_description: ExtractionField = Field(..., description="Detailed description of what happened")
    cause_of_loss: ExtractionField = Field(..., description="Primary cause (collision, theft, etc.)")
    police_report_number: ExtractionField = Field(..., description="Police report number")
    police_department: ExtractionField = Field(..., description="Police department name")


class VehicleInformation(BaseModel):
    """Vehicle information parent group for Auto FNOL"""
    year: ExtractionField = Field(..., description="Vehicle year")
    make: ExtractionField = Field(..., description="Vehicle make (Honda, Ford, etc.)")
    model: ExtractionField = Field(..., description="Vehicle model (Accord, F-150, etc.)")
    vin: ExtractionField = Field(..., description="17-character VIN")
    license_plate: ExtractionField = Field(..., description="License plate number")
    license_state: ExtractionField = Field(..., description="State of registration")
    vehicle_owner: ExtractionField = Field(..., description="Owner name if different from insured")
    damage_description: ExtractionField = Field(..., description="Description of vehicle damage")


class DriverInformation(BaseModel):
    """Driver information parent group for Auto FNOL"""
    driver_name: ExtractionField = Field(..., description="Name of driver at time of loss")
    driver_relationship: ExtractionField = Field(..., description="Relationship to insured")
    driver_license_number: ExtractionField = Field(..., description="Driver license number")
    driver_license_state: ExtractionField = Field(..., description="Driver license state")


class ClaimantInformationAuto(BaseModel):
    """Claimant information parent group for Auto FNOL"""
    claimant_type: ExtractionField = Field(..., description="First party or Third party")
    claimant_name: ExtractionField = Field(..., description="Claimant name if different from insured")
    claimant_phone: ExtractionField = Field(..., description="Claimant phone")
    claimant_email: ExtractionField = Field(..., description="Claimant email")
    injury_description: ExtractionField = Field(..., description="Description of injuries if applicable")


class FinancialInformationAuto(BaseModel):
    """Financial information parent group for Auto FNOL"""
    estimated_loss_amount: ExtractionField = Field(..., description="Estimated total loss (numeric only)")
    deductible_amount: ExtractionField = Field(..., description="Policy deductible (numeric only)")
    vehicle_repair_estimate: ExtractionField = Field(..., description="Repair estimate (numeric only)")
    towing_cost: ExtractionField = Field(..., description="Towing costs (numeric only)")
    rental_cost: ExtractionField = Field(..., description="Rental costs (numeric only)")


class BrokerAgentInformation(BaseModel):
    """Broker/Agent information parent group"""
    broker_name: ExtractionField = Field(..., description="Broker or agent name")
    broker_company: ExtractionField = Field(..., description="Brokerage company name")
    broker_phone: ExtractionField = Field(..., description="Broker phone")
    broker_email: ExtractionField = Field(..., description="Broker email")


class AttachmentsInformation(BaseModel):
    """Attachments information parent group"""
    acord_form_present: ExtractionField = Field(..., description="Automobile Loss Notice attached (true/false)")
    police_report_attached: ExtractionField = Field(..., description="Police report attached (true/false)")
    photos_attached: ExtractionField = Field(..., description="Photos attached (true/false)")
    repair_estimate_attached: ExtractionField = Field(..., description="Repair estimate attached (true/false)")
    other_documents: ExtractionField = Field(..., description="List of other documents")


class FNOLAutoExtraction(BaseModel):
    """Complete extraction schema for FNOL Auto with hierarchical structure"""
    claim_information: ClaimInformationAuto
    policy_information: PolicyInformationAuto
    insured_information: InsuredInformationAuto
    loss_information: LossInformationAuto
    vehicle_information: VehicleInformation
    driver_information: DriverInformation
    claimant_information: ClaimantInformationAuto
    financial_information: FinancialInformationAuto
    broker_agent_information: BrokerAgentInformation
    attachments: AttachmentsInformation


# ========================================================================
# FNOL GENERAL LIABILITY - Hierarchical Structure
# ========================================================================
class ClaimInformationGL(BaseModel):
    """Claim information parent group for General Liability FNOL"""
    claim_number: ExtractionField = Field(..., description="Chubb claim number. It can contain oly letters and numbers but not any special symbols. So, if there are any special symbols in between just get dir of them and keep letters and numbers only.")
    report_date: ExtractionField = Field(..., description="Report date (YYYY-MM-DD)")


class PolicyInformationGL(BaseModel):
    """Policy information parent group for General Liability FNOL"""
    policy_number: ExtractionField = Field(..., description="GL policy number")
    policy_type: ExtractionField = Field(..., description="Type of GL policy")


class InsuredInformationGL(BaseModel):
    """Insured information parent group for General Liability FNOL"""
    business_name: ExtractionField = Field(..., description="Insured business name")
    contact_person: ExtractionField = Field(..., description="Primary contact name")
    address_line1: ExtractionField = Field(..., description="Street address")
    city: ExtractionField = Field(..., description="City")
    state: ExtractionField = Field(..., description="State")
    zip_code: ExtractionField = Field(..., description="ZIP code")
    phone: ExtractionField = Field(..., description="Phone number")
    email: ExtractionField = Field(..., description="Email address")


class LossInformationGL(BaseModel):
    """Loss information parent group for General Liability FNOL"""
    date_of_loss: ExtractionField = Field(..., description="Date of incident (YYYY-MM-DD)")
    loss_location: ExtractionField = Field(..., description="Where incident occurred")
    loss_description: ExtractionField = Field(..., description="What happened")
    alleged_cause: ExtractionField = Field(..., description="Alleged cause of injury/damage")


class ClaimantInformationGL(BaseModel):
    """Claimant information parent group for General Liability FNOL"""
    claimant_name: ExtractionField = Field(..., description="Third party claimant name")
    claimant_type: ExtractionField = Field(..., description="Individual, business, etc.")
    injury_type: ExtractionField = Field(..., description="Bodily injury, property damage, personal injury")
    injury_description: ExtractionField = Field(..., description="Description of injury/damage")
    claimant_phone: ExtractionField = Field(..., description="Claimant phone")
    claimant_address: ExtractionField = Field(..., description="Claimant address")


class FinancialInformationGL(BaseModel):
    """Financial information parent group for General Liability FNOL"""
    estimated_loss_amount: ExtractionField = Field(..., description="Estimated total exposure (numeric)")
    property_damage_amount: ExtractionField = Field(..., description="Property damage amount (numeric)")
    medical_expenses: ExtractionField = Field(..., description="Medical expenses (numeric)")
    demand_amount: ExtractionField = Field(..., description="Demand amount (numeric)")


class FNOLGeneralLiabilityExtraction(BaseModel):
    """Complete extraction schema for FNOL General Liability"""
    claim_information: ClaimInformationGL
    policy_information: PolicyInformationGL
    insured_information: InsuredInformationGL
    loss_information: LossInformationGL
    claimant_information: ClaimantInformationGL
    financial_information: FinancialInformationGL


# ========================================================================
# FNOL PROPERTY - Hierarchical Structure
# ========================================================================
class ClaimInformationProperty(BaseModel):
    """Claim information parent group for Property FNOL"""
    claim_number: ExtractionField = Field(..., description="Chubb claim number")
    report_date: ExtractionField = Field(..., description="Report date (YYYY-MM-DD)")


class PolicyInformationProperty(BaseModel):
    """Policy information parent group for Property FNOL"""
    policy_number: ExtractionField = Field(..., description="Property policy number")
    coverage_type: ExtractionField = Field(..., description="Building, contents, business interruption, etc.")


class InsuredInformationProperty(BaseModel):
    """Insured information parent group for Property FNOL"""
    insured_name: ExtractionField = Field(..., description="Insured name")
    business_name: ExtractionField = Field(..., description="Business name if commercial")
    contact_phone: ExtractionField = Field(..., description="Contact phone")
    contact_email: ExtractionField = Field(..., description="Contact email")


class PropertyInformation(BaseModel):
    """Property information parent group for Property FNOL"""
    property_address: ExtractionField = Field(..., description="Address of damaged property")
    property_type: ExtractionField = Field(..., description="Residential, commercial, warehouse, etc.")
    property_use: ExtractionField = Field(..., description="How property is used")


class LossInformationProperty(BaseModel):
    """Loss information parent group for Property FNOL"""
    date_of_loss: ExtractionField = Field(..., description="Date of loss (YYYY-MM-DD)")
    time_of_loss: ExtractionField = Field(..., description="Time of loss (HH:MM)")
    cause_of_loss: ExtractionField = Field(..., description="Fire, water, wind, theft, vandalism, etc.")
    loss_description: ExtractionField = Field(..., description="Description of what happened")
    extent_of_damage: ExtractionField = Field(..., description="Partial, total, specific areas")


class FinancialInformationProperty(BaseModel):
    """Financial information parent group for Property FNOL"""
    estimated_loss_amount: ExtractionField = Field(..., description="Total estimated loss (numeric)")
    building_damage_estimate: ExtractionField = Field(..., description="Building damage (numeric)")
    contents_damage_estimate: ExtractionField = Field(..., description="Contents damage (numeric)")
    business_interruption_estimate: ExtractionField = Field(..., description="Business interruption (numeric)")
    deductible_amount: ExtractionField = Field(..., description="Deductible (numeric)")


class FNOLPropertyExtraction(BaseModel):
    """Complete extraction schema for FNOL Property"""
    claim_information: ClaimInformationProperty
    policy_information: PolicyInformationProperty
    insured_information: InsuredInformationProperty
    property_information: PropertyInformation
    loss_information: LossInformationProperty
    financial_information: FinancialInformationProperty


# ========================================================================
# FNOL FINANCIAL LINES - Hierarchical Structure
# ========================================================================
class ClaimInformationFinancial(BaseModel):
    """Claim information parent group for Financial Lines FNOL"""
    claim_number: ExtractionField = Field(..., description="Chubb claim number")
    report_date: ExtractionField = Field(..., description="Report date (YYYY-MM-DD)")


class PolicyInformationFinancial(BaseModel):
    """Policy information parent group for Financial Lines FNOL"""
    policy_number: ExtractionField = Field(..., description="Financial lines policy number")
    coverage_type: ExtractionField = Field(..., description="D&O, E&O, EPL, Cyber, Fidelity, Fiduciary")


class InsuredInformationFinancial(BaseModel):
    """Insured information parent group for Financial Lines FNOL"""
    company_name: ExtractionField = Field(..., description="Company name")
    contact_person: ExtractionField = Field(..., description="Primary contact")
    contact_title: ExtractionField = Field(..., description="Contact title/role")
    contact_phone: ExtractionField = Field(..., description="Contact phone")
    contact_email: ExtractionField = Field(..., description="Contact email")


class IncidentInformation(BaseModel):
    """Incident information parent group for Financial Lines FNOL"""
    incident_date: ExtractionField = Field(..., description="Incident/discovery date (YYYY-MM-DD)")
    incident_type: ExtractionField = Field(..., description="Lawsuit, regulatory action, cyber breach, fraud, etc.")
    incident_description: ExtractionField = Field(..., description="Description of incident")


class LegalInformation(BaseModel):
    """Legal information parent group for Financial Lines FNOL"""
    lawsuit_filed: ExtractionField = Field(..., description="Lawsuit filed (true/false)")
    court_name: ExtractionField = Field(..., description="Court name")
    case_number: ExtractionField = Field(..., description="Case number")
    plaintiff_name: ExtractionField = Field(..., description="Plaintiff name")
    allegations: ExtractionField = Field(..., description="Nature of allegations")


class FinancialInformationFinancial(BaseModel):
    """Financial information parent group for Financial Lines FNOL"""
    estimated_exposure: ExtractionField = Field(..., description="Estimated exposure (numeric)")
    demand_amount: ExtractionField = Field(..., description="Demand amount (numeric)")
    defense_costs_estimate: ExtractionField = Field(..., description="Defense costs estimate (numeric)")


class FNOLFinancialLinesExtraction(BaseModel):
    """Complete extraction schema for FNOL Financial Lines"""
    claim_information: ClaimInformationFinancial
    policy_information: PolicyInformationFinancial
    insured_information: InsuredInformationFinancial
    incident_information: IncidentInformation
    legal_information: LegalInformation
    financial_information: FinancialInformationFinancial


# ========================================================================
# FNOL WORKERS COMPENSATION - Hierarchical Structure
# ========================================================================
class ClaimInformationWC(BaseModel):
    """Claim information parent group for Workers Compensation FNOL"""
    claim_number: ExtractionField = Field(..., description="Chubb claim number")
    report_date: ExtractionField = Field(..., description="Report date (YYYY-MM-DD)")


class PolicyInformationWC(BaseModel):
    """Policy information parent group for Workers Compensation FNOL"""
    policy_number: ExtractionField = Field(..., description="Workers comp policy number")


class EmployerInformation(BaseModel):
    """Employer information parent group for Workers Compensation FNOL"""
    employer_name: ExtractionField = Field(..., description="Employer name")
    employer_address: ExtractionField = Field(..., description="Employer address")
    employer_phone: ExtractionField = Field(..., description="Employer phone")
    contact_person: ExtractionField = Field(..., description="Contact person")


class EmployeeInformation(BaseModel):
    """Employee information parent group for Workers Compensation FNOL"""
    employee_name: ExtractionField = Field(..., description="Employee name")
    date_of_birth: ExtractionField = Field(..., description="Employee DOB (YYYY-MM-DD)")
    job_title: ExtractionField = Field(..., description="Job title")
    hire_date: ExtractionField = Field(..., description="Hire date (YYYY-MM-DD)")
    wage_information: ExtractionField = Field(..., description="Wage information")


class InjuryInformation(BaseModel):
    """Injury information parent group for Workers Compensation FNOL"""
    date_of_injury: ExtractionField = Field(..., description="Injury date (YYYY-MM-DD)")
    time_of_injury: ExtractionField = Field(..., description="Injury time (HH:MM)")
    location_of_injury: ExtractionField = Field(..., description="Where on premises injury occurred")
    injury_description: ExtractionField = Field(..., description="Description of injury")
    body_parts_affected: ExtractionField = Field(..., description="Body parts affected")
    injury_cause: ExtractionField = Field(..., description="How injury occurred")


class MedicalInformation(BaseModel):
    """Medical information parent group for Workers Compensation FNOL"""
    medical_treatment_required: ExtractionField = Field(..., description="Medical treatment required (true/false)")
    treating_physician: ExtractionField = Field(..., description="Treating physician name")
    hospital_name: ExtractionField = Field(..., description="Hospital name")
    lost_time_from_work: ExtractionField = Field(..., description="Lost time from work (true/false)")
    expected_return_date: ExtractionField = Field(..., description="Expected return date (YYYY-MM-DD)")


class FNOLWorkersCompensationExtraction(BaseModel):
    """Complete extraction schema for FNOL Workers Compensation"""
    claim_information: ClaimInformationWC
    policy_information: PolicyInformationWC
    employer_information: EmployerInformation
    employee_information: EmployeeInformation
    injury_information: InjuryInformation
    medical_information: MedicalInformation


# ========================================================================
# FNOL OTHER - Minimal Structure
# ========================================================================
class ClaimInformationOther(BaseModel):
    """Claim information parent group for FNOL Other"""
    claim_number: ExtractionField = Field(..., description="Chubb claim number")
    report_date: ExtractionField = Field(..., description="Report date (YYYY-MM-DD)")


class PolicyInformationOther(BaseModel):
    """Policy information parent group for FNOL Other"""
    policy_number: ExtractionField = Field(..., description="Policy number")


class LossInformationOther(BaseModel):
    """Loss information parent group for FNOL Other"""
    date_of_loss: ExtractionField = Field(..., description="Date of loss (YYYY-MM-DD)")
    loss_description: ExtractionField = Field(..., description="Description of loss")


class FNOLOtherExtraction(BaseModel):
    """Complete extraction schema for FNOL Other"""
    claim_information: ClaimInformationOther
    policy_information: PolicyInformationOther
    loss_information: LossInformationOther


# ========================================================================
# OTHER (Non-FNOL) - Follow-up/Existing Claims
# ========================================================================
class ExistingClaimInformation(BaseModel):
    """Existing claim information parent group for OTHER category"""
    claim_number: ExtractionField = Field(..., description="Existing Chubb claim number")
    request_type: ExtractionField = Field(..., description="Status update, supplemental docs, adjuster contact, etc.")
    request_description: ExtractionField = Field(..., description="What is being requested or provided")


class SubmitterInformation(BaseModel):
    """Submitter information parent group for OTHER category"""
    submitter_name: ExtractionField = Field(..., description="Submitter name")
    submitter_email: ExtractionField = Field(..., description="Submitter email")
    submitter_role: ExtractionField = Field(..., description="Broker, insured, claimant, attorney, etc.")


class AdditionalInformation(BaseModel):
    """Additional information parent group for OTHER category"""
    documents_provided: ExtractionField = Field(..., description="List of documents included")
    notes: ExtractionField = Field(..., description="Additional context or notes")


class OtherExtraction(BaseModel):
    """Complete extraction schema for OTHER (non-FNOL follow-ups)"""
    existing_claim_information: ExistingClaimInformation
    submitter_information: SubmitterInformation
    additional_information: AdditionalInformation


# ========================================================================
# REGISTRY
# ========================================================================
EXTRACTION_SCHEMA_REGISTRY: Dict[str, Type[BaseModel]] = {
    "First Notification of Loss (FNOL) - Auto": FNOLAutoExtraction,
    "First Notification of Loss (FNOL) - General Liability": FNOLGeneralLiabilityExtraction,
    "First Notification of Loss (FNOL) - Financial Lines": FNOLFinancialLinesExtraction,
    "First Notification of Loss (FNOL) - Property": FNOLPropertyExtraction,
    "First Notification of Loss (FNOL) - Workers Compensation": FNOLWorkersCompensationExtraction,
    "First Notification of Loss (FNOL) - Other": FNOLOtherExtraction,
    "OTHER": OtherExtraction,
}


def get_extraction_model(category: str) -> Type[BaseModel]:
    """
    Get the Pydantic model for a given category
    
    Args:
        category: The document category
        
    Returns:
        Pydantic model class for the category
        
    Raises:
        ValueError: If category not found in registry
    """
    if category not in EXTRACTION_SCHEMA_REGISTRY:
        raise ValueError(
            f"No extraction schema found for category: {category}. "
            f"Available categories: {list(EXTRACTION_SCHEMA_REGISTRY.keys())}"
        )
    
    return EXTRACTION_SCHEMA_REGISTRY[category]


def has_extraction_model(category: str) -> bool:
    """
    Check if extraction model exists for a category
    
    Args:
        category: The document category
        
    Returns:
        True if model exists, False otherwise
    """
    return category in EXTRACTION_SCHEMA_REGISTRY


def get_extraction_schema_json(category: str) -> Dict[str, Any]:
    """
    Get the JSON schema for a given category (for use in LLM prompts)
    
    Args:
        category: The document category
        
    Returns:
        JSON schema as dictionary
        
    Raises:
        ValueError: If category not found
    """
    model = get_extraction_model(category)
    return model.model_json_schema()


def get_all_categories() -> List[str]:
    """
    Get list of all available categories
    
    Returns:
        List of category names
    """
    return list(EXTRACTION_SCHEMA_REGISTRY.keys())


def validate_extraction_data(category: str, data: Dict[str, Any]) -> BaseModel:
    """
    Validate extraction data against the schema for a category
    
    Args:
        category: The document category
        data: Extracted data dictionary
        
    Returns:
        Validated Pydantic model instance
        
    Raises:
        ValueError: If category not found
        ValidationError: If data doesn't match schema
    """
    model = get_extraction_model(category)
    return model(**data)