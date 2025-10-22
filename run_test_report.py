#!/usr/bin/env python3
"""
Generate and download a test arbitrage report
"""
import sys
import os
import webbrowser
from datetime import datetime

def main():
    print("🔍 GENERATING TEST ARBITRAGE REPORT")
    print("=" * 50)
    
    # Import and run the test
    sys.path.append('.')
    
    try:
        from services.arbitrage_service import ArbitrageService
        from services.arbitrage_report_generator import ArbitrageReportGenerator
        import uuid
        
        # Initialize services
        arbitrage_service = ArbitrageService()
        report_generator = ArbitrageReportGenerator()
        
        # Create test user data
        test_user_data = {
            'user_id': str(uuid.uuid4()),
            'name': 'Test User',
            'email': 'boookssales@gmail.com',
            'category': 'Electronics',
            'product_type': 'Tablets',
            'roi_threshold': 25,
            'ranking_limit': 10000,
            'timestamp': datetime.now().isoformat()
        }
        
        print(f"📊 Analysis: {test_user_data['category']} - {test_user_data['product_type']}")
        print(f"🎯 ROI Threshold: {test_user_data['roi_threshold']}%")
        
        # Run analysis
        opportunities = arbitrage_service.find_opportunities(
            test_user_data['category'],
            test_user_data['product_type'], 
            test_user_data['roi_threshold'],
            test_user_data['ranking_limit']
        )
        
        print(f"✅ Found {len(opportunities['results'])} opportunities")
        
        # Prepare report data
        report_data = {
            'opportunities': opportunities['results'],
            'user_data': test_user_data,
            'analysis_summary': {
                'total_opportunities': len(opportunities['results']),
                'search_method': opportunities.get('search_method', 'exact_criteria'),
                'criteria_used': opportunities.get('original_criteria', {})
            }
        }
        
        # Generate reports
        pdf_filename = report_generator.generate_arbitrage_report(report_data, 'pdf')
        html_filename = report_generator.generate_arbitrage_report(report_data, 'html')
        
        print(f"📄 PDF Report: {pdf_filename}")
        print(f"🌐 HTML Report: {html_filename}")
        
        # Check file sizes
        if os.path.exists(pdf_filename):
            size_kb = round(os.path.getsize(pdf_filename) / 1024, 1)
            print(f"📏 PDF Size: {size_kb} KB")
        
        if os.path.exists(html_filename):
            size_kb = round(os.path.getsize(html_filename) / 1024, 1)
            print(f"📏 HTML Size: {size_kb} KB")
            
        print("\n🔗 DOWNLOAD LINKS:")
        print(f"PDF: http://localhost:5000/direct-download/{os.path.basename(pdf_filename)}")
        print(f"HTML: http://localhost:5000/direct-download/{os.path.basename(html_filename)}")
        print(f"Test Route: http://localhost:5000/bypass-payment-test")
        
        # Try to open in browser
        try:
            webbrowser.open(f"http://localhost:5000/bypass-payment-test")
            print("\n🌐 Opened test page in browser")
        except:
            print("\n💡 Manually open: http://localhost:5000/bypass-payment-test")
            
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)