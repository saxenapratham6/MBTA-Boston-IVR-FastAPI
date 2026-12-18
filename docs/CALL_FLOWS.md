# Demo personas and call flows

All people, phone numbers and account details below are fictional test data. 555-01xx numbers are reserved for fiction.

## Test Phone Numbers

| Phone Number | Name | Status | Balance | Notes |
|--------------|------|--------|---------|-------|
| 999-888-7777 | Sarah Smith | Activated | $150.00 | Active user, payment methods on file |
| 617-555-0142 | Alex Rivera | Suspended | $450.75 | Account locked - failed PIN |
| 617-555-0123 | Jamie Chen | Not Activated | $32.00 | Purchased but never used for travel |
| 617-555-0164 | Maria Garcia | Pending | $0.00 | New account, no deposits |
| 617-555-0177 | Sam Okafor | Pending | $0.00 | New account, no deposits |
| 617-555-0199 | Test User | Activated | $75.50 | Has expired payment method on file |

## Account Credentials for Testing

| Phone | Account Number | PIN/AAC |
|-------|----------------|---------|
| 999-888-7777 | ACC-2024-001 | 1234 |
| 617-555-0142 | ACC-2024-002 | 5678 |
| 617-555-0123 | ACC-2024-003 | 9012 |
| 617-555-0164 | ACC-2024-004 | 3456 |
| 617-555-0177 | ACC-2024-005 | 7890 |
| 617-555-0199 | ACC-2024-006 | 4567 |

## Payment Method IDs (for testing)

| User | Payment Method ID | Type | Nickname | Status |
|------|------------------|------|----------|--------|
| Sarah Smith | pm_visa_001 | Visa | Primary Visa | Active |
| Alex Rivera | pm_visa_002 | Visa | Personal Visa | Active |
| Jamie Chen | pm_visa_003 | Visa | Main Card | Active |
| Test User | pm_mc_001 | Mastercard | Work Card | Active |
| Test User | pm_visa_expired | Visa | Old Visa | Expired |

## Demo-Ready Features

### ✅ All Demo Requirements Supported

**2.1 Caller Identification & Proactive Context**
- `/users/lookup` returns full user profile with insights
- Jamie Chen (617-555-0123) pre-configured with demo scenario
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

### Demo Flow Example (Jamie Chen)

```
1. Call comes in from 617-555-0123
2. AI calls /users/lookup
3. Response includes:
   - "Jamie Chen"
   - "card_status": "not_activated"
   - "card_balance": 32
   - insights: ["purchased card but haven't used it", "inactive for 14 days"]
4. AI proactively mentions: "I see you purchased a card 2 weeks ago but haven't activated it"
5. User: "Yes, can you activate it?"
6. AI calls /users/activate-card
7. Backend changes status to "activated"
8. AI confirms: "Your card is now activated with a balance of 32 dollars"
```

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

**User calls from:** 617-555-0123

```
IVR: "Welcome to Transit Services. I see you're calling from 617, 555, 0123. 
      Is this Jamie Chen?"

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

**User calls from:** 617-555-0142

```
IVR: "Welcome to Transit Services. I see you're calling from 617, 555, 0142. 
      Is this Alex Rivera?"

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

**User calls from:** 617-555-0123 (Jamie Chen - purchased but never used)

```
IVR: "Welcome to Transit Services. I see you're calling from 617, 555, 0123. 
      Is this Jamie Chen?"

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

**User calls from:** 617-555-0199

```
IVR: "Welcome to Transit Services. I see you're calling from 617, 555, 0199. 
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

**User calls from:** 617-555-0123

```
IVR: "Welcome to Transit Services. I see you're calling from 617, 555, 0123. 
      Is this Jamie Chen?"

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

**User calls from:** 617-555-0142

```
IVR: "Welcome to Transit Services. I see you're calling from 617, 555, 0142. 
      Is this Alex Rivera?"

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

