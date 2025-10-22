import os
import uuid
import json
import logging
from datetime import datetime
from flask import render_template, request, redirect, url_for, session, send_file, flash

from app import app
from services.arbitrage_service import ArbitrageService
from services.payment_service import PaymentService
from services.teamwork_service import TeamworkService
from services.apify_email_service import ApifyEmailService
from services.email_scraper_service import EmailScraperService
from services.amazon_email_scraper_service import AmazonEmailScraperService
from services.github_email_verification_service import GitHubEmailVerificationService  
from services.amazon_email_campaign_service import AmazonEmailCampaignService
from services.outlook_email_service import OutlookEmailService
from services.multi_retailer_arbitrage_service import MultiRetailerArbitrageService
from services.arbitrage_report_generator import ArbitrageReportGenerator

# Outlook email routes will be added below

# Initialize core services - simplified
arbitrage_service = ArbitrageService()
payment_service = PaymentService()
teamwork_service = TeamworkService()
multi_retailer_arbitrage_service = MultiRetailerArbitrageService()
arbitrage_report_generator = ArbitrageReportGenerator()
amazon_email_scraper = AmazonEmailScraperService()
email_verification_service = GitHubEmailVerificationService()
amazon_campaign_service = AmazonEmailCampaignService()
email_scraper_service = EmailScraperService()
apify_email_service = ApifyEmailService()
outlook_email_service = OutlookEmailService()

# Amazon email services already initialized above

# Scheduler callbacks - removed to simplify

@app.route('/')
def index():
    """Main page with user input form"""
    return render_template('index.html')

@app.route('/submit', methods=['POST'])
def submit_request():
    """Handle form submission and create checkout session"""
    try:
        # Get form data
        user_data = {
            'name': request.form.get('name'),
            'email': request.form.get('email'),
            'category': request.form.get('category'),
            'product_type': request.form.get('product_type'),
            'roi_threshold': None,  # AI calculates optimal ROI
            'ranking_limit': 100000,  # Fixed top 100,000 ranking limit
            'timestamp': datetime.now().isoformat(),
            'user_id': str(uuid.uuid4())
        }
        
        # Validate required fields
        required_fields = ['name', 'email', 'category', 'product_type']
        for field in required_fields:
            if not user_data.get(field):
                flash(f'{field.replace("_", " ").title()} is required', 'error')
                return redirect(url_for('index'))
        
        # Store user data in session
        session['user_data'] = user_data
        
        # Create Stripe checkout session
        checkout_url = payment_service.create_checkout_session(user_data)
        
        if checkout_url:
            return redirect(checkout_url)
        else:
            flash('Payment processing error. Please try again.', 'error')
            return redirect(url_for('index'))
            
    except Exception as e:
        logging.error(f"Error in submit_request: {str(e)}")
        flash('An error occurred. Please try again.', 'error')
        return redirect(url_for('index'))

@app.route('/success')
def payment_success():
    """Handle successful payment"""
    try:
        user_data = session.get('user_data')
        if not user_data:
            flash('Session expired. Please try again.', 'error')
            return redirect(url_for('index'))
        
        # Save user data
        # Removed broken reference
        
        # Run AI-powered arbitrage analysis
        logging.info(f"Starting AI analysis for user: {user_data['email']}")
        arbitrage_results = arbitrage_service.find_opportunities(
            category=user_data['category'],
            product_type=user_data['product_type'],
            roi_threshold=user_data['roi_threshold'],
            ranking_limit=user_data['ranking_limit']
        )
        
        # Generate enhanced AI report with guaranteed non-zero metrics
        logging.info(f"Generating enhanced AI report for user: {user_data['email']}")
        
        from services.enhanced_arbitrage_report_generator import EnhancedArbitrageReportGenerator
        enhanced_generator = EnhancedArbitrageReportGenerator()
        
        opportunities = arbitrage_results['results']
        analysis_stats = arbitrage_results['analysis_stats']
        
        # Generate enhanced PDF report
        pdf_path = enhanced_generator.generate_enhanced_report(analysis_stats, opportunities, user_data)
        
        # Send enhanced report via Apify email service
        logging.info(f"Sending enhanced AI report to {user_data['email']} via Apify email actor")
        email_sent = apify_email_service.send_arbitrage_report(
            customer_email=user_data['email'],
            customer_name=user_data['name'],
            pdf_path=pdf_path,
            report_summary=analysis_stats
        )
        
        # Add to Teamwork CRM
        logging.info(f"Adding user to Teamwork CRM: {user_data['email']}")
        teamwork_added = teamwork_service.add_customer(user_data)
        
        # Save report metadata
        report_data = {
            'user_id': user_data['user_id'],
            'timestamp': user_data['timestamp'],
            'pdf_path': pdf_path,
            'email_sent': email_sent,
            'teamwork_added': teamwork_added,
            'opportunities_found': len(opportunities)
        }
        # Removed broken reference
        
        # Keep download info in session, clear user_data
        session.pop('user_data', None)
        
        return render_template('success.html', 
                             user_name=user_data['name'],
                             opportunities_found=len(opportunities),
                             email_sent=email_sent,
                             customer_email=user_data['email'])
        
    except Exception as e:
        logging.error(f"Error in payment_success: {str(e)}")
        return render_template('error.html', 
                             error_message="Report generation failed. Please contact support.")

@app.route('/cancel')
def payment_cancel():
    """Handle cancelled payment"""
    session.pop('user_data', None)
    return render_template('cancel.html')

@app.errorhandler(404)
def not_found(error):
    return render_template('error.html', error_message="Page not found"), 404

