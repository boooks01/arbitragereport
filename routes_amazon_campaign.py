#!/usr/bin/env python3
"""
Flask routes for Amazon Seller Email Campaign
High-converting email campaigns with 80% click rate optimization
"""

from flask import Blueprint, render_template, request, jsonify, redirect, url_for
import logging
from services.amazon_seller_email_campaign import AmazonSellerEmailCampaign

# Create blueprint for Amazon campaign routes
amazon_campaign_bp = Blueprint('amazon_campaign', __name__)

@amazon_campaign_bp.route('/amazon-campaign')
def amazon_campaign_dashboard():
    """Amazon seller email campaign dashboard"""
    try:
        campaign_service = AmazonSellerEmailCampaign()
        
        # Get campaign stats
        stats = campaign_service.get_campaign_stats()
        
        # Get email preview
        preview = campaign_service.preview_campaign_email()
        
        return render_template('amazon_campaign_dashboard.html', 
                             stats=stats, 
                             preview=preview)
                             
    except Exception as e:
        logging.error(f"Error loading campaign dashboard: {e}")
        return f"Error: {e}", 500

@amazon_campaign_bp.route('/amazon-campaign/preview')
def preview_campaign():
    """Preview the high-converting email template"""
    try:
        campaign_service = AmazonSellerEmailCampaign()
        preview = campaign_service.preview_campaign_email()
        
        if preview['success']:
            return render_template('amazon_email_preview.html', 
                                 subject=preview['subject_line'],
                                 html_content=preview['html_content'],
                                 features=preview['optimization_features'])
        else:
            return f"Error generating preview: {preview['error']}", 500
            
    except Exception as e:
        return f"Error: {e}", 500

@amazon_campaign_bp.route('/amazon-campaign/send', methods=['POST'])
def send_amazon_campaign():
    """Send high-converting email campaign to Amazon sellers"""
    try:
        data = request.get_json()
        
        # Validate input
        if not data or 'emails' not in data:
            return jsonify({
                'success': False,
                'error': 'Email list required'
            }), 400
            
        target_emails = data['emails']
        custom_subject = data.get('custom_subject')
        
        if not isinstance(target_emails, list) or not target_emails:
            return jsonify({
                'success': False,
                'error': 'Valid email list required'
            }), 400
        
        # Send campaign
        campaign_service = AmazonSellerEmailCampaign()
        result = campaign_service.send_high_converting_campaign(
            target_emails=target_emails,
            custom_subject=custom_subject
        )
        
        if result['success']:
            return jsonify({
                'success': True,
                'message': f'Campaign sent successfully to {result["sent_count"]} recipients',
                'campaign_results': result['campaign_results'],
                'subject_used': result['subject_used']
            })
        else:
            return jsonify({
                'success': False,
                'error': result['error']
            }), 500
            
    except Exception as e:
        logging.error(f"Error sending Amazon campaign: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@amazon_campaign_bp.route('/amazon-campaign/stats')
def campaign_stats():
    """Get campaign performance statistics"""
    try:
        campaign_service = AmazonSellerEmailCampaign()
        stats = campaign_service.get_campaign_stats()
        
        return jsonify({
            'success': True,
            'stats': stats
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@amazon_campaign_bp.route('/amazon-campaign/test')
def test_campaign():
    """Test the email campaign system"""
    try:
        campaign_service = AmazonSellerEmailCampaign()
        
        # Test with sample email
        test_emails = ["test@example.com"]
        result = campaign_service.send_high_converting_campaign(
            target_emails=test_emails,
            custom_subject="🚨 TEST: Amazon Profit Alert System"
        )
        
        return jsonify({
            'success': True,
            'message': 'Test campaign completed',
            'result': result
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# Sample email list for testing
SAMPLE_AMAZON_SELLER_EMAILS = [
    "seller1@example.com",
    "amazonfba@example.com", 
    "retailer@example.com",
    "ecommerce@example.com",
    "onlinestore@example.com"
]

@amazon_campaign_bp.route('/amazon-campaign/demo')
def demo_campaign():
    """Demo campaign with sample email list"""
    try:
        campaign_service = AmazonSellerEmailCampaign()
        
        # Use sample emails for demo
        result = campaign_service.send_high_converting_campaign(
            target_emails=SAMPLE_AMAZON_SELLER_EMAILS,
            custom_subject="🚨 DEMO: Your Amazon profits are bleeding $2,847/month"
        )
        
        return jsonify({
            'success': True,
            'message': 'Demo campaign sent to sample email list',
            'demo_emails': SAMPLE_AMAZON_SELLER_EMAILS,
            'result': result
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500