import requests
import json

BASE_URL = "http://localhost:8000"

def test_lookup_registered():
    print("\n=== Test 1: Lookup Registered User (Sarah) ===")
    response = requests.post(
        f"{BASE_URL}/users/lookup",
        json={"Phone": "9998887777"}
    )
    print(f"Status: {response.status_code}")
    print(json.dumps(response.json(), indent=2))

def test_lookup_not_registered():
    print("\n=== Test 2: Lookup Unregistered Phone ===")
    response = requests.post(
        f"{BASE_URL}/users/lookup",
        json={"Phone": "0000000000"}
    )
    print(f"Status: {response.status_code}")
    print(json.dumps(response.json(), indent=2))

def test_verify_card():
    print("\n=== Test 3: Verify Card Number ===")
    response = requests.post(
        f"{BASE_URL}/users/verify-card",
        json={
            "Phone": "1111111111",
            "card_number": "9012"
        }
    )
    print(f"Status: {response.status_code}")
    print(json.dumps(response.json(), indent=2))

def test_verify_transit_id():
    print("\n=== Test 4: Verify Transit ID ===")
    response = requests.post(
        f"{BASE_URL}/users/verify-card",
        json={
            "Phone": "2222222222",
            "transit_id": "TID-5551234"
        }
    )
    print(f"Status: {response.status_code}")
    print(json.dumps(response.json(), indent=2))

def test_account_verification_success():
    print("\n=== Test 5: Account Verification (Success) ===")
    response = requests.post(
        f"{BASE_URL}/users/verify-account",
        json={
            "Phone": "9998887777",
            "account_number": "ACC-2024-001",
            "aac": "1234"
        }
    )
    print(f"Status: {response.status_code}")
    print(json.dumps(response.json(), indent=2))

def test_account_verification_fail():
    print("\n=== Test 6: Account Verification (Wrong PIN) ===")
    response = requests.post(
        f"{BASE_URL}/users/verify-account",
        json={
            "Phone": "9998887777",
            "account_number": "ACC-2024-001",
            "aac": "9999"
        }
    )
    print(f"Status: {response.status_code}")
    print(json.dumps(response.json(), indent=2))

def test_add_funds_success():
    print("\n=== Test 7: Add Funds (Success) ===")
    response = requests.post(
        f"{BASE_URL}/users/add-funds",
        json={
            "Phone": "9998887777",
            "amount": 50.0,
            "payment_method_id": "pm_visa_001"
        }
    )
    print(f"Status: {response.status_code}")
    print(json.dumps(response.json(), indent=2))

def test_add_funds_expired_card():
    print("\n=== Test 8: Add Funds (Expired Payment Method) ===")
    response = requests.post(
        f"{BASE_URL}/users/add-funds",
        json={
            "Phone": "5186280620",
            "amount": 25.0,
            "payment_method_id": "pm_visa_expired"
        }
    )
    print(f"Status: {response.status_code}")
    print(json.dumps(response.json(), indent=2))

def test_add_funds_suspended():
    print("\n=== Test 9: Add Funds (Suspended Account) ===")
    response = requests.post(
        f"{BASE_URL}/users/add-funds",
        json={
            "Phone": "6028073088",
            "amount": 100.0,
            "payment_method_id": "pm_visa_002"
        }
    )
    print(f"Status: {response.status_code}")
    print(json.dumps(response.json(), indent=2))

def test_purchase_history():
    print("\n=== Test 10: Purchase History ===")
    response = requests.post(
        f"{BASE_URL}/users/history",
        json={
            "Phone": "9998887777",
            "history_type": "purchase",
            "limit": 5
        }
    )
    print(f"Status: {response.status_code}")
    print(json.dumps(response.json(), indent=2))

def test_travel_history():
    print("\n=== Test 11: Travel History ===")
    response = requests.post(
        f"{BASE_URL}/users/history",
        json={
            "Phone": "9998887777",
            "history_type": "travel",
            "limit": 3
        }
    )
    print(f"Status: {response.status_code}")
    print(json.dumps(response.json(), indent=2))

def test_call_history():
    print("\n=== Test 12: Call History ===")
    response = requests.post(
        f"{BASE_URL}/users/history",
        json={
            "Phone": "6028073088",
            "history_type": "call",
            "limit": 5
        }
    )
    print(f"Status: {response.status_code}")
    print(json.dumps(response.json(), indent=2))

def test_not_activated_card():
    print("\n=== Test 13: Not Activated Card (Juan Pablo) ===")
    response = requests.post(
        f"{BASE_URL}/users/lookup",
        json={"Phone": "7134980217"}
    )
    print(f"Status: {response.status_code}")
    print(json.dumps(response.json(), indent=2))

def test_pending_activation():
    print("\n=== Test 14: Pending Activation (Maria) ===")
    response = requests.post(
        f"{BASE_URL}/users/lookup",
        json={"Phone": "8884449876"}
    )
    print(f"Status: {response.status_code}")
    print(json.dumps(response.json(), indent=2))

def test_register_phone():
    print("\n=== Test 15: Register New Phone Number ===")
    response = requests.post(
        f"{BASE_URL}/users/register-phone",
        json={
            "new_phone": "5551112222",
            "account_number": "ACC-2024-001",
            "transit_id": "TID-5551234",
            "aac": "1234"
        }
    )
    print(f"Status: {response.status_code}")
    print(json.dumps(response.json(), indent=2))

def test_activate_card():
    print("\n=== Test 16: Activate Card (Juan Pablo) ===")
    response = requests.post(
        f"{BASE_URL}/users/activate-card",
        json={
            "Phone": "7134980217",
            "confirm": True
        }
    )
    print(f"Status: {response.status_code}")
    print(json.dumps(response.json(), indent=2))

def test_activate_already_active():
    print("\n=== Test 17: Activate Already Active Card ===")
    response = requests.post(
        f"{BASE_URL}/users/activate-card",
        json={
            "Phone": "9998887777",
            "confirm": True
        }
    )
    print(f"Status: {response.status_code}")
    print(json.dumps(response.json(), indent=2))

def run_all_tests():
    print("=" * 60)
    print("TRANSIT IVR API - TEST SUITE")
    print("=" * 60)
    
    try:
        test_lookup_registered()
        test_lookup_not_registered()
        test_verify_card()
        test_verify_transit_id()
        test_account_verification_success()
        test_account_verification_fail()
        test_add_funds_success()
        test_add_funds_expired_card()
        test_add_funds_suspended()
        test_purchase_history()
        test_travel_history()
        test_call_history()
        test_not_activated_card()
        test_pending_activation()
        test_register_phone()
        test_activate_card()
        test_activate_already_active()
        
        print("\n" + "=" * 60)
        print("ALL TESTS COMPLETED")
        print("=" * 60)
        
    except requests.exceptions.ConnectionError:
        print("\n❌ ERROR: Could not connect to server.")
        print("Make sure the server is running: python main.py")
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")

if __name__ == "__main__":
    run_all_tests()
