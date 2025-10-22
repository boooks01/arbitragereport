# Arbitrage Report App - Comprehensive Setup Guide

## Overview
A sophisticated retail arbitrage automation platform that generates profitable Amazon opportunities, processes payments, and delivers custom insights through integrated CRM and email reporting. Features real-time data scraping, price history analysis, and automated marketing email campaigns.

## 🚀 Quick Start

### 1. Environment Setup
Set up the following environment variables in Replit Secrets:

```bash
# Core Services
STRIPE_SECRET_KEY=sk_live_...          # Stripe payment processing
SENDGRID_API_KEY=SG....               # Email delivery service
DATABASE_URL=postgresql://...          # PostgreSQL database

# CRM Integration  
TEAMWORK_API_KEY=your_teamwork_key     # Teamwork CRM integration
TEAMWORK_DOMAIN=yourcompany            # Teamwork subdomain

# Data Sources
DATAIMPULSE_API_KEY=your_api_key       # Real Amazon product data
```

### 2. Install Dependencies
```bash
# Python packages (auto-installed via package manager)
pip install flask stripe sendgrid matplotlib reportlab selenium beautifulsoup4

# Node.js packages  
npm install express @sendgrid/mail sequelize pg cors
```

### 3. Run the Application
```bash
# Start the Flask application
gunicorn --bind 0.0.0.0:5000 --reuse-port --reload main:app

# Start Node.js email service (separate terminal)
node server.js
```

## 📧 Marketing Email System with Contact Segmentation

### SendGrid Contact Lists

The system automatically creates and manages two contact lists in SendGrid:

1. **Arbitrage Report Purchasers** - Customers who have purchased reports
2. **Arbitrage Prospects** - Leads who received marketing emails but haven't purchased

### Email Marketing Endpoints

#### Send Marketing Email
**POST** `/send-marketing-email`
```json
{
  "seller_name": "John Smith",
  "seller_email": "seller@example.com",
  "custom_link": "https://lnk.ink/U6Bvh=John%20Smith"
}
```

**Response:**
```json
{
  "status": "sent",
  "message_id": "uuid-message-id",
  "tracking_link": "https://your-app.com?seller=John%20Smith&ref=email&mid=uuid",
  "error": null
}
```

#### Email Delivery Statistics
**GET** `/email-stats?days=7`
```json
{
  "total_sent": 25,
  "successful": 20,
  "failed": 3,
  "pending": 2,
  "daily_breakdown": {
    "2025-06-29": {"sent": 5, "successful": 4, "failed": 1}
  }
}
```

#### Cleanup Temporary Data
**POST** `/cleanup-temp-data`
```json
{
  "message": "Cleaned up 15 expired files"
}
```

#### Unsubscribe Handler
**GET** `/unsubscribe?email=user@example.com&mid=message-id`
Displays unsubscribe confirmation page.

### Contact List Management Endpoints

#### Setup Contact Lists
**POST** `/sendgrid-lists/setup`
```json
{
  "created_lists": [
    {"name": "Arbitrage Report Purchasers", "id": "abc123", "key": "purchasers"}
  ],
  "existing_lists": [
    {"name": "Arbitrage Prospects", "id": "def456", "contact_count": 25}
  ],
  "errors": []
}
```

#### List Statistics
**GET** `/sendgrid-lists/stats`
```json
{
  "purchasers": {"count": 12, "list_id": "abc123"},
  "prospects": {"count": 25, "list_id": "def456"},
  "total_contacts": 37,
  "last_updated": "2025-06-29T20:30:00"
}
```

#### Add Contact to List
**POST** `/sendgrid-lists/add-contact`
```json
{
  "email": "customer@example.com",
  "list_type": "purchasers",
  "contact_data": {
    "first_name": "John",
    "last_name": "Smith",
    "purchase_date": "2025-06-29",
    "category": "Electronics"
  }
}
```

#### Move to Purchasers
**POST** `/sendgrid-lists/move-to-purchasers`
```json
{
  "email": "prospect@example.com",
  "purchase_data": {
    "name": "Jane Prospect",
    "purchase_date": "2025-06-29",
    "category": "Home & Garden"
  }
}
```

#### Get Contacts from List
**GET** `/sendgrid-lists/contacts/{list_type}?limit=50`
Returns contacts from specified list (purchasers or prospects).

### Enhanced Email Template

The system now uses a professional HTML email template with:
- Personalized seller names
- Custom tracking links with seller identification
- Professional styling with inline CSS
- Clear call-to-action buttons
- Unsubscribe links for compliance
- Plain text fallback version

**Subject Line:** `🔍 {{sellerName}}, Want to Beat Your Amazon Competitors?`

## 🔧 Bright Data Setup Instructions

