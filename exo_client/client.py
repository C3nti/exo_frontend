"""Python client wrapper for the Exo AI Cluster API."""

import requests
from typing import Dict, List, Optional, Any, Iterator
import json


class ExoClient:
    """Client for interacting with the Exo AI Cluster API."""
    
    def __init__(self, base_url: str = "http://192.168.1.139:52415"):
        """Initialize the Exo client.
        
        Args:
            base_url: Base URL of the Exo API server
        """
        self.base_url = base_url.rstrip('/')
        self.session = requests.Session()
    
    def get_cluster_state(self) -> Dict[str, Any]:
        """Get the current cluster state.
        
        Returns:
            Dictionary containing cluster state information
        """
        response = self.session.get(f"{self.base_url}/state")
        response.raise_for_status()
        return response.json()
    
    def list_models(self) -> List[Dict[str, Any]]:
        """List all available models.
        
        Returns:
            List of available models
        """
        response = self.session.get(f"{self.base_url}/models")
        response.raise_for_status()
        return response.json()
    
    def preview_instance(self, model_id: str) -> Dict[str, Any]:
        """Preview instance placements for a model.
        
        Args:
            model_id: ID of the model to preview
            
        Returns:
            Dictionary containing preview information
        """
        response = self.session.get(
            f"{self.base_url}/instance/previews",
            params={"model_id": model_id}
        )
        response.raise_for_status()
        return response.json()
    
    def create_instance(self, instance_config: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new model instance.
        
        Args:
            instance_config: Configuration for the instance
            
        Returns:
            Response containing command ID
        """
        response = self.session.post(
            f"{self.base_url}/instance",
            json=instance_config,
            headers={"Content-Type": "application/json"}
        )
        response.raise_for_status()
        return response.json()
    
    def delete_instance(self, instance_id: str) -> Dict[str, Any]:
        """Delete a model instance.
        
        Args:
            instance_id: ID of the instance to delete
            
        Returns:
            Response from the API
        """
        response = self.session.delete(f"{self.base_url}/instance/{instance_id}")
        response.raise_for_status()
        return response.json()
    
    def chat_completion(
        self,
        model: str,
        messages: List[Dict[str, str]],
        stream: bool = True,
        temperature: float = 0.7,
        max_tokens: int = 2048
    ) -> Iterator[str]:
        """Send a chat completion request.
        
        Args:
            model: Model ID to use
            messages: List of message dictionaries with 'role' and 'content'
            stream: Whether to stream the response
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
            
        Yields:
            Response chunks if streaming, otherwise returns full response
        """
        payload = {
            "model": model,
            "messages": messages,
            "stream": stream,
            "temperature": temperature,
            "max_tokens": max_tokens
        }
        
        response = self.session.post(
            f"{self.base_url}/v1/chat/completions",
            json=payload,
            headers={"Content-Type": "application/json"},
            stream=stream
        )
        response.raise_for_status()
        
        if stream:
            for line in response.iter_lines():
                if line:
                    line_str = line.decode('utf-8')
                    if line_str.startswith('data: '):
                        data_str = line_str[6:]  # Remove 'data: ' prefix
                        if data_str.strip() == '[DONE]':
                            break
                        try:
                            data = json.loads(data_str)
                            if 'choices' in data and len(data['choices']) > 0:
                                delta = data['choices'][0].get('delta', {})
                                content = delta.get('content', '')
                                if content:
                                    yield content
                        except json.JSONDecodeError:
                            continue
        else:
            data = response.json()
            if 'choices' in data and len(data['choices']) > 0:
                yield data['choices'][0]['message']['content']
    
    def generate_image(
        self,
        prompt: str,
        model: str = "flux-schnell",
        n: int = 1,
        size: str = "512x512"
    ) -> Dict[str, Any]:
        """Generate images from text prompts.
        
        Args:
            prompt: Text description of the desired image
            model: Model ID to use for generation (e.g., "flux-schnell", "stable-diffusion")
            n: Number of images to generate (1-4)
            size: Image dimensions (e.g., "256x256", "512x512", "1024x1024")
            
        Returns:
            Dictionary containing generated image data with URLs or base64-encoded images
        """
        payload = {
            "prompt": prompt,
            "model": model,
            "n": n,
            "size": size
        }
        
        response = self.session.post(
            f"{self.base_url}/v1/images/generations",
            json=payload,
            headers={"Content-Type": "application/json"}
        )
        response.raise_for_status()
        return response.json()
    
    def edit_image(
        self,
        image: str,
        prompt: str,
        mask: Optional[str] = None,
        model: str = "flux-schnell",
        n: int = 1,
        size: str = "512x512"
    ) -> Dict[str, Any]:
        """Edit an existing image using a text prompt.
        
        Args:
            image: Base64-encoded image or file path
            prompt: Text description of the desired edit
            mask: Optional base64-encoded mask image
            model: Model ID to use for editing
            n: Number of edited images to generate
            size: Image dimensions
            
        Returns:
            Dictionary containing edited image data
        """
        payload = {
            "image": image,
            "prompt": prompt,
            "model": model,
            "n": n,
            "size": size
        }
        
        if mask:
            payload["mask"] = mask
        
        response = self.session.post(
            f"{self.base_url}/v1/images/edits",
            json=payload,
            headers={"Content-Type": "application/json"}
        )
        response.raise_for_status()
        return response.json()
    
    def health_check(self) -> bool:
        """Check if the Exo API is reachable.
        
        Returns:
            True if API is reachable, False otherwise
        """
        try:
            response = self.session.get(f"{self.base_url}/state", timeout=2)
            return response.status_code == 200
        except requests.RequestException:
            return False
