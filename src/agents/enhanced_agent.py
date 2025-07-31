#!/usr/bin/env python3
"""
Enhanced Desktop Agent with Claude 3.7 Computer-Use Tools
Uses Anthropic's latest computer-use API with thinking capability
"""
import asyncio
import json
from pathlib import Path
from typing import Any, Dict, List, Optional

import structlog

from ..core.automation import Automation
from ..core.screenshot import ScreenCapture
from ..core.vision_ai import VisionAI
try:
    from ..core.audio_ai import AudioAI, AudioSegment
except ImportError:
    AudioAI = None
    AudioSegment = None
from ..tools.anthropic_tools import AnthropicTools


logger = structlog.get_logger(__name__)


class EnhancedDesktopAgent:
    """Next-generation desktop agent using Claude 3.7 with computer-use tools"""
    
    def __init__(self,
                 ai_model: str = "claude-3-7-sonnet-20250219",
                 screenshot_dir: Optional[str] = None,
                 max_steps: int = 20,
                 step_delay: float = 1.0,
                 enable_thinking: bool = True):
        """
        Initialize the enhanced desktop agent
        
        Args:
            ai_model: AI model to use (defaults to Claude 3.7)
            screenshot_dir: Directory for screenshots
            max_steps: Maximum steps per task
            step_delay: Delay between steps
            enable_thinking: Enable thinking mode to see reasoning
        """
        self.max_steps = max_steps
        self.step_delay = step_delay
        self.enable_thinking = enable_thinking
        
        # Initialize core components
        self.vision = VisionAI(
            provider="anthropic", 
            model=ai_model,
            enable_thinking=enable_thinking,
            thinking_budget=1024
        )
        self.screen = ScreenCapture(output_dir=screenshot_dir)
        self.automation = Automation(delay=step_delay)
        self.anthropic_tools = AnthropicTools()
        
        # Initialize audio capabilities (optional)
        self.audio = None
        self.audio_enabled = False
        try:
            self.audio = AudioAI(
                use_csm=True,
                use_whisper=True,
                whisper_model="base",
                device="auto"
            )
            self.audio_enabled = True
            logger.info("Audio capabilities initialized", **self.audio.get_capabilities())
        except Exception as e:
            logger.warning("Audio initialization failed", error=str(e))
        
        # Task tracking
        self.current_task = None
        self.step_count = 0
        self.action_history = []
        self.thinking_log = []
        
        # Get screen dimensions for computer tool
        self.screen_width, self.screen_height = self.screen.get_screen_size()
        
        logger.info("Enhanced desktop agent initialized", 
                   model=ai_model, 
                   thinking=enable_thinking,
                   screen_size=f"{self.screen_width}x{self.screen_height}")
    
    async def complete_task_with_computer_use(self, task: str) -> Dict[str, Any]:
        """
        Complete a task using Anthropic's computer-use tools
        
        Args:
            task: Description of the task to complete
            
        Returns:
            Task completion result with thinking logs
        """
        self.current_task = task
        self.step_count = 0
        self.action_history = []
        self.thinking_log = []
        
        logger.info("Starting enhanced task", task=task)
        
        try:
            # Main computer-use agent loop
            messages = [{
                "role": "user",
                "content": f"Please complete this task: {task}\n\nTake a screenshot first to see the current state, then proceed step by step."
            }]
            
            while self.step_count < self.max_steps:
                self.step_count += 1
                
                logger.info("Executing enhanced step", step=self.step_count, task=task)
                
                # Take screenshot to see current state
                screenshot_path = await self.screen.take_screenshot()
                
                # Get computer action from Claude 3.7
                action_result = await self.vision.get_computer_action(
                    screenshot_path,
                    task,
                    self.screen_width,
                    self.screen_height,
                    self.action_history
                )
                
                # Log thinking if available
                if "thinking" in action_result:
                    self.thinking_log.append({
                        "step": self.step_count,
                        "thinking": action_result["thinking"],
                        "screenshot": screenshot_path
                    })
                    logger.info("Claude thinking", 
                               step=self.step_count,
                               thinking=action_result["thinking"][:200] + "...")
                
                # Execute tool calls
                task_completed = await self._execute_tool_calls(
                    action_result.get("tool_calls", []),
                    screenshot_path
                )
                
                if task_completed:
                    logger.info("Task completed successfully", 
                               step=self.step_count, 
                               task=task)
                    return {
                        "success": True,
                        "task": task,
                        "steps_taken": self.step_count,
                        "action_history": self.action_history,
                        "thinking_log": self.thinking_log,
                        "final_screenshot": screenshot_path,
                        "message": "Task completed using computer-use tools",
                        "model": "claude-3-7-sonnet-20250219"
                    }
                
                # Add delay between steps
                await asyncio.sleep(self.step_delay)
            
            # Task exceeded max steps
            logger.warning("Task exceeded max steps", 
                         max_steps=self.max_steps, 
                         task=task)
            return {
                "success": False,
                "task": task,
                "steps_taken": self.step_count,
                "action_history": self.action_history,
                "thinking_log": self.thinking_log,
                "error": f"Task exceeded maximum {self.max_steps} steps",
                "message": "Task incomplete - too many steps required"
            }
            
        except Exception as e:
            logger.error("Enhanced task execution failed", error=str(e), task=task)
            return {
                "success": False,
                "task": task,
                "steps_taken": self.step_count,
                "action_history": self.action_history,
                "thinking_log": self.thinking_log,
                "error": str(e),
                "message": f"Enhanced task failed: {e}"
            }
    
    async def _execute_tool_calls(self, tool_calls: List[Dict], screenshot_path: str) -> bool:
        """
        Execute Anthropic computer-use tool calls
        
        Args:
            tool_calls: List of tool calls from Claude
            screenshot_path: Current screenshot path
            
        Returns:
            True if task is completed, False to continue
        """
        if not tool_calls:
            # No tool calls means Claude thinks the task is done
            return True
        
        for tool_call in tool_calls:
            tool_name = tool_call.get("name")
            tool_input = tool_call.get("input", {})
            
            action_record = {
                "step": self.step_count,
                "tool": tool_name,
                "input": tool_input,
                "screenshot": screenshot_path
            }
            
            try:
                logger.info("Executing tool call", 
                           tool=tool_name, 
                           input=tool_input)
                
                if tool_name == "computer":
                    await self._execute_computer_tool(tool_input, action_record)
                    
                elif tool_name == "str_replace_editor":
                    await self._execute_text_editor_tool(tool_input, action_record)
                    
                elif tool_name == "bash":
                    await self._execute_bash_tool(tool_input, action_record)
                    
                else:
                    logger.warning("Unknown tool", tool=tool_name)
                    action_record["error"] = f"Unknown tool: {tool_name}"
                
            except Exception as e:
                logger.error("Tool execution failed", 
                           tool=tool_name, 
                           error=str(e))
                action_record["error"] = str(e)
            
            # Add to action history
            self.action_history.append(action_record)
        
        return False  # Continue with next step
    
    async def _execute_computer_tool(self, tool_input: Dict, action_record: Dict) -> None:
        """Execute computer tool actions (click, type, scroll, screenshot)"""
        action = tool_input.get("action")
        
        if action == "screenshot":
            # Take a new screenshot
            screenshot_path = await self.screen.take_screenshot()
            action_record["result"] = f"Screenshot taken: {screenshot_path}"
            
        elif action == "left_click":
            coordinate = tool_input.get("coordinate", [0, 0])
            x, y = coordinate
            await self.automation.click_at(x, y, button="left")
            action_record["result"] = f"Left clicked at ({x}, {y})"
            action_record["coordinates"] = (x, y)
            
        elif action == "right_click":
            coordinate = tool_input.get("coordinate", [0, 0])
            x, y = coordinate
            await self.automation.click_at(x, y, button="right")
            action_record["result"] = f"Right clicked at ({x}, {y})"
            action_record["coordinates"] = (x, y)
            
        elif action == "double_click":
            coordinate = tool_input.get("coordinate", [0, 0])
            x, y = coordinate
            await self.automation.double_click_at(x, y)
            action_record["result"] = f"Double clicked at ({x}, {y})"
            action_record["coordinates"] = (x, y)
            
        elif action == "middle_click":
            coordinate = tool_input.get("coordinate", [0, 0])
            x, y = coordinate
            await self.automation.click_at(x, y, button="middle")
            action_record["result"] = f"Middle clicked at ({x}, {y})"
            action_record["coordinates"] = (x, y)
            
        elif action == "type":
            text = tool_input.get("text", "")
            await self.automation.type_text(text)
            action_record["result"] = f"Typed: '{text}'"
            action_record["text"] = text
            
        elif action == "key":
            key = tool_input.get("key", "")
            await self.automation.press_key(key)
            action_record["result"] = f"Pressed key: {key}"
            action_record["key"] = key
            
        elif action == "scroll":
            coordinate = tool_input.get("coordinate", [0, 0])
            scroll_direction = tool_input.get("scroll_direction", "down")
            scroll_amount = tool_input.get("scroll_amount", 3)
            
            # Convert to our automation system
            x, y = coordinate
            # Note: Our automation system doesn't have scroll yet, 
            # this would need to be implemented
            action_record["result"] = f"Scroll {scroll_direction} {scroll_amount} at ({x}, {y})"
            action_record["coordinates"] = (x, y)
            
        elif action == "drag":
            startCoordinate = tool_input.get("startCoordinate", [0, 0])
            endCoordinate = tool_input.get("endCoordinate", [0, 0])
            start_x, start_y = startCoordinate
            end_x, end_y = endCoordinate
            
            await self.automation.drag_to(start_x, start_y, end_x, end_y)
            action_record["result"] = f"Dragged from ({start_x}, {start_y}) to ({end_x}, {end_y})"
            action_record["start"] = (start_x, start_y)
            action_record["end"] = (end_x, end_y)
            
        else:
            action_record["error"] = f"Unknown computer action: {action}"
    
    async def _execute_text_editor_tool(self, tool_input: Dict, action_record: Dict) -> None:
        """Execute text editor tool actions"""
        command = tool_input.get("command")
        
        if command == "str_replace":
            # This would integrate with our file operations
            old_str = tool_input.get("old_str", "")
            new_str = tool_input.get("new_str", "")
            action_record["result"] = f"Text replace: '{old_str}' -> '{new_str}'"
            
        elif command == "create":
            file_text = tool_input.get("file_text", "")
            path = tool_input.get("path", "")
            action_record["result"] = f"Created file: {path}"
            
        elif command == "view":
            path = tool_input.get("path", "")
            action_record["result"] = f"Viewed file: {path}"
            
        else:
            action_record["error"] = f"Unknown text editor command: {command}"
    
    async def _execute_bash_tool(self, tool_input: Dict, action_record: Dict) -> None:
        """Execute bash tool actions"""
        command = tool_input.get("command", "")
        
        # For safety, we'll just log the command rather than execute it
        # In a production system, you'd want proper sandboxing
        action_record["result"] = f"Bash command (logged only): {command}"
        action_record["command"] = command
    
    async def take_screenshot_with_thinking(self, objective: str) -> Dict[str, Any]:
        """
        Take screenshot and analyze with thinking enabled
        
        Args:
            objective: What to analyze in the screenshot
            
        Returns:
            Screenshot and analysis with thinking process
        """
        try:
            screenshot_path = await self.screen.take_screenshot()
            analysis = await self.vision.analyze_screenshot(screenshot_path, objective)
            
            result = {
                "success": True,
                "screenshot_path": screenshot_path,
                "analysis": analysis.get("analysis", ""),
                "objective": objective,
                "model": self.vision.model
            }
            
            # Include thinking if available
            if "thinking" in analysis:
                result["thinking"] = analysis["thinking"]
                result["thinking_tokens"] = analysis.get("thinking_tokens", 0)
            
            return result
            
        except Exception as e:
            logger.error("Screenshot with thinking failed", error=str(e), objective=objective)
            return {
                "success": False,
                "error": str(e),
                "objective": objective
            }
    
    def get_thinking_summary(self) -> Dict[str, Any]:
        """Get summary of Claude's thinking process during task execution"""
        return {
            "total_thinking_steps": len(self.thinking_log),
            "thinking_log": self.thinking_log,
            "current_task": self.current_task,
            "steps_completed": self.step_count,
            "model": self.vision.model,
            "thinking_enabled": self.enable_thinking
        }
    
    async def complete_workflow_with_all_tools(self, workflow_description: str) -> Dict[str, Any]:
        """
        Complete a complex workflow using all available Anthropic tools
        
        Args:
            workflow_description: Description of the workflow to complete
            
        Returns:
            Workflow completion results
        """
        try:
            result = await self.anthropic_tools.complete_workflow(
                workflow_description=workflow_description,
                required_tools=["text_editor", "web_search", "code_execution", "computer"]
            )
            
            # Add to action history
            if result["success"]:
                self.action_history.append({
                    "step": len(self.action_history) + 1,
                    "action_type": "multi_tool_workflow",
                    "workflow": workflow_description,
                    "tools_used": result.get("tools_used", []),
                    "result": result.get("response", ""),
                    "tool_calls": len(result.get("tool_calls", []))
                })
                
                # Add thinking to log if available
                if "thinking" in result:
                    self.thinking_log.append({
                        "step": len(self.thinking_log) + 1,
                        "thinking": result["thinking"],
                        "workflow": workflow_description
                    })
            
            return result
            
        except Exception as e:
            logger.error("Multi-tool workflow failed", error=str(e))
            return {
                "success": False,
                "error": str(e),
                "workflow": workflow_description
            }
    
    async def search_and_automate(self, 
                                search_query: str,
                                automation_task: str) -> Dict[str, Any]:
        """
        Search for information and then automate based on findings
        
        Args:
            search_query: What to search for
            automation_task: What to automate based on search results
            
        Returns:
            Combined search and automation results
        """
        workflow = f"""
        1. Search for: {search_query}
        2. Analyze the search results
        3. Use the findings to: {automation_task}
        4. Take a screenshot to verify the automation worked
        
        Combine web search with computer automation to complete this task.
        """
        
        return await self.complete_workflow_with_all_tools(workflow)
    
    async def code_analyze_automate(self,
                                  analysis_task: str,
                                  automation_goal: str) -> Dict[str, Any]:
        """
        Use code execution for analysis and then automate based on results
        
        Args:
            analysis_task: What to analyze with code
            automation_goal: What to automate based on analysis
            
        Returns:
            Combined analysis and automation results
        """
        workflow = f"""
        1. Write and execute code to: {analysis_task}
        2. Analyze the results and insights
        3. Based on the analysis, automate: {automation_goal}
        4. Take a screenshot to verify the automation
        
        Use code_execution for analysis and computer tool for automation.
        """
        
        return await self.complete_workflow_with_all_tools(workflow)
    
    async def research_document_automate(self,
                                       research_topic: str,
                                       document_creation: str,
                                       automation_task: str) -> Dict[str, Any]:
        """
        Research, create documents, and automate - full workflow
        
        Args:
            research_topic: What to research
            document_creation: What document to create
            automation_task: What to automate with the document
            
        Returns:
            Complete workflow results
        """
        workflow = f"""
        Complete workflow:
        1. Research: {research_topic}
        2. Create document: {document_creation}
        3. Automate: {automation_task}
        
        Use all available tools:
        - web_search for research
        - str_replace_editor for document creation
        - code_execution for any data processing
        - computer for desktop automation
        
        Work through this systematically, building on each step.
        """
        
        return await self.complete_workflow_with_all_tools(workflow)
    
    # Audio-enhanced workflows
    async def transcribe_and_automate(self, 
                                    audio_path: str,
                                    automation_task: Optional[str] = None) -> Dict[str, Any]:
        """
        Transcribe audio and optionally automate based on content
        
        Args:
            audio_path: Path to audio file to transcribe
            automation_task: Optional automation task based on transcription
            
        Returns:
            Transcription and automation results
        """
        if not self.audio_enabled:
            return {
                "success": False,
                "error": "Audio capabilities not available"
            }
        
        try:
            # Transcribe audio
            transcription = await self.audio.transcribe_audio(audio_path)
            
            result = {
                "success": True,
                "transcription": transcription,
                "audio_path": audio_path
            }
            
            # If automation task specified, use transcription
            if automation_task:
                workflow = f"""
                Based on this transcribed audio content: "{transcription['text']}"
                
                Please: {automation_task}
                
                Use the transcribed text as context for the automation task.
                """
                
                automation_result = await self.complete_workflow_with_all_tools(workflow)
                result["automation"] = automation_result
                
            return result
            
        except Exception as e:
            logger.error("Audio transcription and automation failed", error=str(e))
            return {
                "success": False,
                "error": str(e),
                "audio_path": audio_path
            }
    
    async def voice_controlled_automation(self, 
                                        audio_command_path: str,
                                        context: Optional[List[AudioSegment]] = None) -> Dict[str, Any]:
        """
        Execute automation based on voice commands
        
        Args:
            audio_command_path: Path to audio command
            context: Previous audio conversation context
            
        Returns:
            Voice command execution results
        """
        if not self.audio_enabled:
            return {
                "success": False,
                "error": "Audio capabilities not available"
            }
        
        try:
            # Transcribe the voice command
            transcription = await self.audio.transcribe_audio(audio_command_path)
            command_text = transcription["text"]
            
            logger.info("Processing voice command", command=command_text)
            
            # Execute the command using computer-use tools
            result = await self.complete_task_with_computer_use(
                f"Execute this voice command: {command_text}"
            )
            
            # Add audio context
            result["voice_command"] = {
                "text": command_text,
                "audio_path": audio_command_path,
                "confidence": transcription.get("confidence", 0.0),
                "language": transcription.get("language", "unknown")
            }
            
            return result
            
        except Exception as e:
            logger.error("Voice-controlled automation failed", error=str(e))
            return {
                "success": False,
                "error": str(e),
                "audio_path": audio_command_path
            }
    
    async def generate_response_audio(self, 
                                    text_response: str,
                                    speaker_id: int = 1,
                                    context: Optional[List[AudioSegment]] = None,
                                    output_path: Optional[str] = None) -> Dict[str, Any]:
        """
        Generate audio response using Sesame AI CSM
        
        Args:
            text_response: Text to convert to speech
            speaker_id: Speaker identity for the response
            context: Conversation context for voice consistency
            output_path: Optional output file path
            
        Returns:
            Audio generation results
        """
        if not self.audio_enabled or not self.audio.use_csm:
            return {
                "success": False,
                "error": "CSM speech generation not available"
            }
        
        try:
            audio_path = await self.audio.generate_speech(
                text=text_response,
                speaker_id=speaker_id,
                context=context,
                output_path=output_path
            )
            
            return {
                "success": True,
                "audio_path": audio_path,
                "text": text_response,
                "speaker_id": speaker_id,
                "sample_rate": self.audio.csm_generator.sample_rate
            }
            
        except Exception as e:
            logger.error("Audio response generation failed", error=str(e))
            return {
                "success": False,
                "error": str(e),
                "text": text_response
            }
    
    async def multimodal_conversation_turn(self,
                                         user_audio_path: str,
                                         screenshot_context: bool = True,
                                         context: Optional[List[AudioSegment]] = None) -> Dict[str, Any]:
        """
        Complete multimodal conversation turn with audio, vision, and automation
        
        Args:
            user_audio_path: Path to user's audio input
            screenshot_context: Include current screen in response
            context: Previous conversation context
            
        Returns:
            Complete multimodal conversation results
        """
        if not self.audio_enabled:
            return {
                "success": False,
                "error": "Audio capabilities not available"
            }
        
        try:
            # Transcribe user input
            transcription = await self.audio.transcribe_audio(user_audio_path)
            user_text = transcription["text"]
            
            logger.info("Multimodal conversation turn", user_input=user_text)
            
            # Optionally take screenshot for visual context
            screenshot_path = None
            if screenshot_context:
                screenshot_path = await self.screen.take_screenshot()
            
            # Generate context-aware response using vision + audio
            prompt = f"User said: '{user_text}'"
            if screenshot_path:
                prompt += f"\n\nCurrent screen context is shown in the screenshot."
                analysis = await self.vision.analyze_screenshot(
                    screenshot_path, 
                    f"Analyze what's on screen and respond to user: {user_text}"
                )
                response_text = analysis.get("analysis", f"I heard: {user_text}")
            else:
                response_text = f"I understand you said: {user_text}. How can I help?"
            
            # Generate audio response
            audio_response = await self.generate_response_audio(
                text_response=response_text,
                context=context
            )
            
            # Update conversation context
            user_segment = await self.audio.load_audio_segment(
                user_audio_path, 
                speaker_id=0, 
                text=user_text
            )
            
            updated_context = (context or []) + [user_segment]
            
            if audio_response["success"]:
                assistant_segment = await self.audio.load_audio_segment(
                    audio_response["audio_path"],
                    speaker_id=1,
                    text=response_text
                )
                updated_context.append(assistant_segment)
            
            return {
                "success": True,
                "user_input": {
                    "text": user_text,
                    "audio_path": user_audio_path,
                    "confidence": transcription.get("confidence", 0.0)
                },
                "response": {
                    "text": response_text,
                    "audio_path": audio_response.get("audio_path"),
                    "audio_success": audio_response["success"]
                },
                "screenshot_path": screenshot_path,
                "context": updated_context,
                "thinking": analysis.get("thinking") if screenshot_context else None
            }
            
        except Exception as e:
            logger.error("Multimodal conversation failed", error=str(e))
            return {
                "success": False,
                "error": str(e),
                "user_audio_path": user_audio_path
            }


# Convenience function for quick tasks with computer-use
async def complete_task_with_computer_use(task: str, 
                                        enable_thinking: bool = True,
                                        max_steps: int = 15) -> Dict[str, Any]:
    """
    Quick function to complete a desktop task using computer-use tools
    
    Args:
        task: Task description
        enable_thinking: Enable thinking mode
        max_steps: Maximum steps allowed
        
    Returns:
        Task completion result with thinking logs
    """
    agent = EnhancedDesktopAgent(
        enable_thinking=enable_thinking, 
        max_steps=max_steps
    )
    return await agent.complete_task_with_computer_use(task)