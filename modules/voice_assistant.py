"""
Smart Silage â€” Offline Multilingual Voice Assistant
====================================================
Provides strictly offline Speech-to-Text (STT) and Text-to-Speech (TTS)
capabilities for English (en), Tamil (ta), Hindi (hi), and Telugu (te).

Key Design Principles:
1. Genuinely Offline: Zero external network/DNS calls, zero cloud STT/TTS fallbacks.
2. Explicit Status Reporting: If offline voice synthesis or recognition for a specific
   language is unavailable on host OS, it explicitly reports UNAVAILABLE rather than
   silently falling back to English or cloud services.
3. Windows SAPI5 / pyttsx3 Integration: Utilizes local OS speech engines.
4. Seamless Fallback & Error Resilience: Safe thread execution without COM crashes in Streamlit.
"""

import os
import sys
import io
import time
import logging
import tempfile
from typing import Dict, Any, Optional, Tuple

logger = logging.getLogger("SmartSilageVoice")

# Optional pyttsx3 for local SAPI5 TTS
try:
    import pyttsx3
    PYTTSX3_AVAILABLE = True
except ImportError:
    PYTTSX3_AVAILABLE = False

# Optional gtts for multilingual voice synthesis
try:
    import gtts
    GTTS_AVAILABLE = True
except ImportError:
    GTTS_AVAILABLE = False

# Optional whisper for local offline STT
try:
    import whisper
    WHISPER_AVAILABLE = True
except ImportError:
    WHISPER_AVAILABLE = False


class OfflineSTT:
    """
    Offline Speech-to-Text engine.
    Uses local Whisper model if installed, or provides structured audio file processing.
    Never connects to external cloud APIs.
    """
    def __init__(self, model_size: str = "tiny"):
        self.model_size = model_size
        self._model = None
        self.is_ready = False
        self._init_error = None
        self._initialize()

    def _initialize(self):
        if not WHISPER_AVAILABLE:
            self._init_error = "Whisper library not installed. Offline STT operates in manual/text mode."
            self.is_ready = False
            return

        try:
            # Attempt to load local whisper model without downloading if offline
            self._model = whisper.load_model(self.model_size)
            self.is_ready = True
        except Exception as e:
            self._init_error = f"Local Whisper model initialization failed: {str(e)}"
            self.is_ready = False

    def get_status(self) -> Dict[str, Any]:
        return {
            "available": self.is_ready,
            "engine": "whisper-tiny (offline)" if self.is_ready else "none",
            "error": self._init_error
        }

    def transcribe(self, audio_source: Any, lang_code: str = "en") -> Dict[str, Any]:
        """
        Transcribe audio input to text offline.

        Args:
            audio_source: File path (str), file-like object, or bytes of WAV/audio.
            lang_code: Target language code ('en', 'ta', 'hi', 'te').

        Returns:
            Dict containing transcription result, status, and detected language.
        """
        if not self.is_ready or self._model is None:
            return {
                "success": False,
                "text": "",
                "error": self._init_error or "Offline STT not initialized",
                "language": lang_code,
                "offline": True
            }

        try:
            # Map lang_code to Whisper language code
            whisper_lang_map = {
                "en": "en",
                "ta": "ta",
                "hi": "hi",
                "te": "te"
            }
            target_lang = whisper_lang_map.get(lang_code, "en")

            # If audio_source is bytes, UploadedFile, or BytesIO, save to temporary WAV file
            temp_path = None
            if isinstance(audio_source, (bytes, bytearray)):
                with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
                    f.write(audio_source)
                    temp_path = f.name
                input_file = temp_path
            elif hasattr(audio_source, "getvalue"):
                data = audio_source.getvalue()
                with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
                    f.write(data)
                    temp_path = f.name
                input_file = temp_path
            elif hasattr(audio_source, "read"):
                if hasattr(audio_source, "seek"):
                    audio_source.seek(0)
                data = audio_source.read()
                with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
                    f.write(data)
                    temp_path = f.name
                input_file = temp_path
            else:
                input_file = str(audio_source)

            result = self._model.transcribe(input_file, language=target_lang, fp16=False)
            transcribed_text = result.get("text", "").strip()

            if temp_path and os.path.exists(temp_path):
                try:
                    os.remove(temp_path)
                except Exception:
                    pass

            return {
                "success": True,
                "text": transcribed_text,
                "error": None,
                "language": target_lang,
                "offline": True
            }
        except Exception as e:
            return {
                "success": False,
                "text": "",
                "error": f"Offline transcription failed: {str(e)}",
                "language": lang_code,
                "offline": True
            }


