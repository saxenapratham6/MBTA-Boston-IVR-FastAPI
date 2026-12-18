from fastapi import FastAPI, HTTPException, Body
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
import logging
import os
import uvicorn
import httpx
from mbta_api import (
    MBTAAPIClient,
    format_prediction_for_speech,
    format_alert_for_speech,
    format_schedule_for_speech,
    POPULAR_STOPS,
    ROUTE_IDS
)

logger = logging.getLogger("transit_ivr")

app = FastAPI(title="Transit IVR API", version="1.1.0")

# Initialize MBTA API client
mbta_client = MBTAAPIClient(api_key=os.getenv("MBTA_API_KEY"))

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class PhoneLookupRequest(BaseModel):
    Phone: str = Field(..., description="Phone number to lookup")

class CardVerificationRequest(BaseModel):
    Phone: str
    card_number: Optional[str] = None
    transit_id: Optional[str] = None

class AccountVerificationRequest(BaseModel):
    Phone: str
    account_number: str
    aac: str = Field(..., description="Account Access Code (PIN)")

class AddFundsRequest(BaseModel):
    Phone: str
    amount: float
    payment_method_id: Optional[str] = None

class RegisterPhoneRequest(BaseModel):
    new_phone: str = Field(..., description="New phone number to register")
    account_number: str
    transit_id: str
    aac: str = Field(..., description="Account Access Code (PIN) for verification")

class ActivateCardRequest(BaseModel):
    Phone: str
    card_number: Optional[str] = None
    transit_id: Optional[str] = None
    confirm: Optional[bool] = True

class HistoryRequest(BaseModel):
    Phone: str
    history_type: str = Field(..., description="call, purchase, or travel")
    limit: Optional[int] = 10

class MBTAPredictionsRequest(BaseModel):
    stop: Optional[str] = Field(None, description="Stop ID (e.g., 'place-pktrm' for Park Street) or stop name")
    route: Optional[str] = Field(None, description="Route ID (e.g., 'Red', 'Orange', 'Green-B') or route name")
    direction_id: Optional[int] = Field(None, description="Direction: 0 or 1")
    limit: Optional[int] = Field(5, description="Max number of predictions to return")

class MBTASchedulesRequest(BaseModel):
    stop: Optional[str] = Field(None, description="Stop ID or stop name")
    route: Optional[str] = Field(None, description="Route ID or route name")
    direction_id: Optional[int] = Field(None, description="Direction: 0 or 1")
    date: Optional[str] = Field(None, description="Date in YYYY-MM-DD format")
    min_time: Optional[str] = Field(None, description="Minimum time in HH:MM format")
    max_time: Optional[str] = Field(None, description="Maximum time in HH:MM format")
    limit: Optional[int] = Field(10, description="Max number of schedules to return")

class MBTARoutesRequest(BaseModel):
    route_type: Optional[str] = Field(None, description="Route type: 0=Light Rail, 1=Heavy Rail, 2=Commuter Rail, 3=Bus, 4=Ferry")
    stop: Optional[str] = Field(None, description="Filter routes by stop ID or name")

class MBTAStopsRequest(BaseModel):
    route: Optional[str] = Field(None, description="Filter stops by route ID or name")
    location_type: Optional[str] = Field(None, description="0=stop/platform, 1=station")

class MBTAAlertsRequest(BaseModel):
    route: Optional[str] = Field(None, description="Filter alerts by route ID or name")
    stop: Optional[str] = Field(None, description="Filter alerts by stop ID or name")
    route_type: Optional[str] = Field(None, description="Route type: 0=Light Rail, 1=Heavy Rail, 2=CR, 3=Bus, 4=Ferry")
    severity: Optional[str] = Field(None, description="Filter by severity (0-10)")

class UserResponse(BaseModel):
    Phone: str
    name: Optional[str] = None
    registered: bool
    card_status: Optional[str] = None
    card_balance: Optional[float] = None
    account_number: Optional[str] = None
    transit_id: Optional[str] = None
    history: Optional[str] = None
    error: Optional[str] = None

