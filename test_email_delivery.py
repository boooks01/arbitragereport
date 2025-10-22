#!/usr/bin/env python3
"""
Test Apify email delivery service
"""
import sys
import os

def test_email_service():
    print("🧪 TESTING APIFY EMAIL DELIVERY")
    print("=" * 50)
    
    sys.path.append('.')
    
    try:
        from services.apify_email_service import ApifyEmailService
        
        # Initialize service
        email_service = ApifyEmailService()
        print(f"✅ Email service initialized")
        print(f"📧 Using actor: {email_service.email_actor_id}")
        print(f"🔑 API token configured: {'Yes' if email_service.api_token else 'No'}")
        
        # Test basic email
        print("\n📤 Sending test email...")
        success = email_service.send_test_email("boookssales@gmail.com")
        
        if success:
            print("✅ Test email sent successfully!")
            print("📬 Check boookssales@gmail.com for delivery")
        else:
            print("❌ Test email failed")
            
        return success
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False

if __name__ == "__main__":
    success = test_email_service()
    sys.exit(0 if success else 1)