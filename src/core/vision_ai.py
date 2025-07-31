#!/usr/bin/env python3
"""
AI Vision Analysis Module
Extracted and enhanced from CODE-X1 agent-zero vision_load.py
"""
import asyncio
import base64
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

import structlog
from anthropic import Anthropic
from openai import OpenAI

from .files_api import FilesAPI


logger = structlog.get_logger(__name__)


class VisionAI:
    """AI-powered vision analysis using multiple model providers with computer-use capabilities"""
    
    def __init__(self, 
                 provider: str = "anthropic",
                 model: Optional[str] = None,
                 api_key: Optional[str] = None,
                 max_tokens: int = 2048,
                 enable_thinking: bool = True,
                 thinking_budget: int = 1024):
        """
        Initialize Vision AI system
        
        Args:
            provider: AI provider ("anthropic", "openai")
            model: Model name (default: claude-3-7-sonnet-20250219)
            api_key: API key (default: from environment)
            max_tokens: Maximum response tokens
            enable_thinking: Enable thinking mode for Claude 3.7+ (shows reasoning)
            thinking_budget: Token budget for thinking (subtracted from max_tokens)
        """
        self.provider = provider.lower()
        self.max_tokens = max_tokens
        self.enable_thinking = enable_thinking
        self.thinking_budget = thinking_budget
        
        # Set default models
        if model is None:
            if self.provider == "anthropic":
                model = "claude-3-7-sonnet-20250219"  # Latest Sonnet 3.7 with computer-use
            elif self.provider == "openai":
                model = "gpt-4o"
            else:
                raise ValueError(f"Unsupported provider: {provider}")
        
        self.model = model
        
        # Initialize clients
        if self.provider == "anthropic":
            self.client = Anthropic(api_key=api_key)
            self.files_api = FilesAPI(api_key=api_key)
        elif self.provider == "openai":
            self.client = OpenAI(api_key=api_key)
            self.files_api = None  # Files API only available for Anthropic
        else:
            raise ValueError(f"Unsupported provider: {provider}")
            
        logger.info("Vision AI initialized", provider=self.provider, model=self.model)
    
    async def analyze_screenshot(self, 
                               image_path: str,
                               objective: str,
                               system_prompt: Optional[str] = None) -> Dict[str, Any]:
        """
        Analyze a screenshot with AI vision
        
        Args:
            image_path: Path to screenshot file
            objective: What to analyze in the image
            system_prompt: Custom system prompt
            
        Returns:
            Analysis results with structured data
        """
        try:
            # Read and encode image
            with open(image_path, "rb") as f:
                image_data = base64.b64encode(f.read()).decode("utf-8")
            
            # Detect media type from file extension
            import mimetypes
            media_type, _ = mimetypes.guess_type(image_path)
            if not media_type or not media_type.startswith('image/'):
                # Default to PNG if can't detect
                media_type = "image/png"
            
            if self.provider == "anthropic":
                return await self._analyze_with_anthropic(image_data, objective, system_prompt, media_type)
            elif self.provider == "openai":
                return await self._analyze_with_openai(image_data, objective, system_prompt, media_type)
            else:
                raise ValueError(f"Unsupported provider: {self.provider}")
                
        except Exception as e:
            logger.error("Vision analysis failed", error=str(e), image_path=image_path)
            raise RuntimeError(f"Vision analysis failed: {e}")
    
    async def _analyze_with_anthropic(self, 
                                    image_data: str,
                                    objective: str,
                                    system_prompt: Optional[str],
                                    media_type: str = "image/png") -> Dict[str, Any]:
        """Analyze image using Anthropic Claude"""
        if system_prompt is None:
            system_prompt = """You are an expert computer vision AI assistant. Analyze the provided screenshot and provide detailed, accurate observations based on the given objective."""
        
        try:
            # Prepare thinking parameter for Claude 3.7+
            thinking_param = None
            if self.enable_thinking and "3-7" in self.model:
                thinking_param = {
                    "type": "enabled",
                    "budget_tokens": self.thinking_budget
                }
            
            response = self.client.messages.create(
                model=self.model,
                max_tokens=self.max_tokens,
                system=system_prompt,
                messages=[{
                    "role": "user", 
                    "content": [{
                        "type": "image",
                        "source": {
                            "type": "base64",
                            "media_type": media_type,
                            "data": image_data
                        }
                    }, {
                        "type": "text",
                        "text": f"Objective: {objective}\n\nPlease analyze this screenshot and provide detailed observations."
                    }]
                }],
                thinking=thinking_param
            )
            
            # Extract thinking and analysis content
            analysis_text = ""
            thinking_text = ""
            
            for content in response.content:
                if content.type == "text":
                    analysis_text = content.text
                elif hasattr(content, 'thinking') and content.thinking:
                    thinking_text = content.thinking
            
            result = {
                "provider": "anthropic",
                "model": self.model,
                "objective": objective,
                "analysis": analysis_text,
                "tokens_used": response.usage.input_tokens + response.usage.output_tokens,
                "success": True
            }
            
            # Include thinking if available
            if thinking_text:
                result["thinking"] = thinking_text
                result["thinking_tokens"] = getattr(response.usage, 'thinking_tokens', 0)
                
            return result
            
        except Exception as e:
            logger.error("Anthropic analysis failed", error=str(e))
            raise
    
    async def _analyze_with_openai(self, 
                                 image_data: str,
                                 objective: str,
                                 system_prompt: Optional[str],
                                 media_type: str = "image/png") -> Dict[str, Any]:
        """Analyze image using OpenAI GPT-4V"""
        if system_prompt is None:
            system_prompt = "You are an expert computer vision AI assistant. Analyze the provided screenshot and provide detailed, accurate observations based on the given objective."
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                max_tokens=self.max_tokens,
                messages=[
                    {
                        "role": "system",
                        "content": system_prompt
                    },
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": f"Objective: {objective}\n\nPlease analyze this screenshot and provide detailed observations."
                            },
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/png;base64,{image_data}"
                                }
                            }
                        ]
                    }
                ]
            )
            
            analysis_text = response.choices[0].message.content
            
            return {
                "provider": "openai",
                "model": self.model,
                "objective": objective,
                "analysis": analysis_text,
                "tokens_used": response.usage.total_tokens,
                "success": True
            }
            
        except Exception as e:
            logger.error("OpenAI analysis failed", error=str(e))
            raise
    
    async def find_elements(self, 
                          image_path: str,
                          element_type: str,
                          description: Optional[str] = None) -> Dict[str, Any]:
        """
        Find specific UI elements in a screenshot
        
        Args:
            image_path: Path to screenshot
            element_type: Type of element (button, text, icon, etc.)
            description: Additional description of the element
            
        Returns:
            Information about found elements including coordinates
        """
        objective = f"Find all {element_type} elements in this screenshot."
        if description:
            objective += f" Specifically look for: {description}"
        objective += " For each element found, provide its approximate pixel coordinates (x, y) and describe what it is."
        
        system_prompt = """You are a UI element detection specialist. Analyze the screenshot and identify the requested elements with their approximate coordinates. 

For each element found, respond in this format:
- Element: [description]
- Type: [element_type]  
- Coordinates: (x, y)
- Confidence: [high/medium/low]

Be as precise as possible with coordinates. Use the center point of each element."""

        return await self.analyze_screenshot(image_path, objective, system_prompt)
    
    async def detect_changes(self, 
                           before_image: str,
                           after_image: str) -> Dict[str, Any]:
        """
        Detect changes between two screenshots
        
        Args:
            before_image: Path to first screenshot
            after_image: Path to second screenshot
            
        Returns:
            Analysis of changes detected
        """
        # Note: This is a simplified version - full implementation would use both images
        objective = "Compare these two screenshots and describe any changes, differences, or new elements that have appeared."
        
        system_prompt = """You are a change detection specialist. Analyze the provided screenshots and identify:
1. New elements that have appeared
2. Elements that have disappeared  
3. Elements that have moved
4. Changes in text or content
5. Changes in colors or visual appearance

Be specific about what changed and where."""

        # For now, analyze the after image with context about change detection
        return await self.analyze_screenshot(after_image, objective, system_prompt)
    
    async def get_computer_action(self, 
                                image_path: str,
                                task: str,
                                screen_width: int = 1024,
                                screen_height: int = 768,
                                previous_actions: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Get next computer action using Anthropic's computer-use tools (Claude 3.7+)
        
        Args:
            image_path: Path to current screenshot
            task: Task to complete
            screen_width: Screen width for computer tool
            screen_height: Screen height for computer tool  
            previous_actions: List of previous actions taken
            
        Returns:
            Next action to take with tool use format
        """
        if self.provider != "anthropic":
            raise ValueError("Computer-use tools only available with Anthropic provider")
            
        try:
            # Read and encode image
            with open(image_path, "rb") as f:
                image_data = base64.b64encode(f.read()).decode("utf-8")
            
            # Prepare context about previous actions
            context = f"Task: {task}\n\n"
            if previous_actions:
                context += f"Previous actions taken:\n"
                for i, action in enumerate(previous_actions, 1):
                    context += f"{i}. {action}\n"
                context += "\n"
            
            # Prepare thinking parameter
            thinking_param = None
            if self.enable_thinking and "3-7" in self.model:
                thinking_param = {
                    "type": "enabled", 
                    "budget_tokens": self.thinking_budget
                }
            
            # System prompt optimized for computer use
            system_prompt = """You are an expert computer automation assistant. You can see the current screen and control the computer using the available tools.

Your goal is to complete the given task step by step. Analyze the screenshot carefully and decide the best next action.

When you need to interact with the computer:
- Use the computer tool for clicking, typing, scrolling, and taking screenshots
- Use the text_editor tool for editing files  
- Use the bash tool for command line operations

Be precise with coordinates and think through each action carefully. If you make a mistake, take a screenshot to see the current state and correct it.

Only complete the task when you are certain it has been accomplished successfully."""

            response = self.client.messages.create(
                model=self.model,
                max_tokens=self.max_tokens,
                system=system_prompt,
                tools=[
                    {
                        "type": "text_editor_20250429", 
                        "name": "str_replace_editor"
                    },
                    {
                        "type": "bash_20250124",
                        "name": "bash"
                    }
                ],
                messages=[{
                    "role": "user",
                    "content": [{
                        "type": "image",
                        "source": {
                            "type": "base64",
                            "media_type": "image/png", 
                            "data": image_data
                        }
                    }, {
                        "type": "text",
                        "text": context + "What should I do next to complete this task? Look at the current screen and decide the best action."
                    }]
                }],
                thinking=thinking_param
            )
            
            # Extract response content
            analysis_text = ""
            thinking_text = ""
            tool_calls = []
            
            for content in response.content:
                if content.type == "text":
                    analysis_text = content.text
                elif content.type == "tool_use":
                    tool_calls.append({
                        "id": content.id,
                        "name": content.name,
                        "input": content.input
                    })
                elif hasattr(content, 'thinking') and content.thinking:
                    thinking_text = content.thinking
            
            result = {
                "provider": "anthropic",
                "model": self.model,
                "task": task,
                "analysis": analysis_text,
                "tool_calls": tool_calls,
                "tokens_used": response.usage.input_tokens + response.usage.output_tokens,
                "success": True
            }
            
            # Include thinking if available
            if thinking_text:
                result["thinking"] = thinking_text
                result["thinking_tokens"] = getattr(response.usage, 'thinking_tokens', 0)
                
            return result
            
        except Exception as e:
            logger.error("Computer action failed", error=str(e), task=task)
            raise RuntimeError(f"Computer action failed: {e}")
    
    async def analyze_multiple_images(self, 
                                    image_sources: List[Union[str, Dict]],
                                    objective: str,
                                    system_prompt: Optional[str] = None) -> Dict[str, Any]:
        """
        Analyze multiple images at once (up to 100 for API)
        
        Args:
            image_sources: List of image paths, URLs, or file_ids
            objective: What to analyze across all images
            system_prompt: Custom system prompt
            
        Returns:
            Analysis results for all images
        """
        if self.provider != "anthropic":
            raise ValueError("Multi-image analysis only available with Anthropic provider")
            
        try:
            # Prepare content blocks for all images
            content_blocks = []
            
            for source in image_sources:
                if isinstance(source, str):
                    # Check if it's a URL, file path, or file_id
                    if source.startswith(('http://', 'https://')):
                        # URL image
                        content_blocks.append({
                            "type": "image",
                            "source": {
                                "type": "url",
                                "url": source
                            }
                        })
                    elif source.startswith('file_'):
                        # File ID
                        content_blocks.append({
                            "type": "image",
                            "source": {
                                "type": "file",
                                "file_id": source
                            }
                        })
                    else:
                        # Local file path - upload via Files API
                        if self.files_api:
                            upload_result = await self.files_api.upload_file(source)
                            if upload_result["success"]:
                                content_blocks.append({
                                    "type": "image",
                                    "source": {
                                        "type": "file",
                                        "file_id": upload_result["file_id"]
                                    }
                                })
                            else:
                                logger.warning("Failed to upload image", path=source)
                        else:
                            # Fallback to base64
                            with open(source, "rb") as f:
                                image_data = base64.b64encode(f.read()).decode("utf-8")
                            content_blocks.append({
                                "type": "image",
                                "source": {
                                    "type": "base64",
                                    "media_type": "image/png",
                                    "data": image_data
                                }
                            })
                elif isinstance(source, dict):
                    # Pre-formatted content block
                    content_blocks.append(source)
            
            # Add text prompt
            content_blocks.append({
                "type": "text",
                "text": f"Objective: {objective}\n\nPlease analyze these {len(image_sources)} images and provide detailed observations."
            })
            
            if system_prompt is None:
                system_prompt = f"""You are an expert computer vision AI assistant analyzing multiple images. Compare and contrast the images, noting similarities, differences, and patterns across all {len(image_sources)} images."""
            
            # Prepare thinking parameter
            thinking_param = None
            if self.enable_thinking and "3-7" in self.model:
                thinking_param = {
                    "type": "enabled",
                    "budget_tokens": self.thinking_budget
                }
            
            response = self.client.messages.create(
                model=self.model,
                max_tokens=self.max_tokens,
                system=system_prompt,
                messages=[{
                    "role": "user",
                    "content": content_blocks
                }],
                thinking=thinking_param
            )
            
            # Extract thinking and analysis content
            analysis_text = ""
            thinking_text = ""
            
            for content in response.content:
                if content.type == "text":
                    analysis_text = content.text
                elif hasattr(content, 'thinking') and content.thinking:
                    thinking_text = content.thinking
            
            result = {
                "provider": "anthropic",
                "model": self.model,
                "objective": objective,
                "image_count": len(image_sources),
                "analysis": analysis_text,
                "tokens_used": response.usage.input_tokens + response.usage.output_tokens,
                "success": True
            }
            
            # Include thinking if available
            if thinking_text:
                result["thinking"] = thinking_text
                result["thinking_tokens"] = getattr(response.usage, 'thinking_tokens', 0)
                
            return result
            
        except Exception as e:
            logger.error("Multi-image analysis failed", error=str(e))
            raise RuntimeError(f"Multi-image analysis failed: {e}")
    
    async def analyze_document(self,
                             document_path: str,
                             objective: str,
                             title: Optional[str] = None,
                             context: Optional[str] = None,
                             enable_citations: bool = True) -> Dict[str, Any]:
        """
        Analyze a PDF or text document using Files API
        
        Args:
            document_path: Path to PDF or text file
            objective: What to analyze in the document
            title: Optional document title
            context: Optional context about the document
            enable_citations: Enable citation generation
            
        Returns:
            Document analysis results
        """
        if self.provider != "anthropic":
            raise ValueError("Document analysis only available with Anthropic provider")
            
        if not self.files_api:
            raise RuntimeError("Files API not initialized")
        
        try:
            # Upload document
            upload_result = await self.files_api.upload_file(document_path)
            
            if not upload_result["success"]:
                raise RuntimeError(f"Document upload failed: {upload_result['error']}")
            
            file_id = upload_result["file_id"]
            
            # Create document content block
            document_block = self.files_api.create_document_content_block(
                file_id=file_id,
                title=title,
                context=context,
                enable_citations=enable_citations
            )
            
            # Prepare thinking parameter
            thinking_param = None
            if self.enable_thinking and "3-7" in self.model:
                thinking_param = {
                    "type": "enabled",
                    "budget_tokens": self.thinking_budget
                }
            
            system_prompt = """You are an expert document analysis AI. Analyze the provided document thoroughly and provide detailed insights based on the given objective. If citations are enabled, include specific references to relevant sections."""
            
            response = self.client.messages.create(
                model=self.model,
                max_tokens=self.max_tokens,
                system=system_prompt,
                messages=[{
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": f"Objective: {objective}\n\nPlease analyze this document and provide detailed observations."
                        },
                        document_block
                    ]
                }],
                thinking=thinking_param
            )
            
            # Extract response content
            analysis_text = ""
            thinking_text = ""
            citations = []
            
            for content in response.content:
                if content.type == "text":
                    analysis_text = content.text
                elif hasattr(content, 'thinking') and content.thinking:
                    thinking_text = content.thinking
                # Extract citations if available
                # Note: Citation format may vary - this is a placeholder
            
            result = {
                "provider": "anthropic",
                "model": self.model,
                "objective": objective,
                "document_path": document_path,
                "file_id": file_id,
                "analysis": analysis_text,
                "tokens_used": response.usage.input_tokens + response.usage.output_tokens,
                "success": True
            }
            
            # Include thinking if available
            if thinking_text:
                result["thinking"] = thinking_text
                result["thinking_tokens"] = getattr(response.usage, 'thinking_tokens', 0)
                
            if citations:
                result["citations"] = citations
                
            return result
            
        except Exception as e:
            logger.error("Document analysis failed", error=str(e))
            raise RuntimeError(f"Document analysis failed: {e}")
    
    async def compare_images(self,
                           image_paths: List[str],
                           comparison_objective: str) -> Dict[str, Any]:
        """
        Compare multiple images and identify differences/similarities
        
        Args:
            image_paths: List of image paths to compare
            comparison_objective: What to compare between images
            
        Returns:
            Comparison analysis results
        """
        objective = f"Compare and contrast these images. Focus on: {comparison_objective}"
        system_prompt = """You are an expert image comparison specialist. Analyze the provided images and identify:
1. Key similarities between the images
2. Notable differences 
3. Patterns or trends across the images
4. Specific details that stand out
5. Overall assessment based on the comparison objective

Be detailed and specific in your observations."""

        return await self.analyze_multiple_images(
            image_sources=image_paths,
            objective=objective,
            system_prompt=system_prompt
        )
    
    async def extract_text(self, image_path: str) -> Dict[str, Any]:
        """
        Extract all readable text from a screenshot
        
        Args:
            image_path: Path to screenshot
            
        Returns:
            Extracted text and locations
        """
        objective = "Extract all readable text from this screenshot. For each piece of text, provide the text content and its approximate location coordinates."
        
        system_prompt = """You are an OCR (Optical Character Recognition) specialist. Extract all visible text from the screenshot including:
- Menu items and buttons
- Window titles and labels
- File names and paths
- Dialog text and messages
- Any other readable text

For each text element, provide:
- Text: [exact text content]
- Location: (x, y) coordinates
- Context: [what type of UI element this text belongs to]"""

        return await self.analyze_screenshot(image_path, objective, system_prompt)
    
    async def get_next_action(self, 
                            image_path: str,
                            task: str,
                            previous_actions: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Determine the next action to take for completing a task
        
        Args:
            image_path: Current screenshot
            task: Task to complete
            previous_actions: List of actions already taken
            
        Returns:
            Recommended next action with coordinates and details
        """
        context = f"Task: {task}\n\n"
        if previous_actions:
            context += f"Previous actions taken:\n"
            for i, action in enumerate(previous_actions, 1):
                context += f"{i}. {action}\n"
            context += "\n"
        
        objective = context + "Based on the current screen state, what is the next action that should be taken to complete this task? Provide specific coordinates if clicking is required."
        
        system_prompt = """You are a task automation specialist. Analyze the screenshot and determine the next logical action to complete the given task.

Respond with this format:
- Action: [click/type/key_press/done]
- Target: [description of what to interact with]
- Coordinates: (x, y) [if clicking]
- Text: [if typing]
- Key: [if pressing a key]
- Reasoning: [why this action makes sense]
- Confidence: [high/medium/low]

Only recommend 'done' if the task is completely finished."""

        return await self.analyze_screenshot(image_path, objective, system_prompt)


# Convenience functions
async def analyze_image(image_path: str, 
                       objective: str,
                       provider: str = "anthropic") -> Dict[str, Any]:
    """Quick image analysis function"""
    vision = VisionAI(provider=provider)
    return await vision.analyze_screenshot(image_path, objective)

async def find_ui_elements(image_path: str, 
                          element_type: str,
                          provider: str = "anthropic") -> Dict[str, Any]:
    """Quick UI element finding function"""
    vision = VisionAI(provider=provider)
    return await vision.find_elements(image_path, element_type)