MOCK_DATABASE = {
    "9998887777": {
        "name": "Sarah Smith",
        "registered": True,
        "card_status": "activated",
        "card_number": "32",
        "card_balance": 150.00,
        "account_number": "ACC-2024-001",
        "transit_id": "TID-5551234",
        "aac": "1234",
        "payment_methods": [
            {"id": "pm_visa_001", "type": "Visa", "expired": False, "nickname": "Primary Visa"}
        ],
        "history": {
            "account": "Sarah activated her card yesterday.",
            "call_history": [
                {"date": "2024-04-02", "reason": "Balance inquiry", "duration": "2m 15s"},
                {"date": "2024-03-28", "reason": "Add funds", "duration": "3m 42s"}
            ],
            "purchase_history": [
                {"date": "2024-04-01", "amount": 50.00, "description": "Monthly pass"},
                {"date": "2024-03-15", "amount": 25.00, "description": "Weekly pass"}
            ],
            "travel_history": [
                {"date": "2024-04-02", "route": "Route 15", "from": "Downtown", "to": "Airport"},
                {"date": "2024-04-01", "route": "Route 8", "from": "Main St", "to": "University"}
            ]
        }
    },
    "6175550142": {
        "name": "Alex Rivera",
        "registered": True,
        "card_status": "suspended",
        "card_number": "48",
        "card_balance": 450.75,
        "account_number": "ACC-2024-002",
        "transit_id": "TID-5559876",
        "aac": "5678",
        "payment_methods": [
            {"id": "pm_visa_002", "type": "Visa", "expired": False, "nickname": "Personal Visa"}
        ],
        "history": {
            "account": "Multiple failed PIN attempts. Account locked for security.",
            "call_history": [
                {"date": "2024-04-02", "reason": "Failed PIN attempts", "duration": "5m 12s"},
                {"date": "2024-03-30", "reason": "Balance inquiry", "duration": "1m 30s"}
            ],
            "purchase_history": [
                {"date": "2024-03-20", "amount": 100.00, "description": "Account reload"},
                {"date": "2024-02-15", "amount": 350.75, "description": "Annual pass"}
            ],
            "travel_history": [
                {"date": "2024-03-31", "route": "Route 22", "from": "Central", "to": "West End"},
                {"date": "2024-03-30", "route": "Route 5", "from": "North Station", "to": "South Terminal"}
            ]
        }
    },
    "6175550123": {
        "name": "Jamie Chen",
        "registered": True,
        "card_status": "not_activated",
        "card_number": "",
        "card_balance": 32.00,
        "account_number": "ACC-2024-003",
        "transit_id": "TID-5554321",
        "aac": "9012",
        "payment_methods": [
            {"id": "pm_visa_003", "type": "Visa", "expired": False, "nickname": "Main Card"}
        ],
        "history": {
            "account": "Jamie Chen purchased a card 2 weeks ago, and has not used it since",
            "call_history": [
                {"date": "2024-03-20", "reason": "Card purchase", "duration": "4m 20s"}
            ],
            "purchase_history": [
                {"date": "2024-03-20", "amount": 32.00, "description": "Initial card purchase"}
            ],
            "travel_history": []
        }
    },
    "6175550164": {
        "name": "Maria Garcia",
        "registered": True,
        "card_status": "pending_activation",
        "card_number": "82",
        "card_balance": 0.00,
        "account_number": "ACC-2024-004",
        "transit_id": "TID-5558765",
        "aac": "3456",
        "payment_methods": [],
        "history": {
            "account": "Account created today. Pending first deposit.",
            "call_history": [
                {"date": "2024-04-03", "reason": "Account creation", "duration": "6m 45s"}
            ],
            "purchase_history": [],
            "travel_history": []
        }
    },
    "6175550177": {
        "name": "Sam Okafor",
        "registered": True,
        "card_status": "not_activated",
        "card_number": "",
        "card_balance": 0.00,
        "account_number": "ACC-2024-005",
        "transit_id": "TID-5552468",
        "aac": "7890",
        "payment_methods": [],
        "history": {
            "account": "Account created today. Pending first deposit.",
            "call_history": [
                {"date": "2024-04-03", "reason": "Account creation", "duration": "5m 30s"}
            ],
            "purchase_history": [],
            "travel_history": []
        }
    },
    "6175550199": {
        "name": "Test User",
        "registered": True,
        "card_status": "activated",
        "card_number": "12",
        "card_balance": 75.50,
        "account_number": "ACC-2024-006",
        "transit_id": "TID-5556789",
        "aac": "4567",
        "payment_methods": [
            {"id": "pm_mc_001", "type": "Mastercard", "expired": False, "nickname": "Work Card"},
            {"id": "pm_visa_expired", "type": "Visa", "expired": True, "nickname": "Old Visa"}
        ],
        "history": {
            "account": "Active user with regular travel patterns.",
            "call_history": [
                {"date": "2024-04-01", "reason": "Balance inquiry", "duration": "1m 45s"},
                {"date": "2024-03-25", "reason": "Add funds", "duration": "3m 10s"}
            ],
            "purchase_history": [
                {"date": "2024-03-25", "amount": 50.00, "description": "Account reload"},
                {"date": "2024-03-10", "amount": 25.50, "description": "Day pass"}
            ],
            "travel_history": [
                {"date": "2024-04-02", "route": "Route 10", "from": "City Center", "to": "Suburbs"},
                {"date": "2024-04-01", "route": "Route 12", "from": "East Side", "to": "West Side"}
            ]
        }
    }
}

