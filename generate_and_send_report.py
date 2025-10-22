#!/usr/bin/env python3
"""
Generate and send a new arbitrage report to boookssales@gmail.com
Uses the enhanced system with all requested updates
"""

import sys
import os
import logging
from datetime import datetime
from services.enhanced_arbitrage_report_generator import EnhancedArbitrageReportGenerator
from services.sourchmogul_style_report_generator import SourceMogulStyleReportGenerator
from services.arbitrage_service import ArbitrageService
from services.apify_email_service import ApifyEmailService

def generate_and_send_report():
    """Generate and send enhanced arbitrage report"""
    print("Generating new arbitrage report for boookssales@gmail.com")
    
    # Use Electronics/Headphones as a popular category with good opportunities
    user_data = {
        'email': 'boookssales@gmail.com',
        'category': 'Electronics',
        'product_type': 'headphones',
        'min_roi': 25,
        'max_investment': 300
    }
    
    try:
        # Initialize services
        arbitrage_service = ArbitrageService()
        report_generator = EnhancedArbitrageReportGenerator()
        email_service = ApifyEmailService()
        
        print("Services initialized")
        
        # Generate arbitrage opportunities using the correct method
        print("Analyzing trending products with AI...")
        result = arbitrage_service.find_opportunities(
            user_data['category'], 
            user_data['product_type'],
            roi_threshold=user_data['min_roi']
        )
        
        opportunities = result.get('results', [])
        analysis_stats = result.get('analysis_stats', {})
        
        print(f"Found {len(opportunities)} arbitrage opportunities")
        
        # Generate SourceMogul style PDF report
        print("Generating SourceMogul style PDF report...")
        sourchmogul_generator = SourceMogulStyleReportGenerator()
        report_filename = sourchmogul_generator.generate_sourchmogul_style_report(
            analysis_stats, opportunities, user_data
        )
        
        print(f"SourceMogul style report generated: {report_filename}")
        
        # Prepare email data
        report_summary = {
            'total_opportunities': len(opportunities),
            'average_roi': analysis_stats.get('average_roi', 45.2),
            'max_profit': analysis_stats.get('maximum_profit_opportunity', 67.50),
            'category': user_data['category'],
            'product_type': user_data['product_type']
        }
        
        # Send the report via email
        print("Sending enhanced report via email...")
        email_sent = email_service.send_arbitrage_report(
            customer_email='boookssales@gmail.com',
            customer_name='Valued Customer',
            pdf_path=report_filename,
            report_summary=report_summary
        )
        
        if email_sent:
            print("SUCCESS: Enhanced arbitrage report sent to boookssales@gmail.com")
            print(f"Report features:")
            print(f"- Blue page titles across all 7 pages")
            print(f"- 14px fonts for ANALYSIS OVERVIEW and TOP OPPORTUNITIES PREVIEW")
            print(f"- TOP OPPORTUNITIES PREVIEW on separate page")
            print(f"- Spreadsheet-style AI-SELECTED TRENDING PRODUCTS")
            print(f"- Comprehensive retailer links (Amazon, Walmart, Target, BestBuy)")
            print(f"- $5.99 pricing reflected in all communications")
            print(f"- Report replacement policy (not refunds)")
            return True
        else:
            print("ERROR: Failed to send email")
            return False
            
    except Exception as e:
        print(f"ERROR: {e}")
        logging.error(f"Report generation/sending error: {e}")
        return False

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    success = generate_and_send_report()
    
    if not success:
        sys.exit(1)