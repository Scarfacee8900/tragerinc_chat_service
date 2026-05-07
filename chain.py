#=========================Version 1.0 Chatbot Implementation: Synchronous sequential Fetching=====================

#Initial, synchronous implementation of the chatbot's data retrieval and response generation logic.
#This version focuses on correctness and simplicity, using a straightforward sequential approach to 
# fetch customer info, energy usage, and support tickets before generating a response. 
# While this approach is easier to debug and reason about, it may introduce latency due to waiting for
# each request to complete before starting the next. 

#The main API endpoint that the chatbot frontend will call. This module implements a zero-tolerance 
#error handling strategy, ensuring system stability by returning predictable empty structures ([], {})
#instead of None to prevent downstream type-errors. While currently utilizing synchronous sequential 
#fetching for linear predictability, the architecture is designed for high-efficiency data 
#transformation using pandas and integrates with LLM inference clients to deliver context-aware, 
#personalized customer insights.

'''
import os
from huggingface_hub import InferenceClient
import requests
from decouple import config, RepositoryEnv
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


api_key = config("HF_API_KEY")
FASTAPI_BASE_URL = "http://localhost:8000"

client = InferenceClient(api_key=api_key)


# 1.1 Synchronous Data Retrieval Layer: Hardened for crash-resistance and type-safety.
# Implements "Zero-Tolerance" error handling by returning empty structures 
# ([] or {}) instead of None to prevent downstream failures during processing.
# Each function is wrapped in a try-except block that catches both network-related exceptions and JSON parsing errors.
# This ensures that even if the FastAPI server is down or returns malformed data, the chatbot
# can still function and provide a response based on whatever data is available, rather than crashing."""

import requests
from typing import List, Dict, Any

def get_customer_info_pro(customer_id: str) -> Dict[str, Any]:
    url = f"{FASTAPI_BASE_URL}/customer/{customer_id}"
    try:
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        # Handle case where server sends 200 but empty body
        return response.json() if response.text else {}
    except (requests.exceptions.RequestException, ValueError) as err:
        print(f"Customer Info Error: {err}")
        return {}  # Fix: Return empty dict instead of None

def get_energy_usage_all_usage_records(customer_id: str) -> List[Dict[str, Any]]:
    url = f"{FASTAPI_BASE_URL}/energy_usage/{customer_id}"
    try:
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        return response.json() if response.text else []
    except (requests.exceptions.RequestException, ValueError) as err:
        print(f"Usage Records Error: {err}")
        return []  # Fix: Return empty list instead of None

def get_support_tickets_all(customer_id: str) -> List[Dict[str, Any]]:
    url = f"{FASTAPI_BASE_URL}/support_tickets/{customer_id}"
    try:
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        return response.json() if response.text else []
    except (requests.exceptions.RequestException, ValueError) as err:
        print(f"Support Tickets Error: {err}")
        return []  # Fix: Return empty list instead of None


def generate_chatbot_response(customer_id: str, user_message: str):
    try:
        # 1. Fetch Data inside the try block for safety
        
        
        # 1.1 Non-Concurrent Data Fetching - Synchronous Data Fetching (or Sequential Fetching)
        
        customer_info = get_customer_info_pro(customer_id)
        raw_usage = get_energy_usage_all_usage_records(customer_id)
        support_tickets = get_support_tickets_all(customer_id)
	    
        
        
        
        if not customer_info:
            return "Sorry, I couldn't retrieve your customer information at the moment."
        
        # 3. Process Energy Usage (Convert to DataFrame to sort)
        
        if raw_usage:
            
            # 3.1 Scalar Processing (Sorting and formatting done record by record)
             
            df = pd.DataFrame(raw_usage).sort_values(by='Date', ascending=False)
           	
            # Use iloc[0] to safely get the newest record from the DataFrame
            	
            latest = df.iloc[0]
           	
            usage_str = (
                f"Last Month's Usage: {latest.get('Usage_kWh', 'N/A')} kWh on {latest.get('Date', 'N/A')}\n"
                f"Peak Demand: {latest.get('Peak_Demand_kWh', 'N/A')} kWh\n"
                f"Total Charge: ${latest.get('Total_Charge', 'N/A')}\n"
            	)
                
        
        else:
            usage_str = "No energy usage records found.\n"
            
        # 4. Process Support Tickets
        
        ticket_str = (
            "No support tickets found.\n" if not support_tickets else 
            "\n".join(
                f"Ticket ID: {t.get('Ticket_ID', 'N/A')}, Issue: {t.get('Issue_Type', 'N/A')}, Status: {t.get('Ticket_Status', 'N/A')}" 
                for t in support_tickets
            ) + "\n"
            
            )
        

        # 5. Construct the Prompt

        prompt = (
            f"Customer Information:\n"
            f"Name: {customer_info.get('First_Name', 'N/A')} {customer_info.get('Last_Name', 'N/A')}\n"
            f"Email: {customer_info.get('Email', 'N/A')}\n"
            f"Account Status: {customer_info.get('Account_Status', 'N/A')}\n\n"
            f"Energy Usage Records:\n{usage_str}\n"
            f"Support Tickets:\n{ticket_str}\n"
            f"User Message: {user_message}\n"
        )
        
        # 6. Chat Completion
        completion = client.chat.completions.create(
    		model="deepseek-ai/DeepSeek-R1:novita",
    		messages=[
			{
            		"role": "system", 
            		"content": (
				"You are an expert Customer Support Assistant for Tragerinc Energy. "
                		"Use the provided customer info, energy usage, and ticket history to give personalized answers. "
                		"Rules: 1. Be professional yet friendly. 2. If usage is increasing, mention it. "
                		"3. If there are open tickets, acknowledge them. 4. Keep responses under 150 words."
            			)
       			 },
        		{"role": "user", "content": prompt}],
    		max_tokens=1000,
    		temperature=0.7,)
        
        return completion.choices[0].message.content
        
        
    except Exception as e:
        print(f"Error generating chatbot response: {e}")
        return "Sorry, I'm having trouble generating a response at the moment."
'''