def format_phone_for_speech(phone: str) -> str:
    """Format phone number for natural speech output"""
    if len(phone) == 10:
        return f"{phone[0:3]}, {phone[3:6]}, {phone[6:10]}"
    return phone

def format_currency_for_speech(amount: float) -> str:
    """Format currency for natural speech output"""
    total_cents = round(amount * 100)
    dollars, cents = divmod(total_cents, 100)
    if cents == 0:
        return f"{dollars} dollars"
    return f"{dollars} dollars and {cents} cents"

def generate_history_insights(user_data: dict) -> list:
    """Generate conversational insights about user history"""
    insights = []
    
    purchase_history = user_data["history"].get("purchase_history", [])
    travel_history = user_data["history"].get("travel_history", [])
    
    if purchase_history:
        recent_purchase = purchase_history[0]
        insights.append(f"I see you recently purchased {recent_purchase['description']} on {recent_purchase['date']} for {format_currency_for_speech(recent_purchase['amount'])}.")
    
    if travel_history:
        recent_travel = travel_history[0]
        insights.append(f"Your last trip was on {recent_travel['date']} on {recent_travel['route']} from {recent_travel['from']} to {recent_travel['to']}.")
        
        if len(travel_history) == 0 and purchase_history:
            insights.append("I notice you haven't used your card for travel yet. Would you like information on how to use it?")
    elif purchase_history and len(travel_history) == 0:
        insights.append("I see you purchased a card but haven't used it for travel yet. Your card is ready to use on any of our routes.")
    
    if user_data["card_status"] == "not_activated" and purchase_history:
        days_since_purchase = (datetime.now() - datetime.strptime(purchase_history[0]["date"], "%Y-%m-%d")).days
        if days_since_purchase > 7:
            insights.append(f"Your card has been inactive for {days_since_purchase} days since purchase. Would you like to activate it now?")
    
    return insights

@app.get("/")
def read_root():
    return {
        "service": "Transit IVR API",
        "version": "1.1.0",
        "status": "operational",
        "endpoints": {
            "account_management": {
                "lookup": "/users/lookup",
                "verify_card": "/users/verify-card",
                "verify_account": "/users/verify-account",
                "add_funds": "/users/add-funds",
                "history": "/users/history",
                "register_phone": "/users/register-phone",
                "activate_card": "/users/activate-card"
            },
            "mbta_transit": {
                "predictions": "/mbta/predictions",
                "schedules": "/mbta/schedules",
                "routes": "/mbta/routes",
                "stops": "/mbta/stops",
                "alerts": "/mbta/alerts"
            }
        }
    }

@app.post("/users/lookup")
def lookup_user(request: PhoneLookupRequest):
    """
    Lookup user by phone number.
    Returns user information if registered, or error if not found.
    """
    phone = request.Phone.strip()
    
    if phone in MOCK_DATABASE:
        user_data = MOCK_DATABASE[phone]
        insights = generate_history_insights(user_data)
        
        return {
            "Phone": phone,
            "phone_spoken": format_phone_for_speech(phone),
            "name": user_data["name"],
            "registered": user_data["registered"],
            "card_status": user_data["card_status"],
            "card_balance": user_data["card_balance"],
            "balance_spoken": format_currency_for_speech(user_data["card_balance"]),
            "account_number": user_data["account_number"],
            "transit_id": user_data["transit_id"],
            "history": user_data["history"]["account"],
            "insights": insights,
            "requires_activation": user_data["card_status"] in ["pending_activation", "not_activated"],
            "is_suspended": user_data["card_status"] == "suspended"
        }
    else:
        return {
            "Phone": phone,
            "phone_spoken": format_phone_for_speech(phone),
            "registered": False,
            "error": "No user found with that phone number. Please provide your card number or transit ID to proceed.",
            "message_for_ivr": f"I don't see a registered account for phone number {format_phone_for_speech(phone)}. To assist you, I'll need either the card number used for travel, or your transit ID number."
        }

