import os
import json
from groq import Groq
from pydantic import BaseModel, ValidationError ,Field #5 import of validationerror
from typing import List
from dotenv import load_dotenv  #2 not load the dotenv so can't access api key from env file

load_dotenv()  #3 load the env

my_api_key = os.getenv("GROQ_API_KEY")

client = Groq(api_key=my_api_key)

# client = Groq(api_key=os.getenv("GROQ_API_KEY")) #1 this is first bug because api_key client option must be set either by passing api_key to the client or setting the GROQ_API_KEY environment variable

MODEL = "openai/gpt-oss-120b"

class TicketInfo(BaseModel):
    customer_name: str
    issue: str
    urgency: int = Field(ge=1, le=5) #1 to 5 field
    tags : List[str] #8 we change from = to : for class format

def extract_ticket(message: str) -> TicketInfo:
    if not my_api_key:
        raise ValueError("Api is not found")

    #6 system role always first because we always tell how model should behave then give the user prompt to model understand how to reply that
    messages = [
        {"role": "system", "content":"Extract ticket info as JSON with keys: customer_name, issue, urgency (1-5), tags." },
        {"role": "user", "content": message},
    ]

    response = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        response_format={"type": "json_object"},
        timeout=30 #timeout 30
    )
    result = response.choices[0].message.content #7 content is not written 

    try:
        return TicketInfo.model_validate_json(result)
    
    except ValidationError as e:
        raise ValueError(f"Invalid json response: {e}") from e    #4 ValidationError not importated model will confused which validationerror if unstructured data is passed

def extract_many(messages: list[str]) -> list[TicketInfo]:
    tickets = []
    for m in messages:
        tickets.append(extract_ticket(m))
    return tickets

if __name__ == "__main__":
    print(extract_many(["Hi I'm Rahul, my payment failed twice, please fix ASAP"]))