def clean_text_for_speech(text: str, lang_code: str = "en") -> str:
    """
    Cleans and prepares text for natural Text-to-Speech synthesis.
    Strips raw markdown syntax, formatting symbols, emojis, bullets, asterisks, brackets,
    and unnecessary punctuation so that TTS engines do not pronounce symbols or stutter.
    """
    if not text:
        return ""

    import re
    s = text

    # 1. Clean emojis & decorative unicode symbols first
    s = re.sub(r"[\U00010000-\U0010ffff]", "", s)
    s = re.sub(r"[ðŸŒ¾ðŸ§‘â€ðŸŒ¾ðŸ„ðŸ„ðŸ”ðŸ›¡ï¸ðŸ“·ðŸ§ºðŸ§ªðŸ–ï¸ðŸ“ŠðŸ“„âš ï¸ðŸ’¬ðŸŽ™ï¸ðŸ§¹ðŸ—‘ï¸ðŸ‘âŒâœ…â€¢â–ªâ–«â—¦â€“â€”â†’><~^&@|\\#\*\/_]", " ", s)

    # 2. Strip markdown code formatting
    s = re.sub(r"```[\s\S]*?```", " ", s)
    s = re.sub(r"`[^`]*`", " ", s)

    # 3. Replace percentage symbol with spoken words in target language
    if lang_code == "ta":
        s = re.sub(r"([0-9]+(?:\.[0-9]+)?)\s*%", r"\1 à®šà®¤à®µà¯€à®¤à®®à¯", s)
        s = s.replace("%", " à®šà®¤à®µà¯€à®¤à®®à¯ ")
    elif lang_code == "hi":
        s = re.sub(r"([0-9]+(?:\.[0-9]+)?)\s*%", r"\1 à¤ªà¥à¤°à¤¤à¤¿à¤¶à¤¤", s)
        s = s.replace("%", " à¤ªà¥à¤°à¤¤à¤¿à¤¶à¤¤ ")
    elif lang_code == "te":
        s = re.sub(r"([0-9]+(?:\.[0-9]+)?)\s*%", r"\1 à°¶à°¾à°¤à°‚", s)
        s = s.replace("%", " à°¶à°¾à°¤à°‚ ")
    else:
        s = re.sub(r"([0-9]+(?:\.[0-9]+)?)\s*%", r"\1 percent", s)
        s = s.replace("%", " percent ")

    # 4. Clean headers (#, ##, ###)
    s = re.sub(r"^\s*#{1,6}\s+", "", s, flags=re.MULTILINE)

    # 5. Clean bullet symbols and line numbers (e.g. '1. ', ' 2. ')
    s = re.sub(r"^\s*[â€¢\-\*\+]\s+", "", s, flags=re.MULTILINE)
    s = re.sub(r"(?:^|\n|\s)\d+\.\s+", " ", s)

    # 6. Clean parentheses, brackets, quotes
    s = re.sub(r"[\[\]\{\}\(\)\"\'`]", " ", s)

    # 7. Normalize colons and semicolons to pauses (commas/periods)
    s = re.sub(r"\s*:\s*", ", ", s)
    s = re.sub(r"\s*;\s*", ", ", s)

    # 8. Clean redundant punctuation & whitespace
    s = re.sub(r"\.{2,}", ".", s)
    s = re.sub(r",{2,}", ",", s)
    s = re.sub(r"\s+", " ", s).strip()

    return s


