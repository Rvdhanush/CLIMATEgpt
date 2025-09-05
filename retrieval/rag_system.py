import faiss
import numpy as np
import pandas as pd
from sentence_transformers import SentenceTransformer
from typing import List, Dict, Any, Optional, Tuple
import os
import pickle
import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ClimateRAGSystem:
    """
    Retrieval-Augmented Generation system for climate and sustainability data.
    Uses FAISS for vector similarity search and sentence transformers for embeddings.
    """
    
    def __init__(
        self,
        embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2",
        vector_db_path: str = "./vector_db",
        chunk_size: int = 512,
        chunk_overlap: int = 50
    ):
        self.embedding_model_name = embedding_model
        self.vector_db_path = vector_db_path
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        
        # Initialize components
        self.embedding_model = None
        self.vector_index = None
        self.documents = []
        self.metadata = []
        
        # Create vector DB directory
        os.makedirs(vector_db_path, exist_ok=True)
        
        self._load_embedding_model()
        self._load_or_create_index()
    
    def _load_embedding_model(self):
        """Load the sentence transformer model for embeddings."""
        try:
            logger.info(f"Loading embedding model: {self.embedding_model_name}")
            self.embedding_model = SentenceTransformer(self.embedding_model_name)
            logger.info("Embedding model loaded successfully")
        except Exception as e:
            logger.error(f"Error loading embedding model: {str(e)}")
            raise
    
    def _load_or_create_index(self):
        """Load existing FAISS index or create a new one."""
        index_path = os.path.join(self.vector_db_path, "faiss_index.index")
        metadata_path = os.path.join(self.vector_db_path, "metadata.pkl")
        
        if os.path.exists(index_path) and os.path.exists(metadata_path):
            try:
                logger.info("Loading existing FAISS index")
                self.vector_index = faiss.read_index(index_path)
                
                with open(metadata_path, 'rb') as f:
                    self.metadata = pickle.load(f)
                
                # Reconstruct documents from metadata
                self.documents = [meta['text'] for meta in self.metadata]
                
                logger.info(f"Loaded index with {len(self.documents)} documents")
            except Exception as e:
                logger.warning(f"Error loading existing index: {str(e)}")
                self._create_new_index()
        else:
            self._create_new_index()
    
    def _create_new_index(self):
        """Create a new FAISS index."""
        logger.info("Creating new FAISS index")
        # Initialize with dimension from embedding model
        dimension = self.embedding_model.get_sentence_embedding_dimension()
        self.vector_index = faiss.IndexFlatIP(dimension)  # Inner product for cosine similarity
        self.documents = []
        self.metadata = []
    
    def _chunk_text(self, text: str) -> List[str]:
        """Split text into overlapping chunks."""
        words = text.split()
        chunks = []
        
        for i in range(0, len(words), self.chunk_size - self.chunk_overlap):
            chunk = " ".join(words[i:i + self.chunk_size])
            if chunk.strip():
                chunks.append(chunk)
        
        return chunks
    
    def add_documents(
        self,
        documents: List[Dict[str, Any]],
        batch_size: int = 100
    ):
        """Add documents to the vector database."""
        try:
            logger.info(f"Adding {len(documents)} documents to vector database")
            
            all_chunks = []
            all_metadata = []
            
            for doc in documents:
                # Extract text content
                text = doc.get('content', doc.get('text', ''))
                if not text:
                    continue
                
                # Chunk the text
                chunks = self._chunk_text(text)
                
                for i, chunk in enumerate(chunks):
                    all_chunks.append(chunk)
                    all_metadata.append({
                        'text': chunk,
                        'source': doc.get('source', 'Unknown'),
                        'title': doc.get('title', ''),
                        'chunk_id': i,
                        'doc_id': doc.get('id', len(self.documents)),
                        'type': doc.get('type', 'document')
                    })
            
            # Process in batches
            for i in range(0, len(all_chunks), batch_size):
                batch_chunks = all_chunks[i:i + batch_size]
                batch_metadata = all_metadata[i:i + batch_size]
                
                # Generate embeddings
                embeddings = self.embedding_model.encode(
                    batch_chunks,
                    convert_to_tensor=False,
                    show_progress_bar=True
                )
                
                # Normalize embeddings for cosine similarity
                embeddings = embeddings / np.linalg.norm(embeddings, axis=1, keepdims=True)
                
                # Add to index
                self.vector_index.add(embeddings.astype('float32'))
                
                # Store metadata
                self.metadata.extend(batch_metadata)
                self.documents.extend(batch_chunks)
            
            # Save index and metadata
            self._save_index()
            
            logger.info(f"Successfully added {len(all_chunks)} chunks to vector database")
            
        except Exception as e:
            logger.error(f"Error adding documents: {str(e)}")
            raise
    
    def search(
        self,
        query: str,
        top_k: int = 5,
        similarity_threshold: float = 0.7
    ) -> List[Dict[str, Any]]:
        """Search for relevant documents using vector similarity."""
        try:
            if not self.documents:
                logger.warning("No documents in vector database")
                return []
            
            # Generate query embedding
            query_embedding = self.embedding_model.encode(
                [query],
                convert_to_tensor=False
            )
            
            # Normalize for cosine similarity
            query_embedding = query_embedding / np.linalg.norm(query_embedding, axis=1, keepdims=True)
            
            # Search
            similarities, indices = self.vector_index.search(
                query_embedding.astype('float32'),
                min(top_k, len(self.documents))
            )
            
            # Filter by similarity threshold and format results
            results = []
            for sim, idx in zip(similarities[0], indices[0]):
                if sim >= similarity_threshold and idx < len(self.metadata):
                    result = {
                        'text': self.documents[idx],
                        'similarity': float(sim),
                        'metadata': self.metadata[idx]
                    }
                    results.append(result)
            
            # Sort by similarity (descending)
            results.sort(key=lambda x: x['similarity'], reverse=True)
            
            return results
            
        except Exception as e:
            logger.error(f"Error searching vector database: {str(e)}")
            return []
    
    def _save_index(self):
        """Save the FAISS index and metadata."""
        try:
            index_path = os.path.join(self.vector_db_path, "faiss_index.index")
            metadata_path = os.path.join(self.vector_db_path, "metadata.pkl")
            
            # Save FAISS index
            faiss.write_index(self.vector_index, index_path)
            
            # Save metadata
            with open(metadata_path, 'wb') as f:
                pickle.dump(self.metadata, f)
            
            logger.info("Vector database saved successfully")
            
        except Exception as e:
            logger.error(f"Error saving vector database: {str(e)}")
    
    def load_sample_data(self):
        """Load sample climate data for demonstration."""
        sample_documents = [
            {
                'id': 'ipcc_ar6_wg1',
                'title': 'IPCC AR6 Working Group I Report',
                'source': 'IPCC',
                'type': 'report',
                'content': '''
                The Intergovernmental Panel on Climate Change (IPCC) Sixth Assessment Report 
                Working Group I contribution provides a comprehensive assessment of the physical 
                science basis of climate change. Key findings include:
                
                1. Global surface temperature has increased by approximately 1.1°C since 1850-1900.
                2. Human influence has warmed the climate at a rate unprecedented in at least 
                   the last 2000 years.
                3. Global warming of 1.5°C and 2°C will be exceeded during the 21st century 
                   unless deep reductions in CO2 and other greenhouse gas emissions occur.
                4. Many changes due to past and future greenhouse gas emissions are irreversible 
                   for centuries to millennia, especially changes in the ocean, ice sheets and 
                   global sea level.
                '''
            },
            {
                'id': 'renewable_energy_2023',
                'title': 'Global Renewable Energy Status Report 2023',
                'source': 'REN21',
                'type': 'report',
                'content': '''
                Renewable energy continues to grow rapidly worldwide, with solar and wind 
                leading the expansion. Key trends include:
                
                1. Solar PV capacity increased by 22% in 2022, reaching 1,047 GW globally.
                2. Wind power capacity grew by 9% to 899 GW.
                3. China leads in renewable energy deployment, followed by the United States 
                   and Germany.
                4. The cost of renewable energy technologies continues to decline, making 
                   them increasingly competitive with fossil fuels.
                5. Energy storage capacity is growing rapidly, supporting grid integration 
                   of variable renewables.
                '''
            },
            {
                'id': 'carbon_pricing_effectiveness',
                'title': 'Effectiveness of Carbon Pricing Policies',
                'source': 'World Bank',
                'type': 'policy_analysis',
                'content': '''
                Carbon pricing mechanisms, including carbon taxes and emissions trading systems, 
                have proven effective in reducing greenhouse gas emissions. Research shows:
                
                1. Carbon pricing can reduce emissions by 5-15% in the first few years of 
                   implementation.
                2. The effectiveness depends on the price level, coverage, and complementary 
                   policies.
                3. Revenue recycling is crucial for political acceptance and economic efficiency.
                4. International cooperation and linking of carbon markets can enhance 
                   effectiveness and reduce costs.
                5. Carbon pricing works best when combined with other climate policies like 
                   renewable energy standards and energy efficiency programs.
                '''
            },
            {
                'id': 'sea_level_rise_projections',
                'title': 'Global Sea Level Rise Projections',
                'source': 'NOAA',
                'type': 'projection',
                'content': '''
                Sea level rise is one of the most significant impacts of climate change. 
                Current projections indicate:
                
                1. Global mean sea level has risen by about 20 cm since 1900.
                2. Under RCP 2.6, sea level is projected to rise by 0.3-0.6 m by 2100.
                3. Under RCP 8.5, sea level could rise by 0.5-1.0 m by 2100.
                4. Regional variations are significant, with some areas experiencing 
                   higher rates of rise.
                5. Long-term commitment to sea level rise means even with emission reductions, 
                   some rise will continue for centuries.
                '''
            }
        ]
        
        logger.info("Loading sample climate data")
        self.add_documents(sample_documents)
    
    def get_database_stats(self) -> Dict[str, Any]:
        """Get statistics about the vector database."""
        return {
            'total_documents': len(self.documents),
            'total_chunks': len(self.metadata),
            'embedding_model': self.embedding_model_name,
            'vector_db_path': self.vector_db_path,
            'index_type': 'FAISS IndexFlatIP'
        }
