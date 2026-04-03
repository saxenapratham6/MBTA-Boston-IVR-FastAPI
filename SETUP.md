# Quick Setup Guide

## Step 1: Install Dependencies

```bash
cd /Users/prathamsaxena/CascadeProjects/transit-ivr-server
pip install -r requirements.txt
```

## Step 2: Start the Server

```bash
python main.py
```

You should see:
```
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000
```

## Step 3: Test the Server (Optional)

Open a new terminal and run:

```bash
python test_api.py
```

Or test manually with curl:

```bash
curl -X POST http://localhost:8000/users/lookup \
  -H "Content-Type: application/json" \
  -d '{"Phone": "9998887777"}'
```

## Step 4: Expose with ngrok

### Install ngrok (if not already installed)

1. Download from https://ngrok.com/download
2. Or use homebrew: `brew install ngrok`
3. Sign up for free account at https://ngrok.com
4. Authenticate: `ngrok config add-authtoken YOUR_TOKEN`

### Start ngrok tunnel

```bash
ngrok http 8000
```

You'll see output like:
```
Session Status                online
Account                       your-account (Plan: Free)
Forwarding                    https://abc123.ngrok.io -> http://localhost:8000
```

**Copy the HTTPS URL** (e.g., `https://abc123.ngrok.io`)

## Step 5: Configure AI Assistant

In your AI Assistant HTTP tool configuration:

1. **Base URL**: `https://abc123.ngrok.io` (your ngrok URL)
2. **Endpoints to configure**:
   - `/users/lookup` - Check phone registration
   - `/users/verify-card` - Verify by card/transit ID
   - `/users/verify-account` - Verify with account number + PIN
   - `/users/add-funds` - Add money to account
   - `/users/history` - Get call/purchase/travel history

3. **Method**: POST
4. **Headers**: 
   ```json
   {
     "Content-Type": "application/json"
   }
   ```

## Example AI Assistant Tool Configuration

### Tool 1: Check Phone Number
- **Name**: lookup_transit_user
- **URL**: `https://abc123.ngrok.io/users/lookup`
- **Method**: POST
- **Body Schema**:
  ```json
  {
    "Phone": "string"
  }
  ```

### Tool 2: Verify Card
- **Name**: verify_transit_card
- **URL**: `https://abc123.ngrok.io/users/verify-card`
- **Method**: POST
- **Body Schema**:
  ```json
  {
    "Phone": "string",
    "card_number": "string (optional)",
    "transit_id": "string (optional)"
  }
  ```

### Tool 3: Verify Account
- **Name**: verify_transit_account
- **URL**: `https://abc123.ngrok.io/users/verify-account`
- **Method**: POST
- **Body Schema**:
  ```json
  {
    "Phone": "string",
    "account_number": "string",
    "aac": "string"
  }
  ```

### Tool 4: Add Funds
- **Name**: add_transit_funds
- **URL**: `https://abc123.ngrok.io/users/add-funds`
- **Method**: POST
- **Body Schema**:
  ```json
  {
    "Phone": "string",
    "amount": "number",
    "payment_card_last4": "string (optional)"
  }
  ```

### Tool 5: Get History
- **Name**: get_transit_history
- **URL**: `https://abc123.ngrok.io/users/history`
- **Method**: POST
- **Body Schema**:
  ```json
  {
    "Phone": "string",
    "history_type": "string (call|purchase|travel)",
    "limit": "number (optional)"
  }
  ```

## Testing with Postman

1. Import the original collection or create new requests
2. Replace `{{url}}` with your ngrok URL
3. Test all endpoints

## Troubleshooting

### Server won't start
- Check if port 8000 is already in use: `lsof -i :8000`
- Kill existing process: `kill -9 <PID>`
- Or change port in main.py: `uvicorn.run(app, host="0.0.0.0", port=8001)`

### ngrok connection issues
- Make sure you're authenticated: `ngrok config add-authtoken YOUR_TOKEN`
- Free tier has session limits - restart if needed
- Check firewall settings

### AI Assistant can't reach server
- Verify ngrok is running and showing "online"
- Use the HTTPS URL, not HTTP
- Check that the server is responding: `curl https://your-ngrok-url.ngrok.io/health`

## Quick Test Commands

```bash
# Test health endpoint
curl http://localhost:8000/health

# Test with ngrok
curl https://your-ngrok-url.ngrok.io/health

# Test lookup
curl -X POST http://localhost:8000/users/lookup \
  -H "Content-Type: application/json" \
  -d '{"Phone": "9998887777"}'

# Test verification
curl -X POST http://localhost:8000/users/verify-account \
  -H "Content-Type: application/json" \
  -d '{"Phone": "9998887777", "account_number": "ACC-2024-001", "aac": "1234"}'
```

## API Documentation

Once running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

With ngrok:
- **Swagger UI**: https://your-ngrok-url.ngrok.io/docs
- **ReDoc**: https://your-ngrok-url.ngrok.io/redoc
