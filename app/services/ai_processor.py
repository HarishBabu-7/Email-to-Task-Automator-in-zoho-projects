import json
import logging
import openai
import re
import html
import hashlib
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Union
from dateutil import parser as dateparser
from pathlib import Path
from ..config import Config
import os
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

# Configure OpenAI API
openai.api_key = os.getenv('OPENAI_API_KEY')

# Constants
TASK_SCHEMA = {
    "type": "object",
    "properties": {
        "sow": {
            "type": "object",
            "properties": {
                "project_scope": {"type": "array", "items": {"type": "string"}},
                "requirements": {"type": "array", "items": {"type": "string"}},
                "deliverables": {"type": "array", "items": {"type": "string"}},
                "budget": {"type": ["string", "number", "null"]},
                "timelines": {
                    "type": ["object", "null"],
                    "properties": {
                        "start_date": {"type": "string", "format": "date"},
                        "end_date": {"type": "string", "format": "date"}
                    }
                },
                "client_instructions": {"type": "array", "items": {"type": "string"}}
            },
            "additionalProperties": False
        },
        "tasks": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "task_name": {"type": "string", "maxLength": Config.MAX_TASK_NAME_LENGTH},
                    "task_description": {"type": "string"},
                    "priority": {"type": "string", "enum": ["Low", "Medium", "High"]},
                    "start_date": {"type": ["string", "null"], "format": "date"},
                    "end_date": {"type": ["string", "null"], "format": "date"},
                    "assignees": {"type": "array", "items": {"type": "string"}},
                    "tags": {"type": "array", "items": {"type": "string"}}
                },
                "required": ["task_name", "task_description"],
                "additionalProperties": False
            }
        }
    },
    "required": ["tasks"]
}

def sanitize_text(text: str) -> str:
    """Sanitize text by removing emojis, control chars, and normalizing whitespace."""
    if not text:
        return ''
        
    # Convert to string if not already
    text = str(text)
    
    # Unescape HTML entities
    text = html.unescape(text)
    
    # Normalize whitespace
    text = re.sub(r'\s+', ' ', text).strip()
    
    # Remove emojis and other non-printable characters
    try:
        text = re.sub(r'[\U00010000-\U0010ffff]', '', text)
    except re.error:
        # Fallback for narrow Python builds
        text = re.sub(r'[\uD800-\uDBFF][\uDC00-\uDFFF]', '', text)
    
    # Remove control characters except newline and tab
    text = re.sub(r'[\x00-\x08\x0B\x0C\x0E-\x1F\x7F-\x9F]', '', text)
    
    return text

def safe_parse_json(raw: str) -> Optional[Dict]:
    """Safely parse JSON from potentially malformed strings."""
    if not raw:
        return None
        
    # Clean up the raw string
    raw = raw.strip()
    
    # Remove markdown code fences
    raw = re.sub(r'^```(?:json)?\s*', '', raw, flags=re.MULTILINE)
    raw = re.sub(r'\s*```$', '', raw, flags=re.MULTILINE)
    
    # Try direct JSON parse first
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        pass
    
    # Try to extract JSON object/array if wrapped in text
    for pattern in [r'(\{[\s\S]*\})', r'(\[[\s\S]*\])']:
        match = re.search(pattern, raw)
        if match:
            try:
                return json.loads(match.group(1))
            except json.JSONDecodeError:
                continue
    
    return None

def normalize_date(date_str: str) -> Optional[str]:
    """Normalize date string to YYYY-MM-DD format."""
    if not date_str:
        return None
        
    try:
        dt = dateparser.parse(date_str, dayfirst=False, yearfirst=True)
        return dt.strftime('%Y-%m-%d') if dt else None
    except (ValueError, TypeError):
        return None

def validate_task(task: Dict) -> Optional[Dict]:
    """Validate and clean a single task dictionary."""
    if not task or not isinstance(task, dict):
        return None
        
    # Ensure required fields
    task_name = task.get('task_name') or task.get('name')
    if not task_name:
        return None
        
    # Clean and validate fields
    clean_task = {
        'task_name': sanitize_text(task_name)[:Config.MAX_TASK_NAME_LENGTH],
        'task_description': sanitize_text(task.get('task_description', task.get('description', ''))),
        'priority': task.get('priority', 'Medium').capitalize(),
        'start_date': normalize_date(task.get('start_date')),
        'end_date': normalize_date(task.get('end_date')),
        'assignees': [str(a).strip() for a in task.get('assignees', []) if str(a).strip()],
        'tags': [str(t).strip() for t in task.get('tags', []) if str(t).strip()]
    }
    
    # Validate priority
    if clean_task['priority'] not in ['Low', 'Medium', 'High']:
        clean_task['priority'] = 'Medium'
    
    return clean_task