@app.post("/users/verify-card")
def verify_card(request: CardVerificationRequest):
    """
    Verify user by card number or transit ID when phone is not registered.
    """
    phone = request.Phone.strip()
    
    if phone in MOCK_DATABASE:
        return {
            "error": "This phone number is already registered. Please use the lookup endpoint.",
            "registered": True
        }
    
    if request.card_number:
        for user_phone, user_data in MOCK_DATABASE.items():
            if user_data.get("transit_id", "").endswith(request.card_number[-4:]):
                insights = generate_history_insights(user_data)
                return {
                    "verified": True,
                    "message": f"Card verified. This card is registered to {user_data['name']}. Would you like to link this phone number {format_phone_for_speech(phone)} to this account?",
                    "existing_phone": user_phone,
                    "name": user_data["name"],
                    "card_status": user_data["card_status"],
                    "card_balance": user_data["card_balance"],
                    "balance_spoken": format_currency_for_speech(user_data["card_balance"]),
                    "insights": insights,
                    "account_number": user_data["account_number"],
                    "transit_id": user_data["transit_id"]
                }
        
        return {
            "verified": False,
            "error": "Card number not found in our system.",
            "message_for_ivr": "I couldn't find that card number in our system. Please verify the number and try again, or contact customer service for assistance."
        }
    
    if request.transit_id:
        for user_phone, user_data in MOCK_DATABASE.items():
            if user_data.get("transit_id") == request.transit_id:
                insights = generate_history_insights(user_data)
                return {
                    "verified": True,
                    "message": f"Transit ID verified. This ID belongs to {user_data['name']}. Would you like to link phone number {format_phone_for_speech(phone)} to this account?",
                    "existing_phone": user_phone,
                    "name": user_data["name"],
                    "card_status": user_data["card_status"],
                    "card_balance": user_data["card_balance"],
                    "balance_spoken": format_currency_for_speech(user_data["card_balance"]),
                    "insights": insights,
                    "account_number": user_data["account_number"],
                    "transit_id": user_data["transit_id"]
                }
        
        return {
            "verified": False,
            "error": "Transit ID not found in our system.",
            "message_for_ivr": "I couldn't find that transit ID in our system. Please verify the ID and try again, or contact customer service for assistance."
        }
    
    return {
        "error": "Please provide either card_number or transit_id for verification."
    }

@app.post("/users/verify-account")
def verify_account(request: AccountVerificationRequest):
    """
    Verify account using account number and AAC (Account Access Code/PIN).
    Required for sensitive operations.
    """
    phone = request.Phone.strip()
    
    if phone not in MOCK_DATABASE:
        raise HTTPException(status_code=404, detail="Phone number not found")
    
    user_data = MOCK_DATABASE[phone]
    
    if user_data["account_number"] != request.account_number:
        return {
            "verified": False,
            "error": "Account number does not match our records.",
            "message_for_ivr": f"The account number you provided does not match the account for phone number {format_phone_for_speech(phone)}. Please try again."
        }
    
    if user_data["aac"] != request.aac:
        return {
            "verified": False,
            "error": "Invalid Account Access Code (PIN).",
            "message_for_ivr": "The PIN you entered is incorrect. Please try again. After 3 failed attempts, your account will be locked for security.",
            "warning": "Failed PIN attempt recorded"
        }
    
    return {
        "verified": True,
        "message": f"Account verified successfully for {user_data['name']}.",
        "message_for_ivr": f"Thank you. Your account has been verified. Account number {request.account_number}.",
        "name": user_data["name"],
        "account_number": user_data["account_number"],
        "card_status": user_data["card_status"],
        "card_balance": user_data["card_balance"],
        "balance_spoken": format_currency_for_speech(user_data["card_balance"])
    }

