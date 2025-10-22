"""
Startup tasks that run when the application starts
This file contains initialization tasks including Amazon email campaigns
"""
import logging
from services.amazon_email_scraper_service import AmazonEmailScraperService
from services.github_email_verification_service import GitHubEmailVerificationService
from services.amazon_email_campaign_service import AmazonEmailCampaignService

def run_startup_tasks():
    """Run all startup tasks when application starts"""
    logging.info("Running application startup tasks...")
    
    try:
        # Initialize Amazon email services
        scraper_service = AmazonEmailScraperService()
        verification_service = GitHubEmailVerificationService()
        campaign_service = AmazonEmailCampaignService()
        
        # Start daily Amazon email campaign
        logging.info("Starting daily Amazon email campaign...")
        campaign_result = campaign_service.run_daily_campaign()
        
        if campaign_result['success']:
            emails_sent = campaign_result.get('emails_sent', 0)
            remaining_quota = campaign_result.get('remaining_quota', 0)
            logging.info(f"Amazon email campaign completed: {emails_sent} emails sent, {remaining_quota} remaining quota")
        else:
            error_msg = campaign_result.get('error', 'Unknown error')
            if 'Daily email limit reached' in campaign_result.get('message', ''):
                logging.info(f"Amazon campaign skipped: Daily limit reached")
            else:
                logging.warning(f"Amazon email campaign failed: {error_msg}")
        
        # Display campaign status
        stats = campaign_service.get_campaign_statistics()
        today_stats = stats.get('today', {})
        
        logging.info(f"Amazon email campaign status:")
        logging.info(f"  - Campaign enabled: True")
        logging.info(f"  - Emails sent today: {today_stats.get('emails_sent', 0)}/{stats.get('daily_limit', 200)}")
        logging.info(f"  - Remaining quota: {stats.get('remaining_quota_today', 0)}")
        logging.info(f"  - Total campaigns run: {stats.get('total_campaigns_run', 0)}")
        logging.info(f"  - Last campaign: {stats.get('last_campaign_date', 'Never')}")
        
        logging.info("Startup tasks completed successfully")
        
    except Exception as e:
        logging.error(f"Error in startup tasks: {str(e)}")
        # Don't fail the application startup if Amazon campaigns fail
        logging.info("Application will continue despite startup task errors")

if __name__ == "__main__":
    # Allow running startup tasks independently for testing
    logging.basicConfig(level=logging.INFO)
    run_startup_tasks()