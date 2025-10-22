const express = require('express');
const cors = require('cors');
const sgMail = require('@sendgrid/mail');
const PDFDocument = require('pdfkit');
const fs = require('fs');
const path = require('path');
const { 
  sequelize,
  initializeDatabase, 
  createUser,
  createReport, 
  updateReport, 
  getUserReports, 
  getReportStats 
} = require('./database');
const TeamworkService = require('./teamwork');

const app = express();
const PORT = process.env.PORT || 5000;

// Middleware
app.use(cors());
app.use(express.json());
app.use(express.static(path.join(__dirname, 'public')));

// SendGrid API Configuration
// To set up SendGrid:
// 1. Create account at https://sendgrid.com
// 2. Go to Settings > API Keys
// 3. Create new API key with Full Access or Mail Send permissions
// 4. Add the API key to Replit Secrets as SENDGRID_API_KEY
// 5. Verify sender email in SendGrid dashboard under Settings > Sender Authentication
const SENDGRID_API_KEY = process.env.SENDGRID_API_KEY;
if (SENDGRID_API_KEY) {
  sgMail.setApiKey(SENDGRID_API_KEY);
} else {
  console.warn('SENDGRID_API_KEY not found in environment variables');
}

// Verified sender email - replace with your verified SendGrid sender
const SENDER_EMAIL = process.env.SENDER_EMAIL || 'support@bargainharolds.ca';

// Create reports directory if it doesn't exist
const reportsDir = path.join(__dirname, 'reports');
if (!fs.existsSync(reportsDir)) {
  fs.mkdirSync(reportsDir);
}

// Initialize services
const teamworkService = new TeamworkService();

// Initialize database on startup with fallback
initializeDatabase().then(() => {
  console.log('Database initialized successfully');
}).catch(error => {
  console.error('Database initialization failed, continuing without database:', error.message);
  // Continue without database for demonstration purposes
});

// Initialize Teamwork service
teamworkService.initializeTeamMembers().then(() => {
  console.log('Teamwork service initialized');
}).catch(error => {
  console.error('Teamwork initialization failed:', error);
});

// Generate placeholder arbitrage report PDF
function generateArbitrageReport(customerEmail, reportId) {
  return new Promise((resolve, reject) => {
    const timestamp = new Date().toISOString().replace(/[:.]/g, '-');
    const filename = `arbitrage_report_${timestamp}.pdf`;
    const filepath = path.join(reportsDir, filename);
    
    // Create PDF document
    const doc = new PDFDocument();
    const stream = fs.createWriteStream(filepath);
    doc.pipe(stream);
    
    // PDF Content
    doc.fontSize(20).text('Retail Arbitrage Analysis Report', 50, 50);
    doc.moveDown();
    
    doc.fontSize(14).text(`Customer: ${customerEmail}`, 50, 120);
    doc.text(`Report Generated: ${new Date().toLocaleDateString()}`, 50, 140);
    doc.moveDown();
    
    doc.text('Executive Summary:', 50, 180);
    doc.fontSize(12).text('This comprehensive arbitrage analysis has identified profitable opportunities across major retail platforms including Amazon, Walmart, Target, and BestBuy.', 50, 200, { width: 500 });
    doc.moveDown();
    
    doc.fontSize(14).text('Key Findings:', 50, 240);
    doc.fontSize(12);
    doc.text('• 15 high-ROI products identified with 25%+ profit margins', 70, 260);
    doc.text('• Electronics category shows strongest arbitrage potential', 70, 280);
    doc.text('• Average shipping times: 1-2 business days', 70, 300);
    doc.text('• Recommended inventory investment: $2,500-$5,000', 70, 320);
    doc.moveDown();
    
    doc.fontSize(14).text('Top Opportunities:', 50, 360);
    doc.fontSize(12);
    doc.text('1. Wireless Headphones - Buy: $45, Sell: $68, ROI: 31%', 70, 380);
    doc.text('2. Bluetooth Speakers - Buy: $32, Sell: $48, ROI: 28%', 70, 400);
    doc.text('3. Phone Cases - Buy: $8, Sell: $15, ROI: 47%', 70, 420);
    doc.text('4. USB Cables - Buy: $5, Sell: $12, ROI: 58%', 70, 440);
    doc.text('5. Power Banks - Buy: $18, Sell: $28, ROI: 35%', 70, 460);
    doc.moveDown();
    
    doc.fontSize(10).text('This report contains proprietary market analysis. All data current as of report generation date.', 50, 600);
    doc.text('For questions or follow-up analysis, please contact our support team.', 50, 620);
    
    doc.end();
    
    stream.on('finish', () => {
      resolve(filepath);
    });
    
    stream.on('error', (error) => {
      reject(error);
    });
  });
}