@app.post("/users/add-funds")
def add_funds(request: AddFundsRequest):
    """
    Add funds to user account from card on file or new card.
    """
    phone = request.Phone.strip()
    
    if phone not in MOCK_DATABASE:
        raise HTTPException(status_code=404, detail="Phone number not found")
    
    user_data = MOCK_DATABASE[phone]
    
    if user_data["card_status"] == "suspended":
        return {
            "success": False,
            "error": "Account is suspended. Please contact customer service.",
            "message_for_ivr": "I'm sorry, but your account is currently suspended. Please contact customer service for assistance."
        }
    
    payment_method = None
    if request.payment_method_id:
        for method in user_data["payment_methods"]:
            if method["id"] == request.payment_method_id:
                payment_method = method
                break
        
        if not payment_method:
            available_methods = [f"{m['nickname']} ({m['type']})" for m in user_data["payment_methods"] if not m["expired"]]
            return {
                "success": False,
                "error": "Payment method not found on file.",
                "message_for_ivr": f"I don't see that payment method on file. You have {len(available_methods)} payment method(s) available: {', '.join(available_methods)}. Would you like to use one of these?",
                "available_payment_methods": [m for m in user_data["payment_methods"] if not m["expired"]]
            }
        
        if payment_method["expired"]:
            active_methods = [m for m in user_data["payment_methods"] if not m["expired"]]
            return {
                "success": False,
                "error": "Payment method has expired.",
                "message_for_ivr": f"The {payment_method['nickname']} has expired. You have {len(active_methods)} active payment method(s) on file. Would you like to use a different payment method?",
                "available_payment_methods": active_methods
            }
    
    old_balance = user_data["card_balance"]
    new_balance = old_balance + request.amount
    user_data["card_balance"] = new_balance
    
    purchase_entry = {
        "date": datetime.now().strftime("%Y-%m-%d"),
        "amount": request.amount,
        "description": "Account reload via IVR"
    }
    user_data["history"]["purchase_history"].insert(0, purchase_entry)
    
    payment_method_desc = f"using {payment_method['nickname']}" if payment_method else "to your account"
    
    return {
        "success": True,
        "message": f"Successfully added {format_currency_for_speech(request.amount)} to your account.",
        "message_for_ivr": f"Your payment of {format_currency_for_speech(request.amount)} has been processed {payment_method_desc}. Your previous balance was {format_currency_for_speech(old_balance)}. Your new balance is {format_currency_for_speech(new_balance)}.",
        "old_balance": old_balance,
        "amount_added": request.amount,
        "new_balance": new_balance,
        "old_balance_spoken": format_currency_for_speech(old_balance),
        "amount_added_spoken": format_currency_for_speech(request.amount),
        "new_balance_spoken": format_currency_for_speech(new_balance),
        "payment_method_used": payment_method["nickname"] if payment_method else None
    }

@app.post("/users/history")
def get_history(request: HistoryRequest):
    """
    Get user history: call history, purchase history, or travel history.
    """
    phone = request.Phone.strip()
    
    if phone not in MOCK_DATABASE:
        raise HTTPException(status_code=404, detail="Phone number not found")
    
    user_data = MOCK_DATABASE[phone]
    history_type = request.history_type.lower()
    
    if history_type not in ["call", "purchase", "travel"]:
        raise HTTPException(status_code=400, detail="history_type must be 'call', 'purchase', or 'travel'")
    
    history_key = f"{history_type}_history"
    history_data = user_data["history"].get(history_key, [])
    
    limited_history = history_data[:request.limit] if request.limit else history_data
    
    spoken_history = []
    if history_type == "call":
        for entry in limited_history:
            spoken_history.append(f"On {entry['date']}, you called regarding {entry['reason']}, duration {entry['duration']}")
    elif history_type == "purchase":
        for entry in limited_history:
            spoken_history.append(f"On {entry['date']}, you purchased {entry['description']} for {format_currency_for_speech(entry['amount'])}")
    elif history_type == "travel":
        for entry in limited_history:
            spoken_history.append(f"On {entry['date']}, you traveled on {entry['route']} from {entry['from']} to {entry['to']}")
    
    return {
        "phone": phone,
        "history_type": history_type,
        "count": len(limited_history),
        "history": limited_history,
        "spoken_history": spoken_history,
        "message_for_ivr": f"Here are your last {len(limited_history)} {history_type} history entries. " + ". ".join(spoken_history[:3]) if spoken_history else f"You have no {history_type} history."
    }