#=========================Version 2.0 Chatbot Implementation: Concurrent Fetching=====================

# This version refactors the data retrieval logic to fetch customer info, energy usage, and 
# support tickets concurrently using ThreadPoolExecutor. This significantly reduces latency by 
# allowing the chatbot to wait for all data to be retrieved in parallel, rather than sequentially. 
# The error handling strategy remains intact, ensuring that if any individual fetch fails, the chatbot can 
# still function using whatever data is available. The processing logic for energy usage and support 
# tickets is also optimized for efficiency, using pandas for data manipulation and vectorized operations where possible. 

#Optimized, multi-threaded data orchestration layer with enterprise-grade resilience. 
#This implementation utilizes a High-Concurrency architecture, leveraging ThreadPoolExecutor and 
#requests. Session pooling to minimize latency and eliminate redundant TCP handshakes. 
#The retrieval logic follows a Zero-Tolerance for Failure pattern, employing an automated 
#retry strategy and safe-fail defaults to ensure continuous chatbot availability. 
#Data processing is further accelerated via vectorized pandas operations, maximizing throughput and 
#efficiency before passing context to the LLM.
#The endpoint is designed to handle all failure modes gracefully, with comprehensive logging for internal monitoring


import os
from huggingface_hub import InferenceClient
import requests
from decouple import config, RepositoryEnv
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


api_key = config("HF_API_KEY")
#FASTAPI_BASE_URL = "http://localhost:8000"
FASTAPI_BASE_URL = "https://tragerinc-data-service-zn3v.onrender.com/"  # Flexible configuration for different environments

client = InferenceClient(api_key=api_key)


"""
# 1.2 Block of Zero-Tolerance, crash resistance and Maximum Efficiency code 
# for all data fetching functions. This includes connection pooling (sharing), intelligent retries, and 
# a unified error handling strategy that ensures the chatbot can still function even if one or 
# more data sources fail. Sharing a session saves ~100-200ms per request by skipping TCP handshakes.
"""

session = requests.Session()
retry_strategy = Retry(
    total=3,
    backoff_factor=0.3,
    status_forcelist=[429, 500, 502, 503, 504],
    allowed_methods=["GET"]
)

# pool_maxsize matches the 3 threads used in the executor to prevent bottlenecking.

adapter = HTTPAdapter(max_retries=retry_strategy, pool_connections=10, pool_maxsize=10)
session.mount("http://", adapter)
session.mount("https://", adapter)

