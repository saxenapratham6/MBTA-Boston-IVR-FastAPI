# Transit IVR API Server

A FastAPI server for handling Interactive Voice Response (IVR) system calls for a transit card management system. This server provides endpoints for account lookup, verification, fund management, and history retrieval.

## Features

### Account Management
- **Phone Number Lookup**: Check if a phone number is registered
- **Card Verification**: Verify users by card number or transit ID
- **Account Verification**: Secure verification using account number and AAC/PIN
- **Fund Management**: Add funds using payment method references (PCI compliant)
- **History Tracking**: Call, purchase, and travel history
- **Speech-Optimized Responses**: Formatted outputs for natural voice reading
- **Conversational Insights**: Smart history tidbits ("I see you recently purchased...")
- **Phone Registration**: Link new phone numbers to existing accounts

### MBTA Transit Information (NEW)
- **Real-Time Predictions**: Get live arrival/departure times for any MBTA route or stop
- **Schedule Lookup**: Query scheduled departure times for planning trips
- **Service Alerts**: Check current delays, disruptions, and service changes
- **Route Information**: Browse all MBTA routes (subway, bus, commuter rail, ferry)
- **Stop Finder**: Find stops and stations on specific routes
- **Natural Language Support**: Use stop names like "Park Street" or route names like "Red Line"
- **IVR-Optimized**: All responses formatted for natural speech output

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the Server Locally

```bash
python main.py
```

The server will start on `http://localhost:8000`

### 3. Expose with ngrok (for AI Assistant HTTP tooling)

```bash
# Install ngrok if you haven't already
# Download from https://ngrok.com/download

# Start ngrok tunnel
ngrok http 8000
```

Copy the HTTPS URL provided by ngrok (e.g., `https://abc123.ngrok.io`) and use it in your AI Assistant HTTP tool configuration.

## API Endpoints

### 1. User Lookup
**POST** `/users/lookup`

Check if a phone number is registered and get account details with conversational insights.

```json
{
  "Phone": "9998887777"
}
```

**Response (Registered):**
```json
{
  "Phone": "9998887777",
  "phone_spoken": "999, 888, 7777",
  "name": "Sarah Smith",
  "registered": true,
  "card_status": "activated",
  "card_balance": 150.0,
  "balance_spoken": "150 dollars",
  "account_number": "ACC-2024-001",
  "transit_id": "TID-5551234",
  "history": "Sarah activated her card yesterday.",
  "insights": [
    "I see you recently purchased Monthly pass on 2024-04-01 for 50 dollars.",
    "Your last trip was on 2024-04-02 on Route 15 from Downtown to Airport."
  ],
  "requires_activation": false,
  "is_suspended": false
}
```

**Response (Not Registered):**
```json
{
  "Phone": "0000000000",
  "phone_spoken": "000, 000, 0000",
  "registered": false,
  "error": "No user found with that phone number...",
  "message_for_ivr": "I don't see a registered account for phone number..."
}
```

### 2. Card Verification
**POST** `/users/verify-card`

Verify a user by last 4 digits of transit ID or full transit ID when phone is not registered.

**Note**: For PCI compliance, we use transit ID verification instead of credit card numbers.

```json
{
  "Phone": "1234567890",
  "card_number": "1234",
  "transit_id": "TID-5551234"
}
```

**Response:**
```json
{
  "verified": true,
  "message": "Card verified. This card is registered to Sarah Smith...",
  "existing_phone": "9998887777",
  "name": "Sarah Smith",
  "card_status": "activated",
  "card_balance": 150.0,
  "balance_spoken": "150 dollars",
  "insights": [
    "I see you recently purchased Monthly pass on 2024-04-01 for 50 dollars."
  ],
  "account_number": "ACC-2024-001",
  "transit_id": "TID-5551234"
}
```

### 3. Account Verification
**POST** `/users/verify-account`

Verify account using account number and AAC (Account Access Code/PIN).

```json
{
  "Phone": "9998887777",
  "account_number": "ACC-2024-001",
  "aac": "1234"
}
```

