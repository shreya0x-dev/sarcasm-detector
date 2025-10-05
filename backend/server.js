const express = require('express');
const cors = require('cors');
const axios = require('axios');

const app = express();
const PORT = process.env.PORT || 3001;
const PYTHON_SERVICE_URL = process.env.PYTHON_SERVICE_URL || 'http://localhost:5000';

// Middleware
app.use(cors());
app.use(express.json());

// Request logging middleware
app.use((req, res, next) => {
  console.log(`${new Date().toISOString()} - ${req.method} ${req.path}`);
  next();
});

// Health check endpoint
app.get('/health', (req, res) => {
  res.json({ 
    status: 'ok', 
    message: 'Node.js backend is running',
    timestamp: new Date().toISOString()
  });
});

// Sarcasm detection endpoint
app.post('/api/detect-sarcasm', async (req, res) => {
  try {
    const { text } = req.body;

    // Validation
    if (!text || text.trim().length === 0) {
      return res.status(400).json({ 
        error: 'Text is required',
        isSarcastic: false,
        confidence: 0,
        explanation: 'No text provided'
      });
    }

    if (text.length > 5000) {
      return res.status(400).json({ 
        error: 'Text is too long (max 5000 characters)',
        isSarcastic: false,
        confidence: 0,
        explanation: 'Text exceeds maximum length'
      });
    }

    console.log(`Processing text: "${text.substring(0, 50)}..."`);

    // Forward request to Python ML service
    const response = await axios.post(
      `${PYTHON_SERVICE_URL}/predict`, 
      { text: text },
      { timeout: 10000 } // 10 second timeout
    );

    console.log(`Prediction: ${response.data.is_sarcastic ? 'SARCASTIC' : 'NOT SARCASTIC'} (${(response.data.confidence * 100).toFixed(1)}%)`);

    // Return formatted response
    res.json({
      isSarcastic: response.data.is_sarcastic,
      confidence: response.data.confidence,
      explanation: response.data.explanation
    });

  } catch (error) {
    console.error('Error:', error.message);
    
    // Handle different error types
    if (error.code === 'ECONNREFUSED') {
      return res.status(503).json({ 
        error: 'ML service unavailable',
        message: 'Please ensure Python ML service is running on port 5000',
        isSarcastic: false,
        confidence: 0,
        explanation: 'Service unavailable'
      });
    }

    if (error.code === 'ECONNABORTED') {
      return res.status(504).json({ 
        error: 'Request timeout',
        message: 'ML service took too long to respond',
        isSarcastic: false,
        confidence: 0,
        explanation: 'Request timed out'
      });
    }

    res.status(500).json({ 
      error: 'Failed to process request',
      message: error.message,
      isSarcastic: false,
      confidence: 0,
      explanation: 'An error occurred'
    });
  }
});

// 404 handler
app.use((req, res) => {
  res.status(404).json({ error: 'Endpoint not found' });
});

// Start server
app.listen(PORT, () => {
  console.log('='.repeat(50));
  console.log(' Sarcasm Detector Backend Server');
  console.log('='.repeat(50));
  console.log(` Server running on: http://localhost:${PORT}`);
  console.log(` Python ML service: ${PYTHON_SERVICE_URL}`);
  console.log(` Started at: ${new Date().toISOString()}`);
  console.log('='.repeat(50));
});