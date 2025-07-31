#!/usr/bin/env python3
"""
Desktop Vision Agent
Complete standalone desktop automation agent using vision AI
"""
import asyncio
import json
from pathlib import Path
from typing import Any, Dict, List, Optional

import structlog

from ..core.automation import Automation
from ..core.screenshot import ScreenCapture
from ..core.vision_ai import VisionAI


logger = structlog.get_logger(__name__)


class DesktopAgent:
    """Intelligent desktop automation agent with vision capabilities"""
    
    def __init__(self,
                 ai_provider: str = "anthropic",
                 ai_model: Optional[str] = None,
                 screenshot_dir: Optional[str] = None,
                 max_steps: int = 20,
                 step_delay: float = 1.0):
        """
        Initialize the desktop agent
        
        Args:
            ai_provider: AI provider for vision analysis
            ai_model: Specific model to use
            screenshot_dir: Directory for screenshots
            max_steps: Maximum steps per task
            step_delay: Delay between steps
        """
        self.max_steps = max_steps
        self.step_delay = step_delay
        
        # Initialize core components
        self.vision = VisionAI(provider=ai_provider, model=ai_model)
        self.screen = ScreenCapture(output_dir=screenshot_dir)
        self.automation = Automation(delay=step_delay)
        
        # Task tracking
        self.current_task = None
        self.step_count = 0
        self.action_history = []
        
        logger.info("Desktop agent initialized", 
                   provider=ai_provider, 
                   model=ai_model or "default")
    
    async def complete_task(self, task: str) -> Dict[str, Any]:
        """
        Complete a desktop automation task using vision AI
        
        Args:
            task: Description of the task to complete
            
        Returns:
            Task completion result with details
        """
        self.current_task = task
        self.step_count = 0
        self.action_history = []
        
        logger.info("Starting task", task=task)
        
        try:
            # Main task execution loop
            while self.step_count < self.max_steps:
                self.step_count += 1
                
                logger.info("Executing step", step=self.step_count, task=task)
                
                # Take screenshot of current state
                screenshot_path = await self.screen.take_screenshot()
                
                # Get next action from AI
                action_result = await self.vision.get_next_action(
                    screenshot_path, 
                    task,
                    self.action_history
                )
                
                # Parse and execute action
                action_executed = await self._execute_action(action_result, screenshot_path)
                
                if action_executed.get("completed", False):
                    logger.info("Task completed successfully", 
                               step=self.step_count, 
                               task=task)
                    return {
                        "success": True,
                        "task": task,
                        "steps_taken": self.step_count,
                        "action_history": self.action_history,
                        "final_screenshot": screenshot_path,
                        "message": "Task completed successfully"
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
                "error": f"Task exceeded maximum {self.max_steps} steps",
                "message": "Task incomplete - too many steps required"
            }
            
        except Exception as e:
            logger.error("Task execution failed", error=str(e), task=task)
            return {
                "success": False,
                "task": task,
                "steps_taken": self.step_count,
                "action_history": self.action_history,
                "error": str(e),
                "message": f"Task failed: {e}"
            }
    
    async def _execute_action(self, action_result: Dict[str, Any], screenshot_path: str) -> Dict[str, Any]:
        """
        Parse and execute an action from the AI vision analysis
        
        Args:
            action_result: Result from vision AI analysis
            screenshot_path: Path to current screenshot
            
        Returns:
            Execution result
        """
        try:
            # Extract action from AI response
            analysis_text = action_result.get("analysis", "")
            action_info = self._parse_action_from_text(analysis_text)
            
            if not action_info:
                logger.warning("No valid action found in AI response", 
                              analysis=analysis_text[:200])
                return {"completed": False, "error": "No valid action found"}
            
            action_type = action_info.get("action", "").lower()
            
            # Record action in history
            action_record = {
                "step": self.step_count,
                "action_type": action_type,
                "action_info": action_info,
                "screenshot": screenshot_path
            }
            
            logger.info("Executing action", action_type=action_type, details=action_info)
            
            # Execute the action
            if action_type == "click":
                x, y = action_info.get("coordinates", (0, 0))
                await self.automation.click_at(x, y)
                action_record["coordinates"] = (x, y)
                
            elif action_type == "double_click":
                x, y = action_info.get("coordinates", (0, 0))
                await self.automation.double_click_at(x, y)
                action_record["coordinates"] = (x, y)
                
            elif action_type == "right_click":
                x, y = action_info.get("coordinates", (0, 0))
                await self.automation.click_at(x, y, button="right")
                action_record["coordinates"] = (x, y)
                
            elif action_type == "type" or action_type == "type_text":
                text = action_info.get("text", "")
                await self.automation.type_text(text)
                action_record["text"] = text
                
            elif action_type == "key_press" or action_type == "press_key":
                key = action_info.get("key", "")
                await self.automation.press_key(key)
                action_record["key"] = key
                
            elif action_type == "key_combo":
                keys = action_info.get("keys", [])
                await self.automation.send_key_combo(keys)
                action_record["keys"] = keys
                
            elif action_type == "drag":
                start_x, start_y = action_info.get("start_coordinates", (0, 0))
                end_x, end_y = action_info.get("end_coordinates", (0, 0))
                await self.automation.drag_to(start_x, start_y, end_x, end_y)
                action_record["start"] = (start_x, start_y)
                action_record["end"] = (end_x, end_y)
                
            elif action_type == "done" or action_type == "complete":
                action_record["completed"] = True
                self.action_history.append(action_record)
                return {"completed": True, "message": action_info.get("message", "Task completed")}
                
            elif action_type == "wait":
                duration = action_info.get("duration", 1.0)
                await asyncio.sleep(duration)
                action_record["duration"] = duration
                
            else:
                logger.warning("Unknown action type", action_type=action_type)
                action_record["error"] = f"Unknown action type: {action_type}"
            
            # Add to action history
            self.action_history.append(action_record)
            
            return {"completed": False, "action_executed": action_type}
            
        except Exception as e:
            logger.error("Action execution failed", error=str(e), action_result=action_result)
            error_record = {
                "step": self.step_count,
                "error": str(e),
                "screenshot": screenshot_path
            }
            self.action_history.append(error_record)
            return {"completed": False, "error": str(e)}
    
    def _parse_action_from_text(self, analysis_text: str) -> Optional[Dict[str, Any]]:
        """
        Parse action information from AI analysis text
        
        Args:
            analysis_text: Raw text from AI analysis
            
        Returns:
            Parsed action information
        """
        try:
            # Look for JSON in the response
            start = analysis_text.find('{')
            end = analysis_text.rfind('}') + 1
            
            if start >= 0 and end > start:
                json_text = analysis_text[start:end]
                try:
                    return json.loads(json_text)
                except json.JSONDecodeError:
                    pass
            
            # Fallback: parse structured text format
            action_info = {}
            lines = analysis_text.split('\n')
            
            for line in lines:
                line = line.strip()
                if not line or line.startswith('#'):
                    continue
                    
                if line.lower().startswith('- action:'):
                    action_info['action'] = line.split(':', 1)[1].strip()
                elif line.lower().startswith('- target:'):
                    action_info['target'] = line.split(':', 1)[1].strip()
                elif line.lower().startswith('- coordinates:'):
                    coords_text = line.split(':', 1)[1].strip()
                    # Parse (x, y) format
                    if '(' in coords_text and ')' in coords_text:
                        coords_text = coords_text.strip('()')
                        try:
                            x, y = map(int, coords_text.split(','))
                            action_info['coordinates'] = (x, y)
                        except (ValueError, TypeError):
                            pass
                elif line.lower().startswith('- text:'):
                    action_info['text'] = line.split(':', 1)[1].strip()
                elif line.lower().startswith('- key:'):
                    action_info['key'] = line.split(':', 1)[1].strip()
                elif line.lower().startswith('- keys:'):
                    keys_text = line.split(':', 1)[1].strip()
                    action_info['keys'] = [k.strip() for k in keys_text.split(',')]
                elif line.lower().startswith('- reasoning:'):
                    action_info['reasoning'] = line.split(':', 1)[1].strip()
                elif line.lower().startswith('- confidence:'):
                    action_info['confidence'] = line.split(':', 1)[1].strip()
                elif line.lower().startswith('- message:'):
                    action_info['message'] = line.split(':', 1)[1].strip()
            
            return action_info if action_info else None
            
        except Exception as e:
            logger.error("Failed to parse action", error=str(e), text=analysis_text[:200])
            return None
    
    async def find_and_click(self, element_description: str) -> Dict[str, Any]:
        """
        Find a UI element and click on it
        
        Args:
            element_description: Description of the element to find
            
        Returns:
            Click result
        """
        try:
            # Take screenshot
            screenshot_path = await self.screen.take_screenshot()
            
            # Find the element
            result = await self.vision.find_elements(
                screenshot_path, 
                "button", 
                element_description
            )
            
            # Parse coordinates from analysis
            analysis = result.get("analysis", "")
            coordinates = self._extract_coordinates_from_text(analysis)
            
            if coordinates:
                x, y = coordinates
                await self.automation.click_at(x, y)
                
                return {
                    "success": True,
                    "element": element_description,
                    "coordinates": coordinates,
                    "screenshot": screenshot_path
                }
            else:
                return {
                    "success": False,
                    "element": element_description,
                    "error": "Element not found or coordinates not detected",
                    "screenshot": screenshot_path
                }
                
        except Exception as e:
            logger.error("Find and click failed", error=str(e), element=element_description)
            return {
                "success": False,
                "element": element_description,
                "error": str(e)
            }
    
    def _extract_coordinates_from_text(self, text: str) -> Optional[tuple]:
        """Extract (x, y) coordinates from text"""
        import re
        
        # Look for coordinate patterns like (123, 456) or 123, 456
        patterns = [
            r'\((\d+),\s*(\d+)\)',  # (x, y)
            r'(\d+),\s*(\d+)',      # x, y
            r'x:\s*(\d+).*?y:\s*(\d+)',  # x: 123 y: 456
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, text)
            if matches:
                try:
                    x, y = map(int, matches[0])
                    return (x, y)
                except (ValueError, IndexError):
                    continue
        
        return None
    
    async def take_screenshot_with_analysis(self, objective: str) -> Dict[str, Any]:
        """
        Take screenshot and analyze it for a specific objective
        
        Args:
            objective: What to analyze in the screenshot
            
        Returns:
            Screenshot and analysis results
        """
        try:
            screenshot_path = await self.screen.take_screenshot()
            analysis = await self.vision.analyze_screenshot(screenshot_path, objective)
            
            return {
                "success": True,
                "screenshot_path": screenshot_path,
                "analysis": analysis,
                "objective": objective
            }
            
        except Exception as e:
            logger.error("Screenshot analysis failed", error=str(e), objective=objective)
            return {
                "success": False,
                "error": str(e),
                "objective": objective
            }
    
    def get_task_status(self) -> Dict[str, Any]:
        """Get current task status"""
        return {
            "current_task": self.current_task,
            "step_count": self.step_count,
            "max_steps": self.max_steps,
            "action_history": self.action_history[-5:],  # Last 5 actions
            "total_actions": len(self.action_history)
        }


# Convenience function for quick tasks
async def complete_desktop_task(task: str, 
                              ai_provider: str = "anthropic",
                              max_steps: int = 15) -> Dict[str, Any]:
    """
    Quick function to complete a desktop task
    
    Args:
        task: Task description
        ai_provider: AI provider to use
        max_steps: Maximum steps allowed
        
    Returns:
        Task completion result
    """
    agent = DesktopAgent(ai_provider=ai_provider, max_steps=max_steps)
    return await agent.complete_task(task)