def extract_tasks(text: str, attachments_info: List[Dict] = None) -> Dict[str, List[Dict]]:
    """
    Extract tasks from text using OpenAI's API with strict schema validation.
    
    Args:
        text: The text to process
        attachments_info: Optional list of attachment metadata
        
    Returns:
        Dict with 'tasks' key containing list of task dicts
    """
    try:
        # Build the prompt with clear instructions
        system_prompt = """You are an AI assistant that extracts tasks and project details from text.
        
        Extract information into this exact JSON structure:
        {
          "sow": {
            "project_scope": ["point1", "point2"],
            "requirements": ["..."],
            "deliverables": ["..."],
            "budget": "string or null",
            "timelines": {"start_date":"YYYY-MM-DD", "end_date":"YYYY-MM-DD"} or null,
            "client_instructions": ["..."]
          },
          "tasks": [
            {
              "task_name": "Short name (max 80 chars)",
              "task_description": "Detailed description with bullet points",
              "priority": "Low|Medium|High",
              "start_date": "YYYY-MM-DD or null",
              "end_date": "YYYY-MM-DD or null",
              "assignees": ["email1@example.com"],
              "tags": ["sow", "urgent"]
            }
          ]
        }
        
        Rules:
        - Output ONLY valid JSON that matches this exact schema
        - If a field is missing, use null or empty array
        - No markdown, no explanations, no code fences
        - Task names must be under 80 characters
        - Dates must be in YYYY-MM-DD format or null
        - Priorities must be one of: Low, Medium, High
        - If no tasks found, return {"tasks": []}
        - Clean and sanitize all text fields
        """
        
        user_prompt = f"Extract tasks and project details from this text:\n\n{text}"
        
        # Call OpenAI API
        response = openai.ChatCompletion.create(
            model=Config.OPENAI_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.3,
            max_tokens=2000
        )
        
        content = response.choices[0].message.content
        logger.info(f"Raw AI response: {content[:500]}...")  # Log first 500 chars
        
        # Parse and validate the response
        parsed = safe_parse_json(content)
        if not parsed or not isinstance(parsed, dict):
            logger.error("Failed to parse AI response as JSON")
            return {"tasks": []}
            
        # Ensure we have a tasks list
        tasks = parsed.get("tasks", [])
        if not isinstance(tasks, list):
            tasks = []
            
        # Process and validate each task
        valid_tasks = []
        for task in tasks:
            clean_task = validate_task(task)
            if clean_task and clean_task.get('task_name'):
                valid_tasks.append(clean_task)
        
        # Process SOW information if present
        sow_data = parsed.get("sow", {})
        if sow_data and isinstance(sow_data, dict):
            # Convert SOW to markdown for task descriptions
            sow_markdown = []
            for section in ['project_scope', 'requirements', 'deliverables', 'client_instructions']:
                items = sow_data.get(section, [])
                if items and isinstance(items, list):
                    section_title = section.replace('_', ' ').title()
                    section_items = [f"- {item}" for item in items if item]
                    if section_items:
                        sow_markdown.append(f"{section_title}:\n" + "\n".join(section_items))
            
            # Add SOW info to task descriptions
            if sow_markdown:
                sow_text = "\n\n".join(sow_markdown)
                for task in valid_tasks:
                    task['description'] = f"{task.get('description', '')}\n\n{sow_text}"
        
        return {"tasks": valid_tasks}
        
    except Exception as e:
        logger.error(f"Error in extract_tasks: {str(e)}", exc_info=True)
        return {"tasks": []}

def get_task_hash(task: Dict) -> str:
    """Generate a unique hash for a task to detect duplicates.
    
    Args:
        task: Task dictionary with at least 'task_name' and 'task_description'
        
    Returns:
        str: SHA-256 hash of the task name and description
    """
    if not task:
        return ""
        
    # Use name and description for hashing
    name = task.get('task_name', task.get('name', ''))
    desc = task.get('task_description', task.get('description', ''))
    hash_input = f"{name}||{desc}".encode('utf-8')
    
    return hashlib.sha256(hash_input).hexdigest()

def extract_sow_tasks(text: str) -> Dict[str, List[Dict]]:
    """Extract tasks from a Statement of Work document.
    
    Args:
        text: Text content of the SOW document
        
    Returns:
        Dict with 'tasks' key containing list of task dictionaries
    """
    try:
        # First try the general extract_tasks function
        result = extract_tasks(text)
        if result.get('tasks'):
            return result
            
        # Fallback to specific SOW extraction if needed
        system_prompt = """Extract tasks and key information from this Statement of Work.
        Focus on deliverables, requirements, and action items.
        Return ONLY a JSON object with this structure:
        {
          "tasks": [
            {
              "task_name": "clear action item",
              "task_description": "detailed description with context",
              "section": "Project Scope|Requirements|Deliverables|Budget|Timelines|Client Instructions",
              "priority": "High|Medium|Low",
              "start_date": "YYYY-MM-DD or null",
              "end_date": "YYYY-MM-DD or null"
            }
          ]
        }"""
        
        response = openai.ChatCompletion.create(
            model=Config.OPENAI_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": text}
            ],
            temperature=0.3,
            max_tokens=2000
        )

        result = response.choices[0].message.content
        logger.info(f"SOW AI Response: {result[:500]}...")  # Log first 500 chars
        
        # Parse and validate the response
        parsed = safe_parse_json(result)
        if not parsed or not isinstance(parsed, dict):
            logger.error("Failed to parse SOW AI response as JSON")
            return {"tasks": []}
            
        # Process and validate tasks
        tasks = parsed.get("tasks", [])
        if not isinstance(tasks, list):
            tasks = []
            
        valid_tasks = []
        for task in tasks:
            clean_task = validate_task(task)
            if clean_task and clean_task.get('task_name'):
                # Add section info to description if available
                section = task.get('section')
                if section:
                    clean_task['description'] = f"[{section}] {clean_task.get('description', '')}"
                valid_tasks.append(clean_task)
        
        return {"tasks": valid_tasks}
        
    except Exception as e:
        logger.error(f"SOW extraction error: {str(e)}", exc_info=True)
        return {"tasks": []}
