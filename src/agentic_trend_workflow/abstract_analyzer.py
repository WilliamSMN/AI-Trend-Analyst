"""
ABSTRACT ANALYZER MODULE

Analyzes paper abstracts using Ollama API to evaluate their impact on current events.

Configuration:
- OLLAMA_BASE_URL = "http://localhost:11434"
- MODEL_NAME = "qwen3.5:4b"

"""

import requests
import re
from typing import Dict, Any, Optional, List


class AbstractAnalyzer:
    """Analyzes paper abstracts to score their technological impact on current events."""
    
    OLLAMA_BASE_URL = "http://localhost:11434"
    MODEL_NAME = "qwen3.5:4b"
    
    def __init__(self):
        """Initialize the Abstract Analyzer."""
        self.ollama_url = f"{self.OLLAMA_BASE_URL}/api/generate"
        self._check_connection()
    
    def _check_connection(self) -> bool:
        """Check if Ollama API is accessible."""
        try:
            response = requests.get(f"{self.OLLAMA_BASE_URL}/api/tags", timeout=5)
            return response.status_code == 200
        except Exception as e:
            print(f"Warning: Could not connect to Ollama at {self.OLLAMA_BASE_URL}: {e}")
            return False
    
    def analyze_abstract(self, abstract: str, keywords: Optional[List[str]] = None) -> Dict[str, Any]:
        """Analyze an abstract for technological advances impacting current events."""
        
        if not abstract or not abstract.strip():
            return {"error": "Empty abstract provided", "score": 0}

        print(f"\nBuilding prompt...")
        prompt = self._build_prompt(abstract, keywords)

        print(f"Analyzing abstract with {self.MODEL_NAME}...")
        try:
            response = requests.post(
                self.ollama_url,
                json={"model": self.MODEL_NAME, "prompt": prompt, "stream": False},
                timeout=120
            )
            
            if response.status_code == 200:
                result = response.json()
                output = result.get("response", "")
                #print(f"LLM response: {output}")
                score = self._parse_score(output)
                
                return {"success": True, "score": score, "output": output}
            else:
                return {"error": f"Ollama API returned status {response.status_code}", "score": 0}
                
        except requests.exceptions.ConnectionError:
            return {"error": "Could not connect to Ollama API", "score": 0, 
                    "message": "Please ensure Ollama is running at http://localhost:11434"}
        except Exception as e:
            print(f"Error analyzing abstract: {e}")
            return {"error": str(e), "score": 0}
    
    def _build_prompt(self, abstract: str, keywords: Optional[List[str]] = None) -> str:
        """Build the prompt sent to Ollama for analysis."""
        
        prompt = f"""Analyze this paper abstract and score its technological impact on current events (0-5).

Abstract:
{abstract}

Scoring criteria:
- 0: No technological advance, purely theoretical or historical  
- 1-2: Incremental improvement, minor technical enhancement
- 3: Significant advance with potential for real-world applications
- 4: Major breakthrough that could transform current technology fields
- 5: Revolutionary impact on current events and future trends

Provide ONLY a score from 0 to 5 based on how this technology advances AI, ML, or computing developments."""
        
        if keywords:
            prompt += f"\nFocus on keywords related to: {', '.join(keywords)}"
        
        return prompt
    
    def _parse_score(self, output: str) -> Optional[float]:
        """Parse the numerical score (0-5) from the Ollama response."""
        matches = re.findall(r'\b([0-5](?:\.\d+)?)\b', output.strip())
        if matches:
            # Take the last match in case the model adds some text before the score
            return float(matches[-1])
        print("Warning: Could not find a score in the LLM's response.")
        return None
    
    def batch_analyze(self, abstracts: list, keywords: Optional[List[str]] = None) -> list:
        """Analyze multiple abstracts."""
        results = []
        for i, abstract in enumerate(abstracts):
            result = self.analyze_abstract(abstract, keywords)
            results.append(result)
        return results


if __name__ == "__main__":
    print("Abstract Analyzer Module loaded successfully")
    
    # Test the analyzer with a sample abstract
    test_abstract = """DeepMind's new research presents a novel transformer architecture called Mamba 
for sequence modeling. Unlike traditional RNNs, Mamba uses state-space models 
that achieve linear computational complexity while maintaining constant memory 
usage. The model outperforms existing recurrent architectures on tasks like 
machine translation and text classification, with applications extending to 
real-time speech recognition where latency is critical."""
    
    analyzer = AbstractAnalyzer()
    
    if not analyzer._check_connection():
        print("Warning: Could not verify Ollama connection.")
    else:
        result = analyzer.analyze_abstract(test_abstract)
        print(f"Score: {result.get('score', 'N/A')}/5")