**Response (Success):**
```json
{
  "verified": true,
  "message": "Account verified successfully for Sarah Smith.",
  "message_for_ivr": "Thank you. Your account has been verified...",
  "name": "Sarah Smith",
  "account_number": "ACC-2024-001",
  "card_status": "activated",
  "card_balance": 150.0,
  "balance_spoken": "150 dollars"
}
```

**Response (Failed):**
```json
{
  "verified": false,
  "error": "Invalid Account Access Code (PIN).",
  "message_for_ivr": "The PIN you entered is incorrect...",
  "warning": "Failed PIN attempt recorded"
}
```

### 4. Add Funds
**POST** `/users/add-funds`

Add funds to account using payment method ID (PCI compliant - no card numbers stored).

```json
{
  "Phone": "9998887777",
  "amount": 50.0,
  "payment_method_id": "pm_visa_001"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Successfully added 50 dollars to your account.",
  "message_for_ivr": "Your payment of 50 dollars has been processed using Primary Visa...",
  "old_balance": 150.0,
  "amount_added": 50.0,
  "new_balance": 200.0,
  "old_balance_spoken": "150 dollars",
  "amount_added_spoken": "50 dollars",
  "new_balance_spoken": "200 dollars",
  "payment_method_used": "Primary Visa"
}
```

### 5. Get History
**POST** `/users/history`

Retrieve call, purchase, or travel history.

```json
{
  "Phone": "9998887777",
  "history_type": "purchase",
  "limit": 5
}
```

**Response:**
```json
{
  "phone": "9998887777",
  "history_type": "purchase",
  "count": 2,
  "history": [
    {
      "date": "2024-04-01",
      "amount": 50.0,
      "description": "Monthly pass"
    }
  ],
  "spoken_history": [
    "On 2024-04-01, you purchased Monthly pass for 50 dollars"
  ],
  "message_for_ivr": "Here are your last 2 purchase history entries..."
}
```

### 6. Activate Card (Transactional)
**POST** `/users/activate-card`

Activate a transit card - demonstrates write-back capability (not just read-only).

```json
{
  "Phone": "7134980217",
  "confirm": true
}
```

**Response (Success):**
```json
{
  "success": true,
  "message": "Card successfully activated for Juan Pablo.",
  "message_for_ivr": "Excellent! Your card has been activated and is now ready to use. Your current balance is 32 dollars. You can start using your card immediately on any of our routes. Simply tap your card on the reader when boarding.",
  "previous_status": "not_activated",
  "new_status": "activated",
  "card_balance": 32.0,
  "balance_spoken": "32 dollars",
  "name": "Juan Pablo",
  "activation_time": "2024-04-03 03:35",
  "insights": [
    "I see you recently purchased Initial card purchase on 2024-03-20 for 32 dollars."
  ]
}
```

**Response (Already Active):**
```json
{
  "success": false,
  "already_active": true,
  "message": "Card is already activated.",
  "message_for_ivr": "Good news! Your card is already activated and ready to use. Your current balance is 150 dollars.",
  "card_status": "activated",
  "card_balance": 150.0,
  "balance_spoken": "150 dollars"
}
```

### 7. Register Phone Number
**POST** `/users/register-phone`

Register a new phone number to an existing account after verification.

```json
{
  "new_phone": "5551234567",
  "account_number": "ACC-2024-001",
  "transit_id": "TID-5551234",
  "aac": "1234"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Phone number 555, 123, 4567 successfully registered to account.",
  "message_for_ivr": "Great! Phone number 555, 123, 4567 is now registered to your account, Sarah Smith. You can now call from this number for faster service. I see you recently purchased Monthly pass on 2024-04-01 for 50 dollars.",
  "new_phone": "5551234567",
  "new_phone_spoken": "555, 123, 4567",
  "name": "Sarah Smith",
  "account_number": "ACC-2024-001",
  "card_balance": 150.0,
  "balance_spoken": "150 dollars",
  "insights": [
    "I see you recently purchased Monthly pass on 2024-04-01 for 50 dollars.",
    "Your last trip was on 2024-04-02 on Route 15 from Downtown to Airport."
  ],
  "previous_phone": "9998887777"
}
```

---

## MBTA Transit API Endpoints

