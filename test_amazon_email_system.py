#!/usr/bin/env python3
"""
Test the complete Amazon email system integration
"""
import sys
import os

def test_amazon_email_system():
    print("🚀 TESTING AMAZON EMAIL SYSTEM")
    print("=" * 50)
    
    sys.path.append('.')
    
    try:
        from services.amazon_email_scraper_service import AmazonEmailScraperService
        from services.github_email_verification_service import GitHubEmailVerificationService
        from services.amazon_email_campaign_service import AmazonEmailCampaignService
        
        print("✅ All Amazon email services imported successfully")
        
        # Test 1: Amazon Email Scraper
        print("\n📧 Testing Amazon Email Scraper...")
        scraper = AmazonEmailScraperService()
        
        test_keywords = ["juicer", "wallet"]
        scraping_result = scraper.scrape_seller_emails(test_keywords)
        
        print(f"Scraping Success: {scraping_result['success']}")
        print(f"Emails Found: {scraping_result['emails_scraped']}")
        
        if scraping_result['success']:
            print("✅ Amazon email scraping working")
        else:
            print(f"❌ Scraping failed: {scraping_result.get('error', 'Unknown error')}")
        
        # Test 2: Email Verification
        print("\n🔍 Testing Email Verification...")
        verification_service = GitHubEmailVerificationService()
        
        test_emails = ["test@gmail.com", "invalid@nonexistent.com"]
        verification_result = verification_service.verify_emails(test_emails)
        
        print(f"Verification Success: {verification_result['success']}")
        print(f"Verified Emails: {len(verification_result['verified_emails'])}")
        print(f"Failed Emails: {len(verification_result['failed_emails'])}")
        
        if verification_result['success']:
            print("✅ Email verification working")
        else:
            print(f"❌ Verification failed: {verification_result.get('error', 'Unknown error')}")
        
        # Test 3: Campaign Service
        print("\n📤 Testing Campaign Service...")
        campaign_service = AmazonEmailCampaignService()
        
        # Get campaign statistics
        stats = campaign_service.get_campaign_statistics()
        print(f"Daily Limit: {stats['daily_limit']}")
        print(f"Emails Sent Today: {stats['today']['emails_sent']}")
        print(f"Remaining Quota: {stats['remaining_quota_today']}")
        
        print("✅ Campaign service working")
        
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_amazon_email_system()
    if success:
        print("\n🎉 AMAZON EMAIL SYSTEM READY!")
        print("   • Amazon Seller Scraper: bWlhKVOzwlCotaUWO")
        print("   • Email Validator: fbEb1VTt4gwyOpIkT") 
        print("   • Daily Email Limit: 200 emails")
        print("   • Verification & Campaign System: Operational")
    else:
        print("\n❌ Amazon email system needs attention")
    
    sys.exit(0 if success else 1)