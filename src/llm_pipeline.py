"""
LLM pipeline for transcript post-processing using LangChain and Ollama.

Optional module for enhancing transcripts using local LLMs.
"""

from typing import Optional

from .config import ENABLE_LLM_ENHANCEMENT, LLM_MODEL, LLM_PROVIDER


class LLMError(Exception):
    """Base exception for LLM-related errors."""
    pass


def is_ollama_available() -> bool:
    """
    Check if Ollama is installed and running.
    
    Returns:
        bool: True if Ollama is available, False otherwise
    """
    try:
        import subprocess
        result = subprocess.run(
            ["ollama", "list"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=5
        )
        return result.returncode == 0
    except Exception:
        return False


def enhance_transcript(
    transcript: str,
    enhancement_type: str = "format",
    model: Optional[str] = None
) -> str:
    """
    Enhance transcript using LangChain and Ollama.
    
    Args:
        transcript: Original transcript text
        enhancement_type: Type of enhancement (format, summarize, clean)
        model: Optional model name override
    
    Returns:
        str: Enhanced transcript, or original if enhancement fails
    """
    # Return original if enhancement is disabled
    if not ENABLE_LLM_ENHANCEMENT:
        return transcript
    
    # Check if Ollama is available
    if not is_ollama_available():
        return transcript
    
    try:
        from langchain_community.llms import Ollama
        from langchain.prompts import PromptTemplate
        from langchain.chains import LLMChain
        
        # Use provided model or default from config
        model_name = model or LLM_MODEL
        
        # Create Ollama LLM instance
        llm = Ollama(model=model_name, temperature=0.3)
        
        # Define prompts for different enhancement types
        prompts = {
            "format": """
            Improve the formatting and readability of this transcript.
            Add proper punctuation, capitalize appropriately, and organize into paragraphs.
            Do not change the content or meaning.
            
            Transcript:
            {transcript}
            
            Enhanced transcript:
            """,
            
            "summarize": """
            Create a concise summary of this transcript.
            Capture the main points and key information.
            
            Transcript:
            {transcript}
            
            Summary:
            """,
            
            "clean": """
            Clean up this transcript by removing filler words (um, uh, like, you know, etc.)
            and repetitions while maintaining the original meaning.
            
            Transcript:
            {transcript}
            
            Cleaned transcript:
            """
        }
        
        # Get prompt template
        prompt_text = prompts.get(enhancement_type, prompts["format"])
        prompt = PromptTemplate(
            input_variables=["transcript"],
            template=prompt_text
        )
        
        # Create chain
        chain = LLMChain(llm=llm, prompt=prompt)
        
        # Run enhancement
        result = chain.run(transcript=transcript)
        
        return result.strip()
    
    except Exception:
        # Return original transcript if enhancement fails
        return transcript


def get_available_models() -> list:
    """
    Get list of available Ollama models.
    
    Returns:
        list: List of available model names
    """
    if not is_ollama_available():
        return []
    
    try:
        import subprocess
        result = subprocess.run(
            ["ollama", "list"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=5
        )
        
        if result.returncode != 0:
            return []
        
        # Parse output to get model names
        output = result.stdout.decode('utf-8')
        lines = output.strip().split('\n')[1:]  # Skip header
        models = [line.split()[0] for line in lines if line.strip()]
        
        return models
    
    except Exception:
        return []
