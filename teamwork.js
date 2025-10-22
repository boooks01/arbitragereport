const https = require('https');

class TeamworkService {
  constructor() {
    this.apiKey = process.env.TEAMWORK_API_KEY;
    this.domain = process.env.TEAMWORK_DOMAIN;
    
    // Handle different domain formats
    let cleanDomain = '';
    if (this.domain) {
      // Remove protocol and common suffixes
      let tempDomain = this.domain
        .replace('https://', '')
        .replace('http://', '')
        .replace('.teamwork.com', '');
      
      // If the domain is just "teamwork.com", it means user provided the wrong format
      // We need the subdomain, not the main domain
      if (tempDomain === 'teamwork' || tempDomain === 'teamwork.com') {
        console.warn('Invalid Teamwork domain format. Using default subdomain "paradiseview"');
        cleanDomain = 'paradiseview';
        this.baseUrl = `https://${cleanDomain}.teamwork.com`;
      } else {
        cleanDomain = tempDomain;
        this.baseUrl = `https://${cleanDomain}.teamwork.com`;
      }
    } else {
      this.baseUrl = null;
    }
    
    console.log(`Teamwork service initialized with domain: ${this.domain} -> ${this.baseUrl}`);
    
    // Round-robin assignment state
    this.lastAssignedIndex = 0;
    this.teamMembers = [];
    this.initialized = false;
  }

  // Make authenticated API request to Teamwork
  async makeRequest(endpoint, method = 'GET', data = null) {
    if (!this.baseUrl || !this.apiKey) {
      throw new Error('Teamwork not properly configured. Check TEAMWORK_API_KEY and TEAMWORK_DOMAIN environment variables.');
    }

    return new Promise((resolve, reject) => {
      const url = new URL(endpoint, this.baseUrl);
      
      const options = {
        method,
        headers: {
          'Authorization': `Basic ${Buffer.from(`${this.apiKey}:xxx`).toString('base64')}`,
          'Content-Type': 'application/json'
        }
      };

      const req = https.request(url, options, (res) => {
        let responseData = '';
        
        res.on('data', (chunk) => {
          responseData += chunk;
        });
        
        res.on('end', () => {
          try {
            const parsed = responseData ? JSON.parse(responseData) : {};
            
            if (res.statusCode >= 200 && res.statusCode < 300) {
              resolve(parsed);
            } else if (res.statusCode === 401) {
              reject(new Error('Teamwork authentication failed. Please check your API key.'));
            } else if (res.statusCode === 404) {
              reject(new Error('Teamwork domain not found. Please check your subdomain.'));
            } else {
              reject(new Error(`Teamwork API error: ${res.statusCode} - ${responseData}`));
            }
          } catch (error) {
            reject(new Error(`Failed to parse Teamwork response: ${error.message}`));
          }
        });
      });

      req.on('error', (error) => {
        if (error.code === 'ENOTFOUND') {
          reject(new Error('Teamwork domain not found. Please verify your subdomain is correct.'));
        } else {
          reject(new Error(`Teamwork request failed: ${error.message}`));
        }
      });

      if (data) {
        req.write(JSON.stringify(data));
      }

      req.end();
    });
  }

  // Initialize team members for round-robin assignment
  async initializeTeamMembers() {
    if (this.initialized) return;
    
    try {
      console.log('Initializing Teamwork team members...');
      const response = await this.makeRequest('/people.json');
      
      if (response.people && response.people.length > 0) {
        // Filter active team members (you can modify this filter as needed)
        this.teamMembers = response.people
          .filter(person => person['user-type'] === 'account' && person['deleted'] === false)
          .map(person => ({
            id: person.id,
            firstName: person['first-name'],
            lastName: person['last-name'],
            emailAddress: person['email-address'],
            username: person['user-name']
          }));
        
        console.log(`Found ${this.teamMembers.length} active team members`);
        this.initialized = true;
      } else {
        console.warn('No team members found in Teamwork');
        this.teamMembers = [];
      }
    } catch (error) {
      console.error('Failed to initialize team members:', error.message);
      this.teamMembers = [];
    }
  }

  // Get next team member for round-robin assignment
  getNextTeamMember() {
    if (this.teamMembers.length === 0) {
      return null;
    }
    
    const member = this.teamMembers[this.lastAssignedIndex];
    this.lastAssignedIndex = (this.lastAssignedIndex + 1) % this.teamMembers.length;
    
    return member;
  }

  // Create or update contact in Teamwork
  async createContact(customerData) {
    try {
      // Check if contact already exists
      const existingContact = await this.findContactByEmail(customerData.email);
      
      if (existingContact) {
        console.log(`Contact already exists: ${customerData.email}`);
        return existingContact;
      }

      // Create new contact
      const contactData = {
        person: {
          'first-name': this.extractFirstName(customerData.name),
          'last-name': this.extractLastName(customerData.name),
          'email-address': customerData.email,
          'user-type': 'contact',
          notes: `Customer interested in ${customerData.category} - ${customerData.productType} arbitrage analysis. ROI threshold: ${customerData.roiThreshold}%, Ranking limit: ${customerData.rankingLimit.toLocaleString()}`
        }
      };

      console.log('Creating new contact in Teamwork...');
      const response = await this.makeRequest('/people.json', 'POST', contactData);
      
      if (response.id || response.personId) {
        const contactId = response.id || response.personId;
        console.log(`Contact created successfully with ID: ${contactId}`);
        
        return {
          id: contactId,
          firstName: contactData.person['first-name'],
          lastName: contactData.person['last-name'],
          email: contactData.person['email-address']
        };
      } else {
        throw new Error('Unexpected response format from Teamwork');
      }
    } catch (error) {
      console.error('Error creating contact:', error.message);
      throw error;
    }
  }

