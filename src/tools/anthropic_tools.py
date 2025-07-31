#!/usr/bin/env python3
"""
Anthropic Tools Integration
Supports text editor, web search, and code execution tools
"""
import asyncio
import json
from typing import Any, Dict, List, Optional

import structlog
from anthropic import Anthropic


logger = structlog.get_logger(__name__)


class AnthropicTools:
    """Integration with Anthropic's built-in tools"""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize Anthropic tools
        
        Args:
            api_key: Anthropic API key (default: from environment)
        """
        self.client = Anthropic(api_key=api_key)
        logger.info("Anthropic tools initialized")
    
    def get_text_editor_tool(self) -> Dict[str, Any]:
        """Get text editor tool definition"""
        return {
            "type": "text_editor_20250124",
            "name": "str_replace_editor"
        }
    
    def get_web_search_tool(self) -> Dict[str, Any]:
        """Get web search tool definition"""
        return {
            "type": "web_search_20250124", 
            "name": "web_search"
        }
    
    def get_code_execution_tool(self) -> Dict[str, Any]:
        """Get code execution tool definition"""
        return {
            "type": "code_execution_20250124",
            "name": "code_interpreter"
        }
    
    def get_computer_tool(self, width: int = 1024, height: int = 768) -> Dict[str, Any]:
        """Get computer use tool definition"""
        return {
            "type": "computer_20250124",
            "name": "computer", 
            "display_width_px": width,
            "display_height_px": height,
            "display_number": 1
        }
    
    async def execute_with_tools(self,
                                task: str,
                                tools: List[str] = None,
                                max_tokens: int = 4096,
                                enable_thinking: bool = True,
                                thinking_budget: int = 1024,
                                screen_width: int = 1024,
                                screen_height: int = 768) -> Dict[str, Any]:
        """
        Execute a task using specified Anthropic tools
        
        Args:
            task: Task description
            tools: List of tools to enable (text_editor, web_search, code_execution, computer)
            max_tokens: Maximum response tokens
            enable_thinking: Enable thinking mode
            thinking_budget: Thinking token budget
            screen_width: Screen width for computer tool
            screen_height: Screen height for computer tool
            
        Returns:
            Task execution results with tool outputs
        """
        if tools is None:
            tools = ["text_editor", "web_search", "code_execution", "computer"]
        
        try:
            # Build tool definitions
            tool_definitions = []
            
            if "text_editor" in tools:
                tool_definitions.append(self.get_text_editor_tool())
            
            if "web_search" in tools:
                tool_definitions.append(self.get_web_search_tool())
                
            if "code_execution" in tools:
                tool_definitions.append(self.get_code_execution_tool())
                
            if "computer" in tools:
                tool_definitions.append(self.get_computer_tool(screen_width, screen_height))
            
            # Prepare thinking parameter
            thinking_param = None
            if enable_thinking:
                thinking_param = {
                    "type": "enabled",
                    "budget_tokens": thinking_budget
                }
            
            # System prompt for multi-tool usage
            system_prompt = f"""You are an expert AI assistant with access to powerful tools. Complete the given task using the available tools effectively.

Available tools: {', '.join(tools)}

Guidelines:
- Use text_editor for file operations and code editing
- Use web_search for finding current information online
- Use code_execution for running code, data analysis, and computations
- Use computer for desktop automation and GUI interactions
- Combine tools when needed for complex workflows
- Take screenshots with computer tool to see current state
- Be methodical and verify your actions