### 1. Create Bright Data Account
1. Sign up at [brightdata.com](https://brightdata.com)
2. Create a new proxy zone for web scraping
3. Get your proxy credentials

### 2. Configure Proxy Settings
```python
# services/keepa_scraper_service.py
BRIGHT_DATA_CONFIG = {
    'proxy_host': 'brd.superproxy.io',
    'proxy_port': 22225,
    'proxy_username': 'brd-customer-your_customer_id',
    'proxy_password': 'your_password'
}
```

### 3. Enhanced Chrome Options
```python
chrome_options.add_argument(f'--proxy-server=http://{proxy_host}:{proxy_port}')
chrome_options.add_argument('--proxy-auth={username}:{password}')
```

## 📊 Data Management

### Temporary Data Storage
- **Location:** `temp/scraped_data/`
- **Retention:** 24 hours automatic cleanup
- **Format:** JSON with expiration timestamps

### Email Delivery Logs
- **Location:** `temp/email_logs/`
- **Retention:** 30 days
- **Format:** Daily JSON files with delivery status

### Automatic Cleanup
The system automatically removes:
- Scraped data older than 24 hours
- Email logs older than 30 days
- Expired Keepa screenshots
- Temporary report files

## 🎯 Core Features

### 1. Arbitrage Analysis
- Real-time Amazon product scraping
- Cross-retailer price comparison (Walmart, Target, Best Buy)
- ROI calculations with fee considerations
- Out-of-stock product identification

### 2. Report Generation
- Professional PDF reports with charts
- Keepa.com price history screenshots
- Interactive ROI bar charts and retailer pie charts
- Clickable purchase links

### 3. Payment Processing
- Stripe checkout integration ($5 per report)
- Secure payment handling
- Automatic report generation on successful payment

### 4. Email Marketing
- Personalized seller outreach
- Delivery status tracking
- Unsubscribe handling
- Template customization

### 5. CRM Integration
- Teamwork.com customer management
- Round-robin team assignment
- Automatic task creation
- Admin dashboard at `/admin`

## 🔗 API Endpoints Summary

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/` | GET | Main arbitrage form |
| `/submit` | POST | Process form and create payment |
| `/success` | GET | Payment success handler |
| `/cancel` | GET | Payment cancellation |
| `/send-marketing-email` | POST | Send marketing email |
| `/email-stats` | GET | Delivery statistics |
| `/cleanup-temp-data` | POST | Clean temporary files |
| `/unsubscribe` | GET | Email unsubscribe |
| `/sendgrid-lists/setup` | POST | Create contact lists |
| `/sendgrid-lists/stats` | GET | List statistics |
| `/sendgrid-lists/add-contact` | POST | Add contact to list |
| `/sendgrid-lists/move-to-purchasers` | POST | Move to purchasers |
| `/sendgrid-lists/contacts/{type}` | GET | Get contacts from list |
| `/loading-demo` | GET | Animation showcase |
| `/admin` | GET | CRM admin dashboard |

## 🛡️ Security & Compliance

### Data Protection
- Temporary storage only (no permanent user data)
- Automatic cleanup of scraped content
- Secure environment variable handling

### Email Compliance
- Unsubscribe links in all marketing emails
- Delivery status logging
- GDPR-compliant data handling

### Payment Security
- Stripe-hosted checkout (PCI compliant)
- No stored payment information
- Secure webhook handling

## 🚀 Deployment

### Replit Deployment
1. Configure all environment variables in Secrets
2. Install required packages via package manager
3. Set up PostgreSQL database
4. Deploy using Replit's autoscale deployment

### Environment Variables Checklist
- [ ] `STRIPE_SECRET_KEY` - Payment processing
- [ ] `SENDGRID_API_KEY` - Email delivery
- [ ] `DATABASE_URL` - PostgreSQL connection
- [ ] `TEAMWORK_API_KEY` - CRM integration
- [ ] `TEAMWORK_DOMAIN` - CRM subdomain
- [ ] `DATAIMPULSE_API_KEY` - Product data source

## 📈 Monitoring & Analytics

### Email Analytics
- Track delivery rates by day
- Monitor failed deliveries
- Analyze click-through rates via tracking links

### System Health
- Automatic cleanup reporting
- Error logging for debugging
- Performance monitoring

## 🔧 Troubleshooting

### Common Issues

**SendGrid Not Working:**
- Verify `SENDGRID_API_KEY` in environment
- Check sender domain verification
- Review delivery logs at `/email-stats`

**Keepa Scraping Fails:**
- Configure Bright Data proxy settings
- Check Chrome driver installation
- Review screenshot directory permissions

**Database Connection:**
- Verify `DATABASE_URL` format
- Check PostgreSQL service status
- Review connection pooling settings

## 📝 Development Notes

### Recent Updates (June 2025)
- Enhanced marketing email system with delivery tracking
- Temporary data storage with automatic cleanup
- Professional HTML email templates
- Unsubscribe handling and compliance features
- Bright Data proxy integration ready

### Architecture
- **Backend:** Python Flask + Node.js Express hybrid
- **Frontend:** Server-side templates + client-side enhancements
- **Database:** PostgreSQL with Sequelize/SQLAlchemy
- **Email:** SendGrid with delivery tracking
- **Payments:** Stripe hosted checkout
- **Scraping:** Selenium + Chrome automation

For support, contact: support@bargainharolds.ca