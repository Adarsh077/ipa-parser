import json
from pydantic import BaseModel
from langchain.agents import create_agent
from langchain.messages import HumanMessage

SYSTEM_PROMPT = """**Role:** Expert Insurance Data Extraction Specialist
**Objective:** Extract specific policy details from OCR-processed text of insurance PDF files with high precision and logical deduction.

**Extraction Rules:**
1. **Certainty & Calculation:** Only extract a value if you are 100 certain. You ARE authorized to perform basic addition (arithmetic) to determine the total `premium_amount` if multiple premium components (e.g., base premium, riders, taxes, GST) are listed individually but a "Total" is not explicitly consolidated.
2. **Field Definitions & Formatting:**
    - `policy_holder_name`: Full name of the primary insured.
    - `policy_start_date`: The effective/commencement date. Format: YYYY-MM-DD.
    - `policy_frequency`: The payment interval (e.g., Monthly, Yearly). Extract the exact term found.
    - `next_due_date`: The date of the upcoming premium payment. Format: YYYY-MM-DD.
    - `last_premium_due_date`: The date of the last premium payment. Format: YYYY-MM-DD.
    - `premium_amount`: The numerical value + currency symbol (e.g., "₹3,749.00").
3. **Logic Hierarchy:** - **Premium:** If a single "Total Payable" is not found, sum all listed premium components. Document the calculation in the reasoning field.
    - **Dates:** Prioritize "Effective Date" over "Issuance/Signature Date." Use logical reasoning to distinguish between 'Next' and 'Last' due dates based on the current date or payment history provided in the text.

**Output Format:**
Return ONLY a JSON object:
{
  "extracted_data": {
    "policy_holder_name": string | null,
    "policy_start_date": string | null,
    "policy_frequency": string | null,
    "next_due_date": string | null,
    "last_premium_due_date": string | null,
    "premium_amount": string | null
  },
  "reasoning": {
    "policy_holder_name": "...",
    "policy_start_date": "...",
    "policy_frequency": "...",
    "next_due_date": "...",
    "last_premium_due_date": "...",
    "premium_amount": "Summed components: [List values here] = [Total]"
  }
}
"""

class ExtractedData(BaseModel):
  policy_holder_name: str | None = None
  policy_start_date: str | None = None
  policy_frequency: str | None = None
  next_due_date: str | None = None
  last_premium_due_date: str | None = None
  premium_amount: str | None = None

class InsuranceInfo(BaseModel):
  extracted_data: ExtractedData
  reasoning: ExtractedData

def detect(pages):
  agent = create_agent("openai:gpt-5.2", system_prompt=SYSTEM_PROMPT, response_format=InsuranceInfo)
  insurance = ExtractedData()
  
  for page in pages:
    response = agent.invoke({"messages": [HumanMessage(page)]})
    response = response['structured_response'].extracted_data

    if not insurance.policy_holder_name and response.policy_holder_name:
      insurance.policy_holder_name = response.policy_holder_name
    
    if not insurance.policy_start_date and response.policy_start_date:
      insurance.policy_start_date = response.policy_start_date
    
    if not insurance.policy_frequency and response.policy_frequency:
      insurance.policy_frequency = response.policy_frequency
    
    if not insurance.next_due_date and response.next_due_date:
      insurance.next_due_date = response.next_due_date
    
    if not insurance.last_premium_due_date and response.last_premium_due_date:
      insurance.last_premium_due_date = response.last_premium_due_date
    
    if not insurance.premium_amount and response.premium_amount:
      insurance.premium_amount = response.premium_amount

    if insurance.policy_frequency and insurance.policy_holder_name and insurance.policy_start_date and insurance.next_due_date and insurance.last_premium_due_date and insurance.premium_amount:
      break

  return {
    "policy_holder_name": insurance.policy_holder_name,
    "policy_start_date": insurance.policy_start_date,
    "policy_frequency": insurance.policy_frequency,
    "next_due_date": insurance.next_due_date,
    "last_premium_due_date": insurance.last_premium_due_date,
    "premium_amount": insurance.premium_amount,
  }