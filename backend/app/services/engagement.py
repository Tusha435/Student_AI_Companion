"""
Engagement Service
Provides daily thoughts, rewards, motivational content, and friendship advice
Implements requirements #6, #8, #9, #11
"""

from typing import Optional, Dict, List, Any
from datetime import datetime, date
import random
from app.config import get_settings
from loguru import logger


class EngagementService:
    """Service for student engagement features"""

    def __init__(self):
        self.settings = get_settings()
        self._thought_of_day_cache: Optional[Dict[str, Any]] = None

    # ==================== Thought of the Day (Requirement #11) ====================

    def get_thought_of_day(self) -> Dict[str, str]:
        """
        Get daily thought/quote to keep students engaged

        Returns:
            Dictionary with thought and author
        """
        # Check if we have cached thought for today
        today = date.today().isoformat()

        if self._thought_of_day_cache and self._thought_of_day_cache.get('date') == today:
            return {
                'thought': self._thought_of_day_cache['thought'],
                'author': self._thought_of_day_cache['author'],
                'category': self._thought_of_day_cache['category']
            }

        # Get new thought for today
        thoughts = self._get_thought_collection()
        selected = random.choice(thoughts)

        # Cache it
        self._thought_of_day_cache = {
            'date': today,
            'thought': selected['thought'],
            'author': selected['author'],
            'category': selected['category']
        }

        return {
            'thought': selected['thought'],
            'author': selected['author'],
            'category': selected['category']
        }

    def _get_thought_collection(self) -> List[Dict[str, str]]:
        """Collection of inspirational thoughts for students"""
        return [
            {
                'thought': "Believe you can and you're halfway there.",
                'author': "Theodore Roosevelt",
                'category': "motivation"
            },
            {
                'thought': "Success is not final, failure is not fatal: it is the courage to continue that counts.",
                'author': "Winston Churchill",
                'category': "perseverance"
            },
            {
                'thought': "The only way to do great work is to love what you do.",
                'author': "Steve Jobs",
                'category': "passion"
            },
            {
                'thought': "Education is the most powerful weapon which you can use to change the world.",
                'author': "Nelson Mandela",
                'category': "education"
            },
            {
                'thought': "Don't watch the clock; do what it does. Keep going.",
                'author': "Sam Levenson",
                'category': "persistence"
            },
            {
                'thought': "The future belongs to those who believe in the beauty of their dreams.",
                'author': "Eleanor Roosevelt",
                'category': "dreams"
            },
            {
                'thought': "It does not matter how slowly you go as long as you do not stop.",
                'author': "Confucius",
                'category': "patience"
            },
            {
                'thought': "You are braver than you believe, stronger than you seem, and smarter than you think.",
                'author': "A.A. Milne",
                'category': "confidence"
            },
            {
                'thought': "Mistakes are proof that you are trying.",
                'author': "Unknown",
                'category': "learning"
            },
            {
                'thought': "Be yourself; everyone else is already taken.",
                'author': "Oscar Wilde",
                'category': "authenticity"
            },
            {
                'thought': "In a world where you can be anything, be kind.",
                'author': "Unknown",
                'category': "kindness"
            },
            {
                'thought': "Your only limit is your mind.",
                'author': "Unknown",
                'category': "mindset"
            },
            {
                'thought': "Every accomplishment starts with the decision to try.",
                'author': "Unknown",
                'category': "action"
            },
            {
                'thought': "Difficult roads often lead to beautiful destinations.",
                'author': "Unknown",
                'category': "challenges"
            },
            {
                'thought': "The expert in anything was once a beginner.",
                'author': "Helen Hayes",
                'category': "growth"
            }
        ]

    # ==================== Rewards System (Requirement #8) ====================

    def generate_reward(
        self,
        context: str,
        reward_type: str = "general"
    ) -> Dict[str, Any]:
        """
        Generate a reward (advice, innovative idea, friendship tip)

        Args:
            context: Context about student's situation
            reward_type: Type of reward (friendship, advice, innovation)

        Returns:
            Reward content
        """
        if reward_type == "friendship":
            return self._generate_friendship_reward()
        elif reward_type == "innovation":
            return self._generate_innovation_reward()
        else:
            return self._generate_general_advice()

    def _generate_friendship_reward(self) -> Dict[str, Any]:
        """Generate friendship-building advice (Requirement #8)"""
        friendship_tips = [
            {
                'title': "Start Small Conversations",
                'advice': "Begin with simple questions like 'How was your weekend?' or comment on something you have in common. Small talks build bridges to deeper friendships.",
                'action': "Try starting a conversation with someone new this week!"
            },
            {
                'title': "Be a Good Listener",
                'advice': "People appreciate when you genuinely listen. Put away distractions, make eye contact, and show you care about what they're saying.",
                'action': "Practice active listening in your next conversation."
            },
            {
                'title': "Find Common Interests",
                'advice': "Join clubs, sports, or activities that interest you. You'll naturally meet people who share your passions.",
                'action': "Explore one new activity or club this month."
            },
            {
                'title': "Be Yourself",
                'advice': "Authentic friendships form when you're genuine. Don't try to be someone you're not just to fit in.",
                'action': "Share something you genuinely enjoy with someone new."
            },
            {
                'title': "Show Kindness",
                'advice': "Small acts of kindness create positive connections. Help with homework, share notes, or simply smile and be friendly.",
                'action': "Do one kind act for a classmate this week."
            },
            {
                'title': "Be Patient",
                'advice': "Good friendships take time to develop. Don't rush it - let relationships grow naturally.",
                'action': "Focus on being consistent and reliable in your interactions."
            }
        ]

        reward = random.choice(friendship_tips)
        return {
            'type': 'friendship_advice',
            'title': reward['title'],
            'content': reward['advice'],
            'action_item': reward['action'],
            'badge': '🤝 Friendship Builder'
        }

    def _generate_innovation_reward(self) -> Dict[str, Any]:
        """Generate innovative ideas to spark creativity"""
        innovation_prompts = [
            {
                'title': "Creative Problem Solving",
                'content': "Think of a problem you face daily. Now imagine you could solve it in the most unusual way possible - what would you do?",
                'prompt': "What if you could invent something to make your school life easier?"
            },
            {
                'title': "Future Thinking",
                'content': "What would the world look like in 20 years? What role do you want to play in shaping that future?",
                'prompt': "If you could create one app or technology to help students, what would it be?"
            },
            {
                'title': "Perspective Shift",
                'content': "Try looking at a challenge from someone else's viewpoint. How would a scientist, artist, or athlete approach it?",
                'prompt': "Choose a subject you find difficult. How would you make it fun to learn?"
            },
            {
                'title': "Combine Ideas",
                'content': "Great innovations come from combining existing ideas in new ways. What two unrelated things can you merge?",
                'prompt': "If you could combine your favorite hobby with your favorite subject, what would you create?"
            }
        ]

        idea = random.choice(innovation_prompts)
        return {
            'type': 'innovation_idea',
            'title': idea['title'],
            'content': idea['content'],
            'thought_prompt': idea['prompt'],
            'badge': '💡 Innovator'
        }

    def _generate_general_advice(self) -> Dict[str, Any]:
        """Generate general motivational advice"""
        advice_items = [
            {
                'title': "Embrace Challenges",
                'content': "Every challenge is an opportunity to grow. When something feels difficult, it means you're learning and expanding your abilities."
            },
            {
                'title': "Celebrate Small Wins",
                'content': "Progress happens in small steps. Celebrate completing that homework, understanding a concept, or helping a friend. Small wins lead to big victories."
            },
            {
                'title': "Practice Self-Compassion",
                'content': "Be as kind to yourself as you would be to a good friend. Everyone makes mistakes - they're part of learning."
            },
            {
                'title': "Stay Curious",
                'content': "Ask questions, explore new topics, and never stop learning. Curiosity is the key to growth and discovery."
            },
            {
                'title': "Build Positive Habits",
                'content': "Start small - read for 10 minutes daily, practice gratitude, or take short study breaks. Small habits create big changes over time."
            }
        ]

        advice = random.choice(advice_items)
        return {
            'type': 'general_advice',
            'title': advice['title'],
            'content': advice['content'],
            'badge': '⭐ Wisdom Seeker'
        }

    # ==================== Competitive Ideology (Requirement #9) ====================

    def get_motivational_content(self, context: str = "general") -> Dict[str, str]:
        """
        Get motivational content to maintain student competitiveness

        Args:
            context: Context for the motivation (academic, sports, personal)

        Returns:
            Motivational content
        """
        if "exam" in context.lower() or "test" in context.lower():
            return {
                'message': "Exams are not about being perfect - they're about showing what you've learned. Prepare well, stay calm, and trust in your abilities. You've got this!",
                'tip': "Break your study into focused 25-minute sessions with 5-minute breaks. Quality over quantity!"
            }
        elif "competition" in context.lower():
            return {
                'message': "Healthy competition brings out your best. Compete with yourself to be better than you were yesterday, not to be better than someone else.",
                'tip': "Set personal goals and track your progress. Your only real competition is your past self."
            }
        elif "failure" in context.lower() or "failed" in context.lower():
            return {
                'message': "Every successful person has faced failures. What separates them is their response - they learn, adapt, and keep going. This setback is setting you up for a comeback!",
                'tip': "Ask yourself: What can I learn from this? How can I improve? Then create a plan and move forward."
            }
        else:
            return {
                'message': "Success is not about being the best among others - it's about being your best self. Set your own standards and work towards them consistently.",
                'tip': "Define what success means to YOU, not what others tell you it should be."
            }

    # ==================== Entertainment & Engagement (Requirement #6) ====================

    def get_fun_fact(self) -> str:
        """Get an interesting fun fact to keep students entertained"""
        fun_facts = [
            "Did you know? Your brain is more active at night than during the day!",
            "Fun fact: Honey never spoils. Archaeologists have found 3,000-year-old honey that's still edible!",
            "Amazing fact: Octopuses have three hearts and blue blood!",
            "Interesting: The shortest war in history lasted 38-45 minutes between Britain and Zanzibar!",
            "Cool fact: A group of flamingos is called a 'flamboyance'!",
            "Did you know? Bananas are berries, but strawberries aren't!",
            "Fun fact: The human brain can generate enough electricity to power a light bulb!",
            "Fascinating: There are more possible iterations of a chess game than atoms in the known universe!",
            "Amazing: The fingerprints of koalas are so similar to humans that they've confused crime scenes!",
            "Cool: The heart of a shrimp is located in its head!"
        ]

        return random.choice(fun_facts)

    def get_brain_teaser(self) -> Dict[str, str]:
        """Get a brain teaser puzzle"""
        teasers = [
            {
                'question': "I speak without a mouth and hear without ears. I have no body, but come alive with wind. What am I?",
                'answer': "An echo"
            },
            {
                'question': "What has keys but no locks, space but no room, and you can enter but can't go inside?",
                'answer': "A keyboard"
            },
            {
                'question': "The more you take, the more you leave behind. What am I?",
                'answer': "Footsteps"
            },
            {
                'question': "What gets wet while drying?",
                'answer': "A towel"
            },
            {
                'question': "What can travel around the world while staying in the corner?",
                'answer': "A stamp"
            }
        ]

        return random.choice(teasers)


# Singleton instance
engagement_service = EngagementService()
