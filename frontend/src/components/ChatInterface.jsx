import { useState, useEffect, useRef } from 'react';
import {
  Box,
  Paper,
  TextField,
  IconButton,
  Typography,
  Avatar,
  Chip,
  Alert,
  AlertTitle,
  List,
  ListItem,
  CircularProgress,
  Card,
  CardContent
} from '@mui/material';
import {
  Send as SendIcon,
  Psychology as BotIcon,
  Person as PersonIcon,
  Phone as PhoneIcon
} from '@mui/icons-material';
import { sendMessage, getChatHistory } from '../services/api';

function ChatInterface({ studentId, studentProfile }) {
  const [messages, setMessages] = useState([]);
  const [inputMessage, setInputMessage] = useState('');
  const [loading, setLoading] = useState(false);
  const [crisisAlert, setCrisisAlert] = useState(null);
  const messagesEndRef = useRef(null);

  useEffect(() => {
    loadChatHistory();
  }, [studentId]);

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const loadChatHistory = async () => {
    try {
      const history = await getChatHistory(studentId, 10);
      setMessages(history.messages || []);
    } catch (error) {
      console.error('Failed to load chat history:', error);
    }
  };

  const handleSendMessage = async () => {
    if (!inputMessage.trim() || loading) return;

    const userMessage = {
      role: 'user',
      content: inputMessage,
      timestamp: new Date().toISOString()
    };

    setMessages(prev => [...prev, userMessage]);
    setInputMessage('');
    setLoading(true);

    try {
      const response = await sendMessage(studentId, inputMessage);

      const aiMessage = {
        role: 'assistant',
        content: response.response,
        sentiment_score: response.sentiment_score,
        mood_detected: response.mood_detected,
        timestamp: new Date().toISOString()
      };

      setMessages(prev => [...prev, aiMessage]);

      // Handle crisis
      if (response.crisis_detected) {
        setCrisisAlert({
          helplines: response.helplines,
          severity: 'high'
        });
      }

      // Show thought of day if included
      if (response.thought_of_day) {
        setTimeout(() => {
          const thoughtMessage = {
            role: 'system',
            content: `💭 Thought of the Day: "${response.thought_of_day}"`,
            timestamp: new Date().toISOString()
          };
          setMessages(prev => [...prev, thoughtMessage]);
        }, 1000);
      }

      // Show reward if included
      if (response.reward) {
        setTimeout(() => {
          const rewardMessage = {
            role: 'reward',
            content: response.reward,
            timestamp: new Date().toISOString()
          };
          setMessages(prev => [...prev, rewardMessage]);
        }, 1500);
      }

    } catch (error) {
      console.error('Failed to send message:', error);
      const errorMessage = {
        role: 'error',
        content: 'Sorry, I had trouble connecting. Please try again.',
        timestamp: new Date().toISOString()
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  const getMoodColor = (mood) => {
    const moodColors = {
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
    return moodColors[mood] || '#6b7280';
  };

  return (
    <Box sx={{ height: 'calc(100vh - 300px)', display: 'flex', flexDirection: 'column' }}>
      {/* Crisis Alert */}
      {crisisAlert && (
        <Alert
          severity="error"
          onClose={() => setCrisisAlert(null)}
          sx={{ mb: 2 }}
        >
          <AlertTitle>Crisis Support Available</AlertTitle>
          <Typography variant="body2" gutterBottom>
            If you're in distress, please reach out to these helplines immediately:
          </Typography>
          <Box sx={{ mt: 1 }}>
            {crisisAlert.helplines?.map((helpline, index) => (
              <Chip
                key={index}
                icon={<PhoneIcon />}
                label={`${helpline.name}: ${helpline.number}`}
                color="error"
                variant="outlined"
                sx={{ m: 0.5 }}
              />
            ))}
          </Box>
        </Alert>
      )}

      {/* Messages Area */}
      <Paper
        sx={{
          flex: 1,
          overflowY: 'auto',
          p: 2,
          mb: 2,
          bgcolor: '#f9fafb',
          borderRadius: 3
        }}
      >
        <List>
          {messages.length === 0 && (
            <Box sx={{ textAlign: 'center', py: 4 }}>
              <BotIcon sx={{ fontSize: 64, color: 'primary.light', mb: 2 }} />
              <Typography variant="h6" color="text.secondary">
                Hi {studentProfile?.name}! How are you feeling today?
              </Typography>
              <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
                I'm here to listen and support you. Feel free to share what's on your mind.
              </Typography>
            </Box>
          )}

          {messages.map((message, index) => (
            <ListItem
              key={index}
              sx={{
                display: 'flex',
                justifyContent: message.role === 'user' ? 'flex-end' : 'flex-start',
                mb: 2
              }}
            >
              <Box
                sx={{
                  display: 'flex',
                  flexDirection: message.role === 'user' ? 'row-reverse' : 'row',
                  alignItems: 'flex-start',
                  maxWidth: '80%'
                }}
              >
                <Avatar
                  sx={{
                    bgcolor: message.role === 'user' ? 'primary.main' : 'secondary.main',
                    mx: 1
                  }}
                >
                  {message.role === 'user' ? <PersonIcon /> : <BotIcon />}
                </Avatar>

                <Box>
                  {message.role === 'reward' ? (
                    <Card sx={{ bgcolor: '#fef3c7', borderLeft: '4px solid #f59e0b' }}>
                      <CardContent>
                        <Typography variant="subtitle2" color="primary" gutterBottom>
                          {message.content.badge || '🎁 Reward'}
                        </Typography>
                        <Typography variant="h6" gutterBottom>
                          {message.content.title}
                        </Typography>
                        <Typography variant="body2">
                          {message.content.content}
                        </Typography>
                        {message.content.action_item && (
                          <Alert severity="info" sx={{ mt: 2 }}>
                            <strong>Action:</strong> {message.content.action_item}
                          </Alert>
                        )}
                      </CardContent>
                    </Card>
                  ) : (
                    <Paper
                      sx={{
                        p: 2,
                        bgcolor: message.role === 'user'
                          ? 'primary.main'
                          : message.role === 'system'
                          ? '#e0e7ff'
                          : 'white',
                        color: message.role === 'user' ? 'white' : 'text.primary',
                        borderRadius: 3,
                        boxShadow: message.role === 'user' ? 2 : 1
                      }}
                    >
                      <Typography variant="body1" sx={{ whiteSpace: 'pre-wrap' }}>
                        {message.content}
                      </Typography>

                      {message.mood_detected && (
                        <Chip
                          label={message.mood_detected}
                          size="small"
                          sx={{
                            mt: 1,
                            bgcolor: getMoodColor(message.mood_detected),
                            color: 'white'
                          }}
                        />
                      )}
                    </Paper>
                  )}

                  <Typography
                    variant="caption"
                    color="text.secondary"
                    sx={{
                      display: 'block',
                      mt: 0.5,
                      textAlign: message.role === 'user' ? 'right' : 'left'
                    }}
                  >
                    {new Date(message.timestamp).toLocaleTimeString()}
                  </Typography>
                </Box>
              </Box>
            </ListItem>
          ))}

          {loading && (
            <ListItem sx={{ justifyContent: 'flex-start' }}>
              <Box sx={{ display: 'flex', alignItems: 'center' }}>
                <Avatar sx={{ bgcolor: 'secondary.main', mr: 1 }}>
                  <BotIcon />
                </Avatar>
                <CircularProgress size={24} />
                <Typography variant="body2" color="text.secondary" sx={{ ml: 1 }}>
                  Thinking...
                </Typography>
              </Box>
            </ListItem>
          )}

          <div ref={messagesEndRef} />
        </List>
      </Paper>

      {/* Input Area */}
      <Paper sx={{ p: 2, borderRadius: 3 }}>
        <Box sx={{ display: 'flex', gap: 1 }}>
          <TextField
            fullWidth
            multiline
            maxRows={4}
            placeholder="Share your thoughts..."
            value={inputMessage}
            onChange={(e) => setInputMessage(e.target.value)}
            onKeyPress={handleKeyPress}
            disabled={loading}
            variant="outlined"
            sx={{
              '& .MuiOutlinedInput-root': {
                borderRadius: 3
              }
            }}
          />
          <IconButton
            color="primary"
            onClick={handleSendMessage}
            disabled={!inputMessage.trim() || loading}
            sx={{
              bgcolor: 'primary.main',
              color: 'white',
              '&:hover': {
                bgcolor: 'primary.dark'
              },
              '&:disabled': {
                bgcolor: 'grey.300'
              }
            }}
          >
            <SendIcon />
          </IconButton>
        </Box>
      </Paper>
    </Box>
  );
}

export default ChatInterface;