The server now includes real-time MBTA transit information endpoints powered by the MBTA V3 API. These endpoints allow the IVR system to provide live transit updates, schedules, and service alerts.

### 8. Get Real-Time Predictions
**POST** `/mbta/predictions`

Get real-time arrival/departure predictions for MBTA transit.

**Natural Language Support**: You can use stop names like "Park Street" or route names like "Red Line" instead of IDs.

```json
{
  "stop": "Park Street",
  "route": "Red Line",
  "direction_id": 1,
  "limit": 5
}
```

**Or using IDs:**
```json
{
  "stop": "place-pktrm",
  "route": "Red",
  "limit": 5
}
```

**Response:**
```json
{
  "success": true,
  "count": 3,
  "message_for_ivr": "I found 3 upcoming arrivals. Red Line at Park Street is arriving in 2 minutes. Red Line at Park Street is arriving in 8 minutes. Red Line at Park Street is arriving in 14 minutes.",
  "predictions": [...],
  "spoken_predictions": [
    "Red Line at Park Street is arriving in 2 minutes",
    "Red Line at Park Street is arriving in 8 minutes",
    "Red Line at Park Street is arriving in 14 minutes"
  ],
  "raw_data": {...}
}
```

**Supported Stop Names:**
- "South Station", "North Station", "Park Street", "Downtown Crossing"
- "Government Center", "Harvard", "Kendall MIT", "Davis", "Alewife"
- "Back Bay", "Ruggles", "Forest Hills", "Oak Grove", "Wonderland"

**Supported Route Names:**
- "Red Line" / "Red", "Orange Line" / "Orange", "Blue Line" / "Blue"
- "Green Line B" / "Green B", "Green Line C" / "Green C", etc.

### 9. Get Schedules
**POST** `/mbta/schedules`

Get scheduled departure times for MBTA transit.

```json
{
  "stop": "South Station",
  "route": "Red Line",
  "direction_id": 0,
  "date": "2024-04-03",
  "min_time": "08:00",
  "max_time": "10:00",
  "limit": 10
}
```

**Response:**
```json
{
  "success": true,
  "count": 10,
  "message_for_ivr": "I found 10 scheduled departures. Red Line departs at 8:05 AM. Red Line departs at 8:15 AM...",
  "schedules": [...],
  "spoken_schedules": [
    "Red Line departs at 8:05 AM",
    "Red Line departs at 8:15 AM",
    "Red Line departs at 8:25 AM"
  ],
  "raw_data": {...}
}
```

### 10. Get Service Alerts
**POST** `/mbta/alerts`

Get current MBTA service alerts, delays, and disruptions.

```json
{
  "route": "Orange Line",
  "route_type": "1",
  "severity": "7,8,9,10"
}
```

**Route Types:**
- `0` = Light Rail (Green Line)
- `1` = Heavy Rail (Red, Orange, Blue)
- `2` = Commuter Rail
- `3` = Bus
- `4` = Ferry

**Response:**
```json
{
  "success": true,
  "count": 2,
  "message_for_ivr": "There are 2 active alerts. High priority alert: Orange Line experiencing delays. Alert: Shuttle buses replacing service.",
  "alerts": [...],
  "spoken_alerts": [
    "High priority alert: Orange Line experiencing delays",
    "Alert: Shuttle buses replacing service"
  ],
  "raw_data": {...}
}
```

**Response (No Alerts):**
```json
{
  "success": true,
  "count": 0,
  "message_for_ivr": "There are no active service alerts at this time. All services are running normally.",
  "alerts": [],
  "raw_data": {...}
}
```

### 11. Get Routes
**POST** `/mbta/routes`

List MBTA routes by type.

```json
{
  "route_type": "1"
}
```

**Response:**
```json
{
  "success": true,
  "count": 4,
  "message_for_ivr": "I found 4 subway routes: Red Line, Orange Line, Blue Line, Mattapan Trolley",
  "routes": [...],
  "route_names": ["Red Line", "Orange Line", "Blue Line", "Mattapan Trolley"],
  "raw_data": {...}
}
```

### 12. Get Stops
**POST** `/mbta/stops`

Get stops and stations on a specific route.

