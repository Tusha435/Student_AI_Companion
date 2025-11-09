"""
Vector Store Service
Manages ChromaDB for Cache Augmented Generation (CAG)
Stores and retrieves psychology knowledge using OpenAI embeddings
"""

from typing import List, Dict, Optional, Any
import chromadb
from chromadb.config import Settings
from chromadb.utils import embedding_functions
import openai
from app.config import get_settings
from loguru import logger
import os


class VectorStoreService:
    """Service for managing vector database for CAG"""

    def __init__(self):
        self.settings = get_settings()
        self.client = None
        self.collection = None
        self.embedding_function = None
        self._initialize_chromadb()

    def _initialize_chromadb(self):
        """Initialize ChromaDB client and collection"""
        try:
            # Ensure directory exists
            os.makedirs(self.settings.chroma_db_dir, exist_ok=True)

            # Initialize ChromaDB client
            self.client = chromadb.PersistentClient(
                path=self.settings.chroma_db_dir,
                settings=Settings(
                    anonymized_telemetry=False,
                    allow_reset=True
                )
            )

            # Set up OpenAI embedding function
            self.embedding_function = embedding_functions.OpenAIEmbeddingFunction(
                api_key=self.settings.openai_api_key,
                model_name=self.settings.embedding_model
            )

            # Get or create collection
            self.collection = self.client.get_or_create_collection(
                name=self.settings.chroma_collection_name,
                embedding_function=self.embedding_function,
                metadata={"description": "Student psychology knowledge base for grades 6-12"}
            )

            logger.info(f"ChromaDB initialized with collection: {self.settings.chroma_collection_name}")

        except Exception as e:
            logger.error(f"Failed to initialize ChromaDB: {e}")
            raise

    def add_documents(
        self,
        documents: List[str],
        metadatas: Optional[List[Dict[str, Any]]] = None,
        ids: Optional[List[str]] = None
    ) -> bool:
        """
        Add documents to the vector store

        Args:
            documents: List of text documents to add
            metadatas: Optional metadata for each document
            ids: Optional IDs for each document (auto-generated if not provided)

        Returns:
            Success status
        """
        try:
            if not documents:
                logger.warning("No documents provided to add")
                return False

            # Generate IDs if not provided
            if ids is None:
                import uuid
                ids = [f"doc_{uuid.uuid4().hex[:12]}" for _ in documents]

            # Add default metadata if not provided
            if metadatas is None:
                metadatas = [{"source": "psychology_knowledge"} for _ in documents]

            # Add to collection
            self.collection.add(
                documents=documents,
                metadatas=metadatas,
                ids=ids
            )

            logger.info(f"Added {len(documents)} documents to vector store")
            return True

        except Exception as e:
            logger.error(f"Failed to add documents: {e}")
            return False

    def query(
        self,
        query_text: str,
        n_results: int = 5,
        filter_metadata: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Query the vector store for relevant documents

        Args:
            query_text: Query text to search for
            n_results: Number of results to return
            filter_metadata: Optional metadata filter

        Returns:
            List of relevant documents with metadata and distances
        """
        try:
            results = self.collection.query(
                query_texts=[query_text],
                n_results=n_results,
                where=filter_metadata
            )

            # Format results
            formatted_results = []
            if results and results['documents']:
                for i in range(len(results['documents'][0])):
                    formatted_results.append({
                        'document': results['documents'][0][i],
                        'metadata': results['metadatas'][0][i] if results['metadatas'] else {},
                        'distance': results['distances'][0][i] if results['distances'] else 0,
                        'id': results['ids'][0][i] if results['ids'] else None
                    })

            return formatted_results

        except Exception as e:
            logger.error(f"Failed to query vector store: {e}")
            return []

    def get_relevant_context(
        self,
        query: str,
        grade: int,
        n_results: int = 3
    ) -> List[str]:
        """
        Get relevant psychology context for a query

        Args:
            query: User's query
            grade: Student's grade level (for filtering)
            n_results: Number of context chunks to return

        Returns:
            List of relevant context strings
        """
        # Query with grade-level filtering
        results = self.query(
            query_text=query,
            n_results=n_results,
            filter_metadata=None  # Can add grade filtering if metadata supports it
        )

        # Extract just the document text
        context = [result['document'] for result in results]
        return context

    def populate_psychology_knowledge(self):
        """
        Populate the vector store with initial psychology knowledge
        This includes general child/teen psychology concepts
        """
        psychology_knowledge = [
            # Emotional Development
            {
                "content": "Adolescence (ages 10-19) is a period of significant emotional development. Students experience mood swings, identity formation, and increased self-awareness. It's normal for teens to feel intense emotions and question their place in the world.",
                "metadata": {"category": "emotional_development", "grade_range": "6-12", "topic": "adolescent_emotions"}
            },
            # Stress Management
            {
                "content": "Academic stress is common among students. Effective coping strategies include: breaking tasks into smaller steps, maintaining a study schedule, taking regular breaks, practicing deep breathing, and seeking help when needed. It's important to balance academics with relaxation and social activities.",
                "metadata": {"category": "stress_management", "grade_range": "6-12", "topic": "academic_stress"}
            },
            # Social Development
            {
                "content": "Peer relationships become increasingly important during adolescence. Students may feel pressure to fit in or struggle with social anxiety. Building healthy friendships involves being authentic, setting boundaries, showing empathy, and communicating openly. It's okay to have a small circle of close friends rather than being popular with everyone.",
                "metadata": {"category": "social_development", "grade_range": "6-12", "topic": "friendships"}
            },
            # Self-Esteem
            {
                "content": "Self-esteem in adolescence can fluctuate. Factors affecting self-esteem include academic performance, social acceptance, body image, and family dynamics. Building healthy self-esteem involves recognizing personal strengths, setting realistic goals, practicing self-compassion, and avoiding constant comparison with others.",
                "metadata": {"category": "self_esteem", "grade_range": "6-12", "topic": "confidence"}
            },
            # Anxiety
            {
                "content": "Anxiety is one of the most common mental health challenges for students. Signs include excessive worrying, difficulty concentrating, physical symptoms like racing heart or stomach aches, and avoidance of certain situations. Helpful strategies include: identifying triggers, challenging negative thoughts, gradual exposure to feared situations, and seeking support from trusted adults.",
                "metadata": {"category": "mental_health", "grade_range": "6-12", "topic": "anxiety"}
            },
            # Depression Awareness
            {
                "content": "Depression in young people can manifest as persistent sadness, loss of interest in activities, changes in sleep or appetite, low energy, feelings of worthlessness, or difficulty concentrating. It's important to know that depression is treatable, and seeking help from a mental health professional is a sign of strength, not weakness.",
                "metadata": {"category": "mental_health", "grade_range": "6-12", "topic": "depression"}
            },
            # Study Skills
            {
                "content": "Effective study techniques for students include: active recall (testing yourself), spaced repetition (reviewing over time), the Pomodoro technique (25-minute focused sessions), creating mind maps, teaching concepts to others, and minimizing distractions. Different students have different learning styles - visual, auditory, or kinesthetic.",
                "metadata": {"category": "academic_success", "grade_range": "6-12", "topic": "study_skills"}
            },
            # Communication
            {
                "content": "Healthy communication involves expressing feelings clearly and respectfully, active listening, using 'I' statements instead of blaming, being open to feedback, and recognizing non-verbal cues. Good communication helps resolve conflicts and strengthens relationships with peers, family, and teachers.",
                "metadata": {"category": "social_skills", "grade_range": "6-12", "topic": "communication"}
            },
            # Goal Setting
            {
                "content": "Setting effective goals using the SMART framework: Specific (clear and defined), Measurable (track progress), Achievable (realistic), Relevant (meaningful to you), and Time-bound (with deadlines). Breaking large goals into smaller milestones helps maintain motivation and celebrate progress.",
                "metadata": {"category": "personal_development", "grade_range": "6-12", "topic": "goal_setting"}
            },
            # Bullying
            {
                "content": "Bullying can take many forms: physical, verbal, social, or cyberbullying. If you're being bullied: document incidents, tell a trusted adult, don't respond with aggression, stay in safe spaces, and remember that bullying is never your fault. If you witness bullying, being an upstander (not a bystander) can make a difference.",
                "metadata": {"category": "safety", "grade_range": "6-12", "topic": "bullying"}
            },
            # Growth Mindset
            {
                "content": "Growth mindset is the belief that abilities can be developed through dedication and hard work. Embrace challenges as opportunities to learn, view failures as stepping stones to success, learn from criticism, and celebrate the success of others. Replace 'I can't do this' with 'I can't do this yet.'",
                "metadata": {"category": "mindset", "grade_range": "6-12", "topic": "growth_mindset"}
            },
            # Time Management
            {
                "content": "Effective time management for students: prioritize tasks using urgent/important matrix, create a daily or weekly schedule, avoid procrastination by starting with small tasks, eliminate time-wasters, use tools like planners or apps, and build in buffer time for unexpected events. Balance is key - schedule time for both work and relaxation.",
                "metadata": {"category": "life_skills", "grade_range": "6-12", "topic": "time_management"}
            }
        ]

        # Add knowledge to vector store
        documents = [item['content'] for item in psychology_knowledge]
        metadatas = [item['metadata'] for item in psychology_knowledge]
        ids = [f"psych_{i:04d}" for i in range(len(psychology_knowledge))]

        success = self.add_documents(documents, metadatas, ids)

        if success:
            logger.info(f"Populated vector store with {len(documents)} psychology knowledge items")
        else:
            logger.error("Failed to populate vector store with psychology knowledge")

        return success

    def get_collection_count(self) -> int:
        """Get number of documents in collection"""
        try:
            return self.collection.count()
        except Exception as e:
            logger.error(f"Failed to get collection count: {e}")
            return 0

    def reset_collection(self):
        """Reset the collection (delete all documents) - use with caution"""
        try:
            self.client.delete_collection(self.settings.chroma_collection_name)
            self.collection = self.client.create_collection(
                name=self.settings.chroma_collection_name,
                embedding_function=self.embedding_function
            )
            logger.warning("Collection reset - all documents deleted")
        except Exception as e:
            logger.error(f"Failed to reset collection: {e}")


# Singleton instance
vector_store = VectorStoreService()
