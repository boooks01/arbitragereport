const { Sequelize, DataTypes } = require('sequelize');

// Database connection
const sequelize = new Sequelize(process.env.DATABASE_URL, {
  dialect: 'postgres',
  logging: false, // Set to console.log to see SQL queries
  dialectOptions: {
    ssl: process.env.NODE_ENV === 'production' ? {
      require: true,
      rejectUnauthorized: false
    } : false
  }
});

// User model
const User = sequelize.define('User', {
  id: {
    type: DataTypes.UUID,
    defaultValue: DataTypes.UUIDV4,
    primaryKey: true
  },
  email: {
    type: DataTypes.STRING,
    allowNull: false,
    unique: true,
    validate: {
      isEmail: true
    }
  },
  name: {
    type: DataTypes.STRING,
    allowNull: true
  },
  totalReports: {
    type: DataTypes.INTEGER,
    defaultValue: 0
  },
  lastReportDate: {
    type: DataTypes.DATE,
    allowNull: true
  }
}, {
  timestamps: true,
  tableName: 'users'
});

// Report model
const Report = sequelize.define('Report', {
  id: {
    type: DataTypes.UUID,
    defaultValue: DataTypes.UUIDV4,
    primaryKey: true
  },
  userId: {
    type: DataTypes.UUID,
    allowNull: false,
    references: {
      model: User,
      key: 'id'
    }
  },
  email: {
    type: DataTypes.STRING,
    allowNull: false,
    validate: {
      isEmail: true
    }
  },
  status: {
    type: DataTypes.ENUM('generating', 'completed', 'failed', 'sent'),
    defaultValue: 'generating'
  },
  category: {
    type: DataTypes.STRING,
    allowNull: true
  },
  productType: {
    type: DataTypes.STRING,
    allowNull: true
  },
  roiThreshold: {
    type: DataTypes.FLOAT,
    allowNull: true
  },
  rankingLimit: {
    type: DataTypes.INTEGER,
    allowNull: true
  },
  opportunitiesFound: {
    type: DataTypes.INTEGER,
    defaultValue: 0
  },
  pdfPath: {
    type: DataTypes.STRING,
    allowNull: true
  },
  emailSent: {
    type: DataTypes.BOOLEAN,
    defaultValue: false
  },
  emailSentAt: {
    type: DataTypes.DATE,
    allowNull: true
  },
  errorMessage: {
    type: DataTypes.TEXT,
    allowNull: true
  },
  // Teamwork CRM integration fields
  teamworkContactId: {
    type: DataTypes.STRING,
    allowNull: true,
    comment: 'Teamwork contact ID for CRM integration'
  },
  teamworkTaskId: {
    type: DataTypes.STRING,
    allowNull: true,
    comment: 'Teamwork task ID for follow-up'
  },
  assignedTeamMember: {
    type: DataTypes.STRING,
    allowNull: true,
    comment: 'Teamwork team member ID assigned to this customer'
  },
  teamworkSyncStatus: {
    type: DataTypes.STRING,
    defaultValue: 'pending',
    comment: 'Status of Teamwork integration (pending, synced, failed)'
  },
  teamworkSyncAt: {
    type: DataTypes.DATE,
    allowNull: true,
    comment: 'Timestamp when customer was synced to Teamwork'
  }
}, {
  timestamps: true,
  tableName: 'reports'
});

// Define associations
User.hasMany(Report, {
  foreignKey: 'userId',
  as: 'reports'
});

Report.belongsTo(User, {
  foreignKey: 'userId',
  as: 'user'
});

// Database initialization
async function initializeDatabase() {
  try {
    // Test connection
    await sequelize.authenticate();
    console.log('Database connection established successfully');
    
    // Sync models (create tables if they don't exist)
    await sequelize.sync({ alter: true });
    console.log('Database tables synchronized');
    
    return true;
  } catch (error) {
    console.error('Unable to connect to database:', error);
    return false;
  }
}

// Helper functions
async function createUser(email, name = null) {
  try {
    const [user, created] = await User.findOrCreate({
      where: { email },
      defaults: { email, name }
    });
    
    if (!created && name && !user.name) {
      user.name = name;
      await user.save();
    }
    
    return user;
  } catch (error) {
    console.error('Error creating user:', error);
    throw error;
  }
}

async function createReport(userData) {
  try {
    const user = await createUser(userData.email, userData.name);
    
    const report = await Report.create({
      userId: user.id,
      email: userData.email,
      category: userData.category,
      productType: userData.productType,
      roiThreshold: userData.roiThreshold,
      rankingLimit: userData.rankingLimit,
      status: 'generating'
    });
    
    return report;
  } catch (error) {
    console.error('Error creating report:', error);
    throw error;
  }
}

async function updateReport(reportId, updates) {
  try {
    const report = await Report.findByPk(reportId);
    if (!report) {
      throw new Error('Report not found');
    }
    
    await report.update(updates);
    
    // Update user statistics if report is completed
    if (updates.status === 'completed' || updates.status === 'sent') {
      const user = await User.findByPk(report.userId);
      if (user) {
        await user.increment('totalReports');
        await user.update({ lastReportDate: new Date() });
      }
    }
    
    return report;
  } catch (error) {
    console.error('Error updating report:', error);
    throw error;
  }
}

async function getUserReports(email) {
  try {
    const user = await User.findOne({
      where: { email },
      include: [{
        model: Report,
        as: 'reports',
        order: [['createdAt', 'DESC']]
      }]
    });
    
    return user ? user.reports : [];
  } catch (error) {
    console.error('Error fetching user reports:', error);
    return [];
  }
}

async function getReportStats() {
  try {
    const totalReports = await Report.count();
    const totalUsers = await User.count();
    const reportsToday = await Report.count({
      where: {
        createdAt: {
          [Sequelize.Op.gte]: new Date(new Date().setHours(0, 0, 0, 0))
        }
      }
    });
    
    const statusBreakdown = await Report.findAll({
      attributes: [
        'status',
        [Sequelize.fn('COUNT', Sequelize.col('status')), 'count']
      ],
      group: ['status']
    });
    
    return {
      totalReports,
      totalUsers,
      reportsToday,
      statusBreakdown: statusBreakdown.reduce((acc, item) => {
        acc[item.status] = parseInt(item.dataValues.count);
        return acc;
      }, {})
    };
  } catch (error) {
    console.error('Error fetching report stats:', error);
    return null;
  }
}

module.exports = {
  sequelize,
  User,
  Report,
  initializeDatabase,
  createUser,
  createReport,
  updateReport,
  getUserReports,
  getReportStats
};