```json
{
  "route": "Red Line",
  "location_type": "1"
}
```

**Location Types:**
- `0` = Stop/Platform
- `1` = Station (parent station)

**Response:**
```json
{
  "success": true,
  "count": 22,
  "message_for_ivr": "I found 22 stops: Alewife, Davis, Porter, Harvard, Central, Kendall/MIT, Charles/MGH, Park Street...",
  "stops": [...],
  "stop_names": ["Alewife", "Davis", "Porter", "Harvard", ...],
  "raw_data": {...}
}
```

## Demo-Ready Features

### ✅ All Demo Requirements Supported

**2.1 Caller Identification & Proactive Context**
- `/users/lookup` returns full user profile with insights
- Juan Pablo (713-498-0217) pre-configured with demo scenario
- Automatic conversational insights: *"I see you purchased a card but haven't used it for travel yet"*

**2.2 Account Balance Inquiry**
- Balance returned in both numeric and spoken format
- `card_balance: 32.0` and `balance_spoken: "32 dollars"`

**2.3 Card Status Check**
- `card_status` field: `activated`, `not_activated`, `pending_activation`, `suspended`
- Boolean flags: `requires_activation`, `is_suspended`

**2.4 Card Activation (Transactional)**
- **NEW:** `/users/activate-card` endpoint
- Changes backend state from `not_activated` → `activated`
- Updates call history automatically
- Returns confirmation with insights

**2.5 Proactive/Predictive Assistance**
- Pre-stored call history per user
- Purchase history with dates and amounts
- Travel history with routes and locations
- Automatic insight generation from history

### Demo Flow Example (Juan Pablo)

```
1. Call comes in from 713-498-0217
2. AI calls /users/lookup
3. Response includes:
   - "Juan Pablo"
   - "card_status": "not_activated"
   - "card_balance": 32
   - insights: ["purchased card but haven't used it", "inactive for 14 days"]
4. AI proactively mentions: "I see you purchased a card 2 weeks ago but haven't activated it"
5. User: "Yes, can you activate it?"
6. AI calls /users/activate-card
7. Backend changes status to "activated"
8. AI confirms: "Your card is now activated with a balance of 32 dollars"
```

## PCI Compliance

**Important**: This system is designed to be PCI compliant:
- ❌ **No credit card numbers stored** - Only payment method IDs and nicknames
- ❌ **No CVV or expiration dates** - Payment processing handled externally
- ✅ **Payment method references** - Uses secure IDs like `pm_visa_001`
- ✅ **Transit ID verification** - Uses transit card IDs instead of payment cards

Payment methods are referenced by:
- **ID**: Secure identifier (e.g., `pm_visa_001`)
- **Type**: Card brand (Visa, Mastercard, etc.)
- **Nickname**: User-friendly name ("Primary Visa", "Work Card")
- **Status**: Active or expired

## IVR Call Flow Scripts

### Scenario 1: Registered Phone Number - Active Card

**User calls from:** 999-888-7777

```
IVR: "Welcome to Transit Services. I see you're calling from 999, 888, 7777. 
      Is this Sarah Smith?"

User: "Yes"

IVR: "Great! Your account is active with a balance of 150 dollars. 
      How can I help you today? You can say 'check balance', 'add funds', 
      'view history', or 'speak to an agent'."

User: "Add funds"

IVR: "I can help you add funds. I see you have a payment method on file: Primary Visa. 
      Would you like to use this payment method?"

User: "Yes"

IVR: "How much would you like to add?"

User: "50 dollars"

IVR: "To confirm, you want to add 50 dollars using your Primary Visa payment method. 
      For security, please provide your account number."

User: "ACC-2024-001"

IVR: "Thank you. Now please enter your 4-digit PIN."

User: "1234"

IVR: "Your account has been verified. Processing payment of 50 dollars using 
      Primary Visa. Your previous balance was 150 dollars. Your new balance is 
      200 dollars. I see you recently purchased Monthly pass on April 1st. 
      Is there anything else I can help you with?"
```

### Scenario 2: Registered Phone Number - Card Not Activated

**User calls from:** 713-498-0217

