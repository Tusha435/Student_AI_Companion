import { useState, useEffect } from 'react';
import { Paper, Typography, Box, IconButton, Collapse } from '@mui/material';
import { AutoStories, ExpandMore, ExpandLess } from '@mui/icons-material';
import { getThoughtOfDay } from '../services/api';

function DailyThought() {
  const [thought, setThought] = useState(null);
  const [expanded, setExpanded] = useState(true);

  useEffect(() => {
    loadThought();
  }, []);

  const loadThought = async () => {
    try {
      const data = await getThoughtOfDay();
      setThought(data);
    } catch (error) {
      console.error('Failed to load thought:', error);
    }
  };

  if (!thought) return null;

  return (
    <Paper
      sx={{
        p: 3,
        background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
        color: 'white',
        borderRadius: 3
      }}
    >
      <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
        <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
          <AutoStories sx={{ fontSize: 32 }} />
          <Typography variant="h6">
            Thought of the Day
          </Typography>
        </Box>
        <IconButton
          onClick={() => setExpanded(!expanded)}
          sx={{ color: 'white' }}
        >
          {expanded ? <ExpandLess /> : <ExpandMore />}
        </IconButton>
      </Box>

      <Collapse in={expanded}>
        <Box sx={{ mt: 2 }}>
          <Typography
            variant="h6"
            sx={{
              fontStyle: 'italic',
              mb: 1,
              fontWeight: 400,
              lineHeight: 1.6
            }}
          >
            "{thought.thought}"
          </Typography>
          <Typography variant="body2" sx={{ opacity: 0.9 }}>
            — {thought.author}
          </Typography>
        </Box>
      </Collapse>
    </Paper>
  );
}

export default DailyThought;
