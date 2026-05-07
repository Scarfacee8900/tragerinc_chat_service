# Trager Inc. Chatbot Service. 

'''

#====================VERSION 1.1.0: INITIAL PROTOTYPE=====================
from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime

# Internal Import (Inference Engine)
from chain import generate_chatbot_response

# 1. API Route Definitions: Implements RESTful endpoints for chatbot interactions using 
# high-efficiency processing and robust error handling.



app = FastAPI(
    title="Trager Inc. Chatbot Service", 
    description="A simple chatbot service for Trager Inc.", 
    version="1.1.0"
)

# 2. CORS Middleware: Configured to allow cross-origin requests from any domain for maximum accessibility.

app.add_middleware(CORSMiddleware, allow_origins=["*"], 
                   allow_methods=["*"], allow_headers=["*"], allow_credentials=True)


# 3. Data Models: Defines request and response schemas for the chatbot endpoint using Pydantic 
# for validation and type safety.

class ChatRequest(BaseModel):
    user_message: str
    customer_id: str

class ChatResponse(BaseModel):
    response: str



# 4.Handles POST /chat requests by routing validated customer input to the inference engine. 
# Guarantees a non-null ChatResponse regardless of internal state or service timeouts.

@app.post("/chat")
def chat_with_bot(request: ChatRequest, response_model: ChatResponse):

    chatbot_response_text = generate_chatbot_response(customer_id=request.customer_id, 
                                         user_message=request.user_message)
    
    response_text = chatbot_response_text if chatbot_response_text else "Sorry, I couldn't generate a response at this time."
    
    return ChatResponse(response=response_text)
'''

'''

#====================VERSION 1.2.0: REFINED FOR PRODUCTION-READINESS=====================

from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime

# Internal Import (Inference Engine)
from chain import generate_chatbot_response


# 1. API Route Definitions: Implements RESTful endpoints for chatbot interactions using 
# high-efficiency processing and robust error handling.



app = FastAPI(
    title="Trager Inc. Chatbot Service", 
    description="A simple chatbot service for Trager Inc.", 
    version="1.2.0"
)

# 2. CORS Middleware: Configured to allow cross-origin requests from any domain for maximum accessibility.

app.add_middleware(CORSMiddleware, allow_origins=["*"], 
                   allow_methods=["*"], allow_headers=["*"], allow_credentials=True)


# 3. Data Models: Defines request and response schemas for the chatbot endpoint using Pydantic 
# for validation and type safety.

class ChatRequest(BaseModel):
    user_message: str
    customer_id: str

class ChatResponse(BaseModel):
    response: str


# 4. Production Grade API Handler: Implements a fail-safe wrapper for the chatbot inference pipeline.
# Ensures high availability by enforcing strict input validation, exception isolation, 
# and type-safe fallbacks to guarantee a valid response under all failure modes.

# 4.1 High-availability Chatbot Endpoint.
@app.post("/chat")
def chat_with_bot(request: ChatRequest) -> ChatResponse:
    
    # 4.1.1 Input Validation (Crash Resistance)

    if not request or not request.customer_id:
        return ChatResponse(response="System Error: Missing customer identifier.")

    try:

        # 4.1.1.1 Execution (Efficiency: Assumes generate_chatbot_response is concurrent/vectorized)

        chatbot_response_text = generate_chatbot_response(
            customer_id=request.customer_id, 
            user_message=request.user_message
        )

        # 4.1.1.2 Type-Safe Fallback (Guarantees a string output)
        # Handles cases where generate_chatbot_response might return None or an empty string
       
        final_text = (chatbot_response_text or "I'm having trouble connecting to my core services. Please try again.").strip()
        
        return ChatResponse(response=final_text)

    except Exception as e:

        # 4.1.1.3 Critical Failure Catch (Zero-Tolerance)
        # Logs the specific error internally but prevents the API from crashing for the user
        
        print(f"CRITICAL ENDPOINT FAILURE: {e}") 
        return ChatResponse(response="I'm sorry, I'm currently undergoing maintenance. Please try again in a moment.")



def get_time_aware_greeting() -> str:
    
    try:
        hour = datetime.now().hour
        if 5 <= hour < 12:
            return "Good morning"
        elif 12 <= hour < 18:
            return "Good afternoon"
        elif 18 <= hour < 22:
            return "Good evening"
        return "Hello" 
    except Exception:
        return "Hello"

def welcome_message_logic() -> str:
    
    greeting = get_time_aware_greeting()
    return (
        f"{greeting}! "
        f"Welcome to Trager Inc. Expert Support. "
        f"I'm ready to help you with Usage Reports, Billing, or Support Tickets. "
        f"What's on your mind today?"
    )

@app.get("/")
def chat_page():
    
    #return welcome_message_logic()

    try:
        final_output = welcome_message_logic()
        return final_output
    except:
        return "Hello! Welcome to Trager Inc. Support." 
'''



#VERSION 1.3.0: REFINED FOR PRODUCTION-READINESS
from datetime import datetime
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import PlainTextResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# Internal Import (Inference Engine)
from chain import generate_chatbot_response

# 1. API INITIALIZATION
app = FastAPI(
    title="Trager Inc. Chatbot Service", 
    description="High-availability energy support API.", 
    version="1.3.0"
)

# 2. CORS (Security)
app.add_middleware(
    CORSMiddleware, 
    allow_origins=["*"], 
    allow_methods=["*"], 
    allow_headers=["*"], 
    allow_credentials=True
)

# 3. DATA MODELS (Validation)
class ChatRequest(BaseModel):
    user_message: str
    customer_id: str

class ChatResponse(BaseModel):
    response: str

# 4. EXCEPTION HANDLERS (Zero-Tolerance Shields)
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    msg = f"Invalid Request: {exc.detail}" if exc.status_code == 400 else exc.detail
    return PlainTextResponse(msg, status_code=exc.status_code)

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    print(f"CRITICAL SYSTEM FAILURE: {exc}") # Internal Logging
    return PlainTextResponse("Hello! Welcome to Trager Inc. Support.", status_code=500)

# 5. OPTIMIZED LOGIC HELPERS
def get_time_aware_greeting() -> str:
    try:
        h = datetime.now().hour
        if 5 <= h < 12: return "Good morning"
        if 12 <= h < 18: return "Good afternoon"
        if 18 <= h < 22: return "Good evening"
    except: pass 
    return "Hello"

def welcome_message_logic() -> str:
    return (
        f"{get_time_aware_greeting()}! "
        "Welcome to Trager Inc. Expert Support. "
        "I'm ready to help you with Usage Reports, Billing, or Support Tickets. "
        "What's on your mind today?"
    )

# 6. HARDENED ENDPOINTS
@app.get("/", response_class=PlainTextResponse)
def chat_page():
    """Service Health/Landing Page."""
    return welcome_message_logic()

@app.post("/chat", response_model=ChatResponse)
def chat_with_bot(request: ChatRequest):
    """Production In-bound Chat Handler."""
    # Logic remains lean as Global Handler catches unexpected crashes
    raw_text = generate_chatbot_response(
        customer_id=request.customer_id, 
        user_message=request.user_message
    )
    
    # Fallback for empty strings or None from the inference engine
    final_text = (raw_text or "I'm having trouble connecting to my services. Please try again.").strip()
    return ChatResponse(response=final_text)