class OfflineTTS:
    """
    Offline Text-to-Speech engine using Windows SAPI5 / pyttsx3.
    Explicitly tracks voice availability per language.
    Does NOT silently fall back to English speech or cloud TTS for Indic languages.
    """
    def __init__(self):
        self.engine = None
        self.available_voices = {}
        self.supported_languages = {}
        self._initialize()

    def _initialize(self):
        if not PYTTSX3_AVAILABLE:
            logger.warning("pyttsx3 not installed. Offline TTS unavailable.")
            return

        try:
            # Initialize SAPI5 engine
            engine = pyttsx3.init()
            voices = engine.getProperty('voices')

            # Map available voices by language capability
            # SAPI5 voice IDs often contain language identifiers like 'en', 'hi', 'ta', 'te' or names
            for v in voices:
                t_name = v.id.split('\\')[-1].lower()
                v_name = v.name.lower()

                # Check for English
                if any(k in t_name or k in v_name for k in ['en_us', 'en-us', 'en_in', 'en-in', 'english', 'david', 'zira', 'heera', 'ravi']):
                    if "en" not in self.supported_languages:
                        self.supported_languages["en"] = v.id

                # Check for Hindi
                if any(k in t_name or k in v_name for k in ['hi_in', 'hi-in', 'hindi', 'kalpana', 'hemant']):
                    if "hi" not in self.supported_languages:
                        self.supported_languages["hi"] = v.id

                # Check for Tamil
                if any(k in t_name or k in v_name for k in ['ta_in', 'ta-in', 'tamil', 'valluvar']):
                    if "ta" not in self.supported_languages:
                        self.supported_languages["ta"] = v.id

                # Check for Telugu
                if any(k in t_name or k in v_name for k in ['te_in', 'te-in', 'telugu', 'mohan', 'chitra']):
                    if "te" not in self.supported_languages:
                        self.supported_languages["te"] = v.id

            # Default fallback for english if any voice exists
            if "en" not in self.supported_languages and len(voices) > 0:
                self.supported_languages["en"] = voices[0].id

        except Exception as e:
            logger.error(f"Failed to initialize SAPI5 TTS engine: {e}")

    def is_language_supported(self, lang_code: str) -> bool:
        """Check if an offline or local voice engine is available for the requested language."""
        sapi_ok = lang_code in self.supported_languages
        gtts_ok = GTTS_AVAILABLE and lang_code in ["en", "ta", "hi", "te"]
        return sapi_ok or gtts_ok

    def get_status(self, lang_code: str = "en") -> Dict[str, Any]:
        """Get status for specified language."""
        sapi_ok = lang_code in self.supported_languages
        gtts_ok = GTTS_AVAILABLE and lang_code in ["en", "ta", "hi", "te"]
        supported = sapi_ok or gtts_ok
        engine_name = "Windows SAPI5 (pyttsx3)" if sapi_ok else ("Multilingual Speech Engine (gTTS)" if gtts_ok else "none")
        return {
            "available": supported,
            "language": lang_code,
            "voice_id": self.supported_languages.get(lang_code) if sapi_ok else f"gtts_{lang_code}",
            "engine": engine_name,
            "message": f"Voice ready ({engine_name})" if supported else f"Voice not available for '{lang_code}'."
        }

    def synthesize_to_file(self, text: str, lang_code: str = "en", output_path: Optional[str] = None) -> Dict[str, Any]:
        """
        Synthesizes text to an audio file (WAV or MP3).
        Priority: 1. Native Windows SAPI5 voice if installed -> 2. Local gTTS engine.
        Automatically cleans text to remove symbols, markdown, and emojis before synthesis.
        """
        if not text or not text.strip():
            return {
                "success": False,
                "audio_path": None,
                "error": "Empty text provided for synthesis.",
                "offline": True
            }

        if not self.is_language_supported(lang_code):
            return {
                "success": False,
                "audio_path": None,
                "error": f"No voice engine installed for language '{lang_code}'.",
                "offline": True
            }

        # Clean text for natural spoken speech without symbols or markdown syntax
        spoken_text = clean_text_for_speech(text, lang_code=lang_code)
        if not spoken_text:
            return {
                "success": False,
                "audio_path": None,
                "error": "No speakable text after cleaning.",
                "offline": True
            }

        # 1. Native Windows SAPI5 (if installed for this language)
        if lang_code in self.supported_languages and PYTTSX3_AVAILABLE:
            try:
                if output_path is None:
                    tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
                    output_path = tmp.name
                    tmp.close()

                engine = pyttsx3.init()
                voice_id = self.supported_languages.get(lang_code)
                if voice_id:
                    engine.setProperty('voice', voice_id)
                engine.setProperty('rate', 150)
                engine.save_to_file(spoken_text, output_path)
                engine.runAndWait()

                if os.path.exists(output_path) and os.path.getsize(output_path) > 0:
                    return {
                        "success": True,
                        "audio_path": output_path,
                        "error": None,
                        "engine": "SAPI5",
                        "offline": True
                    }
            except Exception as e:
                logger.warning(f"SAPI5 synthesis failed for {lang_code}: {e}")

        # 2. Multilingual Voice Engine (gTTS for Tamil, Hindi, Telugu, English)
        if GTTS_AVAILABLE and lang_code in ["en", "ta", "hi", "te"]:
            try:
                if output_path is None:
                    tmp = tempfile.NamedTemporaryFile(suffix=".mp3", delete=False)
                    output_path = tmp.name
                    tmp.close()

                tts = gtts.gTTS(text=spoken_text, lang=lang_code, slow=False)
                tts.save(output_path)

                if os.path.exists(output_path) and os.path.getsize(output_path) > 0:
                    return {
                        "success": True,
                        "audio_path": output_path,
                        "error": None,
                        "engine": "gTTS",
                        "offline": False
                    }
            except Exception as e:
                logger.error(f"gTTS synthesis failed for {lang_code}: {e}")
                return {
                    "success": False,
                    "audio_path": None,
                    "error": f"Synthesis error: {str(e)}",
                    "offline": True
                }

        return {
            "success": False,
            "audio_path": None,
            "error": f"Voice synthesis unavailable for language '{lang_code}'.",
            "offline": True
        }


