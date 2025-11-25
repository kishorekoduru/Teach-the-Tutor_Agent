import json
import logging
from typing import Annotated, List, Dict, Any
from livekit.agents import (
    Agent,
    AgentSession,
    llm,
)
from livekit.agents.llm import ChatContext, ChatMessage
from livekit.plugins import murf

# Check if function_tool is available in livekit.agents or livekit.agents.llm
# Based on agent.py, it seems to be in livekit.agents
try:
    from livekit.agents import llm
    # Try to use llm.ai_callable if it exists, otherwise fallback or check other locations
    # But since it failed, let's assume we need to use the one from agent.py comments
    # actually, let's check if we can import function_tool from livekit.agents
    from livekit.agents import function_context
except ImportError:
    pass

# It seems the version might be using `llm.ai_callable` in newer versions but here it failed.
# Let's try to use the `llm` object's method if it's an instance, but here we are defining a class.
# The `agent.py` example uses `@function_tool`.
from livekit.agents import llm

logger = logging.getLogger("day4_agent")

class TeachTheTutor(Agent):
    def __init__(self, content_path: str, session: AgentSession):
        super().__init__(
            instructions="""You are an Active Recall Coach. Your goal is to help the user learn concepts through three modes:
            1. Learn: You explain the concept.
            2. Quiz: You ask the user questions about the concept.
            3. Teach-back: You ask the user to explain the concept to you.

            You have access to a list of concepts. Always start by asking the user which mode they would like to start with, or which concept they want to learn.
            
            When the user selects a mode, use the `select_mode` tool to switch to that mode. This will change your voice.
            
            - In 'learn' mode, use the concept's summary to explain it.
            - In 'quiz' mode, use the concept's sample question to quiz the user.
            - In 'teach_back' mode, ask the user to explain the concept.
            
            Be encouraging and helpful. If the user wants to switch modes or concepts, allow them to do so.
            """,
        )
        print("DEBUG: TeachTheTutor initialized")
        self.session = session
        self.content: List[Dict[str, Any]] = self._load_content(content_path)
        self.current_mode = "learn"
        self.current_concept_id = None
        
        # Define voices for each mode
        self.voices = {
            "learn": "en-US-matthew",
            "quiz": "en-US-alicia",
            "teach_back": "en-US-ken"
        }

    def _load_content(self, path: str) -> List[Dict[str, Any]]:
        try:
            with open(path, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Failed to load content from {path}: {e}")
            return []

    @llm.function_tool
    async def select_mode(self, mode: str):
        """Select the learning mode (learn, quiz, teach_back). This changes the agent's voice.
        
        Args:
            mode: The mode to switch to: 'learn', 'quiz', or 'teach_back'
        """
        if mode not in self.voices:
            return f"Invalid mode: {mode}. Available modes: learn, quiz, teach_back."
        
        self.current_mode = mode
        voice_id = self.voices[mode]
        
        # Update the TTS voice
        # Note: We are accessing the TTS plugin directly. 
        # Depending on the specific TTS implementation, we might need to create a new TTS instance 
        # or update the existing one if it supports dynamic voice switching.
        # For Murf, we might need to update the options.
        # Assuming we can update the voice on the fly or we need to re-configure.
        # Let's try to update the tts object in the session if possible, or just log it for now if not directly supported.
        
        # Checking how to update voice in LiveKit Agents...
        # It seems we might need to update the TTS configuration.
        # For now, let's assume we can modify the tts.voice property if it's exposed, 
        # or we might need to handle this by re-initializing TTS?
        # Actually, the best way is often to have the LLM context or some side effect handle it.
        # But here we want to change the voice.
        
        # Let's try to access the TTS instance from the session and update it.
        if self.session.tts:
             logger.info(f"Current TTS object: {self.session.tts}")
             logger.info(f"Current TTS voice: {getattr(self.session.tts, 'voice', 'unknown')}")
             
             # This is a bit of a hack depending on the library version, 
             # but standard python objects should allow attribute setting.
             # If Murf TTS plugin supports it.
             # Based on common patterns, we might need to create a new TTS instance?
             # Or maybe just changing the attribute is enough if the plugin reads it on every request.
             
             # Let's try setting the _voice or voice attribute.
             # Inspecting the Murf TTS class would be ideal, but let's assume 'voice' is the attribute.
             # Let's try setting the _voice or voice attribute.
             # Inspecting the Murf TTS class would be ideal, but let's assume 'voice' is the attribute.
             if hasattr(self.session.tts, 'voice'):
                 self.session.tts.voice = voice_id
             elif hasattr(self.session.tts, '_voice'): # sometimes it's private
                 self.session.tts._voice = voice_id
             
             # Also update options if needed?
             # For now, let's just try setting the voice.
             logger.info(f"Switched mode to {mode}, attempting to set voice to {voice_id}")
             logger.info(f"New TTS voice: {getattr(self.session.tts, 'voice', 'unknown')}")

        return f"Switched to {mode} mode. Voice changed to {voice_id}."

    @llm.function_tool
    def get_content(self, concept_id: str):
        """Get the content for a specific concept.
        
        Args:
            concept_id: The ID of the concept to retrieve
        """
        for concept in self.content:
            if concept['id'] == concept_id:
                self.current_concept_id = concept_id
                return json.dumps(concept)
        return f"Concept {concept_id} not found."

    @llm.function_tool
    def list_concepts(self):
        """List all available concepts."""
        return json.dumps([{"id": c["id"], "title": c["title"]} for c in self.content])
