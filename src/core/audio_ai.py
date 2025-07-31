"""
Audio AI module - Integrates Sesame AI CSM and OpenAI Whisper for audio processing
"""

import os
import sys
import asyncio
import tempfile
import warnings
from pathlib import Path
from typing import Optional, List, Dict, Union, Tuple, Any
from dataclasses import dataclass

import torch
import torchaudio
import numpy as np
import whisper
from huggingface_hub import login
import logging

# Add CSM to path
CSM_PATH = Path(__file__).parent.parent.parent / "csm"
if CSM_PATH.exists():
    sys.path.insert(0, str(CSM_PATH))
    try:
        from generator import load_csm_1b, Segment, Generator
        CSM_AVAILABLE = True
    except ImportError as e:
        logging.warning(f"CSM not available: {e}")
        CSM_AVAILABLE = False
else:
    CSM_AVAILABLE = False

@dataclass
class AudioSegment:
    """Audio segment for conversational AI"""
    speaker_id: int
    text: str
    audio_path: Optional[str] = None
    audio_tensor: Optional[torch.Tensor] = None
    start_time: Optional[float] = None
    end_time: Optional[float] = None
    confidence: Optional[float] = None

class AudioAI:
    """Unified audio AI system with Sesame CSM and OpenAI Whisper"""
    
    def __init__(self, 
                 use_csm: bool = True,
                 use_whisper: bool = True,
                 whisper_model: str = "base",
                 device: str = "auto",
                 hf_token: Optional[str] = None):
        """
        Initialize AudioAI with multiple backends
        
        Args:
            use_csm: Enable Sesame AI CSM for speech generation
            use_whisper: Enable OpenAI Whisper for speech recognition
            whisper_model: Whisper model size (tiny, base, small, medium, large)
            device: Device to use (auto, cpu, cuda, mps)
            hf_token: Hugging Face token for CSM access
        """
        self.use_csm = use_csm and CSM_AVAILABLE
        self.use_whisper = use_whisper
        
        # Set device - prioritize MPS for macOS
        if device == "auto":
            if torch.backends.mps.is_available():
                self.device = "mps"
                logging.info("Using MPS (Metal Performance Shaders) for audio processing")
            elif torch.cuda.is_available():
                self.device = "cuda"
                logging.info("Using CUDA for audio processing")
            else:
                self.device = "cpu"
                logging.info("Using CPU for audio processing")
        else:
            self.device = device
            logging.info(f"Using specified device: {device}")
            
        # Initialize backends
        self.csm_generator = None
        self.whisper_model = None
        
        # Setup HuggingFace authentication for CSM
        if self.use_csm and hf_token:
            try:
                login(token=hf_token)
                logging.info("Logged into Hugging Face")
            except Exception as e:
                logging.warning(f"HF login failed: {e}")
        
        # Initialize CSM
        if self.use_csm:
            self._init_csm()
            
        # Initialize Whisper
        if self.use_whisper:
            self._init_whisper(whisper_model)
    
    def _init_csm(self):
        """Initialize Sesame AI CSM generator"""
        try:
            if not CSM_AVAILABLE:
                logging.warning("CSM not available - skipping initialization")
                self.use_csm = False
                return
                
            # Set environment for CSM
            os.environ["NO_TORCH_COMPILE"] = "1"
            
            # CSM works best with MPS on macOS
            csm_device = self.device
            if self.device == "mps":
                logging.info("Using MPS for CSM speech generation")
            
            logging.info(f"Initializing CSM on device: {csm_device}")
            self.csm_generator = load_csm_1b(device=csm_device)
            logging.info("CSM initialized successfully")
            
        except Exception as e:
            logging.error(f"Failed to initialize CSM: {e}")
            logging.info("CSM requires PyTorch 2.4.0 and proper dependencies")
            self.use_csm = False
            self.csm_generator = None
    
    def _init_whisper(self, model_name: str):
        """Initialize OpenAI Whisper"""
        try:
            logging.info(f"Loading Whisper model: {model_name}")
            
            # Whisper doesn't fully support MPS yet, use CPU for stability
            whisper_device = "cpu" if self.device == "mps" else self.device
            logging.info(f"Using device for Whisper: {whisper_device}")
            
            self.whisper_model = whisper.load_model(model_name, device=whisper_device)
            logging.info("Whisper initialized successfully")
            
        except Exception as e:
            logging.error(f"Failed to initialize Whisper: {e}")
            self.use_whisper = False
            self.whisper_model = None
    
    async def transcribe_audio(self, 
                              audio_path: str,
                              language: Optional[str] = None,
                              translate: bool = False) -> Dict[str, Any]:
        """
        Transcribe audio using Whisper
        
        Args:
            audio_path: Path to audio file
            language: Language code (None for auto-detect)
            translate: Translate to English
            
        Returns:
            Transcription result with text, segments, and metadata
        """
        if not self.use_whisper or not self.whisper_model:
            raise RuntimeError("Whisper not available")
            
        try:
            logging.info(f"Transcribing audio: {audio_path}")
            
            # Load and process audio
            # Use fp16=False for MPS and CPU for better compatibility
            use_fp16 = self.device == "cuda"
            
            result = self.whisper_model.transcribe(
                audio_path,
                language=language,
                task="translate" if translate else "transcribe",
                fp16=use_fp16
            )
            
            # Extract segments with speaker info (basic implementation)
            segments = []
            for i, segment in enumerate(result.get("segments", [])):
                segments.append(AudioSegment(
                    speaker_id=0,  # Single speaker for now
                    text=segment["text"].strip(),
                    start_time=segment["start"],
                    end_time=segment["end"],
                    confidence=segment.get("avg_logprob", 0.0)
                ))
            
            return {
                "text": result["text"].strip(),
                "language": result.get("language", "unknown"),
                "segments": segments,
                "duration": result.get("duration", 0.0),
                "confidence": np.mean([s.confidence for s in segments]) if segments else 0.0
            }
            
        except Exception as e:
            logging.error(f"Transcription failed: {e}")
            raise
    
    async def generate_speech(self,
                             text: str,
                             speaker_id: int = 0,
                             context: Optional[List[AudioSegment]] = None,
                             max_length_ms: float = 10000,
                             temperature: float = 0.9,
                             output_path: Optional[str] = None) -> str:
        """
        Generate speech using Sesame AI CSM
        
        Args:
            text: Text to synthesize
            speaker_id: Speaker identity (0-based)
            context: Previous conversation context
            max_length_ms: Maximum audio length in milliseconds
            temperature: Generation temperature
            output_path: Output file path (optional)
            
        Returns:
            Path to generated audio file
        """
        if not self.use_csm or not self.csm_generator:
            # Fallback: Use a simple TTS placeholder
            logging.warning("CSM not available, using placeholder TTS")
            output_path = output_path or tempfile.mktemp(suffix=".wav")
            
            # Create a simple placeholder audio file
            import torchaudio
            sample_rate = 22050
            duration = min(max_length_ms / 1000.0, 10.0)  # Max 10 seconds
            samples = int(sample_rate * duration)
            
            # Generate simple sine wave as placeholder
            t = torch.linspace(0, duration, samples)
            frequency = 440  # A4 note
            audio_tensor = 0.3 * torch.sin(2 * torch.pi * frequency * t)
            
            torchaudio.save(output_path, audio_tensor.unsqueeze(0), sample_rate)
            logging.info(f"Placeholder audio generated: {output_path}")
            return output_path
            
        try:
            logging.info(f"Generating speech for: {text[:50]}...")
            
            # Convert context to CSM segments
            csm_context = []
            if context:
                for segment in context:
                    if segment.audio_tensor is not None:
                        csm_segment = Segment(
                            speaker=segment.speaker_id,
                            text=segment.text,
                            audio=segment.audio_tensor
                        )
                        csm_context.append(csm_segment)
            
            # Generate audio
            audio_tensor = self.csm_generator.generate(
                text=text,
                speaker=speaker_id,
                context=csm_context,
                max_audio_length_ms=max_length_ms,
                temperature=temperature
            )
            
            # Save to file
            if output_path is None:
                output_path = tempfile.mktemp(suffix=".wav")
                
            torchaudio.save(
                output_path, 
                audio_tensor.unsqueeze(0).cpu(), 
                self.csm_generator.sample_rate
            )
            
            logging.info(f"Speech generated: {output_path}")
            return output_path
            
        except Exception as e:
            logging.error(f"Speech generation failed: {e}")
            raise
    
    async def load_audio_segment(self, 
                                audio_path: str,
                                speaker_id: int = 0,
                                text: Optional[str] = None) -> AudioSegment:
        """
        Load audio file as AudioSegment
        
        Args:
            audio_path: Path to audio file
            speaker_id: Speaker identity
            text: Transcribed text (will auto-transcribe if None)
            
        Returns:
            AudioSegment object
        """
        try:
            # Load audio tensor
            audio_tensor, sample_rate = torchaudio.load(audio_path)
            
            # Resample if needed (CSM uses 24kHz)
            target_rate = 24000 if self.use_csm else sample_rate
            if sample_rate != target_rate:
                audio_tensor = torchaudio.functional.resample(
                    audio_tensor.squeeze(0), 
                    orig_freq=sample_rate, 
                    new_freq=target_rate
                )
            else:
                audio_tensor = audio_tensor.squeeze(0)
            
            # Auto-transcribe if no text provided
            if text is None and self.use_whisper:
                transcription = await self.transcribe_audio(audio_path)
                text = transcription["text"]
            
            return AudioSegment(
                speaker_id=speaker_id,
                text=text or "",
                audio_path=audio_path,
                audio_tensor=audio_tensor
            )
            
        except Exception as e:
            logging.error(f"Failed to load audio segment: {e}")
            raise
    
    async def conversation_turn(self,
                               user_audio_path: str,
                               context: Optional[List[AudioSegment]] = None,
                               assistant_speaker_id: int = 1,
                               max_response_length_ms: float = 15000) -> Tuple[str, str, List[AudioSegment]]:
        """
        Complete conversation turn: transcribe user -> generate response
        
        Args:
            user_audio_path: Path to user's audio
            context: Previous conversation context
            assistant_speaker_id: Speaker ID for assistant
            max_response_length_ms: Max response audio length
            
        Returns:
            Tuple of (user_text, response_audio_path, updated_context)
        """
        try:
            # Transcribe user audio
            transcription = await self.transcribe_audio(user_audio_path)
            user_text = transcription["text"]
            
            # Load user audio segment
            user_segment = await self.load_audio_segment(
                user_audio_path, 
                speaker_id=0, 
                text=user_text
            )
            
            # Update context
            updated_context = (context or []) + [user_segment]
            
            # Generate response text (placeholder - integrate with LLM)
            response_text = f"I understand you said: {user_text}"
            
            # Generate response audio
            response_audio_path = await self.generate_speech(
                text=response_text,
                speaker_id=assistant_speaker_id,
                context=updated_context,
                max_length_ms=max_response_length_ms
            )
            
            # Add assistant response to context
            assistant_segment = await self.load_audio_segment(
                response_audio_path,
                speaker_id=assistant_speaker_id,
                text=response_text
            )
            updated_context.append(assistant_segment)
            
            return user_text, response_audio_path, updated_context
            
        except Exception as e:
            logging.error(f"Conversation turn failed: {e}")
            raise
    
    def get_capabilities(self) -> Dict[str, Any]:
        """Get audio system capabilities"""
        return {
            "speech_generation": self.use_csm,
            "speech_recognition": self.use_whisper,
            "device": self.device,
            "csm_available": CSM_AVAILABLE,
            "whisper_available": self.whisper_model is not None,
            "sample_rate": getattr(self.csm_generator, 'sample_rate', 24000) if self.csm_generator else 16000,
            "max_speakers": 10,  # CSM supports multiple speakers
            "languages": ["en"] if not self.use_whisper else ["auto-detect"],
            "formats": ["wav", "mp3", "flac", "m4a"]
        }

# Convenience functions
async def transcribe_audio_file(audio_path: str, 
                               model: str = "base",
                               language: Optional[str] = None) -> Dict[str, Any]:
    """Quick audio transcription"""
    audio_ai = AudioAI(use_csm=False, whisper_model=model)
    return await audio_ai.transcribe_audio(audio_path, language)

async def generate_speech_file(text: str,
                              output_path: Optional[str] = None,
                              speaker_id: int = 0,
                              hf_token: Optional[str] = None) -> str:
    """Quick speech generation"""
    audio_ai = AudioAI(use_whisper=False, hf_token=hf_token)
    return await audio_ai.generate_speech(text, speaker_id, output_path=output_path)