@app.post("/users/activate-card")
def activate_card(request: ActivateCardRequest):
    """
    Activate a user's transit card (transactional action).
    Changes card status from 'not_activated' or 'pending_activation' to 'activated'.
    """
    logger.info("Activate card request: %s", request)
    phone = request.Phone.strip()
    
    if phone not in MOCK_DATABASE:
        raise HTTPException(status_code=404, detail="Phone number not found")
    
    user_data = MOCK_DATABASE[phone]
    current_status = user_data["card_status"]
    
    if current_status == "activated":
        return {
            "success": False,
            "already_active": True,
            "message": "Card is already activated.",
            "message_for_ivr": f"Good news! Your card is already activated and ready to use. Your current balance is {format_currency_for_speech(user_data['card_balance'])}.",
            "card_status": current_status,
            "card_balance": user_data["card_balance"],
            "balance_spoken": format_currency_for_speech(user_data["card_balance"])
        }
    
    if current_status == "suspended":
        return {
            "success": False,
            "error": "Card is suspended and cannot be activated.",
            "message_for_ivr": "I'm sorry, but your card is currently suspended. Please contact customer service to resolve this issue before activation.",
            "card_status": current_status
        }
    
    old_status = current_status
    user_data["card_status"] = "activated"
    
    activation_time = datetime.now().strftime("%Y-%m-%d %H:%M")
    user_data["history"]["account"] = f"Card activated on {activation_time}."
    
    call_entry = {
        "date": datetime.now().strftime("%Y-%m-%d"),
        "reason": "Card activation",
        "duration": "N/A"
    }
    user_data["history"]["call_history"].insert(0, call_entry)
    
    insights = generate_history_insights(user_data)
    
    return {
        "success": True,
        "message": f"Card successfully activated for {user_data['name']}.",
        "message_for_ivr": f"Excellent! Your card has been activated and is now ready to use. Your current balance is {format_currency_for_speech(user_data['card_balance'])}. You can start using your card immediately on any of our routes. Simply tap your card on the reader when boarding.",
        "previous_status": old_status,
        "new_status": "activated",
        "card_balance": user_data["card_balance"],
        "balance_spoken": format_currency_for_speech(user_data["card_balance"]),
        "name": user_data["name"],
        "activation_time": activation_time,
        "insights": insights
    }

@app.post("/users/register-phone")
def register_phone(request: RegisterPhoneRequest):
    """
    Register a new phone number to an existing account.
    Requires account verification via account number, transit ID, and AAC/PIN.
    """
    new_phone = request.new_phone.strip()
    
    if new_phone in MOCK_DATABASE:
        return {
            "success": False,
            "error": "This phone number is already registered to an account.",
            "message_for_ivr": f"Phone number {format_phone_for_speech(new_phone)} is already registered. Please use a different phone number or contact customer service if you believe this is an error."
        }
    
    account_found = None
    existing_phone = None
    
    for phone, user_data in MOCK_DATABASE.items():
        if (user_data["account_number"] == request.account_number and 
            user_data["transit_id"] == request.transit_id):
            account_found = user_data
            existing_phone = phone
            break
    
    if not account_found:
        return {
            "success": False,
            "error": "Account not found with provided credentials.",
            "message_for_ivr": "I couldn't find an account matching the account number and transit ID you provided. Please verify your information and try again."
        }
    
    if account_found["aac"] != request.aac:
        return {
            "success": False,
            "error": "Invalid Account Access Code (PIN).",
            "message_for_ivr": "The PIN you entered is incorrect. Please try again. For security, your account will be locked after 3 failed attempts.",
            "warning": "Failed PIN attempt recorded"
        }
    
    MOCK_DATABASE[new_phone] = account_found.copy()
    
    insights = generate_history_insights(account_found)
    insight_message = " " + insights[0] if insights else ""
    
    return {
        "success": True,
        "message": f"Phone number {format_phone_for_speech(new_phone)} successfully registered to account.",
        "message_for_ivr": f"Great! Phone number {format_phone_for_speech(new_phone)} is now registered to your account, {account_found['name']}. You can now call from this number for faster service.{insight_message}",
        "new_phone": new_phone,
        "new_phone_spoken": format_phone_for_speech(new_phone),
        "name": account_found["name"],
        "account_number": account_found["account_number"],
        "card_balance": account_found["card_balance"],
        "balance_spoken": format_currency_for_speech(account_found["card_balance"]),
        "insights": insights,
        "previous_phone": existing_phone
    }

@app.get("/health")
def health_check():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

# ============================================================================
# MBTA TRANSIT API ENDPOINTS
# ============================================================================

def normalize_stop_name(stop_input: str) -> str:
    """Convert stop name to stop ID if needed"""
    if stop_input and not stop_input.startswith("place-"):
        normalized = stop_input.lower().strip()
        return POPULAR_STOPS.get(normalized, stop_input)
    return stop_input

