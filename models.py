
from datetime import date 
from typing import Literal 

from pydantic import BaseModel 

class Letter(BaseModel):
    # What the LLM reads from one filled-out letter form.  
    """
    What Claude reads from one letter.
    Contains all relevant information extracted from the letter.
    """
    sender: str
    letter_type: Literal["claim_notice", "hearing_notice", "decision", "tax_notice", "information"]
    client: str
    employee: str | None
    reference_number: str | None
    due_date: date | None
    response_method: Literal["portal", "mail", "none"]
    portal_address: str | None
    access_code: str | None
    unclear_fields: list[str]

class WorkItem(BaseModel):
    """
    Represents a work item generated from a letter.
    Contains all necessary information for processing the work item.
    """
    file: str
    letter: Letter | None
    route: Literal["review", "portal", "mail", "file"] = "review"
    reason: str = ""
    document: str | None = None
          