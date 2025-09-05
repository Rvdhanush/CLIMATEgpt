import torch
from transformers import (
    AutoTokenizer, 
    AutoModelForCausalLM, 
    BitsAndBytesConfig,
    TrainingArguments,
    Trainer
)
from peft import (
    LoraConfig, 
    get_peft_model, 
    TaskType,
    PeftModel,
    prepare_model_for_kbit_training
)
import os
from typing import Optional, Dict, Any, List
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ClimateMistralModel:
    """
    Climate-specialized Mistral-7B model with QLoRA fine-tuning capabilities.
    """
    
    def __init__(
        self,
        model_name: str = "mistralai/Mistral-7B-v0.1",
        adapter_path: Optional[str] = None,
        device: str = "auto",
        load_in_4bit: bool = True,
        load_in_8bit: bool = False
    ):
        self.model_name = model_name
        self.adapter_path = adapter_path
        self.device = device
        self.load_in_4bit = load_in_4bit
        self.load_in_8bit = load_in_8bit
        
        self.model = None
        self.tokenizer = None
        self.peft_model = None
        
        self._load_model()
    
    def _get_quantization_config(self) -> Optional[BitsAndBytesConfig]:
        """Get quantization configuration for memory efficiency."""
        if self.load_in_4bit:
            return BitsAndBytesConfig(
                load_in_4bit=True,
                bnb_4bit_use_double_quant=True,
                bnb_4bit_quant_type="nf4",
                bnb_4bit_compute_dtype=torch.float16
            )
        elif self.load_in_8bit:
            return BitsAndBytesConfig(
                load_in_8bit=True
            )
        return None
    
    def _get_lora_config(self) -> LoraConfig:
        """Get LoRA configuration for efficient fine-tuning."""
        return LoraConfig(
            task_type=TaskType.CAUSAL_LM,
            inference_mode=False,
            r=16,  # Rank
            lora_alpha=32,  # Scaling parameter
            lora_dropout=0.1,
            target_modules=[
                "q_proj",
                "k_proj", 
                "v_proj",
                "o_proj",
                "gate_proj",
                "up_proj",
                "down_proj"
            ]
        )
    
    def _load_model(self):
        """Load the Mistral model with QLoRA configuration."""
        try:
            logger.info(f"Loading model: {self.model_name}")
            
            # Load tokenizer
            self.tokenizer = AutoTokenizer.from_pretrained(
                self.model_name,
                trust_remote_code=True
            )
            
            # Add padding token if not present
            if self.tokenizer.pad_token is None:
                self.tokenizer.pad_token = self.tokenizer.eos_token
            
            # Get quantization config
            quantization_config = self._get_quantization_config()
            
            # Load model
            self.model = AutoModelForCausalLM.from_pretrained(
                self.model_name,
                quantization_config=quantization_config,
                device_map=self.device,
                trust_remote_code=True,
                torch_dtype=torch.float16 if quantization_config else torch.float32
            )
            
            # Prepare model for k-bit training if using quantization
            if quantization_config:
                self.model = prepare_model_for_kbit_training(self.model)
            
            # Load adapter if provided
            if self.adapter_path and os.path.exists(self.adapter_path):
                logger.info(f"Loading adapter from: {self.adapter_path}")
                self.model = PeftModel.from_pretrained(
                    self.model,
                    self.adapter_path,
                    torch_dtype=torch.float16
                )
            else:
                # Initialize LoRA if no adapter exists
                logger.info("Initializing LoRA configuration")
                lora_config = self._get_lora_config()
                self.model = get_peft_model(self.model, lora_config)
            
            logger.info("Model loaded successfully")
            
        except Exception as e:
            logger.error(f"Error loading model: {str(e)}")
            raise
    
    def generate_response(
        self,
        prompt: str,
        max_new_tokens: int = 500,
        temperature: float = 0.7,
        top_p: float = 0.9,
        do_sample: bool = True,
        pad_token_id: Optional[int] = None
    ) -> str:
        """Generate a response using the climate-specialized model."""
        try:
            # Tokenize input
            inputs = self.tokenizer(
                prompt,
                return_tensors="pt",
                truncation=True,
                max_length=2048,
                padding=True
            )
            
            # Move to same device as model
            inputs = {k: v.to(self.model.device) for k, v in inputs.items()}
            
            # Generate response
            with torch.no_grad():
                outputs = self.model.generate(
                    **inputs,
                    max_new_tokens=max_new_tokens,
                    temperature=temperature,
                    top_p=top_p,
                    do_sample=do_sample,
                    pad_token_id=pad_token_id or self.tokenizer.eos_token_id,
                    eos_token_id=self.tokenizer.eos_token_id,
                    repetition_penalty=1.1
                )
            
            # Decode response
            response = self.tokenizer.decode(
                outputs[0][inputs['input_ids'].shape[1]:],
                skip_special_tokens=True
            )
            
            return response.strip()
            
        except Exception as e:
            logger.error(f"Error generating response: {str(e)}")
            return f"Sorry, I encountered an error: {str(e)}"
    
    def fine_tune(
        self,
        training_data: List[Dict[str, str]],
        output_dir: str = "./adapters/climate-mistral-qlora",
        num_epochs: int = 3,
        batch_size: int = 4,
        learning_rate: float = 2e-4,
        warmup_steps: int = 100
    ):
        """Fine-tune the model on climate-specific data."""
        try:
            logger.info("Starting fine-tuning process")
            
            # Prepare training arguments
            training_args = TrainingArguments(
                output_dir=output_dir,
                num_train_epochs=num_epochs,
                per_device_train_batch_size=batch_size,
                gradient_accumulation_steps=4,
                warmup_steps=warmup_steps,
                learning_rate=learning_rate,
                fp16=True,
                logging_steps=10,
                save_steps=500,
                evaluation_strategy="no",
                save_strategy="steps",
                load_best_model_at_end=False,
                report_to=None,
                remove_unused_columns=False
            )
            
            # Create trainer
            trainer = Trainer(
                model=self.model,
                args=training_args,
                train_dataset=training_data,
                tokenizer=self.tokenizer,
                data_collator=self._data_collator
            )
            
            # Train
            trainer.train()
            
            # Save adapter
            trainer.save_model()
            self.tokenizer.save_pretrained(output_dir)
            
            logger.info(f"Fine-tuning completed. Adapter saved to: {output_dir}")
            
        except Exception as e:
            logger.error(f"Error during fine-tuning: {str(e)}")
            raise
    
    def _data_collator(self, features):
        """Data collator for training."""
        batch = {}
        batch["input_ids"] = torch.stack([f["input_ids"] for f in features])
        batch["attention_mask"] = torch.stack([f["attention_mask"] for f in features])
        batch["labels"] = torch.stack([f["labels"] for f in features])
        return batch
    
    def prepare_training_data(
        self,
        climate_data: List[Dict[str, str]]
    ) -> List[Dict[str, torch.Tensor]]:
        """Prepare climate data for training."""
        training_examples = []
        
        for example in climate_data:
            # Create prompt
            prompt = f"""<s>[INST] You are ClimateGPT, an AI assistant specialized in climate change and sustainability. 
            Answer the following question about climate change, environmental policies, or sustainability: 
            
            Question: {example['question']}
            
            Context: {example.get('context', '')}
            
            Please provide a detailed, accurate, and well-sourced answer. [/INST]
            
            Answer: {example['answer']}</s>"""
            
            # Tokenize
            tokenized = self.tokenizer(
                prompt,
                truncation=True,
                max_length=2048,
                padding=False,
                return_tensors="pt"
            )
            
            # Create labels (same as input_ids for causal LM)
            labels = tokenized["input_ids"].clone()
            
            training_examples.append({
                "input_ids": tokenized["input_ids"].squeeze(),
                "attention_mask": tokenized["attention_mask"].squeeze(),
                "labels": labels.squeeze()
            })
        
        return training_examples
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get information about the loaded model."""
        return {
            "model_name": self.model_name,
            "adapter_path": self.adapter_path,
            "device": str(self.model.device) if self.model else "Not loaded",
            "quantization": "4-bit" if self.load_in_4bit else "8-bit" if self.load_in_8bit else "None",
            "lora_enabled": hasattr(self.model, 'peft_config') if self.model else False
        }