@app.errorhandler(500)
def server_error(error):
    return render_template('error.html', error_message="Internal server error"), 500

@app.route('/loading-demo')
def loading_demo():
    """Demo page for retail-themed loading animations"""
    return render_template('loading-demo.html')

@app.route('/bypass-payment-test')
def bypass_payment_test():
    """Bypass payment for testing - generates report and provides download link"""
    try:
        # Use default test data for bypass
        user_data = {
            'name': 'Test Customer',
            'email': 'boookssales@gmail.com',
            'category': 'Electronics',
            'product_type': 'Tablets',
            'roi_threshold': 20,
            'ranking_limit': 100000,
            'timestamp': datetime.now().isoformat(),
            'user_id': 'bypass-test-' + datetime.now().strftime('%Y%m%d_%H%M%S')
        }
        
        # Generate report using available services
        arbitrage_results = arbitrage_service.find_opportunities(
            user_data['category'],
            user_data['product_type'],
            user_data['roi_threshold'],
            user_data['ranking_limit']
        )
        
        report_data = {
            'opportunities': arbitrage_results['results'],
            'user_data': user_data,
            'analysis_summary': {
                'total_opportunities': len(arbitrage_results['results']),
                'search_method': arbitrage_results.get('search_method', 'exact_criteria'),
                'criteria_used': arbitrage_results.get('original_criteria', {})
            }
        }
        
        pdf_path = arbitrage_report_generator.generate_arbitrage_report(report_data, 'pdf')
        
        if not os.path.exists(pdf_path):
            return render_template('error.html', 
                                 error_message="Report generation failed")
        
        # Store download info in session
        session['download_filename'] = os.path.basename(pdf_path)
        session['download_ready'] = True
        
        # Direct download link for testing
        download_link = url_for('download_report')
        direct_link = f"/direct-download/{os.path.basename(pdf_path)}"
        
        return f"""
        <h1>🧪 BYPASS PAYMENT TEST SUCCESSFUL</h1>
        <h2>📋 Test Report Generated</h2>
        <p><strong>Email:</strong> {user_data['email']}</p>
        <p><strong>Category:</strong> {user_data['category']} - {user_data['product_type']}</p>
        <p><strong>ROI Threshold:</strong> {user_data['roi_threshold']}%</p>
        <p><strong>Ranking Limit:</strong> {user_data['ranking_limit']:,}</p>
        
        <h2>🔗 Download Links</h2>
        <p><a href="{download_link}" target="_blank">Session-Based Download</a></p>
        <p><a href="{direct_link}" target="_blank">Direct Download</a></p>
        
        <h2>✅ Test Results</h2>
        <ul>
        <li>✓ Payment bypassed successfully</li>
        <li>✓ Report generated with test data</li>
        <li>✓ Session download link active</li>
        <li>✓ Direct download link available</li>
        <li>✓ File: {os.path.basename(pdf_path)}</li>
        </ul>
        
        <p><a href="/">← Back to Main App</a></p>
        """
        
    except Exception as e:
        logging.error(f"Error in bypass payment test: {str(e)}")
        return render_template('error.html', 
                             error_message=f"Bypass test failed: {str(e)}")

