"""
QA-Sentinel — Fine-Tuning with QLoRA
Trains Llama 3.1 8B Instruct with QLoRA adapters for QA expertise.
"""

import logging
from pathlib import Path

import torch
import yaml
from datasets import load_dataset
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    BitsAndBytesConfig,
    TrainingArguments,
)
from trl import SFTTrainer

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S"
)
logger = logging.getLogger("qa-sentinel-train")


def load_config(config_path: str = "training/config.yaml") -> dict:
    """Load training configuration from YAML"""
    with open(config_path) as f:
        return yaml.safe_load(f)


def format_conversation(example: dict) -> str:
    """Format conversation to Llama 3.1 chat template"""
    convs = example.get("conversations", [])
    if not convs:
        return ""

    formatted = ""
    for msg in convs:
        role = msg["role"]
        content = msg["content"]

        if role == "system":
            formatted += (
                f"<|begin_of_text|><|start_header_id|>system<|end_header_id|>\n\n"
                f"{content}<|eot_id|>"
            )
        elif role == "user":
            formatted += (
                f"<|start_header_id|>user<|end_header_id|>\n\n"
                f"{content}<|eot_id|>"
            )
        elif role == "assistant":
            formatted += (
                f"<|start_header_id|>assistant<|end_header_id|>\n\n"
                f"{content}<|eot_id|>"
            )

    return formatted


def setup_model_and_tokenizer(config: dict):
    """Load base model with 4-bit quantization and apply LoRA"""
    model_cfg = config["model"]

    # 4-bit quantization config (runs on 8GB VRAM GPU)
    bnb_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type=model_cfg.get("bnb_4bit_quant_type", "nf4"),
        bnb_4bit_compute_dtype=torch.float16,
        bnb_4bit_use_double_quant=model_cfg.get("use_nested_quant", True),
    )

    logger.info(f"🔄 Loading base model: {model_cfg['base_model']}")
    model = AutoModelForCausalLM.from_pretrained(
        model_cfg["base_model"],
        quantization_config=bnb_config,
        device_map="auto",
        trust_remote_code=True,
    )
    model.config.use_cache = False
    model.config.pretraining_tp = 1

    # Prepare for k-bit training
    model = prepare_model_for_kbit_training(model)

    # Apply LoRA adapters
    lora_cfg = config["lora"]
    lora_config = LoraConfig(
        r=lora_cfg["r"],
        lora_alpha=lora_cfg["lora_alpha"],
        target_modules=lora_cfg["target_modules"],
        lora_dropout=lora_cfg["lora_dropout"],
        bias=lora_cfg["bias"],
        task_type=lora_cfg["task_type"],
    )
    model = get_peft_model(model, lora_config)

    # Print trainable parameters
    model.print_trainable_parameters()

    # Load tokenizer
    tokenizer = AutoTokenizer.from_pretrained(
        model_cfg["base_model"],
        trust_remote_code=True,
    )
    tokenizer.pad_token = tokenizer.eos_token
    tokenizer.padding_side = "right"

    logger.info("✅ Model and tokenizer loaded")
    return model, tokenizer


def load_and_prepare_dataset(config: dict):
    """Load training and validation datasets from JSONL"""
    data_cfg = config["data"]

    train_file = data_cfg["train_file"]
    val_file = data_cfg["val_file"]

    # Check files exist
    if not Path(train_file).exists():
        raise FileNotFoundError(
            f"Training file not found: {train_file}\n"
            "Run 'python training/prepare_dataset.py' first!"
        )

    dataset = load_dataset(
        "json",
        data_files={
            "train": train_file,
            "validation": val_file if Path(val_file).exists() else train_file,
        }
    )

    logger.info(f"📊 Train size: {len(dataset['train'])}")
    logger.info(f"📊 Validation size: {len(dataset['validation'])}")
    return dataset


def train(config_path: str = "training/config.yaml"):
    """Main training function"""
    logger.info("=" * 60)
    logger.info("🚀 QA-SENTINEL FINE-TUNING")
    logger.info("=" * 60)

    config = load_config(config_path)
    train_cfg = config["training"]

    # Check GPU availability
    if torch.cuda.is_available():
        gpu_name = torch.cuda.get_device_name(0)
        gpu_mem = torch.cuda.get_device_properties(0).total_mem / 1024**3
        logger.info(f"🖥️ GPU: {gpu_name} ({gpu_mem:.1f} GB)")
    else:
        logger.warning("⚠️ No GPU detected! Training will be VERY slow on CPU.")

    # Setup model
    model, tokenizer = setup_model_and_tokenizer(config)

    # Load dataset
    dataset = load_and_prepare_dataset(config)

    # Training arguments
    output_dir = train_cfg["output_dir"]
    training_args = TrainingArguments(
        output_dir=output_dir,
        num_train_epochs=train_cfg["num_train_epochs"],
        per_device_train_batch_size=train_cfg["per_device_train_batch_size"],
        gradient_accumulation_steps=train_cfg["gradient_accumulation_steps"],
        learning_rate=train_cfg["learning_rate"],
        weight_decay=train_cfg["weight_decay"],
        warmup_ratio=train_cfg["warmup_ratio"],
        lr_scheduler_type=train_cfg["lr_scheduler_type"],
        logging_steps=train_cfg["logging_steps"],
        save_steps=train_cfg["save_steps"],
        eval_steps=train_cfg["eval_steps"],
        eval_strategy="steps",
        fp16=train_cfg.get("fp16", True),
        gradient_checkpointing=train_cfg.get("gradient_checkpointing", True),
        load_best_model_at_end=True,
        report_to="none",  # Set to "wandb" for experiment tracking
        save_total_limit=3,
        dataloader_num_workers=train_cfg.get("dataloader_num_workers", 2),
    )

    # SFT Trainer
    trainer = SFTTrainer(
        model=model,
        args=training_args,
        train_dataset=dataset["train"],
        eval_dataset=dataset["validation"],
        tokenizer=tokenizer,
        formatting_func=lambda x: format_conversation(x),
        max_seq_length=train_cfg["max_seq_length"],
        packing=False,
    )

    logger.info(f"🏋️ Starting training...")
    logger.info(f"   Epochs: {train_cfg['num_train_epochs']}")
    logger.info(f"   Train examples: {len(dataset['train'])}")
    logger.info(f"   Batch size: {train_cfg['per_device_train_batch_size']}")
    logger.info(f"   Gradient accumulation: {train_cfg['gradient_accumulation_steps']}")
    logger.info(f"   Effective batch: {train_cfg['per_device_train_batch_size'] * train_cfg['gradient_accumulation_steps']}")
    logger.info(f"   Output: {output_dir}")

    # Train!
    trainer.train()

    # Save final model
    final_dir = Path(output_dir) / "final"
    final_dir.mkdir(parents=True, exist_ok=True)
    trainer.save_model(str(final_dir))
    tokenizer.save_pretrained(str(final_dir))

    logger.info(f"\n{'=' * 60}")
    logger.info(f"✅ TRAINING COMPLETE!")
    logger.info(f"   Model saved to: {final_dir}")
    logger.info(f"{'=' * 60}")


if __name__ == "__main__":
    train()
