import { useState, useEffect } from 'react';
import {
  Box,
  Grid,
  Paper,
  Typography,
  Card,
  CardContent,
  Chip,
  Alert,
  CircularProgress,
  LinearProgress
} from '@mui/material';
import {
  Mood as MoodIcon,
  TrendingUp,
  TrendingDown,
  TrendingFlat,
  Warning as WarningIcon
} from '@mui/icons-material';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts';
import { getMoodHistory, getMoodReport } from '../services/api';
import { format } from 'date-fns';

function MoodDashboard({ studentId }) {
  const [moodHistory, setMoodHistory] = useState(null);
  const [moodReport, setMoodReport] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadDashboardData();
  }, [studentId]);

  const loadDashboardData = async () => {
    setLoading(true);
    try {
      const [history, report] = await Promise.all([
        getMoodHistory(studentId, 7),
        getMoodReport(studentId, 7)
      ]);
      setMoodHistory(history);
      setMoodReport(report);
    } catch (error) {
      console.error('Failed to load dashboard data:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', py: 8 }}>
        <CircularProgress />
      </Box>
    );
  }

  if (!moodReport) {
    return (
      <Alert severity="info">
        No mood data available yet. Start chatting to see your mood trends!
      </Alert>
    );
  }

  const getMoodColor = (mood) => {
    const colors = {
      happy: '#10b981',
      excited: '#f59e0b',
      calm: '#3b82f6',
      sad: '#6b7280',
      anxious: '#ef4444',
      stressed: '#dc2626',
      confused: '#8b5cf6',
      angry: '#dc2626',
      motivated: '#10b981',
      demotivated: '#9ca3af'
    };
    return colors[mood] || '#6b7280';
  };

  const getTrendIcon = (trend) => {
    if (trend === 'improving') return <TrendingUp color="success" />;
    if (trend === 'declining') return <TrendingDown color="error" />;
    return <TrendingFlat color="info" />;
  };

  const sentimentData = moodHistory?.moods?.map(mood => ({
    time: format(new Date(mood.timestamp), 'MMM dd'),
    sentiment: mood.sentiment_score,
    mood: mood.mood
  })) || [];

  const pieData = Object.entries(moodReport.mood_distribution).map(([mood, count]) => ({
    name: mood,
    value: count
  }));

  const COLORS = ['#10b981', '#3b82f6', '#f59e0b', '#ef4444', '#8b5cf6', '#6b7280'];

  return (
    <Box>
      {/* Alert for concerning patterns */}
      {moodReport.requires_attention && (
        <Alert severity="warning" icon={<WarningIcon />} sx={{ mb: 3 }}>
          <Typography variant="subtitle2" gutterBottom>
            We've noticed some patterns that might need attention
          </Typography>
          <Typography variant="body2">
            {moodReport.concerning_patterns.join(', ')}
          </Typography>
        </Alert>
      )}

      <Grid container spacing={3}>
        {/* Summary Cards */}
        <Grid item xs={12} md={3}>
          <Card>
            <CardContent>
              <Typography color="text.secondary" gutterBottom>
                Dominant Mood
              </Typography>
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                <MoodIcon sx={{ color: getMoodColor(moodReport.dominant_mood), fontSize: 32 }} />
                <Typography variant="h5">
                  {moodReport.dominant_mood}
                </Typography>
              </Box>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={3}>
          <Card>
            <CardContent>
              <Typography color="text.secondary" gutterBottom>
                Average Sentiment
              </Typography>
              <Typography variant="h5" sx={{ mb: 1 }}>
                {(moodReport.average_sentiment * 100).toFixed(0)}%
              </Typography>
              <LinearProgress
                variant="determinate"
                value={((moodReport.average_sentiment + 1) / 2) * 100}
                sx={{
                  height: 8,
                  borderRadius: 4,
                  bgcolor: '#e5e7eb',
                  '& .MuiLinearProgress-bar': {
                    bgcolor: moodReport.average_sentiment > 0 ? '#10b981' : '#ef4444'
                  }
                }}
              />
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={3}>
          <Card>
            <CardContent>
              <Typography color="text.secondary" gutterBottom>
                Sentiment Trend
              </Typography>
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                {getTrendIcon(moodReport.sentiment_trend)}
                <Typography variant="h6">
                  {moodReport.sentiment_trend}
                </Typography>
              </Box>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={3}>
          <Card>
            <CardContent>
              <Typography color="text.secondary" gutterBottom>
                Total Entries
              </Typography>
              <Typography variant="h5">
                {moodReport.total_entries}
              </Typography>
              <Typography variant="caption" color="text.secondary">
                Last 7 days
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        {/* Sentiment Timeline */}
        <Grid item xs={12} md={8}>
          <Paper sx={{ p: 3 }}>
            <Typography variant="h6" gutterBottom>
              Sentiment Over Time
            </Typography>
            <ResponsiveContainer width="100%" height={300}>
              <LineChart data={sentimentData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="time" />
                <YAxis domain={[-1, 1]} />
                <Tooltip />
                <Line
                  type="monotone"
                  dataKey="sentiment"
                  stroke="#6366f1"
                  strokeWidth={2}
                  dot={{ fill: '#6366f1', r: 4 }}
                />
              </LineChart>
            </ResponsiveContainer>
          </Paper>
        </Grid>

        {/* Mood Distribution */}
        <Grid item xs={12} md={4}>
          <Paper sx={{ p: 3 }}>
            <Typography variant="h6" gutterBottom>
              Mood Distribution
            </Typography>
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie
                  data={pieData}
                  cx="50%"
                  cy="50%"
                  labelLine={false}
                  label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                  outerRadius={80}
                  fill="#8884d8"
                  dataKey="value"
                >
                  {pieData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </Paper>
        </Grid>

        {/* Recommendations */}
        <Grid item xs={12}>
          <Paper sx={{ p: 3 }}>
            <Typography variant="h6" gutterBottom>
              Recommendations
            </Typography>
            <Grid container spacing={2}>
              {moodReport.recommendations.map((recommendation, index) => (
                <Grid item xs={12} md={6} key={index}>
                  <Chip
                    label={recommendation}
                    variant="outlined"
                    color="primary"
                    sx={{ width: '100%', justifyContent: 'flex-start', py: 2, px: 2 }}
                  />
                </Grid>
              ))}
            </Grid>
          </Paper>
        </Grid>

        {/* Insights */}
        {moodReport.insights && moodReport.insights.length > 0 && (
          <Grid item xs={12}>
            <Paper sx={{ p: 3 }}>
              <Typography variant="h6" gutterBottom>
                Insights
              </Typography>
              {moodReport.insights.map((insight, index) => (
                <Alert key={index} severity="info" sx={{ mb: 1 }}>
                  {insight}
                </Alert>
              ))}
            </Paper>
          </Grid>
        )}
      </Grid>
    </Box>
  );
}

export default MoodDashboard;