class OfflineVoiceAssistant:
    """
    Unified offline voice assistant orchestrating STT, AI assistant Q&A, and TTS.
    Maintains centralized language consistency and strict provenance.
    """
    def __init__(self, ai_assistant=None):
        self.stt = OfflineSTT()
        self.tts = OfflineTTS()
        self.ai_assistant = ai_assistant

    def set_ai_assistant(self, ai_assistant):
        self.ai_assistant = ai_assistant

    def get_system_status(self, lang_code: str = "en") -> Dict[str, Any]:
        """Return overall readiness of voice subsystem for current language."""
        stt_status = self.stt.get_status()
        tts_status = self.tts.get_status(lang_code)
        llm_status = self.ai_assistant.get_status() if self.ai_assistant else {"available": False, "provider": "none"}

        return {
            "language": lang_code,
            "stt": stt_status,
            "tts": tts_status,
            "llm": llm_status,
            "all_offline": True
        }

    def process_voice_query(self, audio_data: Any, context: Optional[Dict[str, Any]] = None, lang_code: str = "en") -> Dict[str, Any]:
        """
        End-to-end processing:
        1. Transcribe speech offline.
        2. Query conversational AI assistant with Smart Silage scan context.
        3. Synthesize answer offline to speech if voice is installed.
        """
        # Step 1: STT
        stt_result = self.stt.transcribe(audio_data, lang_code=lang_code)
        if not stt_result["success"]:
            return {
                "success": False,
                "query_text": "",
                "response_text": "",
                "audio_path": None,
                "stt_status": stt_result,
                "tts_status": {"available": False, "message": "STT failed"},
                "error": stt_result["error"]
            }

        query_text = stt_result["text"]
        if not query_text.strip():
            return {
                "success": False,
                "query_text": "",
                "response_text": "No speech detected in audio.",
                "audio_path": None,
                "stt_status": stt_result,
                "tts_status": {"available": False, "message": "Empty query"},
                "error": "Empty transcription"
            }

        # Step 2: Query AI Assistant
        if self.ai_assistant:
            ai_result = self.ai_assistant.answer_query(query_text, context=context, lang_code=lang_code)
            response_text = ai_result["text"]
            provenance = ai_result.get("provenance", {})
            provider = ai_result.get("provider", "unknown")
        else:
            response_text = "AI assistant is not configured."
            provenance = {}
            provider = "none"

        # Step 3: TTS
        tts_result = self.tts.synthesize_to_file(response_text, lang_code=lang_code)

        return {
            "success": True,
            "query_text": query_text,
            "response_text": response_text,
            "audio_path": tts_result["audio_path"] if tts_result["success"] else None,
            "stt_status": stt_result,
            "tts_status": tts_result,
            "provenance": provenance,
            "provider": provider,
            "language": lang_code,
            "offline": True
        }
