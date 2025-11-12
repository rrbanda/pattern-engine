"""API client for LangGraph Pattern Engine."""

import json
import time
from typing import Any, Dict, Iterator, Optional
import uuid

import requests
import streamlit as st

from streamlit_ui.config import get_config


class PatternEngineAPIClient:
    """Client for agentic platform API server."""
    
    def __init__(self):
        """Initialize API client with config."""
        self.config = get_config()
        self.base_url = self.config.api_url
        self.timeout = self.config.api_timeout
    
    def check_health(self) -> bool:
        """Check if API server is accessible."""
        try:
            response = requests.get(
                f"{self.base_url}/docs",
                timeout=5
            )
            return response.status_code == 200
        except Exception:
            return False
    
    def create_thread(self) -> str:
        """Create a new thread and return thread ID."""
        try:
            response = requests.post(
                f"{self.base_url}/threads",
                headers={"Content-Type": "application/json"},
                json={},
                timeout=10
            )
            response.raise_for_status()
            return response.json()["thread_id"]
        except Exception as e:
            raise Exception(f"Failed to create thread: {e}")
    
    def run_pattern_learning(self, thread_id: Optional[str] = None) -> Iterator[Dict[str, Any]]:
        """
        Run pattern learning mode and stream results.
        
        Args:
            thread_id: Optional thread ID. If None, creates new thread.
            
        Yields:
            Stream events from the API
        """
        if thread_id is None:
            thread_id = self.create_thread()
        
        try:
            response = requests.post(
                f"{self.base_url}/threads/{thread_id}/runs/stream",
                headers={"Content-Type": "application/json"},
                json={
                    "assistant_id": "pattern_engine",
                    "input": {
                        "mode": "learn"
                    },
                    "stream_mode": ["values"]
                },
                stream=True,
                timeout=self.timeout
            )
            response.raise_for_status()
            
            # Parse SSE stream
            current_event = None
            
            for line in response.iter_lines():
                if not line:
                    continue
                
                line_str = line.decode('utf-8')
                
                # Parse event type line
                if line_str.startswith('event: '):
                    current_event = line_str[7:]  # Remove 'event: ' prefix
                
                # Parse data line
                elif line_str.startswith('data: '):
                    data_str = line_str[6:]  # Remove 'data: ' prefix
                    try:
                        data = json.loads(data_str)
                        # Add event type if we have one
                        if current_event:
                            data['_event_type'] = current_event
                            current_event = None  # Reset for next event
                        yield data
                    except json.JSONDecodeError:
                        continue
        
        except Exception as e:
            raise Exception(f"Pattern learning failed: {e}")
    
    def run_payment_processing(
        self,
        payment: Dict[str, Any],
        thread_id: Optional[str] = None
    ) -> Iterator[Dict[str, Any]]:
        """
        Process a payment and stream results.
        
        Args:
            payment: Payment dictionary with required fields
            thread_id: Optional thread ID. If None, creates new thread.
            
        Yields:
            Stream events from the API
        """
        if thread_id is None:
            thread_id = self.create_thread()
        
        try:
            response = requests.post(
                f"{self.base_url}/threads/{thread_id}/runs/stream",
                headers={"Content-Type": "application/json"},
                json={
                    "assistant_id": "pattern_engine",
                    "input": {
                        "mode": "process",
                        "new_payments": [payment]
                    },
                    "stream_mode": ["values"]
                },
                stream=True,
                timeout=self.timeout
            )
            response.raise_for_status()
            
            # Parse SSE stream
            current_event = None
            
            for line in response.iter_lines():
                if not line:
                    continue
                
                line_str = line.decode('utf-8')
                
                # Parse event type line
                if line_str.startswith('event: '):
                    current_event = line_str[7:]
                
                # Parse data line
                elif line_str.startswith('data: '):
                    data_str = line_str[6:]
                    try:
                        data = json.loads(data_str)
                        # Add event type if we have one
                        if current_event:
                            data['_event_type'] = current_event
                            current_event = None  # Reset for next event
                        yield data
                    except json.JSONDecodeError:
                        continue
        
        except Exception as e:
            raise Exception(f"Payment processing failed: {e}")
    
    def get_thread_state(self, thread_id: str) -> Dict[str, Any]:
        """
        Get current state of a thread.
        
        Args:
            thread_id: Thread ID to query
            
        Returns:
            Thread state dictionary
        """
        try:
            response = requests.get(
                f"{self.base_url}/threads/{thread_id}/state",
                timeout=10
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            raise Exception(f"Failed to get thread state: {e}")


def get_api_client() -> PatternEngineAPIClient:
    """Get or create cached API client."""
    if 'api_client' not in st.session_state:
        st.session_state.api_client = PatternEngineAPIClient()
    
    return st.session_state.api_client

