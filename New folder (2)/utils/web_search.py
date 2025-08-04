"""
Utility functions for web search and content extraction.
"""

import requests
import json
from typing import List, Dict, Any, Optional
from bs4 import BeautifulSoup
import re
import time
from urllib.parse import urlparse, urljoin
from config.config import SERPER_API_KEY, SEARCH_RESULTS_COUNT
from utils.logger import setup_logger

# Set up logger
logger = setup_logger("web_search")

def search_web(query: str, num_results: int = SEARCH_RESULTS_COUNT) -> List[Dict[str, Any]]:
    """
    Search the web using Google Search API via Serper.
    
    Args:
        query (str): Search query.
        num_results (int, optional): Number of results to return. Defaults to SEARCH_RESULTS_COUNT.
        
    Returns:
        List[Dict[str, Any]]: List of search results with title, url, and snippet.
    """
    if not SERPER_API_KEY:
        logger.warning("SERPER_API_KEY not set. Using fallback search method.")
        return fallback_search(query, num_results)
    
    try:
        url = "https://google.serper.dev/search"
        payload = json.dumps({
            "q": query,
            "num": num_results
        })
        headers = {
            'X-API-KEY': SERPER_API_KEY,
            'Content-Type': 'application/json'
        }
        
        response = requests.request("POST", url, headers=headers, data=payload)
        response.raise_for_status()
        
        search_results = []
        data = response.json()
        
        # Process organic results
        if "organic" in data:
            for result in data["organic"]:
                search_results.append({
                    "title": result.get("title", ""),
                    "url": result.get("link", ""),
                    "snippet": result.get("snippet", "")
                })
        
        return search_results[:num_results]
    
    except Exception as e:
        logger.error(f"Error searching web with Serper API: {e}")
        return fallback_search(query, num_results)

def fallback_search(query: str, num_results: int = SEARCH_RESULTS_COUNT) -> List[Dict[str, Any]]:
    """
    Fallback search method using DuckDuckGo.
    
    Args:
        query (str): Search query.
        num_results (int, optional): Number of results to return. Defaults to SEARCH_RESULTS_COUNT.
        
    Returns:
        List[Dict[str, Any]]: List of search results with title, url, and snippet.
    """
    try:
        # Use DuckDuckGo as a fallback
        url = f"https://html.duckduckgo.com/html/?q={query}"
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, "html.parser")
        results = soup.find_all("div", class_="result")
        
        search_results = []
        for result in results[:num_results]:
            title_elem = result.find("a", class_="result__a")
            snippet_elem = result.find("a", class_="result__snippet")
            
            if title_elem and title_elem.get("href"):
                url = title_elem.get("href")
                # Extract actual URL from DuckDuckGo redirect
                if "duckduckgo.com/l/?uddg=" in url:
                    url = url.split("uddg=")[1].split("&")[0]
                
                search_results.append({
                    "title": title_elem.text.strip(),
                    "url": url,
                    "snippet": snippet_elem.text.strip() if snippet_elem else ""
                })
        
        return search_results
    
    except Exception as e:
        logger.error(f"Error in fallback search: {e}")
        return []

def extract_webpage_content(url: str) -> str:
    """
    Extract content from a webpage.
    
    Args:
        url (str): URL of the webpage.
        
    Returns:
        str: Extracted content.
    """
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, "html.parser")
        
        # Remove script and style elements
        for script in soup(["script", "style"]):
            script.extract()
        
        # Get text
        text = soup.get_text()
        
        # Break into lines and remove leading and trailing space on each
        lines = (line.strip() for line in text.splitlines())
        
        # Break multi-headlines into a line each
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        
        # Remove blank lines
        text = '\n'.join(chunk for chunk in chunks if chunk)
        
        return text
    
    except Exception as e:
        logger.error(f"Error extracting content from {url}: {e}")
        return f"[Error extracting content: {str(e)}]"

def extract_links_from_webpage(url: str) -> List[str]:
    """
    Extract links from a webpage.
    
    Args:
        url (str): URL of the webpage.
        
    Returns:
        List[str]: List of links.
    """
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, "html.parser")
        base_url = urlparse(url).scheme + "://" + urlparse(url).netloc
        
        links = []
        for link in soup.find_all('a', href=True):
            href = link['href']
            
            # Convert relative URLs to absolute URLs
            if not bool(urlparse(href).netloc):
                href = urljoin(base_url, href)
            
            # Filter out non-HTTP/HTTPS links and anchors
            if href.startswith(('http://', 'https://')) and '#' not in href:
                links.append(href)
        
        return links
    
    except Exception as e:
        logger.error(f"Error extracting links from {url}: {e}")
        return []

def search_and_extract(query: str, num_results: int = 3) -> Dict[str, Any]:
    """
    Search the web and extract content from top results.
    
    Args:
        query (str): Search query.
        num_results (int, optional): Number of results to extract content from. Defaults to 3.
        
    Returns:
        Dict[str, Any]: Dictionary with search results and extracted content.
    """
    try:
        # Search the web
        search_results = search_web(query, num_results * 2)  # Get more results in case some fail
        
        # Extract content from top results
        results_with_content = []
        for result in search_results[:num_results]:
            try:
                content = extract_webpage_content(result["url"])
                results_with_content.append({
                    "title": result["title"],
                    "url": result["url"],
                    "content": content
                })
            except Exception as e:
                logger.error(f"Error extracting content from {result['url']}: {e}")
        
        return {
            "query": query,
            "results": results_with_content
        }
    
    except Exception as e:
        logger.error(f"Error in search_and_extract for query '{query}': {e}")
        return {
            "query": query,
            "results": []
        }

def is_valid_url(url: str) -> bool:
    """
    Check if a URL is valid.
    
    Args:
        url (str): URL to check.
        
    Returns:
        bool: True if valid, False otherwise.
    """
    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc])
    except Exception:
        return False

def download_file(url: str, save_path: str) -> bool:
    """
    Download a file from a URL.
    
    Args:
        url (str): URL of the file.
        save_path (str): Path to save the file.
        
    Returns:
        bool: True if successful, False otherwise.
    """
    try:
        if not is_valid_url(url):
            logger.error(f"Invalid URL: {url}")
            return False
        
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        
        response = requests.get(url, headers=headers, stream=True)
        response.raise_for_status()
        
        with open(save_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
        
        logger.info(f"Successfully downloaded file from {url} to {save_path}")
        return True
    
    except Exception as e:
        logger.error(f"Error downloading file from {url}: {e}")
        return False