def normalize_route_name(route_input: str) -> str:
    """Convert route name to route ID if needed"""
    if route_input:
        normalized = route_input.lower().strip()
        return ROUTE_IDS.get(normalized, route_input)
    return route_input

@app.post("/mbta/predictions")
async def get_mbta_predictions(request: MBTAPredictionsRequest):
    """
    Get real-time MBTA arrival/departure predictions.
    Use this to answer questions like 'When is the next Red Line train at Park Street?'
    """
    try:
        # Normalize stop and route names
        stop = normalize_stop_name(request.stop) if request.stop else None
        route = normalize_route_name(request.route) if request.route else None
        
        if not stop and not route:
            raise HTTPException(
                status_code=400,
                detail="At least one filter (stop or route) is required for predictions"
            )
        
        # Call MBTA API
        result = await mbta_client.get_predictions(
            stop=stop,
            route=route,
            direction_id=str(request.direction_id) if request.direction_id is not None else None,
            include="stop,route,trip",
            limit=request.limit
        )
        
        # Format for IVR
        data = result.get("data", [])
        included = result.get("included", [])
        
        if not data:
            return {
                "success": True,
                "count": 0,
                "message_for_ivr": "There are no predictions available at this time. The service may not be running or there are no upcoming arrivals.",
                "predictions": [],
                "raw_data": result
            }
        
        # Format predictions for speech
        spoken_predictions = []
        for pred in data[:request.limit]:
            spoken = format_prediction_for_speech(pred, included)
            spoken_predictions.append(spoken)
        
        count = len(spoken_predictions)
        message = f"I found {count} upcoming arrival{'s' if count != 1 else ''}. " + ". ".join(spoken_predictions[:3])
        
        return {
            "success": True,
            "count": count,
            "message_for_ivr": message,
            "predictions": data,
            "spoken_predictions": spoken_predictions,
            "raw_data": result
        }
    
    except httpx.HTTPStatusError as e:
        raise HTTPException(status_code=e.response.status_code, detail=f"MBTA API error: {str(e)}")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching predictions: {str(e)}")

@app.post("/mbta/schedules")
async def get_mbta_schedules(request: MBTASchedulesRequest):
    """
    Get MBTA scheduled arrival/departure times.
    Use this for questions like 'What is the Red Line schedule?' or 'When does the last train leave?'
    """
    try:
        # Normalize stop and route names
        stop = normalize_stop_name(request.stop) if request.stop else None
        route = normalize_route_name(request.route) if request.route else None
        
        if not stop and not route:
            raise HTTPException(
                status_code=400,
                detail="At least one filter (stop or route) is required for schedules"
            )
        
        # Call MBTA API
        result = await mbta_client.get_schedules(
            stop=stop,
            route=route,
            direction_id=str(request.direction_id) if request.direction_id is not None else None,
            date=request.date,
            min_time=request.min_time,
            max_time=request.max_time,
            include="stop,route,trip",
            limit=request.limit,
            sort="departure_time"
        )
        
        # Format for IVR
        data = result.get("data", [])
        included = result.get("included", [])
        
        if not data:
            return {
                "success": True,
                "count": 0,
                "message_for_ivr": "No schedules found for your query. Please try different parameters.",
                "schedules": [],
                "raw_data": result
            }
        
        # Format schedules for speech
        spoken_schedules = []
        for sched in data[:request.limit]:
            spoken = format_schedule_for_speech(sched, included)
            spoken_schedules.append(spoken)
        
        count = len(spoken_schedules)
        message = f"I found {count} scheduled departure{'s' if count != 1 else ''}. " + ". ".join(spoken_schedules[:5])
        
        return {
            "success": True,
            "count": count,
            "message_for_ivr": message,
            "schedules": data,
            "spoken_schedules": spoken_schedules,
            "raw_data": result
        }
    
    except httpx.HTTPStatusError as e:
        raise HTTPException(status_code=e.response.status_code, detail=f"MBTA API error: {str(e)}")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching schedules: {str(e)}")

