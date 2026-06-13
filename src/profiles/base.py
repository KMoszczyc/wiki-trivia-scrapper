from abc import ABC, abstractmethod
from typing import List, Dict, Any

class ExtractorProfile(ABC):
    """
    Abstract base class defining an extraction profile for a specific entity type 
    (e.g., People, Countries, Battles).
    """

    @property
    @abstractmethod
    def name(self) -> str:
        """The name of the profile (e.g., 'people', 'battles')."""
        pass

    @property
    def wiki_language(self) -> str:
        """The target Wikipedia language (e.g., 'en', 'pl'). Defaults to 'en'."""
        return "en"

    @abstractmethod
    def get_date_intervals(self) -> List[str]:
        """
        Returns a list of SPARQL FILTER strings to partition the Phase 1 queries.
        Example: ['FILTER(?date < "1000-01-01"^^xsd:dateTime)', ...]
        """
        pass

    @abstractmethod
    def get_phase1_query(self, date_filter: str) -> str:
        """
        Returns the Phase 1 SPARQL query given a specific date_filter.
        This query must return at least `?subject` and `?links`.
        """
        pass

    @abstractmethod
    def get_phase2_query(self, uris_str: str) -> str:
        """
        Returns the Phase 2 SPARQL query to fetch details for a batch of URIs.
        `uris_str` is a space-separated string of URIs (e.g., 'wd:Q1 wd:Q2').
        """
        pass

    @abstractmethod
    def parse_results(self, bindings: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Parses the raw SPARQL JSON bindings from Phase 2 into a clean list of dictionaries.
        """
        pass

    def calculate_hpi(self, item: Dict[str, Any]) -> float:
        """
        Calculates the Historical Popularity Index for a given item.
        Default implementation is sitelinks * pageviews.
        Can be overridden to add regional penalties.
        """
        return float(item.get('links', 0) * max(item.get('pageviews', 1), 1))
