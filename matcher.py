import re
from rapidfuzz import fuzz
from typing import List, Tuple, Optional
import logging

logger = logging.getLogger(__name__)


class TitleMatcher:
    def __init__(self, similarity_threshold: int = 85):
        """
        Initialize title matcher
        
        Args:
            similarity_threshold: Minimum similarity score (0-100) for a match
        """
        self.similarity_threshold = similarity_threshold

    def extract_titles_from_message(self, message: str) -> List[str]:
        """
        Extract potential movie/series titles from a message
        
        Args:
            message: The message text
            
        Returns:
            List of potential titles
        """
        # Common patterns for title announcements
        patterns = [
            r'(?:añadido|agregado|subido|nuevo|nueva)\s+["\']([^"\']+)["\']',  # "añadido 'Título'"
            r'["\']([^"\']+)["\']',  # Any text in quotes
            r'(?:película|serie|film|movie|show):\s*(.+?)(?:\n|$)',  # "película: Título"
            r'^-\s*(.+?)(?:\n|$)',  # "- Título" (list format)
            r'^\d+\.\s*(.+?)(?:\n|$)',  # "1. Título" (numbered list)
        ]
        
        titles = []
        for pattern in patterns:
            matches = re.finditer(pattern, message, re.IGNORECASE | re.MULTILINE)
            for match in matches:
                title = match.group(1).strip()
                if title and len(title) > 2:  # Avoid very short matches
                    titles.append(title)
        
        # If no patterns matched, try to extract capitalized phrases
        if not titles:
            # Look for capitalized words (potential titles)
            capitalized_pattern = r'\b([A-Z][a-zA-Z\s]+(?:[A-Z][a-zA-Z\s]+)*)\b'
            matches = re.finditer(capitalized_pattern, message)
            for match in matches:
                title = match.group(1).strip()
                if len(title) > 5:  # Longer threshold for capitalized extraction
                    titles.append(title)
        
        # Remove duplicates while preserving order
        seen = set()
        unique_titles = []
        for title in titles:
            title_lower = title.lower()
            if title_lower not in seen:
                seen.add(title_lower)
                unique_titles.append(title)
        
        logger.info(f"Extracted {len(unique_titles)} potential titles from message")
        return unique_titles

    def clean_title(self, title: str) -> str:
        """
        Clean a title for better matching
        
        Args:
            title: The title to clean
            
        Returns:
            Cleaned title
        """
        # Remove year in parentheses
        title = re.sub(r'\s*\(\d{4}\)\s*', ' ', title)
        
        # Remove common prefixes/suffixes
        title = re.sub(r'\s*(temporada|season|s\d+|parte|part)\s*\d*\s*', ' ', title, flags=re.IGNORECASE)
        
        # Remove extra whitespace
        title = ' '.join(title.split())
        
        return title.strip()

    def calculate_similarity(self, title1: str, title2: str) -> int:
        """
        Calculate similarity between two titles
        
        Args:
            title1: First title
            title2: Second title
            
        Returns:
            Similarity score (0-100)
        """
        # Clean both titles
        clean1 = self.clean_title(title1).lower()
        clean2 = self.clean_title(title2).lower()
        
        # Use token sort ratio for better matching with word order differences
        similarity = fuzz.token_sort_ratio(clean1, clean2)
        
        return similarity

    def find_matches(self, extracted_titles: List[str], watchlist: List[dict]) -> List[Tuple[str, dict, int]]:
        """
        Find matches between extracted titles and watchlist
        
        Args:
            extracted_titles: Titles extracted from message
            watchlist: User's watchlist items
            
        Returns:
            List of tuples (extracted_title, watchlist_item, similarity_score)
        """
        matches = []
        
        for extracted_title in extracted_titles:
            best_match = None
            best_score = 0
            
            for watchlist_item in watchlist:
                watchlist_title = watchlist_item['title']
                similarity = self.calculate_similarity(extracted_title, watchlist_title)
                
                if similarity > best_score and similarity >= self.similarity_threshold:
                    best_score = similarity
                    best_match = watchlist_item
            
            if best_match:
                matches.append((extracted_title, best_match, best_score))
                logger.info(f"Match found: '{extracted_title}' -> '{best_match['title']}' ({best_score}%)")
        
        return matches

    def format_match_message(self, extracted_title: str, watchlist_item: dict, similarity: int) -> str:
        """
        Format a match notification message
        
        Args:
            extracted_title: Title extracted from friend's message
            watchlist_item: Matching watchlist item
            similarity: Similarity score
            
        Returns:
            Formatted message
        """
        title = watchlist_item['title']
        year = watchlist_item.get('year', 'N/A')
        media_type = watchlist_item.get('type', 'unknown')
        
        # Emoji based on media type
        emoji = "🎬" if media_type == "movie" else "📺" if media_type == "show" else "🎭"
        
        message = f"{emoji} **¡Coincidencia encontrada!**\n\n"
        message += f"**Tu amigo añadió:** {extracted_title}\n"
        message += f"**En tu watchlist:** {title}"
        
        if year and year != 'N/A':
            message += f" ({year})"
        
        message += f"\n**Tipo:** {media_type.capitalize()}"
        message += f"\n**Similitud:** {similarity}%"
        
        return message
