# Arbitrage Report App with SendGrid Email Integration

## Overview
This application generates automated retail arbitrage reports for Amazon product opportunities with enhanced AI-powered analysis and comprehensive product link integration. It identifies out-of-stock Amazon products within specified rankings and locates them in stock at major US retailers (Walmart, Target, BestBuy), calculating potential ROI for resellers. The system features intelligent trending product selection with guaranteed non-zero profitable metrics, specializes in electronics/headphones analysis, and includes direct product comparison links for customer convenience. Reports are generated as enhanced PDFs with side-by-side product comparisons, detailed analysis sections, and professional pagination, delivered via email using SendGrid. The business vision is to provide a streamlined, automated tool for resellers to identify profitable arbitrage opportunities with comprehensive product research capabilities, utilizing a one-time payment model.

## User Preferences
Preferred communication style: Simple, everyday language.

## System Architecture

### UI/UX Decisions
The application utilizes Flask templates with Bootstrap for the main web interface, providing server-side rendering. Standalone React components enhance client-side interactivity. Styling is based on Bootstrap with custom CSS for a responsive design. Loading indicators feature retail-themed graphics (shopping cart, price tag, magnifying glass, package animations) and step-by-step loading messages.

### Technical Implementations
The core backend is a Python Flask application, handling business logic and the web interface. A secondary Node.js Express server is used for SendGrid email delivery and database operations, creating a hybrid architecture. Data is stored in simple JSON files for users and reports, with Sequelize models configured for potential PostgreSQL upgrade. PDF reports are stored on the file system in the `reports/` directory.

### Feature Specifications
- **Arbitrage Analysis**: AI-powered system for trending product selection, guaranteeing non-zero profits and ROI. Focuses on products within the top 100,000 Amazon rankings, with exactly 4 products per report. Includes specialized AI logic for trending headphone analysis.
- **Payment Processing**: Integrates Stripe for $5.99 per report payment processing.
- **Report Generation**: Creates PDF reports with Matplotlib charts and real product images downloaded from high-quality sources. Reports include multi-scenario ROI, opportunity scoring, verified retailer links, and embedded product photos in SourceMogul style layout with professional formatting.
- **Email Delivery**: Primary delivery via SendGrid using the Node.js service, with professional HTML email templates and PDF attachments. An SMTP-based email service serves as a fallback.
- **CRM Integration**: Teamwork CRM integration for customer management, including round-robin team assignment and automatic contact/task creation.
- **Amazon Product Scraper**: Integrates with a dedicated actor for real-time Amazon product analysis, providing Keepa-like reports.
- **Email Verification**: GitHub-based email validation using verify-email library (kakshay21/verify_email) with format, domain, and SMTP verification, replacing Apify integration.
- **Email Scraping**: Scrapes emails with website crawling and regex extraction, supporting Selenium for JavaScript-heavy sites. Password-protected access with a web dashboard for management.
- **SendGrid Contact Segmentation**: Automatically segments contacts into "Arbitrage Report Purchasers" and "Arbitrage Prospects" with automatic movement after payment.
- **Amazon Seller Email System**: Replaces previous Facebook automation, focusing on harvesting and validating Amazon seller emails for targeted outreach with a 200 daily email limit. Includes an Amazon dashboard for analytics.
- **Outlook Mass Email System**: Implemented 25 Outlook accounts for high-volume email campaigns with automatic rotation, daily limits (320 per account = 8,000 total), and comprehensive tracking. Replaces old Apify email services with direct SMTP delivery.

### System Design Choices
- **Hybrid Architecture**: Leverages Python for core logic and Flask's web capabilities, combined with Node.js for efficient I/O operations like email delivery and certain database interactions.
- **File-based Storage with DB Option**: Starts with simple JSON files for ease of development and offers a clear path to PostgreSQL for scalability.
- **Modular Components**: Services like `ArbitrageService`, `PaymentService`, `ReportService`, and `EmailService` are designed as distinct units.
- **Environment Variable Configuration**: Relies heavily on environment variables for sensitive API keys and configurations, promoting security and flexibility.
- **Multi-language Runtime**: Configured on Replit to support both Python and Node.js environments.
- **Process Management**: Gunicorn is used for production Flask serving, ensuring robustness.

## External Dependencies

### Third-Party Services
- **Stripe**: Payment processing and checkout sessions.
- **SendGrid**: Transactional email delivery and marketing email system.
- **Teamwork**: Customer relationship management (CRM).
- **Keepa.com**: Data source for Amazon price history and product information (accessed via scraping).
- **PostgreSQL**: Optional database for production deployment.
- **Apify**: Utilized for email delivery (actor e643gqfZae2TfQEbA) and Amazon Product Scraper (actor 58mk5hRxqn9v0eGLc), and Amazon seller email harvesting (actor bWlhKVOzwlCotaUWO), plus email validation (actor fbEb1VTt4gwyOpIkT).

### Environment Variables
- `STRIPE_SECRET_KEY`
- `SENDGRID_API_KEY`
- `TEAMWORK_API_KEY`
- `TEAMWORK_DOMAIN`
- `APIFY_API_TOKEN`
- `EMAIL_SCRAPER_PASSWORD`
- `SMTP_USER`
- `SMTP_PASS`
- `DATABASE_URL` (optional)

### Python Packages
- Flask, Stripe, Matplotlib, ReportLab, Requests, BeautifulSoup4, SQLAlchemy, verify-email.

### Node.js Packages
- Express, @sendgrid/mail, PDFKit, Sequelize, pg, CORS.