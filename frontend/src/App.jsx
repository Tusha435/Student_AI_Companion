import { useState, useEffect } from 'react';
import {
  ThemeProvider,
  createTheme,
  CssBaseline,
  Container,
  Box,
  AppBar,
  Toolbar,
  Typography,
  Button,
  Dialog,
  DialogTitle,
  DialogContent,
  TextField,
  MenuItem,
  Grid,
  Paper,
  Tabs,
  Tab
} from '@mui/material';
import {
  Psychology as PsychologyIcon,
  Dashboard as DashboardIcon,
  Chat as ChatIcon,
  Analytics as AnalyticsIcon
} from '@mui/icons-material';

import ChatInterface from './components/ChatInterface';
import MoodDashboard from './components/MoodDashboard';
import DailyThought from './components/DailyThought';
import { registerStudent, getStudent } from './services/api';

// Professional theme with calming colors
const theme = createTheme({
  palette: {
    mode: 'light',
    primary: {
      main: '#6366f1', // Indigo
      light: '#818cf8',
      dark: '#4f46e5',
    },
    secondary: {
      main: '#10b981', // Emerald
      light: '#34d399',
      dark: '#059669',
    },
    background: {
      default: '#f9fafb',
      paper: '#ffffff',
    },
  },
  typography: {
    fontFamily: '"Inter", "Roboto", "Helvetica", "Arial", sans-serif',
    h4: {
      fontWeight: 600,
    },
    h6: {
      fontWeight: 500,
    },
  },
  shape: {
    borderRadius: 12,
  },
});

