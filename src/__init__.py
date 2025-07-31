"""
Vision Agent - Standalone Computer Vision and Automation System
Extracted and enhanced from CODE-X1
"""

__version__ = "1.0.0"
__author__ = "CODE-X1 Team"
__description__ = "Standalone computer vision and desktop automation system"

# Core imports
from .core.screenshot import ScreenCapture, take_screenshot, screenshot_to_base64
from .core.vision_ai import VisionAI, analyze_image, find_ui_elements  
from .core.automation import Automation, click, type_text, press_key
from .core.files_api import FilesAPI, upload_image, upload_document
try:
    from .core.audio_ai import AudioAI, AudioSegment, transcribe_audio_file, generate_speech_file
except ImportError:
    AudioAI = None
    AudioSegment = None
    transcribe_audio_file = None
    generate_speech_file = None

# Tools imports
from .tools.anthropic_tools import AnthropicTools, search_web, execute_code, edit_files

# Agent imports
from .agents.desktop_agent import DesktopAgent, complete_desktop_task
from .agents.enhanced_agent import EnhancedDesktopAgent, complete_task_with_computer_use

# Main class for convenience
class VisionAgent:
    """Main Vision Agent class for easy usage"""
    
    def __init__(self, 
                 ai_provider: str = "anthropic",
                 ai_model: str = "claude-3-7-sonnet-20250219",
                 screenshot_dir: str = None,
                 use_computer_tools: bool = True,
                 enable_thinking: bool = True):
        """
        Initialize Vision Agent
        
        Args:
            ai_provider: AI provider ("anthropic" or "openai")
            ai_model: Specific model to use (defaults to Claude 3.7)
            screenshot_dir: Directory for screenshots (optional)
            use_computer_tools: Use enhanced computer-use tools (Claude 3.7+)
            enable_thinking: Enable thinking mode to see reasoning
        """
        self.use_computer_tools = use_computer_tools and ai_provider == "anthropic"
        
        if self.use_computer_tools:
            # Use enhanced agent with computer-use tools
            self.enhanced_agent = EnhancedDesktopAgent(
                ai_model=ai_model,
                screenshot_dir=screenshot_dir,
                enable_thinking=enable_thinking
            )
            # Backward compatibility - expose enhanced agent as desktop_agent
            self.desktop_agent = self.enhanced_agent
        else:
            # Use original desktop agent
            self.desktop_agent = DesktopAgent(
                ai_provider=ai_provider,
                ai_model=ai_model, 
                screenshot_dir=screenshot_dir
            )
        
        # Direct access to core components
        self.screen = self.desktop_agent.screen
        self.vision = self.desktop_agent.vision
        self.automation = self.desktop_agent.automation
        
        # Files API access (Anthropic only)
        if self.use_computer_tools and hasattr(self.vision, 'files_api'):
            self.files_api = self.vision.files_api
        else:
            self.files_api = None
            
        # Anthropic tools access (enhanced agent only)
        if self.use_computer_tools and hasattr(self.enhanced_agent, 'anthropic_tools'):
            self.anthropic_tools = self.enhanced_agent.anthropic_tools
        else:
            self.anthropic_tools = None
        
        # Audio access (enhanced agent only)
        if self.use_computer_tools and hasattr(self.enhanced_agent, 'audio'):
            self.audio = self.enhanced_agent.audio
            self.audio_enabled = self.enhanced_agent.audio_enabled
        else:
            self.audio = None
            self.audio_enabled = False
    
    async def complete_task(self, task: str):
        """Complete a desktop automation task"""
        if self.use_computer_tools:
            return await self.enhanced_agent.complete_task_with_computer_use(task)
        else:
            return await self.desktop_agent.complete_task(task)
    
    async def take_screenshot(self, filename: str = None):
        """Take a screenshot"""
        return await self.screen.take_screenshot(filename)
    
    async def analyze_screenshot(self, image_path: str, objective: str):
        """Analyze a screenshot"""
        return await self.vision.analyze_screenshot(image_path, objective)
    
    async def click_at(self, x: int, y: int, button: str = "left"):
        """Click at coordinates"""
        return await self.automation.click_at(x, y, button)
    
    async def type_text(self, text: str):
        """Type text"""
        return await self.automation.type_text(text)
    
    async def press_key(self, key: str):
        """Press a key"""
        return await self.automation.press_key(key)
    
    async def find_and_click(self, element_description: str):
        """Find an element and click on it"""
        return await self.desktop_agent.find_and_click(element_description)
    
    async def take_screenshot_with_thinking(self, objective: str):
        """Take screenshot and analyze with thinking (Claude 3.7+)"""
        if self.use_computer_tools:
            return await self.enhanced_agent.take_screenshot_with_thinking(objective)
        else:
            return await self.desktop_agent.take_screenshot_with_analysis(objective)
    
    def get_thinking_summary(self):
        """Get Claude's thinking process summary (Claude 3.7+)"""
        if self.use_computer_tools:
            return self.enhanced_agent.get_thinking_summary()
        else:
            return {"message": "Thinking mode not available - use Claude 3.7 with computer tools"}
    
    # Files API and Multi-Image Methods
    async def analyze_multiple_images(self, image_sources, objective):
        """Analyze multiple images at once (Claude 3.7+)"""
        return await self.vision.analyze_multiple_images(image_sources, objective)
    
    async def analyze_document(self, document_path, objective, title=None):
        """Analyze PDF or text document (Claude 3.7+)"""
        return await self.vision.analyze_document(document_path, objective, title)
    
    async def compare_images(self, image_paths, comparison_objective):
        """Compare multiple images"""
        return await self.vision.compare_images(image_paths, comparison_objective)
    
    async def upload_file(self, file_path):
        """Upload file to Files API"""
        if self.files_api:
            return await self.files_api.upload_file(file_path)
        else:
            raise RuntimeError("Files API not available - use Anthropic provider")
    
    async def list_files(self):
        """List uploaded files"""
        if self.files_api:
            return await self.files_api.list_files()
        else:
            raise RuntimeError("Files API not available - use Anthropic provider")
    
    async def get_storage_usage(self):
        """Get storage usage info"""
        if self.files_api:
            return await self.files_api.get_storage_usage()
        else:
            raise RuntimeError("Files API not available - use Anthropic provider")
    
    # Anthropic Tools Methods
    async def search_and_automate(self, search_query, automation_task):
        """Search web and automate based on findings"""
        if self.use_computer_tools:
            return await self.enhanced_agent.search_and_automate(search_query, automation_task)
        else:
            raise RuntimeError("Multi-tool workflows require Claude 3.7 with computer tools")
    
    async def code_analyze_automate(self, analysis_task, automation_goal):
        """Analyze with code and automate based on results"""
        if self.use_computer_tools:
            return await self.enhanced_agent.code_analyze_automate(analysis_task, automation_goal)
        else:
            raise RuntimeError("Multi-tool workflows require Claude 3.7 with computer tools")
    
    async def research_document_automate(self, research_topic, document_creation, automation_task):
        """Complete research-document-automation workflow"""
        if self.use_computer_tools:
            return await self.enhanced_agent.research_document_automate(research_topic, document_creation, automation_task)
        else:
            raise RuntimeError("Multi-tool workflows require Claude 3.7 with computer tools")
    
    async def complete_workflow(self, workflow_description):
        """Complete complex workflow using all tools"""
        if self.use_computer_tools:
            return await self.enhanced_agent.complete_workflow_with_all_tools(workflow_description)
        else:
            raise RuntimeError("Multi-tool workflows require Claude 3.7 with computer tools")
    
    async def search_web(self, query, analysis_prompt=None):
        """Search web and analyze results"""
        if self.anthropic_tools:
            return await self.anthropic_tools.search_and_analyze(query, analysis_prompt)
        else:
            raise RuntimeError("Web search requires Anthropic tools")
    
    async def execute_code(self, code_description, language="python"):
        """Write and execute code"""
        if self.anthropic_tools:
            return await self.anthropic_tools.code_and_execute(code_description, language)
        else:
            raise RuntimeError("Code execution requires Anthropic tools")
    
    async def edit_files(self, file_operations, file_paths=None):
        """Edit and create files"""
        if self.anthropic_tools:
            return await self.anthropic_tools.edit_and_create_files(file_operations, file_paths)
        else:
            raise RuntimeError("File editing requires Anthropic tools")
    
    # Audio methods
    async def transcribe_audio(self, audio_path, language=None, translate=False):
        """Transcribe audio using Whisper"""
        if self.audio_enabled:
            return await self.audio.transcribe_audio(audio_path, language, translate)
        else:
            raise RuntimeError("Audio capabilities not available")
    
    async def generate_speech(self, text, speaker_id=0, context=None, max_length_ms=10000, output_path=None):
        """Generate speech using Sesame AI CSM"""
        if self.audio_enabled:
            return await self.audio.generate_speech(text, speaker_id, context, max_length_ms, output_path)
        else:
            raise RuntimeError("Audio capabilities not available")
    
    async def voice_controlled_task(self, audio_command_path):
        """Execute task based on voice command"""
        if self.use_computer_tools:
            return await self.enhanced_agent.voice_controlled_automation(audio_command_path)
        else:
            raise RuntimeError("Voice control requires Claude 3.7 with computer tools")
    
    async def transcribe_and_automate(self, audio_path, automation_task=None):
        """Transcribe audio and optionally automate based on content"""
        if self.use_computer_tools:
            return await self.enhanced_agent.transcribe_and_automate(audio_path, automation_task)
        else:
            raise RuntimeError("Audio automation requires Claude 3.7 with computer tools")
    
    async def multimodal_conversation(self, user_audio_path, screenshot_context=True, context=None):
        """Complete multimodal conversation with audio, vision, and automation"""
        if self.use_computer_tools:
            return await self.enhanced_agent.multimodal_conversation_turn(user_audio_path, screenshot_context, context)
        else:
            raise RuntimeError("Multimodal conversation requires Claude 3.7 with computer tools")
    
    async def load_audio_segment(self, audio_path, speaker_id=0, text=None):
        """Load audio file as AudioSegment"""
        if self.audio_enabled:
            return await self.audio.load_audio_segment(audio_path, speaker_id, text)
        else:
            raise RuntimeError("Audio capabilities not available")
    
    # Feature detection and capability methods
    def has_thinking_capability(self):
        """Check if thinking capability is available"""
        return self.use_computer_tools
    
    def has_files_api(self):
        """Check if Files API is available"""
        return self.files_api is not None
    
    def has_computer_use(self):
        """Check if computer-use tools are available"""
        return self.use_computer_tools
    
    def has_anthropic_tools(self):
        """Check if additional Anthropic tools are available"""
        return self.anthropic_tools is not None
    
    def has_audio_capabilities(self):
        """Check if audio capabilities are available"""
        return self.audio_enabled
    
    def has_speech_generation(self):
        """Check if speech generation (CSM) is available"""
        return self.audio_enabled and self.audio.use_csm
    
    def has_speech_recognition(self):
        """Check if speech recognition (Whisper) is available"""
        return self.audio_enabled and self.audio.use_whisper
    
    def get_capabilities(self):
        """Get all available capabilities"""
        capabilities = {
            "claude_version": "3.7" if self.use_computer_tools else "3.5",
            "thinking": self.has_thinking_capability(),
            "files_api": self.has_files_api(),
            "computer_use": self.has_computer_use(),
            "multi_image_analysis": self.use_computer_tools,
            "document_processing": self.use_computer_tools,
            "web_search": self.has_anthropic_tools(),
            "code_execution": self.has_anthropic_tools(),
            "text_editor": self.has_anthropic_tools(),
            "cross_platform": True,
            "max_images": 100 if self.use_computer_tools else 20,
            "max_file_size": "32MB" if self.has_files_api() else "20MB",
            "storage_limit": "100GB" if self.has_files_api() else "N/A",
            
            # Audio capabilities
            "audio_enabled": self.has_audio_capabilities(),
            "speech_generation": self.has_speech_generation(),
            "speech_recognition": self.has_speech_recognition(),
            "voice_control": self.has_audio_capabilities() and self.use_computer_tools,
            "multimodal_conversation": self.has_audio_capabilities() and self.use_computer_tools,
        }
        
        # Add audio-specific details if available
        if self.audio_enabled:
            audio_caps = self.audio.get_capabilities()
            capabilities.update({
                "audio_device": audio_caps.get("device", "unknown"),
                "audio_sample_rate": audio_caps.get("sample_rate", 24000),
                "audio_formats": audio_caps.get("formats", ["wav"]),
                "max_speakers": audio_caps.get("max_speakers", 1),
                "whisper_available": audio_caps.get("whisper_available", False),
                "csm_available": audio_caps.get("speech_generation", False)
            })
            
        return capabilities

# Export all main components
__all__ = [
    # Main classes
    "VisionAgent",
    "DesktopAgent",
    "EnhancedDesktopAgent", 
    "ScreenCapture",
    "VisionAI",
    "Automation",
    "FilesAPI",
    "AudioAI",
    "AudioSegment",
    
    # Tools
    "AnthropicTools",
    
    # Convenience functions
    "complete_desktop_task",
    "complete_task_with_computer_use",
    "take_screenshot",
    "screenshot_to_base64", 
    "analyze_image",
    "find_ui_elements",
    "upload_image",
    "upload_document",
    "transcribe_audio_file",
    "generate_speech_file",
    "search_web",
    "execute_code", 
    "edit_files",
    "click",
    "type_text", 
    "press_key",
    
    # Metadata
    "__version__",
    "__author__",
    "__description__"
]