Complete the task step by step, using tools as needed."""

            logger.info("Executing task with tools", task=task, tools=tools)
            
            response = self.client.messages.create(
                model="claude-3-7-sonnet-20250219",
                max_tokens=max_tokens,
                system=system_prompt,
                tools=tool_definitions,
                messages=[{
                    "role": "user",
                    "content": task
                }],
                thinking=thinking_param
            )
            
            # Extract response content
            text_response = ""
            thinking_text = ""
            tool_calls = []
            
            for content in response.content:
                if content.type == "text":
                    text_response = content.text
                elif content.type == "tool_use":
                    tool_calls.append({
                        "id": content.id,
                        "name": content.name,
                        "input": content.input
                    })
                elif hasattr(content, 'thinking') and content.thinking:
                    thinking_text = content.thinking
            
            result = {
                "success": True,
                "task": task,
                "tools_used": tools,
                "response": text_response,
                "tool_calls": tool_calls,
                "tokens_used": response.usage.input_tokens + response.usage.output_tokens
            }
            
            # Include thinking if available
            if thinking_text:
                result["thinking"] = thinking_text
                result["thinking_tokens"] = getattr(response.usage, 'thinking_tokens', 0)
            
            logger.info("Task completed with tools", 
                       task=task,
                       tool_calls_count=len(tool_calls))
            
            return result
            
        except Exception as e:
            logger.error("Tool execution failed", error=str(e), task=task)
            return {
                "success": False,
                "error": str(e),
                "task": task,
                "tools_used": tools
            }
    
    async def search_and_analyze(self, 
                               query: str,
                               analysis_prompt: str = None) -> Dict[str, Any]:
        """
        Search the web and analyze results
        
        Args:
            query: Search query
            analysis_prompt: How to analyze the search results
            
        Returns:
            Search results and analysis
        """
        if analysis_prompt is None:
            analysis_prompt = "Summarize the key findings and provide insights"
        
        task = f"""
        Search for: {query}
        
        Then analyze the results and {analysis_prompt}.
        
        Please:
        1. Use web_search to find current information
        2. Review the search results
        3. Provide a comprehensive analysis
        """
        
        return await self.execute_with_tools(
            task=task,
            tools=["web_search"],
            max_tokens=2000
        )
    
    async def code_and_execute(self,
                             code_description: str,
                             language: str = "python") -> Dict[str, Any]:
        """
        Write and execute code
        
        Args:
            code_description: Description of what code to write
            language: Programming language
            
        Returns:
            Code execution results
        """
        task = f"""
        Write and execute {language} code to: {code_description}
        
        Please:
        1. Write clear, well-commented code
        2. Execute the code using code_execution
        3. Explain the results
        4. Handle any errors that occur
        """
        
        return await self.execute_with_tools(
            task=task,
            tools=["code_execution"],
            max_tokens=3000
        )
    
    async def edit_and_create_files(self,
                                  file_operations: str,
                                  file_paths: List[str] = None) -> Dict[str, Any]:
        """
        Edit and create files using text editor
        
        Args:
            file_operations: Description of file operations to perform
            file_paths: List of file paths to work with
            
        Returns:
            File operation results
        """
        paths_info = f"\nFiles to work with: {', '.join(file_paths)}" if file_paths else ""
        
        task = f"""
        File operations: {file_operations}{paths_info}
        
        Please:
        1. Use str_replace_editor to view/edit files as needed
        2. Make the requested changes
        3. Verify the changes are correct
        4. Provide a summary of what was done
        """
        
        return await self.execute_with_tools(
            task=task,
            tools=["text_editor"],
            max_tokens=2000
        )
    
    async def complete_workflow(self,
                              workflow_description: str,
                              required_tools: List[str] = None) -> Dict[str, Any]:
        """
        Complete a complex workflow using multiple tools
        
        Args:
            workflow_description: Description of the complete workflow
            required_tools: Specific tools required (default: all tools)
            
        Returns:
            Workflow completion results
        """
        if required_tools is None:
            required_tools = ["text_editor", "web_search", "code_execution", "computer"]
        
        task = f"""
        Complete this workflow: {workflow_description}
        
        You have access to multiple tools - use them strategically:
        - Research information with web_search
        - Write and test code with code_execution  
        - Create/edit files with str_replace_editor
        - Automate desktop tasks with computer
        
        Work through this step by step, using the most appropriate tool for each part of the workflow.
        """
        
        return await self.execute_with_tools(
            task=task,
            tools=required_tools,
            max_tokens=4000
        )


# Convenience functions
async def search_web(query: str, api_key: Optional[str] = None) -> Dict[str, Any]:
    """Quick web search function"""
    tools = AnthropicTools(api_key)
    return await tools.search_and_analyze(query)

async def execute_code(code_description: str, 
                      language: str = "python",
                      api_key: Optional[str] = None) -> Dict[str, Any]:
    """Quick code execution function"""
    tools = AnthropicTools(api_key)
    return await tools.code_and_execute(code_description, language)

async def edit_files(file_operations: str,
                    file_paths: List[str] = None,
                    api_key: Optional[str] = None) -> Dict[str, Any]:
    """Quick file editing function"""
    tools = AnthropicTools(api_key)
    return await tools.edit_and_create_files(file_operations, file_paths)