function App() {
  const [currentTab, setCurrentTab] = useState(0);
  const [studentId, setStudentId] = useState(null);
  const [studentProfile, setStudentProfile] = useState(null);
  const [showRegister, setShowRegister] = useState(false);

  // Registration form state
  const [formData, setFormData] = useState({
    name: '',
    age: 14,
    grade: 9,
    gender: 'prefer_not_to_say',
    parent_email: '',
    parent_phone: '',
  });

  useEffect(() => {
    // Check if student ID exists in localStorage
    const savedStudentId = localStorage.getItem('studentId');
    if (savedStudentId) {
      loadStudent(savedStudentId);
    } else {
      setShowRegister(true);
    }
  }, []);

  const loadStudent = async (id) => {
    try {
      const profile = await getStudent(id);
      setStudentProfile(profile);
      setStudentId(id);
      localStorage.setItem('studentId', id);
    } catch (error) {
      console.error('Failed to load student:', error);
      setShowRegister(true);
    }
  };

  const handleRegister = async () => {
    try {
      const profile = await registerStudent(formData);
      setStudentProfile(profile);
      setStudentId(profile.student_id);
      localStorage.setItem('studentId', profile.student_id);
      setShowRegister(false);
    } catch (error) {
      console.error('Registration failed:', error);
      alert('Registration failed. Please try again.');
    }
  };

  const handleInputChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value,
    });
  };

  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <Box sx={{ display: 'flex', flexDirection: 'column', minHeight: '100vh' }}>
        {/* App Bar */}
        <AppBar position="static" elevation={0} sx={{ background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)' }}>
          <Toolbar>
            <PsychologyIcon sx={{ mr: 2, fontSize: 32 }} />
            <Typography variant="h6" sx={{ flexGrow: 1, fontWeight: 600 }}>
              Student AI Companion
            </Typography>
            {studentProfile && (
              <Typography variant="body2" sx={{ opacity: 0.9 }}>
                Welcome, {studentProfile.name}!
              </Typography>
            )}
          </Toolbar>
        </AppBar>

        {/* Main Content */}
        <Container maxWidth="xl" sx={{ flex: 1, py: 4 }}>
          {studentId ? (
            <Grid container spacing={3}>
              {/* Daily Thought */}
              <Grid item xs={12}>
                <DailyThought />
              </Grid>

              {/* Tabs */}
              <Grid item xs={12}>
                <Paper sx={{ mb: 2 }}>
                  <Tabs
                    value={currentTab}
                    onChange={(e, newValue) => setCurrentTab(newValue)}
                    centered
                  >
                    <Tab icon={<ChatIcon />} label="Chat" />
                    <Tab icon={<DashboardIcon />} label="Dashboard" />
                    <Tab icon={<AnalyticsIcon />} label="Analytics" />
                  </Tabs>
                </Paper>
              </Grid>

              {/* Tab Content */}
              <Grid item xs={12}>
                {currentTab === 0 && (
                  <ChatInterface studentId={studentId} studentProfile={studentProfile} />
                )}
                {currentTab === 1 && (
                  <MoodDashboard studentId={studentId} />
                )}
                {currentTab === 2 && (
                  <Box>
                    <Typography variant="h5" gutterBottom>
                      Analytics Coming Soon
                    </Typography>
                    <Typography color="text.secondary">
                      Detailed analytics and mood reports will be available here.
                    </Typography>
                  </Box>
                )}
              </Grid>
            </Grid>
          ) : null}
        </Container>

        {/* Footer */}
        <Box sx={{ bgcolor: 'background.paper', py: 3, mt: 'auto', borderTop: '1px solid #e5e7eb' }}>
          <Container maxWidth="lg">
            <Typography variant="body2" color="text.secondary" align="center">
              Student AI Companion - Your Mental Health Companion
            </Typography>
            <Typography variant="caption" color="text.secondary" align="center" display="block" sx={{ mt: 1 }}>
              Crisis Helpline: Childline India - 1098 | Vandrevala Foundation - 1860-2662-345
            </Typography>
          </Container>
        </Box>

        {/* Registration Dialog */}
        <Dialog open={showRegister} maxWidth="sm" fullWidth>
          <DialogTitle>Welcome! Let's Get Started</DialogTitle>
          <DialogContent>
            <Box component="form" sx={{ display: 'flex', flexDirection: 'column', gap: 2, pt: 2 }}>
              <TextField
                label="Your Name"
                name="name"
                value={formData.name}
                onChange={handleInputChange}
                required
                fullWidth
              />
              <Grid container spacing={2}>
                <Grid item xs={6}>
                  <TextField
                    label="Age"
                    name="age"
                    type="number"
                    value={formData.age}
                    onChange={handleInputChange}
                    required
                    fullWidth
                    inputProps={{ min: 10, max: 19 }}
                  />
                </Grid>
                <Grid item xs={6}>
                  <TextField
                    label="Grade"
                    name="grade"
                    type="number"
                    value={formData.grade}
                    onChange={handleInputChange}
                    required
                    fullWidth
                    inputProps={{ min: 6, max: 12 }}
                  />
                </Grid>
              </Grid>
              <TextField
                label="Gender"
                name="gender"
                select
                value={formData.gender}
                onChange={handleInputChange}
                fullWidth
              >
                <MenuItem value="male">Male</MenuItem>
                <MenuItem value="female">Female</MenuItem>
                <MenuItem value="other">Other</MenuItem>
                <MenuItem value="prefer_not_to_say">Prefer not to say</MenuItem>
              </TextField>
              <TextField
                label="Parent/Guardian Email (Optional)"
                name="parent_email"
                type="email"
                value={formData.parent_email}
                onChange={handleInputChange}
                fullWidth
                helperText="For safety notifications only"
              />
              <TextField
                label="Parent/Guardian Phone (Optional)"
                name="parent_phone"
                value={formData.parent_phone}
                onChange={handleInputChange}
                fullWidth
                helperText="Include country code (e.g., +91 for India)"
              />
              <Button
                variant="contained"
                size="large"
                onClick={handleRegister}
                disabled={!formData.name || !formData.age || !formData.grade}
                sx={{ mt: 2 }}
              >
                Start Your Journey
              </Button>
            </Box>
          </DialogContent>
        </Dialog>
      </Box>
    </ThemeProvider>
  );
}

export default App;