```
IVR: "Welcome to Transit Services. I see you're calling from 713, 498, 0217. 
      Is this Juan Pablo?"

User: "Yes"

IVR: "I notice your card has not been activated yet. You purchased a card 
      2 weeks ago with a balance of 32 dollars. Would you like to activate 
      it now?"

User: "Yes"

IVR: "Great! To activate your card, I'll need to verify your account. 
      Please provide your account number."

User: "ACC-2024-003"

IVR: "Thank you. Now please enter your 4-digit PIN."

User: "9012"

IVR: "Perfect! Your card is now activated. Your current balance is 32 dollars. 
      You can start using your card immediately for travel. Is there anything 
      else I can help you with?"
```

### Scenario 3: Registered Phone Number - Suspended Account

**User calls from:** 602-807-3088

```
IVR: "Welcome to Transit Services. I see you're calling from 602, 807, 3088. 
      Is this Satwik Mazumdar?"

User: "Yes"

IVR: "I see there's an issue with your account. Your account is currently 
      suspended due to multiple failed PIN attempts. For security reasons, 
      you'll need to speak with a customer service representative to unlock 
      your account. Your current balance is 450 dollars and 75 cents, which 
      is secure. Would you like me to transfer you to an agent?"

User: "Yes"

IVR: "I'm connecting you now. Please have your account number ACC-2024-002 
      and a valid photo ID ready."
```

### Scenario 4: Unregistered Phone Number - Register New Phone

**User calls from:** 555-111-2222 (not in system, wants to register)

```
IVR: "Welcome to Transit Services. I don't see a registered account for 
      phone number 555, 111, 2222. To assist you, I'll need either the 
      last 4 digits of your transit ID, or your full transit ID number. 
      Which would you like to provide?"

User: "I have my transit ID"

IVR: "Great! Please provide your transit ID number."

User: "TID-5551234"

IVR: "Thank you. Transit ID verified. This ID belongs to Sarah Smith with 
      a balance of 150 dollars. I see you recently purchased a Monthly pass 
      on April 1st. Would you like to link phone number 555, 111, 2222 to 
      this account for easier access in the future?"

User: "Yes"

IVR: "Perfect! For security, I'll need to verify your account. Please 
      provide your account number."

User: "ACC-2024-001"

IVR: "Thank you. Now please enter your 4-digit PIN."

User: "1234"

IVR: "Excellent! Phone number 555, 111, 2222 is now registered to your account. 
      Next time you call, I'll recognize you automatically. I see you recently 
      purchased Monthly pass on April 1st for 50 dollars. How can I help you today?"
```

### Scenario 5: Card Not Used - Conversational Insight

**User calls from:** 713-498-0217 (Juan Pablo - purchased but never used)

```
IVR: "Welcome to Transit Services. I see you're calling from 713, 498, 0217. 
      Is this Juan Pablo?"

User: "Yes"

IVR: "I see you purchased a card but haven't used it for travel yet. Your card 
      is ready to use on any of our routes. Your card has been inactive for 14 
      days since purchase. Would you like to activate it now? Your current 
      balance is 32 dollars."

User: "Yes, how do I use it?"

IVR: "Great! Your card is now activated. Simply tap your card on any reader 
      when boarding. The fare will be automatically deducted from your balance. 
      Is there anything else I can help you with?"
```

### Scenario 6: Check History

**User calls from:** 999-888-7777

```
IVR: "Welcome to Transit Services. I see you're calling from 999, 888, 7777. 
      Is this Sarah Smith?"

User: "Yes"

IVR: "How can I help you today?"

User: "I want to check my travel history"

IVR: "I can show you your recent travel history. Here are your last 2 trips. 
      On 2024-04-02, you traveled on Route 15 from Downtown to Airport. 
      On 2024-04-01, you traveled on Route 8 from Main Street to University. 
      Would you like to hear more trips or get a different type of history?"

User: "Check purchase history"

IVR: "Here are your last 2 purchase history entries. On 2024-04-01, you 
      purchased Monthly pass for 50 dollars. On 2024-03-15, you purchased 
      Weekly pass for 25 dollars. Is there anything else I can help you with?"
```

### Scenario 7: Expired Payment Method

**User calls from:** 518-628-0620