  // Find contact by email address
  async findContactByEmail(email) {
    try {
      const response = await this.makeRequest(`/people.json?searchTerm=${encodeURIComponent(email)}`);
      
      if (response.people && response.people.length > 0) {
        const contact = response.people.find(person => 
          person['email-address'].toLowerCase() === email.toLowerCase()
        );
        
        if (contact) {
          return {
            id: contact.id,
            firstName: contact['first-name'],
            lastName: contact['last-name'],
            email: contact['email-address']
          };
        }
      }
      
      return null;
    } catch (error) {
      console.error('Error searching for contact:', error.message);
      return null;
    }
  }

  // Create task and assign to team member
  async createCustomerTask(contact, customerData, assignedMember = null) {
    try {
      // Get default project ID (you may want to make this configurable)
      const projects = await this.makeRequest('/projects.json');
      let projectId = null;
      
      if (projects.projects && projects.projects.length > 0) {
        // Use first active project or create a default one
        const activeProject = projects.projects.find(p => p.status === 'active');
        projectId = activeProject ? activeProject.id : projects.projects[0].id;
      }

      if (!projectId) {
        console.warn('No projects found, creating task without project assignment');
      }

      const taskData = {
        'todo-item': {
          content: `Follow up with ${contact.firstName} ${contact.lastName} - Arbitrage Report Customer`,
          description: `Customer Details:
- Name: ${contact.firstName} ${contact.lastName}
- Email: ${contact.email}
- Category Interest: ${customerData.category}
- Product Type: ${customerData.productType}
- ROI Threshold: ${customerData.roiThreshold}%
- Ranking Limit: ${customerData.rankingLimit.toLocaleString()}

Action Required:
- Contact customer to discuss report results
- Identify upselling opportunities
- Provide additional support if needed
- Update customer status in CRM

Report Details:
- Generated on: ${new Date().toLocaleDateString()}
- Status: Completed and sent via email`,
          'responsible-party-id': assignedMember ? assignedMember.id : null,
          'notify': true,
          'due-date': this.getTaskDueDate(3), // 3 days from now
          priority: 'medium'
        }
      };

      const endpoint = projectId ? `/projects/${projectId}/todo_items.json` : '/todo_items.json';
      console.log(`Creating task for ${contact.email}${assignedMember ? ` assigned to ${assignedMember.firstName}` : ''}...`);
      
      const response = await this.makeRequest(endpoint, 'POST', taskData);
      
      if (response.id || response['todo-item-id']) {
        const taskId = response.id || response['todo-item-id'];
        console.log(`Task created successfully with ID: ${taskId}`);
        
        return {
          id: taskId,
          assignedTo: assignedMember,
          dueDate: taskData['todo-item']['due-date']
        };
      } else {
        throw new Error('Unexpected response format from Teamwork task creation');
      }
    } catch (error) {
      console.error('Error creating task:', error.message);
      throw error;
    }
  }

  // Process new customer (main integration point)
  async processNewCustomer(customerData) {
    try {
      if (!this.apiKey || !this.domain) {
        console.warn('Teamwork credentials not configured');
        return { success: false, reason: 'Teamwork not configured' };
      }

      // Initialize team members if not done yet
      await this.initializeTeamMembers();

      // Create or get contact
      const contact = await this.createContact(customerData);
      
      // Get next team member for assignment
      const assignedMember = this.getNextTeamMember();
      
      // Create follow-up task
      const task = await this.createCustomerTask(contact, customerData, assignedMember);
      
      console.log(`Teamwork integration completed for ${customerData.email}`);
      
      return {
        success: true,
        contact,
        task,
        assignedMember,
        teamMemberCount: this.teamMembers.length
      };
    } catch (error) {
      console.error('Teamwork integration failed:', error.message);
      return {
        success: false,
        error: error.message
      };
    }
  }

  // Get team assignment statistics
  async getTeamStats() {
    try {
      await this.initializeTeamMembers();
      
      return {
        totalMembers: this.teamMembers.length,
        nextAssigneeIndex: this.lastAssignedIndex,
        nextAssignee: this.teamMembers.length > 0 ? this.teamMembers[this.lastAssignedIndex] : null,
        members: this.teamMembers.map(member => ({
          id: member.id,
          name: `${member.firstName} ${member.lastName}`,
          email: member.emailAddress
        }))
      };
    } catch (error) {
      console.error('Error getting team stats:', error.message);
      return {
        totalMembers: 0,
        error: error.message
      };
    }
  }

  // Helper methods
  extractFirstName(fullName) {
    if (!fullName) return 'Customer';
    const parts = fullName.trim().split(' ');
    return parts[0] || 'Customer';
  }

  extractLastName(fullName) {
    if (!fullName) return '';
    const parts = fullName.trim().split(' ');
    return parts.length > 1 ? parts.slice(1).join(' ') : '';
  }

  getTaskDueDate(daysFromNow) {
    const date = new Date();
    date.setDate(date.getDate() + daysFromNow);
    return date.toISOString().split('T')[0]; // YYYY-MM-DD format
  }

  // Test Teamwork connection
  async testConnection() {
    try {
      const response = await this.makeRequest('/account.json');
      return {
        success: true,
        account: response.account ? {
          name: response.account.name,
          url: response.account.URL
        } : 'Connected successfully'
      };
    } catch (error) {
      return {
        success: false,
        error: error.message
      };
    }
  }
}

module.exports = TeamworkService;