// Send email with report attachment using SendGrid
async function sendReportEmail(customerEmail, reportPath) {
  try {
    // Read the PDF file
    const reportBuffer = fs.readFileSync(reportPath);
    const reportBase64 = reportBuffer.toString('base64');
    
    const msg = {
      to: customerEmail,
      from: {
        email: SENDER_EMAIL,
        name: 'Arbitrage Analytics'
      },
      subject: 'Your Retail Arbitrage Analysis Report',
      text: `Dear Valued Customer,

Thank you for your purchase! Your comprehensive retail arbitrage analysis report is now ready.

This report contains detailed market analysis and profitable opportunities across major retail platforms. Our team has identified high-ROI products with verified profit margins and shipping information.

Key highlights from your report:
- 15+ profitable product opportunities
- Detailed ROI calculations including fees
- Shipping time estimates
- Recommended investment amounts

Please find your complete analysis attached as a PDF document.

If you have any questions about your report or need assistance implementing these strategies, our support team is here to help.

Best regards,
The Arbitrage Analytics Team

---
This email was sent to ${customerEmail} regarding your arbitrage report purchase.
If you did not request this report, please contact our support team.`,
      html: `
        <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; padding: 20px;">
          <h2 style="color: #333; border-bottom: 2px solid #007bff; padding-bottom: 10px;">
            Your Arbitrage Analysis Report
          </h2>
          
          <p>Dear Valued Customer,</p>
          
          <p><strong>Thank you for your purchase!</strong> Your comprehensive retail arbitrage analysis report is now ready.</p>
          
          <div style="background-color: #f8f9fa; padding: 15px; border-radius: 5px; margin: 20px 0;">
            <h3 style="color: #007bff; margin-top: 0;">Report Highlights:</h3>
            <ul style="color: #555;">
              <li>15+ profitable product opportunities identified</li>
              <li>Detailed ROI calculations including all fees</li>
              <li>Shipping time estimates for each opportunity</li>
              <li>Recommended investment amounts</li>
            </ul>
          </div>
          
          <p>Our team has analyzed market data across Amazon, Walmart, Target, and BestBuy to identify the most profitable arbitrage opportunities for you.</p>
          
          <p><strong>Your complete analysis is attached as a PDF document.</strong></p>
          
          <div style="background-color: #e3f2fd; padding: 15px; border-radius: 5px; margin: 20px 0;">
            <p style="margin: 0;"><strong>Need Help?</strong> Our support team is available to assist with implementing these strategies and answer any questions about your report.</p>
          </div>
          
          <p>Best regards,<br>
          <strong>The Arbitrage Analytics Team</strong></p>
          
          <hr style="margin: 30px 0; border: none; border-top: 1px solid #ddd;">
          <p style="font-size: 12px; color: #666;">
            This email was sent to ${customerEmail} regarding your arbitrage report purchase.<br>
            If you did not request this report, please contact our support team.
          </p>
        </div>
      `,
      attachments: [
        {
          content: reportBase64,
          filename: 'arbitrage_report.pdf',
          type: 'application/pdf',
          disposition: 'attachment'
        }
      ]
    };
    
    await sgMail.send(msg);
    console.log(`Report sent successfully to ${customerEmail}`);
    return { success: true };
    
  } catch (error) {
    console.error('SendGrid Error:', error);
    if (error.response) {
      console.error('SendGrid Response Body:', error.response.body);
    }
    return { success: false, error: error.message };
  }
}

