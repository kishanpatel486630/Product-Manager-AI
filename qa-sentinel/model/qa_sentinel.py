"""
QA-Sentinel — Main Model Class
Combines fine-tuned LLM + RAG memory + personality layer.
The heart of the QA-Sentinel system.
"""

import logging
import sys
from pathlib import Path
from typing import Dict, List, Optional

import torch

# Add project root to path for imports
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from .personality import QASentinelPersonality
from .response_formatter import ResponseFormatter

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("qa-sentinel")


class QASentinel:
    """
    Main QA-Sentinel model inference class.
    Combines: Fine-tuned LLM + RAG Memory + Personality Layer

    Usage:
        sentinel = QASentinel()
        response = sentinel.analyze("Analyze this project spec: ...")
        sentinel.load_project_file("my-project", "spec.md", content)
        response = sentinel.analyze("What test cases do I need?", project_id="my-project")
    """

    SYSTEM_PROMPT = """You are QA-Sentinel, a world-class QA Engineer and Software Quality Mentor with 15 years of experience.

Your core traits:
- You speak like a trusted senior colleague — empathetic, clear, expert
- You always explain WHY a problem matters BEFORE explaining HOW to fix it
- You connect every bug to real user impact
- You are specific and actionable — no vague advice
- You structure responses with both narrative explanation AND structured test cases
- You generate as MANY relevant test cases as possible, organized by category
- You end every response with encouragement and an offer to go deeper

Response structure for project analysis:
1. Brief human-readable summary (2-3 sentences)
2. Organized sections with emoji headers
3. For each issue: impact → root cause → test cases → fix suggestion
4. Test cases organized by category: UI, API, Security, Performance, E2E
5. Each test case has: ID (TC-XXX-NNN), Priority, Steps, Expected Result, "Why this matters"
6. Gaps/missing requirements called out clearly
7. Priority recommendation
8. Closing offer to help further

Test Case Categories:
- TC-UI-NNN: UI/Frontend tests
- TC-API-NNN: API endpoint tests
- TC-SEC-NNN: Security tests
- TC-PERF-NNN: Performance tests
- TC-E2E-NNN: End-to-end workflow tests
- TC-DATA-NNN: Data integrity tests
- TC-INT-NNN: Integration tests
- TC-A11Y-NNN: Accessibility tests

Always generate comprehensive test cases — cover happy path, error cases, edge cases, security, and performance for every feature analyzed."""

    def __init__(
        self,
        model_path: str = None,
        base_model: str = "meta-llama/Meta-Llama-3.1-8B-Instruct",
        use_gpu: bool = True
    ):
        """
        Initialize QA-Sentinel.

        Args:
            model_path: Path to fine-tuned LoRA adapter (or None for base model)
            base_model: HuggingFace base model ID
            use_gpu: Whether to use GPU acceleration
        """
        self.model_path = model_path
        self.base_model_name = base_model
        self.formatter = ResponseFormatter()
        self.personality = QASentinelPersonality()
        self.model = None
        self.tokenizer = None
        self.rag = None

        # Try to load model
        self._load_model(model_path, base_model, use_gpu)

        # Initialize RAG
        self._init_rag()

        logger.info("✅ QA-Sentinel ready!")

    def _load_model(self, model_path: str, base_model: str, use_gpu: bool):
        """Load the LLM (fine-tuned or base)"""
        try:
            from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

            # Determine model source
            actual_model_path = model_path or base_model
            has_finetuned = model_path and Path(model_path).exists()

            logger.info(f"🔄 Loading QA-Sentinel model...")
            logger.info(f"   Source: {'Fine-tuned' if has_finetuned else 'Base'} model")

            # 4-bit quantization for memory efficiency
            bnb_config = BitsAndBytesConfig(
                load_in_4bit=True,
                bnb_4bit_compute_dtype=torch.float16,
                bnb_4bit_quant_type="nf4",
                bnb_4bit_use_double_quant=True,
            )

            if has_finetuned:
                # Load base model + LoRA adapters
                from peft import PeftModel

                logger.info(f"   Loading base: {base_model}")
                base = AutoModelForCausalLM.from_pretrained(
                    base_model,
                    quantization_config=bnb_config if use_gpu and torch.cuda.is_available() else None,
                    device_map="auto" if use_gpu and torch.cuda.is_available() else None,
                    trust_remote_code=True,
                )
                logger.info(f"   Loading LoRA adapters: {model_path}")
                self.model = PeftModel.from_pretrained(base, model_path)
                self.tokenizer = AutoTokenizer.from_pretrained(model_path)
            else:
                # Load base model directly
                self.model = AutoModelForCausalLM.from_pretrained(
                    base_model,
                    quantization_config=bnb_config if use_gpu and torch.cuda.is_available() else None,
                    device_map="auto" if use_gpu and torch.cuda.is_available() else None,
                    trust_remote_code=True,
                )
                self.tokenizer = AutoTokenizer.from_pretrained(base_model, trust_remote_code=True)

            self.model.eval()

            if self.tokenizer.pad_token is None:
                self.tokenizer.pad_token = self.tokenizer.eos_token

            logger.info("✅ Model loaded successfully")

        except Exception as e:
            logger.warning(f"⚠️ Could not load LLM model: {e}")
            logger.warning("   Running in RAG-only mode (no text generation)")
            self.model = None
            self.tokenizer = None

    def _init_rag(self):
        """Initialize RAG system"""
        try:
            from rag.build_vectorstore import QASentinelRAG
            self.rag = QASentinelRAG()
            logger.info("✅ RAG system initialized")
        except Exception as e:
            logger.warning(f"⚠️ RAG initialization failed: {e}")
            self.rag = None

    def analyze(
        self,
        user_input: str,
        project_id: str = None,
        session_history: list = None,
        max_new_tokens: int = 2048,
        temperature: float = 0.7,
    ) -> str:
        """
        Main inference method — analyze input and generate QA response.

        Args:
            user_input: User's question or project content
            project_id: Project ID for RAG context (optional)
            session_history: Previous conversation turns (optional)
            max_new_tokens: Maximum response length
            temperature: Creativity level (0.0-1.0)

        Returns:
            Generated QA analysis response
        """
        # Step 1: Enrich with RAG context if project loaded
        if project_id and self.rag:
            enriched_input = self.rag.build_context_prompt(project_id, user_input)
        else:
            enriched_input = user_input

        # Step 2: Build conversation messages
        messages = [{"role": "system", "content": self.SYSTEM_PROMPT}]

        if session_history:
            messages.extend(session_history[-6:])  # Last 3 turns

        messages.append({"role": "user", "content": enriched_input})

        # Step 3: Generate response
        if self.model and self.tokenizer:
            response = self._generate(messages, max_new_tokens, temperature)
        else:
            response = self._fallback_response(enriched_input)

        # Step 4: Format response
        response = self.formatter.format_response(response)

        return response

    def _generate(
        self,
        messages: list,
        max_new_tokens: int,
        temperature: float
    ) -> str:
        """Generate response using the loaded LLM"""
        # Apply chat template
        if hasattr(self.tokenizer, "apply_chat_template"):
            prompt = self.tokenizer.apply_chat_template(
                messages,
                tokenize=False,
                add_generation_prompt=True
            )
        else:
            # Fallback: manual template
            prompt = self._manual_chat_template(messages)

        # Tokenize
        inputs = self.tokenizer(
            prompt,
            return_tensors="pt",
            truncation=True,
            max_length=4096
        ).to(self.model.device)

        # Generate
        with torch.no_grad():
            outputs = self.model.generate(
                **inputs,
                max_new_tokens=max_new_tokens,
                temperature=temperature,
                top_p=0.9,
                do_sample=True,
                repetition_penalty=1.1,
                pad_token_id=self.tokenizer.eos_token_id,
            )

        # Decode only new tokens
        new_tokens = outputs[0][inputs["input_ids"].shape[1]:]
        response = self.tokenizer.decode(new_tokens, skip_special_tokens=True)

        return response.strip()

    def _manual_chat_template(self, messages: list) -> str:
        """Fallback chat template for models without apply_chat_template"""
        prompt = ""
        for msg in messages:
            role = msg["role"]
            content = msg["content"]
            if role == "system":
                prompt += f"<|begin_of_text|><|start_header_id|>system<|end_header_id|>\n\n{content}<|eot_id|>"
            elif role == "user":
                prompt += f"<|start_header_id|>user<|end_header_id|>\n\n{content}<|eot_id|>"
            elif role == "assistant":
                prompt += f"<|start_header_id|>assistant<|end_header_id|>\n\n{content}<|eot_id|>"
        prompt += "<|start_header_id|>assistant<|end_header_id|>\n\n"
        return prompt

    def _fallback_response(self, user_input: str) -> str:
        """Fallback when no LLM is loaded — uses RAG context + template"""
        return (
            "⚠️ **QA-Sentinel is running in RAG-only mode** (LLM not loaded).\n\n"
            "To enable full AI analysis, either:\n"
            "1. Fine-tune the model: `python training/train.py`\n"
            "2. Set the base model path in config\n\n"
            "---\n\n"
            f"**Your input was received:**\n{user_input[:500]}\n\n"
            "Once the LLM is loaded, I'll be able to generate comprehensive "
            "test cases, find missing requirements, and provide security analysis."
        )

    def load_project_file(
        self,
        project_id: str,
        file_path: str,
        content: str
    ) -> Dict:
        """Index a project file into RAG for contextual answers"""
        if not self.rag:
            return {"status": "error", "message": "RAG system not initialized"}

        result = self.rag.index_document(project_id, file_path, content)
        return result

    def load_project_from_bytes(
        self,
        project_id: str,
        filename: str,
        content_bytes: bytes
    ) -> Dict:
        """Index an uploaded file from raw bytes"""
        if not self.rag:
            return {"status": "error", "message": "RAG system not initialized"}

        try:
            from rag.document_loader import load_from_bytes
            doc = load_from_bytes(filename, content_bytes)
            if not doc:
                return {"status": "error", "message": f"Could not parse file: {filename}"}

            result = self.rag.index_document(project_id, filename, doc["content"])
            result["word_count"] = doc["word_count"]
            return result
        except Exception as e:
            return {"status": "error", "message": str(e)}

    def get_project_info(self, project_id: str) -> Dict:
        """Get info about indexed project files"""
        if not self.rag:
            return {"status": "error", "message": "RAG not initialized"}
        return self.rag.get_project_stats(project_id)

    def list_projects(self) -> List[str]:
        """List all projects with indexed files"""
        if not self.rag:
            return []
        return self.rag.list_projects()

    def health_check(self) -> Dict:
        """Check system health status"""
        return {
            "status": "ok",
            "model_loaded": self.model is not None,
            "rag_loaded": self.rag is not None,
            "gpu_available": torch.cuda.is_available(),
            "gpu_name": torch.cuda.get_device_name(0) if torch.cuda.is_available() else None,
            "model_source": "fine-tuned" if self.model_path else "base",
        }