```
IVR: "Welcome to Transit Services. I see you're calling from 518, 628, 0620. 
      Is this Test User?"

User: "Yes"

IVR: "Your account is active with a balance of 75 dollars and 50 cents. 
      I see you recently purchased Account reload on March 25th. How can I 
      help you today?"

User: "Add funds"

IVR: "I can help you add funds. I see you have 2 payment methods on file: 
      Work Card (Mastercard) and Old Visa. Which would you like to use?"

User: "Old Visa"

IVR: "I'm sorry, but the Old Visa has expired. You have 1 active payment 
      method on file: Work Card (Mastercard). Would you like to use this 
      payment method instead?"

User: "Yes"

IVR: "Perfect! I'll use your Work Card. How much would you like to add?"
```

### Scenario 8: MBTA Transit Query - Real-Time Predictions

**User calls from:** 999-888-7777

```
IVR: "Welcome to Transit Services. I see you're calling from 999, 888, 7777. 
      Is this Sarah Smith?"

User: "Yes"

IVR: "Great! Your account is active with a balance of 150 dollars. How can I 
      help you today?"

User: "When is the next Red Line train at Park Street?"

IVR: "Let me check the real-time predictions for you. I found 3 upcoming 
      arrivals. Red Line at Park Street is arriving in 2 minutes. Red Line 
      at Park Street is arriving in 8 minutes. Red Line at Park Street is 
      arriving in 14 minutes. Is there anything else I can help you with?"

User: "Are there any delays on the Red Line?"

IVR: "Checking current service alerts. There are no active service alerts at 
      this time. All services are running normally. Your Red Line train should 
      arrive on schedule."
```

### Scenario 9: MBTA Transit Query - Schedule and Route Info

**User calls from:** 713-498-0217

```
IVR: "Welcome to Transit Services. I see you're calling from 713, 498, 0217. 
      Is this Juan Pablo?"

User: "Yes"

IVR: "I notice your card has not been activated yet. You purchased a card 
      2 weeks ago with a balance of 32 dollars. How can I help you today?"

User: "What stops are on the Orange Line?"

IVR: "I found 20 stops on the Orange Line: Oak Grove, Malden Center, Wellington, 
      Assembly, Sullivan Square, Community College, North Station, Haymarket, 
      State, Downtown Crossing, Chinatown, Tufts Medical Center, Back Bay, 
      Massachusetts Avenue, Ruggles, and more. Would you like me to continue?"

User: "No, that's good. What time does the Orange Line run?"

IVR: "The Orange Line typically runs from approximately 5 AM to 1 AM on weekdays. 
      Would you like me to check the specific schedule for a particular stop?"

User: "Actually, can you activate my card?"

IVR: "Absolutely! To activate your card, I'll need to verify your account. 
      Please provide your account number."
```

### Scenario 10: Combined Account + Transit Query

**User calls from:** 602-807-3088

```
IVR: "Welcome to Transit Services. I see you're calling from 602, 807, 3088. 
      Is this Satwik Mazumdar?"

User: "Yes"

IVR: "I see there's an issue with your account. Your account is currently 
      suspended due to multiple failed PIN attempts. For security reasons, 
      you'll need to speak with a customer service representative. However, 
      I can still help you with transit information. How can I assist you?"

User: "Are there any delays on the Blue Line?"

IVR: "Let me check current service alerts for the Blue Line. There are no 
      active service alerts at this time. The Blue Line is running normally. 
      To resolve your account suspension, would you like me to transfer you 
      to a customer service representative?"

User: "Yes, please"

IVR: "I'm connecting you now. Please have your account number ACC-2024-002 
      and a valid photo ID ready."
```

### Scenario 11: Multi-Route Transit Planning

**User calls from:** New caller (not registered)