// API endpoint to handle report purchase
app.post('/api/purchase', async (req, res) => {
  let report = null;
  
  try {
    const { email, name, category, productType, roiThreshold, rankingLimit } = req.body;
    
    // Validate email
    if (!email || !email.includes('@')) {
      return res.status(400).json({ 
        success: false, 
        message: 'Valid email address is required' 
      });
    }
    
    console.log(`Processing purchase for: ${email}`);
    
    // Check if SendGrid is configured
    if (!SENDGRID_API_KEY) {
      return res.status(500).json({
        success: false,
        message: 'Email service not configured. Please contact administrator.'
      });
    }
    
    // Create report record in database
    const userData = {
      email,
      name: name || 'Customer',
      category: category || 'Electronics',
      productType: productType || 'general products',
      roiThreshold: roiThreshold || 20,
      rankingLimit: rankingLimit || 10000
    };
    
    report = await createReport(userData);
    console.log(`Report created with ID: ${report.id}`);
    
    // Generate the arbitrage report
    console.log('Generating arbitrage report...');
    const reportPath = await generateArbitrageReport(email, report.id);
    
    // Update report with file path
    await updateReport(report.id, { 
      pdfPath: reportPath,
      opportunitiesFound: 15,
      status: 'completed'
    });
    
    // Send email with report
    console.log('Sending email with report...');
    const emailResult = await sendReportEmail(email, reportPath);
    
    if (emailResult.success) {
      // Process Teamwork integration for new customer
      const teamworkResult = await teamworkService.processNewCustomer(userData);
      
      if (teamworkResult.success) {
        console.log(`Customer ${email} added to Teamwork and assigned to ${teamworkResult.assignedMember?.firstName || 'team'}`);
        
        // Update report with Teamwork integration details
        await updateReport(report.id, { 
          emailSent: true,
          emailSentAt: new Date(),
          status: 'sent',
          teamworkContactId: teamworkResult.contact?.id,
          teamworkTaskId: teamworkResult.task?.id,
          assignedTeamMember: teamworkResult.assignedMember?.id
        });
      } else {
        console.warn(`Teamwork integration failed for ${email}:`, teamworkResult.reason || teamworkResult.error);
        
        // Update report without Teamwork details
        await updateReport(report.id, { 
          emailSent: true,
          emailSentAt: new Date(),
          status: 'sent'
        });
      }
      
      // Clean up the file after sending
      fs.unlinkSync(reportPath);
      
      res.json({
        success: true,
        message: 'Report generated and sent successfully! Check your email for the arbitrage analysis.',
        reportId: report.id,
        teamAssigned: teamworkResult.success ? teamworkResult.assignedMember?.firstName : null
      });
    } else {
      await updateReport(report.id, { 
        status: 'failed',
        errorMessage: 'Email delivery failed'
      });
      
      res.status(500).json({
        success: false,
        message: 'Report generated but failed to send email. Please contact support.'
      });
    }
    
  } catch (error) {
    console.error('Purchase endpoint error:', error);
    
    if (report) {
      await updateReport(report.id, { 
        status: 'failed',
        errorMessage: error.message
      });
    }
    
    res.status(500).json({
      success: false,
      message: 'An error occurred while processing your request. Please try again.'
    });
  }
});

// Test endpoint to bypass payment and send report directly
app.post('/api/test-email', async (req, res) => {
  try {
    console.log('Test email endpoint called');
    
    // Randomly selected test data for Michael Dingwall
    const testUserData = {
      email: 'boookssales@gmail.com',
      name: 'Michael Dingwall',
      category: 'Electronics',
      productType: 'Headphones',
      roiThreshold: 25,
      rankingLimit: 50000,
      timestamp: new Date().toISOString()
    };
    
    console.log('Test user data:', testUserData);
    
    // Create user in database
    const user = await createUser(testUserData.email, testUserData.name);
    console.log('User created:', user.id);
    
    // Create report record
    const report = await createReport({
      userId: user.id,
      email: testUserData.email,
      name: testUserData.name,
      category: testUserData.category,
      productType: testUserData.productType,
      roiThreshold: testUserData.roiThreshold,
      rankingLimit: testUserData.rankingLimit,
      status: 'processing'
    });
    
    console.log('Report created:', report.id);
    
    // Generate the report
    const reportPath = await generateArbitrageReport(testUserData.email, report.id);
    console.log('Report generated at:', reportPath);
    
    // Send email
    const emailResult = await sendReportEmail(testUserData.email, reportPath);
    console.log('Email result:', emailResult);
    
    // Add to Teamwork CRM
    const teamworkService = new TeamworkService();
    const teamworkResult = await teamworkService.processNewCustomer({
      email: testUserData.email,
      name: testUserData.name,
      category: testUserData.category,
      productType: testUserData.productType,
      roiThreshold: testUserData.roiThreshold
    });
    
    console.log('Teamwork result:', teamworkResult);
    
    if (emailResult.success) {
      await updateReport(report.id, { 
        status: 'completed',
        opportunitiesFound: 12,
        sentAt: new Date()
      });
      
      // Clean up the file
      fs.unlinkSync(reportPath);
      
      res.json({
        success: true,
        message: 'Test report sent successfully to boookssales@gmail.com!',
        reportId: report.id,
        teamAssigned: teamworkResult.success ? teamworkResult.assignedMember?.firstName : null,
        testData: testUserData
      });
    } else {
      await updateReport(report.id, { 
        status: 'failed',
        errorMessage: 'Email delivery failed'
      });
      
      res.status(500).json({
        success: false,
        message: 'Failed to send test email'
      });
    }
    
  } catch (error) {
    console.error('Test email endpoint error:', error);
    res.status(500).json({
      success: false,
      message: 'Test email failed: ' + error.message
    });
  }
});