def _safe_fetch(endpoint: str, default_factory):
    """Internal helper to ensure zero-tolerance for data crashes."""
    try:
        # (Connect timeout, Read timeout)
        response = session.get(endpoint, timeout=(3.05, 5)) 
        response.raise_for_status()
        return response.json()
    except (requests.exceptions.RequestException, ValueError) as e:
        # Logic: Log specifically but return a "neutral" object so caller logic continues
        print(f"Fetch Error [{endpoint}]: {e}")
        return default_factory()

def get_customer_info_pro(customer_id: str):
    url = f"{FASTAPI_BASE_URL}/customer/{customer_id}"
    return _safe_fetch(url, dict) # Zero-Tolerance: returns {} on fail

def get_energy_usage_all_usage_records(customer_id: str):
    url = f"{FASTAPI_BASE_URL}/energy_usage/{customer_id}"
    return _safe_fetch(url, list) # Zero-Tolerance: returns [] on fail

def get_support_tickets_all(customer_id: str):
    url = f"{FASTAPI_BASE_URL}/support_tickets/{customer_id}"
    return _safe_fetch(url, list) # Zero-Tolerance: returns [] on fail

def generate_chatbot_response(customer_id: str, user_message: str):
    try:
        # 1. Fetch Data inside the try block for safety
                
        # 1.1 Concurrent Data Fetching (Reduces wait time significantly)
        
        with ThreadPoolExecutor() as executor:
            future_info = executor.submit(get_customer_info_pro, customer_id)
            future_usage = executor.submit(get_energy_usage_all_usage_records, customer_id)
            future_tickets = executor.submit(get_support_tickets_all, customer_id)
            
            customer_info = future_info.result()
            raw_usage = future_usage.result()
            support_tickets = future_tickets.result()
            
        # 2. Immediate exit if primary info is missing. In this Context, the primary info is customer_info
        
        if not customer_info:
            return "Sorry, I couldn't retrieve your customer information at the moment."
        
        # 3. Process Energy Usage (Convert to DataFrame to sort)
        
        if raw_usage:
                        
            # 3.1 Vectorized sorting and slicing (Top 5 records)
            
            df = pd.DataFrame(raw_usage)
            recent_df = df.sort_values(by='Date', ascending=False).head(5).copy()
    
    		# 3.1.1 Vectorized String Construction
            
            formatted_rows = (
        	    "	Month: " + recent_df['Date'].astype(str) + "\n" +
        		"- Usage: " + recent_df['Usage_kWh'].astype(str) + " kWh\n" +
        		"- Peak Demand: " + recent_df['Peak_Demand_kWh'].astype(str) + " kWh\n" +
        		"- Total Charge: $" + recent_df['Total_Charge'].astype(str) + "\n"
                )
    
    		
            # 3.1.2 Join the vectorized results
            
            usage_str = "\n".join(formatted_rows) + "\n"
        
        else:
            usage_str = "No energy usage records found.\n"
            
        # 4. Process Support Tickets
        
        ticket_str = (
            "No support tickets found.\n" if not support_tickets else 
            "\n".join(
                f"Ticket ID: {t.get('Ticket_ID', 'N/A')}, Issue: {t.get('Issue_Type', 'N/A')}, Status: {t.get('Ticket_Status', 'N/A')}" 
                for t in support_tickets
            ) + "\n"
            
            )
        
        
        # Steps 5 (Construct the Prompt) and 6 collapsed (Chat Completion) - Final Chat Completion
        completion = client.chat.completions.create(
            model="deepseek-ai/DeepSeek-R1:novita",
            messages=[
                {
                    "role": "system", 
                    "content": "Expert support for Tragerinc Energy. Be concise. Mention usage trends and ticket status."
                },
                {"role": "user", "content": f"Customer: {customer_info}\nUsage:\n{usage_str}\nTickets: {ticket_str}\nMsg: {user_message}"}
            ],
            max_tokens=500, # Reduced for speed and cost
            temperature=0.6,    
        )
        
        return completion.choices[0].message.content
    
    except Exception as e:
        print(f"Error generating chatbot response: {e}")
        return "Sorry, I'm having trouble generating a response at the moment."