```
IVR: "Welcome to Transit Services. I don't see a registered account for this 
      phone number. I can still help you with transit information. How can I 
      assist you today?"

User: "I need to get from South Station to Harvard"

IVR: "Let me help you with that. From South Station, you can take the Red Line 
      inbound. Let me check the next trains. I found 3 upcoming arrivals at 
      South Station. Red Line is arriving in 3 minutes. Red Line is arriving 
      in 9 minutes. Red Line is arriving in 15 minutes. The trip to Harvard 
      takes approximately 15 minutes. Would you like me to check for any 
      service alerts on the Red Line?"

User: "Yes"

IVR: "There are no active service alerts at this time. All services are running 
      normally. Your journey should be smooth. Is there anything else I can 
      help you with?"

User: "No, thank you"

IVR: "You're welcome! If you'd like to create an account for faster service 
      and to manage your transit card, please visit our website or call back 
      with your transit card information. Have a great trip!"
```

## Test Phone Numbers

| Phone Number | Name | Status | Balance | Notes |
|--------------|------|--------|---------|-------|
| 999-888-7777 | Sarah Smith | Activated | $150.00 | Active user, payment methods on file |
| 602-807-3088 | Satwik Mazumdar | Suspended | $450.75 | Account locked - failed PIN |
| 713-498-0217 | Juan Pablo | Not Activated | $32.00 | Purchased but never used for travel |
| 888-444-9876 | Maria Garcia | Pending | $0.00 | New account, no deposits |
| 437-868-4836 | Alireza Daghighfarsoodeh | Pending | $0.00 | New account, no deposits |
| 518-628-0620 | Test User | Activated | $75.50 | Has expired payment method on file |

## Account Credentials for Testing

| Phone | Account Number | PIN/AAC |
|-------|----------------|---------|
| 999-888-7777 | ACC-2024-001 | 1234 |
| 602-807-3088 | ACC-2024-002 | 5678 |
| 713-498-0217 | ACC-2024-003 | 9012 |
| 888-444-9876 | ACC-2024-004 | 3456 |
| 437-868-4836 | ACC-2024-005 | 7890 |
| 518-628-0620 | ACC-2024-006 | 4567 |

## Payment Method IDs (for testing)

| User | Payment Method ID | Type | Nickname | Status |
|------|------------------|------|----------|--------|
| Sarah Smith | pm_visa_001 | Visa | Primary Visa | Active |
| Satwik Mazumdar | pm_visa_002 | Visa | Personal Visa | Active |
| Juan Pablo | pm_visa_003 | Visa | Main Card | Active |
| Test User | pm_mc_001 | Mastercard | Work Card | Active |
| Test User | pm_visa_expired | Visa | Old Visa | Expired |

## Using with AI Assistant HTTP Tooling

1. Start the server locally: `python main.py`
2. Start ngrok: `ngrok http 8000`
3. Copy the HTTPS URL from ngrok (e.g., `https://abc123.ngrok.io`)
4. In your AI Assistant, configure HTTP tools with:
   - Base URL: Your ngrok URL
   - Endpoints: `/users/lookup`, `/users/verify-card`, `/users/register-phone`, etc.
   - Method: POST
   - Headers: `Content-Type: application/json`

## API Documentation

Once the server is running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Key Features for IVR Integration

1. **Phone Number Reading**: All responses include `phone_spoken` field with formatted numbers (e.g., "999, 888, 7777")
2. **Currency Reading**: Amounts formatted for speech (e.g., "150 dollars and 75 cents")
3. **IVR-Optimized Messages**: `message_for_ivr` fields provide natural language responses
4. **Conversational Insights**: Smart tidbits like "I see you recently purchased Monthly pass on April 1st"
5. **PCI Compliance**: No credit card data stored - uses payment method references
6. **Phone Registration**: Users can register new phone numbers after account verification
7. **Comprehensive Error Handling**: Clear error messages for all scenarios
8. **Security**: Account verification with AAC/PIN for sensitive operations
9. **History Tracking**: Spoken history entries for easy voice playback
10. **Real-Time Transit Data**: Live MBTA predictions, schedules, and alerts
11. **Natural Language Support**: Use friendly names like "Park Street" instead of IDs
12. **Speech-Optimized Transit Info**: All MBTA responses formatted for voice output

## Using MBTA Endpoints with AI Assistants

The MBTA endpoints are designed to work seamlessly with AI assistants (like Claude) in IVR systems. Here's how to integrate them:

### AI Assistant Configuration

When configuring your AI assistant's HTTP tools, add these MBTA endpoints:

**Base URL**: Your server URL (e.g., `https://your-ngrok-url.ngrok.io` or `http://localhost:8000`)

**Available Tools**:
1. **mbta_predictions** - POST `/mbta/predictions`
   - Use for: "When is the next train?", "What time does the bus arrive?"
   - Required: At least one of `stop` or `route`
   
2. **mbta_schedules** - POST `/mbta/schedules`
   - Use for: "What's the schedule?", "When does the last train leave?"
   - Required: At least one of `stop` or `route`
   
3. **mbta_alerts** - POST `/mbta/alerts`
   - Use for: "Are there any delays?", "What service alerts are active?"
   - Optional filters: `route`, `stop`, `route_type`, `severity`
   
4. **mbta_routes** - POST `/mbta/routes`
   - Use for: "What subway lines are there?", "Show me bus routes"
   - Optional filters: `route_type`, `stop`
   
5. **mbta_stops** - POST `/mbta/stops`
   - Use for: "What stops are on the Red Line?", "Find stations"
   - Optional filters: `route`, `location_type`

### Example AI Assistant Prompt

```
You are a helpful IVR assistant for a Boston transit system. You can help users with:

1. Account Management: Check balances, add funds, activate cards, view history
2. Transit Information: Real-time predictions, schedules, alerts, routes, and stops

When users ask about transit:
- Use natural language: "Park Street" instead of "place-pktrm"
- Use friendly route names: "Red Line" instead of "Red"
- Always read the message_for_ivr field for speech output
- Combine multiple queries when helpful (e.g., check predictions AND alerts)

For account operations, always verify identity first using phone lookup.
```

### Example AI Tool Calls

**User asks: "When is the next Red Line train at Park Street?"**

AI calls:
```json
POST /mbta/predictions
{
  "stop": "Park Street",
  "route": "Red Line",
  "limit": 3
}
```

AI reads response: "I found 3 upcoming arrivals. Red Line at Park Street is arriving in 2 minutes..."

**User asks: "Are there any delays on the Orange Line?"**

AI calls:
```json
POST /mbta/alerts
{
  "route": "Orange Line"
}
```

AI reads response: "There are no active service alerts at this time. All services are running normally."

**User asks: "What stops are on the Blue Line?"**

AI calls:
```json
POST /mbta/stops
{
  "route": "Blue Line",
  "location_type": "1"
}
```

AI reads response: "I found 12 stops: Wonderland, Revere Beach, Beachmont..."

### Combining Account + Transit Queries

The AI can seamlessly handle both account management and transit queries in the same conversation:

```
User: "Check my balance"
AI: Calls /users/lookup → "Your balance is 150 dollars"

User: "When is the next train at Park Street?"
AI: Calls /mbta/predictions → "Red Line arriving in 2 minutes"

User: "Add 50 dollars to my account"
AI: Calls /users/verify-account → /users/add-funds → "Payment processed"
```

### Rate Limits

- **Without MBTA API key**: 20 requests/minute
- **With MBTA API key**: 1,000 requests/minute
- To add an API key, set the `MBTA_API_KEY` environment variable

### MBTA API Documentation

For more details on the MBTA V3 API:
- Official Docs: https://api-v3.mbta.com/docs/swagger/index.html
- API Portal: https://www.mbta.com/developers/v3-api

## Development

To modify the mock database, edit the `MOCK_DATABASE` dictionary in `main.py`. Each user entry includes:
- Basic info (name, phone, registration status)
- Card details (status, balance)
- Account credentials (account number, AAC/PIN, transit ID)
- Payment methods (ID, type, nickname, status) - **PCI compliant, no card numbers**
- History (call, purchase, travel)

### Adding Conversational Insights

The `generate_history_insights()` function automatically creates natural language tidbits:
- Recent purchases: "I see you recently purchased Monthly pass on 2024-04-01 for 50 dollars."
- Recent travel: "Your last trip was on 2024-04-02 on Route 15 from Downtown to Airport."
- Unused cards: "I see you purchased a card but haven't used it for travel yet."
- Inactive cards: "Your card has been inactive for 14 days since purchase."

## License

MIT
