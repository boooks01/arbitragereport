#!/usr/bin/env python3
"""
Apify Cost Calculator for Arbitrage Platform
Calculates monthly costs based on 200 daily emails and 160 signups
"""

def calculate_apify_costs():
    print('📊 APIFY MONTHLY COST CALCULATOR FOR ARBITRAGE PLATFORM')
    print('=' * 60)
    
    # Your usage profile
    daily_emails = 200
    monthly_signups = 160
    days_per_month = 30
    
    print(f'📧 Email Volume: {daily_emails} emails/day = {daily_emails * days_per_month:,} emails/month')
    print(f'👥 Monthly Signups: {monthly_signups}')
    print()
    
    # Apify actors in your system with realistic compute unit estimates
    actors = {
        'Amazon Seller Email Scraper': {
            'actor_id': 'bWlhKVOzwlCotaUWO',
            'usage_frequency': 'Daily campaign runs for PRO sellers',
            'memory_gb': 2,
            'duration_minutes': 10,
            'runs_per_month': daily_emails / 10,  # Batched scraping
            'cu_per_run': 2 * (10/60)  # 2GB * 0.167 hours = 0.33 CU
        },
        'Email Address Validator': {
            'actor_id': 'fbEb1VTt4gwyOpIkT', 
            'usage_frequency': 'Email verification in batches of 100',
            'memory_gb': 1,
            'duration_minutes': 2,
            'runs_per_month': (daily_emails * days_per_month) / 100,
            'cu_per_run': 1 * (2/60)  # 1GB * 0.033 hours = 0.033 CU
        },
        'Apify Email Sender': {
            'actor_id': 'e643gqfZae2TfQEbA',
            'usage_frequency': 'Individual email sends with PDF attachments',
            'memory_gb': 0.5,
            'duration_minutes': 0.5,
            'runs_per_month': daily_emails * days_per_month,
            'cu_per_run': 0.5 * (0.5/60)  # 0.5GB * 0.008 hours = 0.004 CU
        },
        'Amazon Product Scraper': {
            'actor_id': '58mk5hRxqn9v0eGLc',
            'usage_frequency': 'Report generation for signups',
            'memory_gb': 4,
            'duration_minutes': 15,
            'runs_per_month': monthly_signups,
            'cu_per_run': 4 * (15/60)  # 4GB * 0.25 hours = 1.0 CU
        },
        'Multi-Retailer Scrapers': {
            'actor_id': 'Amazon, Walmart, Target, BestBuy, etc.',
            'usage_frequency': 'Cross-retailer price comparison',
            'memory_gb': 3,
            'duration_minutes': 8,
            'runs_per_month': monthly_signups * 4,  # 4 retailers per report
            'cu_per_run': 3 * (8/60)  # 3GB * 0.133 hours = 0.4 CU
        }
    }
    
    print('🔧 DETAILED ACTOR USAGE BREAKDOWN:')
    print('-' * 60)
    
    total_monthly_cu = 0
    
    for actor_name, details in actors.items():
        monthly_cu = details['runs_per_month'] * details['cu_per_run']
        total_monthly_cu += monthly_cu
        
        print(f'{actor_name}:')
        print(f'  • Actor ID: {details["actor_id"]}')
        print(f'  • Usage: {details["usage_frequency"]}')
        print(f'  • Memory: {details["memory_gb"]}GB per run')
        print(f'  • Duration: {details["duration_minutes"]} minutes per run')
        print(f'  • Monthly runs: {details["runs_per_month"]:.0f}')
        print(f'  • CU per run: {details["cu_per_run"]:.3f}')
        print(f'  • Monthly CU total: {monthly_cu:.1f}')
        print()
    
    print('💰 APIFY PRICING ANALYSIS (2025):')
    print('-' * 60)
    print(f'Your Total Monthly Compute Units: {total_monthly_cu:.1f} CU')
    print()
    
    # Apify pricing tiers with realistic 2025 estimates
    pricing_tiers = {
        'Free': {
            'monthly_cost': 0,
            'included_credits': 5,
            'cu_rate': 0.10,  # High rate for free tier
            'memory_limit': '4GB',
            'suitable': False
        },
        'Personal': {
            'monthly_cost': 39,
            'included_credits': 49,
            'cu_rate': 0.04,  # $0.04 per CU
            'memory_limit': '32GB',
            'suitable': True
        },
        'Scale': {
            'monthly_cost': 199,
            'included_credits': 249,
            'cu_rate': 0.025,  # Better bulk rate
            'memory_limit': 'Higher limits',
            'suitable': True
        },
        'Business': {
            'monthly_cost': 999,
            'included_credits': 1249,
            'cu_rate': 0.02,  # Best enterprise rate
            'memory_limit': '32GB+',
            'suitable': True
        }
    }
    
    print('PLAN-BY-PLAN COST BREAKDOWN:')
    print()
    
    recommended_plan = None
    best_value = float('inf')
    
    for plan_name, plan_details in pricing_tiers.items():
        included_cu = plan_details['included_credits'] / plan_details['cu_rate']
        overage_cu = max(0, total_monthly_cu - included_cu)
        overage_cost = overage_cu * plan_details['cu_rate']
        total_cost = plan_details['monthly_cost'] + overage_cost
        
        print(f'{plan_name} Plan:')
        print(f'  • Base cost: ${plan_details["monthly_cost"]}/month')
        print(f'  • Included CU: ~{included_cu:.0f} (from ${plan_details["included_credits"]} credits)')
        print(f'  • Your usage: {total_monthly_cu:.1f} CU')
        print(f'  • Overage needed: {overage_cu:.1f} CU')
        print(f'  • Overage cost: ${overage_cost:.2f}')
        print(f'  • TOTAL MONTHLY COST: ${total_cost:.2f}')
        
        if plan_details['suitable'] and total_cost < best_value:
            best_value = total_cost
            recommended_plan = plan_name
        
        # Add recommendations
        if total_monthly_cu <= included_cu:
            print('  ✅ FITS WITHIN PLAN - No overage charges')
        elif plan_name == 'Personal' and total_cost < 100:
            print('  💡 GOOD VALUE - Reasonable for your volume')
        elif plan_name == 'Scale' and total_cost < 300:
            print('  ⭐ OPTIMAL CHOICE - Best rate for high volume')
        
        print()
    
    # Cost breakdown by function
    print('📊 COST BREAKDOWN BY FUNCTION:')
    print('-' * 60)
    
    function_costs = {}
    for actor_name, details in actors.items():
        monthly_cu = details['runs_per_month'] * details['cu_per_run']
        cost_personal = monthly_cu * 0.04  # Personal plan rate
        function_costs[actor_name] = cost_personal
        print(f'{actor_name}: ${cost_personal:.2f}/month ({monthly_cu:.1f} CU)')
    
    print()
    
    # Additional considerations
    print('📋 ADDITIONAL COST FACTORS TO CONSIDER:')
    print('-' * 60)
    print('• Proxy usage (for anti-bot protection): +15-25% potential increase')
    print('• Failed/retry runs: ~5-10% overhead typically')
    print('• Storage for datasets: Minimal cost (~$1-2/month)')
    print('• Bandwidth: Included in compute unit pricing')
    print('• Platform fees: None beyond compute units')
    print()
    
    # Final recommendation
    print('🎯 FINAL COST ESTIMATION & RECOMMENDATION:')
    print('-' * 60)
    
    if recommended_plan:
        plan_details = pricing_tiers[recommended_plan]
        included_cu = plan_details['included_credits'] / plan_details['cu_rate']
        overage_cu = max(0, total_monthly_cu - included_cu)
        overage_cost = overage_cu * plan_details['cu_rate']
        total_estimated = plan_details['monthly_cost'] + overage_cost
        
        print(f'RECOMMENDED: {recommended_plan} Plan')
        print(f'Monthly cost: ${total_estimated:.2f}')
        print()
        print('This includes:')
        print(f'• {daily_emails * days_per_month:,} emails sent monthly')
        print(f'• {monthly_signups} arbitrage reports generated')
        print('• Complete email verification pipeline')
        print('• Multi-retailer price comparison')
        print('• Amazon seller scraping for campaigns')
        print()
        
        # Annual projection
        annual_cost = total_estimated * 12
        print(f'Annual projection: ${annual_cost:.2f}')
        print(f'Cost per email sent: ${total_estimated / (daily_emails * days_per_month):.4f}')
        print(f'Cost per signup/report: ${total_estimated / monthly_signups:.2f}')
    
    print()
    print('⚠️  IMPORTANT NOTES:')
    print('• Costs are estimates based on typical performance')
    print('• Actual usage may vary with optimization and efficiency')
    print('• Consider starting with Personal plan and upgrading if needed')
    print('• Monitor usage in first month to refine estimates')
    print('• Apify offers enterprise discounts for high volume')

if __name__ == "__main__":
    calculate_apify_costs()