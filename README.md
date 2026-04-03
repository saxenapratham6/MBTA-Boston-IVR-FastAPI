# Transit IVR API Server

A FastAPI server for handling Interactive Voice Response (IVR) system calls for a transit card management system. This server provides endpoints for account lookup, verification, fund management, and history retrieval.

## Features

- **Phone Number Lookup**: Check if a phone number is registered
- **Card Verification**: Verify users by card number or transit ID
- **Account Verification**: Secure verification using account number and AAC/PIN
- **Fund Management**: Add funds using payment method references (PCI compliant)
- **History Tracking**: Call, purchase, and travel history
- **Speech-Optimized Responses**: Formatted outputs for natural voice reading
- **Conversational Insights**: Smart history tidbits ("I see you recently purchased...")
- **Phone Registration**: Link new phone numbers to existing accounts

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