// Get user's report history
app.get('/api/reports/:email', async (req, res) => {
  try {
    const { email } = req.params;
    const reports = await getUserReports(email);
    
    res.json({
      success: true,
      reports: reports.map(report => ({
        id: report.id,
        status: report.status,
        category: report.category,
        productType: report.productType,
        opportunitiesFound: report.opportunitiesFound,
        emailSent: report.emailSent,
        createdAt: report.createdAt
      }))
    });
  } catch (error) {
    console.error('Error fetching reports:', error);
    res.status(500).json({
      success: false,
      message: 'Error fetching reports'
    });
  }
});

// Get dashboard statistics
app.get('/api/stats', async (req, res) => {
  try {
    const stats = await getReportStats();
    res.json({
      success: true,
      stats
    });
  } catch (error) {
    console.error('Error fetching stats:', error);
    res.status(500).json({
      success: false,
      message: 'Error fetching statistics'
    });
  }
});

// Get team assignment statistics
app.get('/api/team/stats', async (req, res) => {
  try {
    const teamStats = await teamworkService.getTeamStats();
    res.json({
      success: true,
      stats: teamStats
    });
  } catch (error) {
    console.error('Error getting team stats:', error);
    res.status(500).json({ 
      success: false, 
      error: 'Failed to get team statistics' 
    });
  }
});

// Test Teamwork connection
app.get('/api/team/test', async (req, res) => {
  try {
    const testResult = await teamworkService.testConnection();
    res.json(testResult);
  } catch (error) {
    console.error('Error testing Teamwork connection:', error);
    res.status(500).json({ 
      success: false, 
      error: 'Failed to test connection' 
    });
  }
});

// Manual customer assignment endpoint (for admin use)
app.post('/api/team/assign', async (req, res) => {
  try {
    const { name, email, category, productType, roiThreshold, rankingLimit } = req.body;
    
    if (!email || !name) {
      return res.status(400).json({ 
        success: false, 
        error: 'Name and email are required' 
      });
    }
    
    const customerData = {
      name,
      email,
      category: category || 'General',
      productType: productType || 'Various',
      roiThreshold: roiThreshold || 20,
      rankingLimit: rankingLimit || 10000
    };
    
    const result = await teamworkService.processNewCustomer(customerData);
    res.json(result);
    
  } catch (error) {
    console.error('Error assigning customer:', error);
    res.status(500).json({ 
      success: false, 
      error: 'Failed to assign customer' 
    });
  }
});

// Health check endpoint
app.get('/api/health', async (req, res) => {
  try {
    // Test database connection
    await sequelize.authenticate();
    const dbStatus = 'connected';
    
    res.json({ 
      status: 'OK', 
      database: dbStatus,
      sendgridConfigured: !!SENDGRID_API_KEY,
      teamworkConfigured: !!(process.env.TEAMWORK_API_KEY && process.env.TEAMWORK_DOMAIN),
      timestamp: new Date().toISOString()
    });
  } catch (error) {
    res.json({ 
      status: 'OK', 
      database: 'disconnected',
      sendgridConfigured: !!SENDGRID_API_KEY,
      teamworkConfigured: !!(process.env.TEAMWORK_API_KEY && process.env.TEAMWORK_DOMAIN),
      timestamp: new Date().toISOString(),
      error: error.message
    });
  }
});

// Serve admin interface
app.get('/admin', (req, res) => {
  res.sendFile(path.join(__dirname, 'public/admin.html'));
});

// Serve Teamwork demo
app.get('/teamwork-demo', (req, res) => {
  res.sendFile(path.join(__dirname, 'public/teamwork-demo.html'));
});

// Serve HTML app for root route
app.get('/', (req, res) => {
  res.sendFile(path.join(__dirname, 'public/index.html'));
});

app.listen(PORT, '0.0.0.0', () => {
  console.log(`Server running on port ${PORT}`);
  console.log(`SendGrid configured: ${!!SENDGRID_API_KEY}`);
  if (!SENDGRID_API_KEY) {
    console.log('⚠️  Add SENDGRID_API_KEY to Replit Secrets to enable email functionality');
  }
  
  console.log(`Teamwork configured: ${!!(process.env.TEAMWORK_API_KEY && process.env.TEAMWORK_DOMAIN)}`);
  if (!process.env.TEAMWORK_API_KEY || !process.env.TEAMWORK_DOMAIN) {
    console.log('⚠️  Add TEAMWORK_API_KEY and TEAMWORK_DOMAIN to Replit Secrets to enable CRM functionality');
  }
});