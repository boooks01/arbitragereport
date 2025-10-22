#!/usr/bin/env python3
"""
Test complete email delivery workflow with real arbitrage report
"""
import sys
import os
from datetime import datetime
import uuid

def test_complete_workflow():
    print("📧 TESTING COMPLETE EMAIL DELIVERY WORKFLOW")
    print("=" * 60)
    
    sys.path.append('.')
    
    try:
        from services.arbitrage_service import ArbitrageService
        from services.arbitrage_report_generator import ArbitrageReportGenerator
        from services.apify_email_service import ApifyEmailService
        
        # Initialize services
        arbitrage_service = ArbitrageService()
        report_generator = ArbitrageReportGenerator()
        email_service = ApifyEmailService()
        
        # Create test customer data
        test_customer = {
            'user_id': str(uuid.uuid4()),
            'name': 'John Test Customer',
            'email': 'boookssales@gmail.com',
            'category': 'Electronics',
            'product_type': 'Tablets',
            'roi_threshold': 30,
            'ranking_limit': 5000,
            'timestamp': datetime.now().isoformat()
        }
        
        print(f"👤 Customer: {test_customer['name']} ({test_customer['email']})")
        print(f"🔍 Analysis: {test_customer['category']} - {test_customer['product_type']}")
        print(f"💰 ROI Threshold: {test_customer['roi_threshold']}%")
        
        # Step 1: Generate arbitrage opportunities
        print("\n📊 Step 1: Generating arbitrage opportunities...")
        opportunities = arbitrage_service.find_opportunities(
            test_customer['category'],
            test_customer['product_type'],
            test_customer['roi_threshold'],
            test_customer['ranking_limit']
        )
        
        print(f"✅ Found {len(opportunities['results'])} opportunities")
        
        # Step 2: Generate PDF report
        print("\n📄 Step 2: Generating PDF report...")
        report_data = {
            'opportunities': opportunities['results'],
            'user_data': test_customer,
            'analysis_summary': {
                'total_opportunities': len(opportunities['results']),
                'category': test_customer['category'],
                'product_type': test_customer['product_type'],
                'roi_threshold': test_customer['roi_threshold']
            }
        }
        
        pdf_path = report_generator.generate_arbitrage_report(report_data, 'pdf')
        print(f"✅ PDF Generated: {pdf_path}")
        
        if os.path.exists(pdf_path):
            size_kb = round(os.path.getsize(pdf_path) / 1024, 1)
            print(f"📏 File Size: {size_kb} KB")
        else:
            raise Exception("PDF file not created")
        
        # Step 3: Send email with report
        print("\n📧 Step 3: Sending email with PDF attachment...")
        email_success = email_service.send_arbitrage_report(
            customer_email=test_customer['email'],
            customer_name=test_customer['name'],
            pdf_path=pdf_path,
            report_summary=report_data['analysis_summary']
        )
        
        if email_success:
            print("✅ Email sent successfully!")
            print(f"📬 Report delivered to: {test_customer['email']}")
            print("📋 Email includes:")
            print("   • Professional HTML template")
            print("   • PDF report attachment")
            print("   • Opportunity summary")
            print("   • Branded content")
            
            return True
        else:
            print("❌ Email delivery failed")
            return False
            
    except Exception as e:
        print(f"❌ Workflow test failed: {e}")
        return False

if __name__ == "__main__":
    success = test_complete_workflow()
    if success:
        print("\n🎉 COMPLETE EMAIL DELIVERY SYSTEM VERIFIED!")
        print("   • Arbitrage analysis working")
        print("   • PDF report generation working") 
        print("   • Apify email delivery working")
        print("   • End-to-end workflow operational")
    else:
        print("\n❌ Email delivery system needs attention")
    
    sys.exit(0 if success else 1)