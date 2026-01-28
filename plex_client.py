from plexapi.server import PlexServer
from plexapi.myplex import MyPlexAccount
from typing import List, Optional
import logging

logger = logging.getLogger(__name__)


class PlexClient:
    def __init__(self, token: str, server_url: Optional[str] = None):
        """
        Initialize Plex client
        
        Args:
            token: Plex authentication token
            server_url: Optional server URL. If not provided, will use MyPlex account
        """
        self.token = token
        self.server_url = server_url
        self.server = None
        self.account = None
        self.connect()

    def connect(self):
        """Connect to Plex server"""
        try:
            if self.server_url:
                # Connect directly to server
                self.server = PlexServer(self.server_url, self.token)
                logger.info(f"Connected to Plex server: {self.server.friendlyName}")
            else:
                # Connect via MyPlex account
                self.account = MyPlexAccount(token=self.token)
                logger.info(f"Connected to Plex account: {self.account.username}")
        except Exception as e:
            logger.error(f"Failed to connect to Plex: {e}")
            raise

    def get_watchlist(self) -> List[dict]:
        """
        Get user's watchlist
        
        Returns:
            List of dicts with title, year, and type
        """
        try:
            if not self.account:
                self.account = MyPlexAccount(token=self.token)
            
            watchlist = self.account.watchlist()
            
            items = []
            for item in watchlist:
                items.append({
                    'title': item.title,
                    'year': getattr(item, 'year', None),
                    'type': item.type,
                    'rating_key': item.ratingKey
                })
            
            logger.info(f"Retrieved {len(items)} items from watchlist")
            return items
            
        except Exception as e:
            logger.error(f"Failed to get watchlist: {e}")
            return []

    def search_library(self, title: str, library_name: str = None) -> List[dict]:
        """
        Search for a title in the library
        
        Args:
            title: Title to search for
            library_name: Optional library name to search in
            
        Returns:
            List of matching items
        """
        try:
            if not self.server:
                logger.warning("No server connection available for library search")
                return []
            
            if library_name:
                library = self.server.library.section(library_name)
                results = library.search(title=title)
            else:
                results = self.server.library.search(title=title)
            
            items = []
            for item in results:
                items.append({
                    'title': item.title,
                    'year': getattr(item, 'year', None),
                    'type': item.type
                })
            
            return items
            
        except Exception as e:
            logger.error(f"Failed to search library: {e}")
            return []

    def get_server_info(self) -> dict:
        """Get server information"""
        try:
            if self.server:
                return {
                    'name': self.server.friendlyName,
                    'version': self.server.version,
                    'platform': self.server.platform
                }
            return {}
        except Exception as e:
            logger.error(f"Failed to get server info: {e}")
            return {}