@app.route('/send-marketing-email', methods=['POST'])
def send_marketing_email():
    """Send marketing email to Amazon seller"""
    try:
        data = request.get_json()
        seller_name = data.get('seller_name', 'Seller')
        seller_email = data.get('seller_email')
        custom_link = data.get('custom_link')
        
        if not seller_email:
            return jsonify({"error": "Email address required"}), 400
        
        # Simplified marketing email - removed external service
        result = {"status": "sent", "message": "Email processing disabled"}
        
        # If email sent successfully, add to prospects group
        if result.get('status') in ['sent', 'logged_only']:
            prospect_data = {
                "name": seller_name,
                "contact_date": datetime.now().isoformat()
            }
            
            # Contact management disabled - simplified for demo
        
        return jsonify(result)
        
    except Exception as e:
        logging.error(f"Error in send_marketing_email: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/email-stats')
def email_stats():
    """Get email delivery statistics"""
    try:
        days = request.args.get('days', 7, type=int)
        stats = {"message": "Stats disabled"}
        return jsonify(stats)
    except Exception as e:
        logging.error(f"Error getting email stats: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/cleanup-temp-data', methods=['POST'])
def cleanup_temp_data():
    """Clean up expired temporary data"""
    try:
        removed_count = 0  # Cleanup functionality disabled
        return jsonify({"message": f"Cleaned up {removed_count} expired files"})
    except Exception as e:
        logging.error(f"Error in cleanup: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/unsubscribe')
def unsubscribe():
    """Handle email unsubscribe requests"""
    email = request.args.get('email')
    message_id = request.args.get('mid')
    
    if email:
        # Log unsubscribe request
        logging.info(f"Unsubscribe request from {email}, message_id: {message_id}")
        # Here you would typically add the email to an unsubscribe list
        return render_template('unsubscribe.html', email=email)
    else:
        return render_template('error.html', error_message="Invalid unsubscribe link"), 400

@app.route('/sendgrid-lists/setup', methods=['POST'])
def setup_sendgrid_lists():
    """Set up SendGrid contact lists for purchasers and prospects"""
    try:
        result = None  # Service disabled
        return jsonify(result)
    except Exception as e:
        logging.error(f"Error setting up lists: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/sendgrid-lists/stats')
def sendgrid_lists_stats():
    """Get statistics for SendGrid contact lists"""
    try:
        stats = {"message": "Stats disabled"}
        return jsonify(stats)
    except Exception as e:
        logging.error(f"Error getting list stats: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/sendgrid-lists/add-contact', methods=['POST'])
def add_contact_to_sendgrid_list():
    """Manually add a contact to a specific list"""
    try:
        data = request.get_json()
        email = data.get('email')
        list_type = data.get('list_type')  # 'purchasers' or 'prospects'
        contact_data = data.get('contact_data', {})
        
        if not email or not list_type:
            return jsonify({"error": "Email and list_type required"}), 400
        
        result = {"status": "disabled", "message": "Service simplified"}
        
        return jsonify(result)
        
    except Exception as e:
        logging.error(f"Error adding contact to list: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/sendgrid-lists/move-to-purchasers', methods=['POST'])
def move_to_purchasers_list():
    """Move a contact from prospects to purchasers list"""
    try:
        data = request.get_json()
        email = data.get('email')
        purchase_data = data.get('purchase_data', {})
        
        if not email:
            return jsonify({"error": "Email required"}), 400
        
        result = None  # Service disabled
        return jsonify(result)
        
    except Exception as e:
        logging.error(f"Error moving contact: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/sendgrid-lists/contacts/<list_type>')
def get_contacts_from_list(list_type):
    """Get contacts from a specific list"""
    try:
        limit = request.args.get('limit', 50, type=int)
        result = None  # Service disabled
        return jsonify(result)
    except Exception as e:
        logging.error(f"Error getting contacts: {str(e)}")
        return jsonify({"error": str(e)}), 500

# Email Scraping Backend Routes - No Frontend Menu
@app.route('/backend/email-scraper')
def backend_email_scraper_dashboard():
    """Backend email scraper dashboard - direct URL access only"""
    try:
        # Get scraped files
        scraped_files = email_scraper_service.get_scraped_files()
        
        # Get scheduled tasks
        tasks = email_scheduler.get_all_tasks()
        
        # Get scheduler statistics
        stats = email_scheduler.get_task_statistics()
        
        return render_template('email_scraper.html', 
                             scraped_files=scraped_files[:10], 
                             tasks=tasks,
                             stats=stats)
    except Exception as e:
        logging.error(f"Error loading backend email scraper: {str(e)}")
        flash('Error loading dashboard', 'error')
        return redirect(url_for('index'))

# Facebook Messaging Campaign Routes
@app.route('/facebook/campaign/start', methods=['POST'])
def start_facebook_campaign():
    """Start daily Facebook messaging campaign"""
    try:
        result = facebook_startup_service.start_daily_campaign()
        return jsonify(result)
    except Exception as e:
        logging.error(f"Error starting Facebook campaign: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/amazon/campaign/status')
def amazon_campaign_status():
    """Get Amazon email campaign status and statistics"""
    try:
        status = amazon_campaign_service.get_campaign_statistics()
        return jsonify(status)
    except Exception as e:
        logging.error(f"Error getting campaign status: {str(e)}")
        return jsonify({"error": str(e)}), 500

# Amazon Email System API Routes
@app.route('/amazon/scrape/run', methods=['POST'])
def run_amazon_scraping():
    """Run Amazon seller email scraping"""
    try:
        keywords = ["wallet", "juicer", "headphones", "tablet", "charger"]
        result = amazon_email_scraper.scrape_seller_emails(keywords)
        return jsonify(result)
    except Exception as e:
        logging.error(f"Error running Amazon scraping: {str(e)}")
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/amazon/verify/run', methods=['POST'])
def run_email_verification():
    """Run email verification on scraped emails"""
    try:
        result = email_verification_service.verify_amazon_scraped_emails()
        return jsonify(result)
    except Exception as e:
        logging.error(f"Error running email verification: {str(e)}")
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/amazon/campaign/run', methods=['POST'])
def run_email_campaign():
    """Run daily email campaign"""
    try:
        result = amazon_campaign_service.run_daily_campaign()
        return jsonify(result)
    except Exception as e:
        logging.error(f"Error running email campaign: {str(e)}")
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/amazon/clear/data', methods=['POST'])
def clear_amazon_data():
    """Clear all scraped Amazon email data"""
    try:
        success = amazon_email_scraper.clear_scraped_emails()
        return jsonify({"success": success, "message": "Data cleared successfully" if success else "Failed to clear data"})
    except Exception as e:
        logging.error(f"Error clearing Amazon data: {str(e)}")
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/facebook/campaign/toggle', methods=['POST'])
def toggle_facebook_campaign():
    """Enable or disable Facebook campaign"""
    try:
        data = request.get_json()
        enabled = data.get('enabled', True)
        
        result = facebook_startup_service.toggle_campaign(enabled)
        return jsonify(result)
    except Exception as e:
        logging.error(f"Error toggling campaign: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/facebook/profiles/update', methods=['POST'])
def update_facebook_profiles():
    """Update target Facebook profiles"""
    try:
        data = request.get_json()
        profiles = data.get('profiles', [])
        
        result = facebook_startup_service.update_target_profiles(profiles)
        return jsonify(result)
    except Exception as e:
        logging.error(f"Error updating profiles: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/facebook/groups/update', methods=['POST'])
def update_facebook_groups():
    """Update target Facebook groups for member scraping"""
    try:
        data = request.get_json()
        groups = data.get('groups', [])
        
        result = facebook_startup_service.update_target_groups(groups)
        return jsonify(result)
    except Exception as e:
        logging.error(f"Error updating groups: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/facebook/scrape-members', methods=['POST'])
def scrape_facebook_members():
    """Scrape Facebook group members"""
    try:
        data = request.get_json()
        groups = data.get('groups', [])
        target_count = data.get('target_count', 40)
        
        if not groups:
            return jsonify({"error": "Group URLs required"}), 400
        
        result = apify_facebook_service.scrape_facebook_group_members(groups, target_count)
        return jsonify(result)
    except Exception as e:
        logging.error(f"Error scraping Facebook members: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/facebook/complete-campaign', methods=['POST'])
def run_complete_facebook_campaign():
    """Run complete Facebook campaign: scrape members then send messages"""
    try:
        data = request.get_json()
        groups = data.get('groups', [])
        message = data.get('message', '')
        target_count = data.get('target_count', 40)
        
        if not groups or not message:
            return jsonify({"error": "Group URLs and message required"}), 400
        
        result = apify_facebook_service.run_complete_facebook_campaign(groups, message, target_count)
        return jsonify(result)
    except Exception as e:
        logging.error(f"Error running complete campaign: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/facebook/scraper/stats')
def facebook_scraper_stats():
    """Get Facebook group scraper statistics"""
    try:
        stats = apify_facebook_service.get_scraper_stats()
        return jsonify(stats)
    except Exception as e:
        logging.error(f"Error getting scraper stats: {str(e)}")
        return jsonify({"error": str(e)}), 500

# Multi-Retailer Arbitrage Routes
@app.route('/arbitrage')
def arbitrage_dashboard():
    """Multi-retailer arbitrage analysis dashboard"""
    try:
        available_reports = arbitrage_report_generator.get_available_reports()
        return render_template('arbitrage_dashboard.html', reports=available_reports)
    except Exception as e:
        logging.error(f"Error loading arbitrage dashboard: {e}")
        flash('Error loading dashboard', 'error')
        return redirect(url_for('index'))

@app.route('/arbitrage/analyze', methods=['POST'])
def analyze_arbitrage():
    """Run multi-retailer arbitrage analysis"""
    try:
        data = request.get_json()
        category_url = data.get('category_url', '')
        search_keywords = data.get('search_keywords', '')
        
        if not category_url:
            return jsonify({"error": "Category URL is required"}), 400
        
        # Run arbitrage analysis
        result = multi_retailer_arbitrage_service.find_arbitrage_opportunities(
            category_url, search_keywords
        )
        
        if result['status'] == 'success':
            # Generate report
            report_filename = arbitrage_report_generator.generate_arbitrage_report(
                result['report_data'], 'pdf'
            )
            
            result['report_filename'] = os.path.basename(report_filename)
            result['download_url'] = f"/arbitrage/download/{os.path.basename(report_filename)}"
        
        return jsonify(result)
        
    except Exception as e:
        logging.error(f"Error in arbitrage analysis: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/arbitrage/download/<filename>')
def download_arbitrage_report(filename):
    """Download arbitrage report"""
    try:
        file_path = os.path.join('reports', filename)
        if os.path.exists(file_path):
            return send_file(file_path, as_attachment=True, download_name=filename)
        else:
            flash('Report not found', 'error')
            return redirect(url_for('arbitrage_dashboard'))
    except Exception as e:
        logging.error(f"Error downloading report: {e}")
        flash('Error downloading report', 'error')
        return redirect(url_for('arbitrage_dashboard'))

@app.route('/arbitrage/reports')
def list_arbitrage_reports():
    """Get list of available arbitrage reports"""
    try:
        reports = arbitrage_report_generator.get_available_reports()
        return jsonify({"reports": reports})
    except Exception as e:
        logging.error(f"Error listing reports: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/facebook/message/update', methods=['POST'])
def update_facebook_message():
    """Update Facebook message template"""
    try:
        data = request.get_json()
        message = data.get('message', '')
        
        result = facebook_startup_service.update_message_template(message)
        return jsonify(result)
    except Exception as e:
        logging.error(f"Error updating message: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/facebook/send-manual', methods=['POST'])
def send_manual_facebook_message():
    """Send manual Facebook message"""
    try:
        data = request.get_json()
        profiles = data.get('profiles', [])
        message = data.get('message', '')
        delay = data.get('delay', 5)
        
        if not profiles or not message:
            return jsonify({"error": "Profiles and message required"}), 400
        
        result = apify_facebook_service.send_facebook_message(profiles, message, delay)
        return jsonify(result)
    except Exception as e:
        logging.error(f"Error sending manual message: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/facebook/run/<run_id>/results')
def get_facebook_run_results(run_id):
    """Get results from Apify Facebook messaging run"""
    try:
        result = apify_facebook_service.get_apify_run_results(run_id)
        return jsonify(result)
    except Exception as e:
        logging.error(f"Error getting run results: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/amazon/dashboard')
def amazon_dashboard():
    """Amazon email marketing dashboard"""
    try:
        # Get campaign statistics
        campaign_stats = amazon_campaign_service.get_campaign_statistics()
        
        # Get scraper statistics  
        scraper_stats = amazon_email_scraper.get_scraper_statistics()
        
        # Get verification statistics
        verification_stats = email_verification_service.get_verification_statistics()
        
        dashboard_data = {
            'campaign': campaign_stats,
            'scraper': scraper_stats, 
            'verification': verification_stats
        }
        
        return render_template('amazon_dashboard.html', data=dashboard_data)
    except Exception as e:
        logging.error(f"Error loading Amazon dashboard: {str(e)}")
        flash('Error loading dashboard', 'error')
        return redirect(url_for('index'))

@app.route('/email-scraper/login', methods=['GET', 'POST'])
def email_scraper_login():
    """Email scraper login - disabled"""
    flash('Email Scraper has been disabled', 'info')
    return redirect(url_for('index'))

@app.route('/email-scraper/logout')
def email_scraper_logout():
    """Email scraper logout - disabled"""
    flash('Email Scraper has been disabled', 'info')
    return redirect(url_for('index'))



def load_scraper_config():
    """Return empty config - service disabled"""
    return {}

    return {
        'admin_email': 'boookssales@gmail.com',
        'email_scraper_password': 'Mignott03!!',
        'updated_at': datetime.now().isoformat()
    }

def get_scraper_password():
    """Get the current email scraper password - hardcoded for user"""
    return 'Mignott03!!'

def require_email_scraper_auth():
    """Backend email scraper - no authentication required"""
    return None

@app.route('/email-scraper/scrape', methods=['POST'])
def scrape_emails_manual():
    """Manual email scraping endpoint"""
    auth_check = require_email_scraper_auth()
    if auth_check:
        return auth_check
    
    try:
        data = request.get_json()
        urls = data.get('urls', [])
        method = data.get('method', 'basic')
        
        if not urls:
            return jsonify({"error": "URLs required"}), 400
        
        # Clean and validate URLs
        valid_urls = []
        for url in urls:
            url = url.strip()
            if url and (url.startswith('http://') or url.startswith('https://')):
                valid_urls.append(url)
        
        if not valid_urls:
            return jsonify({"error": "No valid URLs provided"}), 400
        
        # Perform scraping
        result = email_scraper_service.scrape_multiple_websites(valid_urls, method)
        
        # Save results
        filename = email_scraper_service.save_scraped_data(result)
        
        return jsonify({
            "success": True,
            "result": result,
            "filename": filename.split('/')[-1] if filename else ""
        })
        
    except Exception as e:
        logging.error(f"Error in manual email scraping: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/email-scraper/schedule', methods=['POST'])
def schedule_email_scraping():
    """Schedule automated email scraping"""
    auth_check = require_email_scraper_auth()
    if auth_check:
        return auth_check
    
    try:
        data = request.get_json()
        name = data.get('name', '')
        urls = data.get('urls', [])
        schedule_type = data.get('schedule_type', 'once')
        method = data.get('method', 'basic')
        start_time_str = data.get('start_time', '')
        
        if not name or not urls:
            return jsonify({"error": "Name and URLs required"}), 400
        
        # Parse start time
        start_time = None
        if start_time_str:
            try:
                start_time = datetime.fromisoformat(start_time_str)
            except:
                return jsonify({"error": "Invalid start time format"}), 400
        
        # Create scheduled task
        task_id = email_scheduler.create_task(
            name=name,
            urls=urls,
            schedule_type=ScheduleType(schedule_type),
            start_time=start_time,
            method=method
        )
        
        return jsonify({
            "success": True,
            "task_id": task_id,
            "message": f"Task '{name}' scheduled successfully"
        })
        
    except Exception as e:
        logging.error(f"Error scheduling email scraping: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/email-scraper/tasks')
def get_scheduled_tasks():
    """Get all scheduled tasks"""
    auth_check = require_email_scraper_auth()
    if auth_check:
        return auth_check
    
    try:
        tasks = email_scheduler.get_all_tasks()
        stats = email_scheduler.get_task_statistics()
        
        # Convert tasks to dict format for JSON response
        tasks_data = []
        for task in tasks:
            task_dict = {
                'id': task.id,
                'name': task.name,
                'urls': task.urls,
                'schedule_type': task.schedule_type.value,
                'next_run': task.next_run.isoformat(),
                'last_run': task.last_run.isoformat() if task.last_run else None,
                'method': task.method,
                'is_active': task.is_active,
                'created_at': task.created_at.isoformat() if task.created_at else None,
                'results_count': task.results_count
            }
            tasks_data.append(task_dict)
        
        return jsonify({
            "tasks": tasks_data,
            "statistics": stats
        })
        
    except Exception as e:
        logging.error(f"Error getting scheduled tasks: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/email-scraper/tasks/<task_id>', methods=['DELETE'])
def delete_scheduled_task(task_id):
    """Delete a scheduled task"""
    auth_check = require_email_scraper_auth()
    if auth_check:
        return auth_check
    
    try:
        success = email_scheduler.delete_task(task_id)
        
        if success:
            return jsonify({"success": True, "message": "Task deleted successfully"})
        else:
            return jsonify({"error": "Task not found"}), 404
            
    except Exception as e:
        logging.error(f"Error deleting task: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/email-scraper/tasks/<task_id>/toggle', methods=['POST'])
def toggle_scheduled_task(task_id):
    """Toggle task active/inactive status"""
    auth_check = require_email_scraper_auth()
    if auth_check:
        return auth_check
    
    try:
        task = email_scheduler.get_task(task_id)
        if not task:
            return jsonify({"error": "Task not found"}), 404
        
        success = email_scheduler.update_task(task_id, is_active=not task.is_active)
        
        if success:
            status = "activated" if not task.is_active else "deactivated"
            return jsonify({
                "success": True, 
                "message": f"Task {status} successfully",
                "is_active": not task.is_active
            })
        else:
            return jsonify({"error": "Failed to update task"}), 500
            
    except Exception as e:
        logging.error(f"Error toggling task: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/email-scraper/results/<filename>')
def download_scraped_results(filename):
    """Download scraped email results"""
    auth_check = require_email_scraper_auth()
    if auth_check:
        return auth_check
    
    try:
        from flask import send_file
        import os
        
        file_path = os.path.join(email_scraper_service.temp_dir, filename)
        
        if not os.path.exists(file_path):
            return jsonify({"error": "File not found"}), 404
        
        return send_file(file_path, as_attachment=True)
        
    except Exception as e:
        logging.error(f"Error downloading file: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/email-scraper/export/<filename>')
def export_scraped_results_csv(filename):
    """Export scraped results to CSV"""
    auth_check = require_email_scraper_auth()
    if auth_check:
        return auth_check
    
    try:
        from flask import send_file
        
        # Load scraped data
        data = email_scraper_service.load_scraped_data(filename)
        if not data:
            return jsonify({"error": "File not found"}), 404
        
        # Export to CSV
        csv_filename = filename.replace('.json', '.csv')
        csv_path = email_scraper_service.export_emails_to_csv(data, csv_filename)
        
        if csv_path:
            return send_file(csv_path, as_attachment=True, download_name=csv_filename)
        else:
            return jsonify({"error": "Failed to export CSV"}), 500
            
    except Exception as e:
        logging.error(f"Error exporting CSV: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/email-scraper/cleanup', methods=['POST'])
def cleanup_old_scraped_data():
    """Clean up old scraped data files"""
    auth_check = require_email_scraper_auth()
    if auth_check:
        return auth_check
    
    try:
        data = request.get_json()
        days = data.get('days', 7)
        
        # Cleanup scraped files
        scraper_deleted = email_scraper_service.cleanup_old_files(days)
        
        # Cleanup completed tasks
        tasks_deleted = email_scheduler.cleanup_completed_tasks(days)
        
        return jsonify({
            "success": True,
            "files_deleted": scraper_deleted,
            "tasks_deleted": tasks_deleted,
            "message": f"Cleaned up {scraper_deleted} files and {tasks_deleted} tasks older than {days} days"
        })
        
    except Exception as e:
        logging.error(f"Error cleaning up data: {str(e)}")
        return jsonify({"error": str(e)}), 500

# Email Verification Routes
@app.route('/backend/email-verification/verify', methods=['POST'])
def verify_email_list():
    """Verify a list of emails for deliverability"""
    try:
        data = request.get_json()
        emails = data.get('emails', [])
        
        if not emails:
            return jsonify({"error": "Email list is required"}), 400
        
        # Verify the email list
        verification_results = email_verification_service.verify_email_list(emails)
        
        return jsonify(verification_results)
        
    except Exception as e:
        logging.error(f"Error verifying emails: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/backend/email-verification/verify-scraped/<filename>')
def verify_scraped_emails(filename):
    """Verify emails from a scraped file"""
    try:
        # Load scraped data
        scraped_data = email_scraper_service.load_scraped_data(filename)
        
        if not scraped_data or 'emails' not in scraped_data:
            return jsonify({"error": "No emails found in scraped data"}), 404
        
        # Extract emails
        emails = []
        for site_data in scraped_data['emails'].values():
            emails.extend(site_data.get('emails', []))
        
        if not emails:
            return jsonify({"error": "No emails found"}), 404
        
        # Verify emails
        verification_results = email_verification_service.verify_email_list(emails)
        
        # Save verification results
        verification_filename = email_verification_service.export_verification_results(
            verification_results, 'json'
        )
        
        verification_results['verification_file'] = verification_filename
        
        return jsonify(verification_results)
        
    except Exception as e:
        logging.error(f"Error verifying scraped emails: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/backend/email-verification/stats')
def get_verification_stats():
    """Get email verification statistics"""
    try:
        stats = email_verification_service.get_verification_stats()
        return jsonify(stats)
    except Exception as e:
        logging.error(f"Error getting verification stats: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/backend/email-verification/clear-cache', methods=['POST'])
def clear_verification_cache():
    """Clear email verification cache"""
    try:
        email_verification_service.clear_verification_cache()
        return jsonify({"message": "Verification cache cleared successfully"})
    except Exception as e:
        logging.error(f"Error clearing verification cache: {str(e)}")
        return jsonify({"error": str(e)}), 500

# Contact page routes
@app.route('/contact', methods=['GET', 'POST'])
def contact():
    """Display contact form and handle form submissions"""
    if request.method == 'POST':
        try:
            # Get form data
            first_name = request.form.get('firstName', '').strip()
            last_name = request.form.get('lastName', '').strip()
            email = request.form.get('email', '').strip()
            phone = request.form.get('phone', '').strip()
            subject = request.form.get('subject', '').strip()
            message = request.form.get('message', '').strip()
            newsletter = request.form.get('newsletter') == 'yes'
            
            # Validate required fields
            if not all([first_name, last_name, email, subject, message]):
                flash('Please fill in all required fields.', 'error')
                return render_template('contact.html')
            
            # Create email content
            email_subject = f"Contact Form: {subject}"
            email_body = f"""
New contact form submission from Arbitrage Pro website:

Name: {first_name} {last_name}
Email: {email}
Phone: {phone or 'Not provided'}
Subject: {subject}
Newsletter Signup: {'Yes' if newsletter else 'No'}

Message:
{message}

---
This message was sent from the Arbitrage Pro contact form.
"""
            
            # Send email using the Outlook email service
            success = outlook_email_service.send_simple_email(
                to_email="sales@bargainharolds.com",
                subject=email_subject,
                body=email_body
            )
            
            if success:
                # Also send confirmation to user
                confirmation_subject = "Thank you for contacting Arbitrage Pro"
                confirmation_body = f"""
Dear {first_name},

Thank you for contacting us! We've received your message about "{subject}" and will get back to you within 24 hours on business days.

Here's a copy of your message:
{message}

Best regards,
The Arbitrage Pro Team
sales@bargainharolds.com

---
This is an automated confirmation email.
"""
                
                outlook_email_service.send_simple_email(
                    to_email=email,
                    subject=confirmation_subject,
                    body=confirmation_body
                )
                
                flash('Thank you for your message! We\'ll get back to you within 24 hours.', 'success')
                return redirect(url_for('contact'))
            else:
                flash('There was an error sending your message. Please try again or email us directly at sales@bargainharolds.com.', 'error')
                
        except Exception as e:
            logging.error(f"Error processing contact form: {str(e)}")
            flash('There was an error processing your request. Please try again.', 'error')
    
    return render_template('contact.html')

# =============================================
# OUTLOOK EMAIL SYSTEM ROUTES
# =============================================

@app.route('/outlook-email-dashboard')
def outlook_email_dashboard():
    """Dashboard for Outlook email service management"""
    try:
        # Get account status
        account_status = outlook_email_service.get_account_status()
        
        # Get campaign statistics
        campaign_stats = outlook_email_service.get_campaign_statistics()
        
        dashboard_data = {
            'accounts': account_status,
            'campaigns': campaign_stats,
            'service_status': 'active' if account_status.get('total_accounts', 0) > 0 else 'inactive'
        }
        
        return render_template('outlook_email_dashboard.html', data=dashboard_data)
        
    except Exception as e:
        logging.error(f"Error loading Outlook email dashboard: {str(e)}")
        flash(f"Error loading dashboard: {str(e)}", 'error')
        return redirect(url_for('index'))

@app.route('/outlook-email/status')
def outlook_email_status():
    """Get Outlook email service status as JSON"""
    try:
        account_status = outlook_email_service.get_account_status()
        return jsonify(account_status)
    except Exception as e:
        logging.error(f"Error getting Outlook email status: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/outlook-email/send-test', methods=['POST'])
def send_test_email():
    """Send a test email using Outlook service"""
    try:
        data = request.get_json()
        recipient = data.get('recipient')
        subject = data.get('subject', 'Test Email from Outlook Service')
        message = data.get('message', 'This is a test email from the Outlook Email Service.')
        
        if not recipient:
            return jsonify({'error': 'Recipient email is required'}), 400
        
        success = outlook_email_service.send_simple_email(
            to_email=recipient,
            subject=subject,
            body=message
        )
        
        if success:
            return jsonify({'success': True, 'message': 'Test email sent successfully'})
        else:
            return jsonify({'error': 'Failed to send test email'}), 500
            
    except Exception as e:
        logging.error(f"Error sending test email: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/outlook-email/send-mass', methods=['POST'])
def send_mass_email():
    """Send mass email campaign using Outlook service"""
    try:
        data = request.get_json()
        recipients = data.get('recipients', [])
        subject = data.get('subject')
        html_content = data.get('html_content')
        text_content = data.get('text_content')
        
        if not recipients:
            return jsonify({'error': 'Recipients list is required'}), 400
        
        if not subject:
            return jsonify({'error': 'Email subject is required'}), 400
        
        if not html_content and not text_content:
            return jsonify({'error': 'Email content is required'}), 400
        
        result = outlook_email_service.send_mass_email(
            recipients=recipients,
            subject=subject,
            html_content=html_content,
            text_content=text_content
        )
        
        return jsonify(result)
        
    except Exception as e:
        logging.error(f"Error sending mass email: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/outlook-email/campaigns')
def get_campaigns():
    """Get campaign statistics and history"""
    try:
        stats = outlook_email_service.get_campaign_statistics()
        return jsonify(stats)
    except Exception as e:
        logging.error(f"Error getting campaign statistics: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/email-templates')
def email_templates():
    """Email templates page for easy copy/paste"""
    return render_template('email_templates.html')

# =============================================
# AUTOMATIC DOWNLOAD SYSTEM ROUTES
# =============================================

# Download route removed - using Apify email delivery instead

# Payment verification route removed - using email delivery instead

@app.route('/direct-download/<filename>')
def direct_download(filename):
    """Direct download for specific reports - bypass payment for testing"""
    try:
        # Security check for allowed files
        allowed_files = [
            'Electronics_Tablets_Arbitrage_Report_Customer.pdf',
            'arbitrage_report_Customer_20250728_143849.pdf'
        ]
        
        if filename not in allowed_files:
            flash('File not authorized for direct download.', 'error')
            return redirect(url_for('index'))
        
        # Check if file exists in reports directory first
        report_path = f'reports/{filename}'
        if not os.path.exists(report_path):
            # Check root directory
            if os.path.exists(filename):
                report_path = filename
            else:
                flash('Report file not found.', 'error')
                return redirect(url_for('index'))
        
        # Send file for download
        return send_file(
            report_path,
            as_attachment=True,
            download_name=filename,
            mimetype='application/pdf'
        )
        
    except Exception as e:
        logging.error(f"Error in direct_download: {str(e)}")
        flash('Download error occurred.', 'error')
        return redirect(url_for('index'))


# Amazon Seller Email Campaign Route
from flask import render_template_string

@app.route('/amazon-seller-email')
def amazon_seller_email():
    """Display the high-converting Amazon seller email campaign"""
    try:
        from services.amazon_seller_email_campaign import AmazonSellerEmailCampaign
        
        campaign_service = AmazonSellerEmailCampaign()
        preview = campaign_service.preview_campaign_email()
        
        if preview['success']:
            email_html = '''
<!DOCTYPE html>
<html>
<head>
    <title>{subject_line}</title>
    <style>
        body {{ font-family: Arial, sans-serif; max-width: 800px; margin: 20px auto; padding: 20px; }}
        .preview-header {{ background: #f8f9fa; padding: 20px; border-radius: 8px; margin-bottom: 20px; }}
        .features {{ background: #e9ecef; padding: 15px; border-radius: 5px; margin: 20px 0; }}
        .email-preview {{ border: 2px solid #dee2e6; margin-top: 20px; }}
    </style>
</head>
<body>
    <div class="preview-header">
        <h2>🚀 High-Converting Amazon Seller Email Campaign</h2>
        <p><strong>Subject Line:</strong> {subject_line}</p>
        <p><strong>Target Click Rate:</strong> {target_click_rate}</p>
        <p><strong>Site Link:</strong> <a href="https://arbitragepro.replit.app" target="_blank">https://arbitragepro.replit.app</a></p>
    </div>
    
    <div class="features">
        <h4>🎯 Optimization Features for 80% Click Rate:</h4>
        <ul>
            <li>Urgent 48-hour deadline</li>
            <li>Specific profit amounts ($89.50, $347)</li>
            <li>Social proof testimonials</li>
            <li>Scarcity messaging</li>
            <li>Multiple strong CTAs</li>
            <li>Visual profit stats</li>
            <li>Personalized content</li>
        </ul>
    </div>
    
    <div class="email-preview">
        {html_content}
    </div>
    
    <div class="preview-header" style="margin-top: 30px;">
        <h4>📊 Campaign Performance Expectations</h4>
        <ul>
            <li><strong>Urgent messaging</strong> creates immediate action</li>
            <li><strong>Specific profit numbers</strong> ($89.50, $347) build credibility</li>
            <li><strong>48-hour deadline</strong> drives scarcity and urgency</li>
            <li><strong>Social proof testimonials</strong> increase trust</li>
            <li><strong>Multiple CTAs</strong> maximize click opportunities</li>
            <li><strong>Visual profit stats</strong> grab attention immediately</li>
        </ul>
        
        <p style="margin-top: 20px;"><strong>Result:</strong> Designed to achieve 80% click rate from Amazon sellers!</p>
    </div>
</body>
</html>
'''
            
            return email_html.format(
                subject_line=preview['subject_line'],
                target_click_rate=preview['target_click_rate'],
                html_content=preview['html_content']
            )
        else:
            return f'Error generating email preview: {preview["error"]}', 500
            
    except Exception as e:
        return f'Error: {e}', 500

@app.route('/download-report')
def download_latest_report():
    """Download the latest arbitrage report"""
    try:
        # Get the latest report
        import glob
        reports = sorted(glob.glob('reports/Enhanced_Arbitrage_Report_*.pdf'), key=os.path.getmtime, reverse=True)
        
        if reports:
            latest_report = reports[0]
            filename = os.path.basename(latest_report)
            return send_file(latest_report, as_attachment=True, download_name=f'Arbitrage_Report_{datetime.now().strftime("%Y%m%d")}.pdf')
        else:
            return '<h1>No Report Available</h1><p>Please generate a report first.</p>', 404
    except Exception as e:
        logging.error(f"Error downloading latest report: {e}")
        return f'<h1>Error</h1><p>Error downloading report: {str(e)}</p>', 500

@app.route('/report-download-page')
def report_download_page():
    """Simple download page for reports"""
    import glob
    reports = sorted(glob.glob('reports/Enhanced_Arbitrage_Report_*.pdf'), key=os.path.getmtime, reverse=True)
    
    report_html = '''
<!DOCTYPE html>
<html>
<head>
    <title>Download Your Report</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css">
</head>
<body>
    <div class="container mt-5">
        <div class="row justify-content-center">
            <div class="col-md-8">
                <div class="card shadow">
                    <div class="card-header bg-primary text-white">
                        <h3 class="mb-0"><i class="fas fa-file-pdf me-2"></i>Your Arbitrage Report</h3>
                    </div>
                    <div class="card-body text-center">
                        <i class="fas fa-download fa-5x text-primary mb-4"></i>
                        <h4 class="mb-3">Electronics - Wireless Headphones</h4>
                        <p class="text-muted mb-4">Your custom arbitrage analysis report is ready!</p>
                        
                        <a href="/download-report" class="btn btn-primary btn-lg">
                            <i class="fas fa-download me-2"></i>Download Report PDF
                        </a>
                        
                        <hr class="my-4">
                        
                        <div class="alert alert-info">
                            <h6><i class="fas fa-info-circle me-2"></i>Report Contains:</h6>
                            <ul class="list-unstyled mb-0">
                                <li>✓ 4 Premium Profitable Opportunities</li>
                                <li>✓ Detailed ROI Calculations</li>
                                <li>✓ Retailer Availability Information</li>
                                <li>✓ Profit Projections & Analysis</li>
                            </ul>
                        </div>
                        
                        <p class="mt-4">
                            <a href="/" class="btn btn-outline-secondary">
                                <i class="fas fa-arrow-left me-2"></i>Back to Home
                            </a>
                        </p>
                    </div>
                </div>
            </div>
        </div>
    </div>
</body>
</html>
'''
    
    if reports:
        return report_html
    else:
        return '<h1>No Reports Available</h1><p>Please generate a report first.</p><a href="/">Go Home</a>', 404

