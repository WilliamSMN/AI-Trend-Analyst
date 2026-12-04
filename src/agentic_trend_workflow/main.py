import re
from arxiv_scanner import ArXivScanner
from abstract_analyzer import AbstractAnalyzer

#---------------Scrapping---------------
scanner = ArXivScanner()

print("\n========== Fetching Papers ==========")
papers = scanner.fetch_papers()
scanner.save_results(papers)

#---------------Papers analysis---------------
#...............1 - Abstract analysis.........
analyzer = AbstractAnalyzer()

print("\n========== Analyzing Paper Abstracts ==========")
if not analyzer._check_connection():
        print("Warning: Could not verify Ollama connection")

print(f"Analyzing {len(papers)} papers...")

for i, paper in enumerate(papers):
    if paper.abstract and paper.abstract.strip():
        abstract_text = paper.abstract
        
        result = analyzer.analyze_abstract(paper.abstract)
        
        print(f"\nPaper {i+1}: Title: {paper.title}")
        print(f"Score: {result.get('score', 'N/A')}/5")
        if 'output' in result:
            output = result['output']
            score_match = re.search(r'Score:\s*([\d.]+)', output)
            if score_match:
                print(f"Detailed Output: {output[:200]}")

print("\n========== Analysis Complete ==========")

#...............2 - Papers deep analysis......