@app.post("/mbta/routes")
async def get_mbta_routes(request: MBTARoutesRequest):
    """
    Get MBTA routes.
    Use this for questions like 'What subway lines are there?' or 'Show me all bus routes.'
    """
    try:
        # Normalize stop name
        stop = normalize_stop_name(request.stop) if request.stop else None
        
        # Call MBTA API
        result = await mbta_client.get_routes(
            route_type=request.route_type,
            stop=stop,
            sort="long_name"
        )
        
        # Format for IVR
        data = result.get("data", [])
        
        if not data:
            return {
                "success": True,
                "count": 0,
                "message_for_ivr": "No routes found for your query.",
                "routes": [],
                "raw_data": result
            }
        
        # Format routes for speech
        route_names = []
        for route in data:
            attrs = route.get("attributes", {})
            name = attrs.get("long_name") or attrs.get("short_name", "Unknown route")
            route_names.append(name)
        
        count = len(route_names)
        route_type_name = {
            "0": "light rail",
            "1": "subway",
            "2": "commuter rail",
            "3": "bus",
            "4": "ferry"
        }.get(request.route_type, "transit")
        
        message = f"I found {count} {route_type_name} route{'s' if count != 1 else ''}: " + ", ".join(route_names[:10])
        
        return {
            "success": True,
            "count": count,
            "message_for_ivr": message,
            "routes": data,
            "route_names": route_names,
            "raw_data": result
        }
    
    except httpx.HTTPStatusError as e:
        raise HTTPException(status_code=e.response.status_code, detail=f"MBTA API error: {str(e)}")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching routes: {str(e)}")

@app.post("/mbta/stops")
async def get_mbta_stops(request: MBTAStopsRequest):
    """
    Get MBTA stops and stations.
    Use this for questions like 'What stops are on the Red Line?' or 'Find stations near me.'
    """
    try:
        # Normalize route name
        route = normalize_route_name(request.route) if request.route else None
        
        # Call MBTA API
        result = await mbta_client.get_stops(
            route=route,
            location_type=request.location_type,
            sort="name"
        )
        
        # Format for IVR
        data = result.get("data", [])
        
        if not data:
            return {
                "success": True,
                "count": 0,
                "message_for_ivr": "No stops found for your query.",
                "stops": [],
                "raw_data": result
            }
        
        # Format stops for speech
        stop_names = []
        for stop in data:
            attrs = stop.get("attributes", {})
            name = attrs.get("name", "Unknown stop")
            stop_names.append(name)
        
        count = len(stop_names)
        message = f"I found {count} stop{'s' if count != 1 else ''}: " + ", ".join(stop_names[:15])
        
        return {
            "success": True,
            "count": count,
            "message_for_ivr": message,
            "stops": data,
            "stop_names": stop_names,
            "raw_data": result
        }
    
    except httpx.HTTPStatusError as e:
        raise HTTPException(status_code=e.response.status_code, detail=f"MBTA API error: {str(e)}")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching stops: {str(e)}")

@app.post("/mbta/alerts")
async def get_mbta_alerts(request: MBTAAlertsRequest):
    """
    Get current MBTA service alerts and delays.
    Use this for questions like 'Are there any delays on the Orange Line?' or 'What alerts are active?'
    """
    try:
        # Normalize stop and route names
        stop = normalize_stop_name(request.stop) if request.stop else None
        route = normalize_route_name(request.route) if request.route else None
        
        # Call MBTA API
        result = await mbta_client.get_alerts(
            route=route,
            stop=stop,
            route_type=request.route_type,
            severity=request.severity,
            datetime_filter="NOW",
            sort="-severity"
        )
        
        # Format for IVR
        data = result.get("data", [])
        
        if not data:
            return {
                "success": True,
                "count": 0,
                "message_for_ivr": "There are no active service alerts at this time. All services are running normally.",
                "alerts": [],
                "raw_data": result
            }
        
        # Format alerts for speech
        spoken_alerts = []
        for alert in data:
            spoken = format_alert_for_speech(alert)
            spoken_alerts.append(spoken)
        
        count = len(spoken_alerts)
        message = f"There {'is' if count == 1 else 'are'} {count} active alert{'s' if count != 1 else ''}. " + ". ".join(spoken_alerts[:3])
        
        return {
            "success": True,
            "count": count,
            "message_for_ivr": message,
            "alerts": data,
            "spoken_alerts": spoken_alerts,
            "raw_data": result
        }
    
    except httpx.HTTPStatusError as e:
        raise HTTPException(status_code=e.response.status_code, detail=f"MBTA API error: {str(e)}")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching alerts: {str(e)}")

if __name__ == "__main__":
    uvicorn.run(app, host=os.getenv("HOST", "0.0.0.0"), port=int(os.getenv("PORT", "8000")))
