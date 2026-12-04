"""
ARXIV SCANNER MODULE

Handles scientific paper scraping from ArXiv with advanced filtering.

"""

import arxiv
from datetime import datetime, timedelta
import json
import csv
from typing import List, Dict, Optional, Any
from pathlib import Path


class PaperData:
    """Structure for storing scraped paper information."""
    
    def __init__(self):
        self.arxiv_id: str = ""
        self.title: str = ""
        self.authors: List[str] = []
        self.abstract: str = ""
        self.published: datetime = None
        self.updated: datetime = None
        self.categories: List[str] = []
        self.primary_category: str = ""
        self.pdf_url: str = ""
        self.abs_url: str = ""
        self.comment: str = ""
        self.journal_ref: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert paper data to dictionary."""
        return {
            "arxiv_id": self.arxiv_id,
            "title": self.title,
            "authors": self.authors,
            "abstract": self.abstract,
            "published": self.published.strftime("%Y-%m-%d") if self.published else None,
            "updated": self.updated.strftime("%Y-%m-%d") if self.updated else None,
            "categories": self.categories,
            "primary_category": self.primary_category,
            "pdf_url": self.pdf_url,
            "abs_url": self.abs_url,
            "comment": self.comment,
            "journal_ref": self.journal_ref,
        }


class ArXivScanner:
    """Advanced ArXiv paper scanner with date-based filtering."""
    
    CATEGORIES = [
        "cs.AI",
        "cs.LG", 
        "cs.CL",
        "cs.CV",
        "stat.ML"
    ]
    
    KEYWORDS = [
        "large language model",
        "reasoning", 
        "AI Agents",
        "transformer",
        "retrieval-augmented generation",
        "agentic"
    ]
    
    def __init__(self, max_results: int = 10, days_back: int = 30):
        """Initialize ArXiv scanner with configuration."""
        self.max_results = max_results
        self.days_back = days_back
        
        query_parts = [f"cat:{cat}" for cat in self.CATEGORIES]
        keyword_queries = [f"fulltext:{kw}" for kw in self.KEYWORDS]
        
        self._query = " or ".join(query_parts)
        if keyword_queries:
            self._query += " or " + " or ".join(keyword_queries)
    
    def fetch_papers(
        self, 
        categories: Optional[List[str]] = None,
        keywords: Optional[List[str]] = None
    ) -> List[PaperData]:
        """Fetch recent AI papers from ArXiv with filtering."""
        
        if categories:
            self.CATEGORIES = categories
        
        cutoff = datetime.now() - timedelta(days=self.days_back)
        
        print(f"Fetching up to {self.max_results} recent AI papers from ArXiv...")
        
        search = arxiv.Search(
            query=self._query,
            max_results=self.max_results,
            sort_by=arxiv.SortCriterion.SubmittedDate,
            sort_order=arxiv.SortOrder.Descending
        )
        
        client = arxiv.Client(
            page_size=100,
            delay_seconds=3.0,
            num_retries=3
        )
        
        papers: List[PaperData] = []
        
        for result in client.results(search):
            if cutoff and result.published.replace(tzinfo=None) < cutoff:
                continue
            
            paper = PaperData()
            paper.arxiv_id = result.entry_id.split("/")[-1]
            paper.title = result.title
            paper.authors = [a.name for a in result.authors]
            paper.abstract = "\n".join(result.summary.replace("\n", " ").strip().split())
            paper.published = result.published
            paper.updated = result.updated
            paper.categories = result.categories
            paper.primary_category = result.primary_category
            paper.pdf_url = result.pdf_url if result.pdf_url else ""
            paper.abs_url = result.entry_id
            paper.comment = result.comment or ""
            paper.journal_ref = result.journal_ref or ""
            
            papers.append(paper)
        
        print(f"\nFound {len(papers)} relevant AI papers.")
        return papers
    
    def save_results(
        self, 
        papers: List[PaperData], 
        format_type: str = "json"
    ) -> Optional[str]:
        """Save scraped results to files."""
        if not papers:
            return None
        
        output_dir = Path("arxiv_outputs")
        output_dir.mkdir(exist_ok=True)
        
        if format_type == "json":
            json_path = output_dir / "arxiv_ai_papers.json"
            with open(json_path, "w", encoding="utf-8") as f:
                json.dump([p.to_dict() for p in papers], f, indent=2)
        elif format_type == "csv":
            csv_path = output_dir / "arxiv_ai_papers.csv"
            with open(csv_path, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=papers[0].to_dict().keys())
                writer.writeheader()
                writer.writerows(p.to_dict() for p in papers)
        
        return str(output_dir / "arxiv_ai_papers.json")