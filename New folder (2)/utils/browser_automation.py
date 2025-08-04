"""
Utility for browser automation using Playwright.
"""

import os
import sys
import time
import asyncio
from typing import Dict, Any, List, Optional, Union, Tuple
from pathlib import Path
from playwright.async_api import async_playwright, Browser, Page, ElementHandle
from config.config import BROWSER_TIMEOUT, HEADLESS_BROWSER
from utils.logger import setup_logger

# Set up logger
logger = setup_logger("browser_automation")

class BrowserAutomation:
    """
    Class for browser automation using Playwright.
    """
    
    def __init__(self, headless: bool = HEADLESS_BROWSER, timeout: int = BROWSER_TIMEOUT):
        """
        Initialize the BrowserAutomation.
        
        Args:
            headless (bool, optional): Whether to run the browser in headless mode. Defaults to HEADLESS_BROWSER.
            timeout (int, optional): Browser timeout in seconds. Defaults to BROWSER_TIMEOUT.
        """
        self.headless = headless
        self.timeout = timeout
        self.browser = None
        self.page = None
        self.context = None
        self.playwright = None
    
    async def start(self) -> bool:
        """
        Start the browser.
        
        Returns:
            bool: True if successful, False otherwise.
        """
        try:
            self.playwright = await async_playwright().start()
            self.browser = await self.playwright.chromium.launch(headless=self.headless)
            self.context = await self.browser.new_context()
            self.page = await self.context.new_page()
            
            # Set default timeout
            self.page.set_default_timeout(self.timeout * 1000)
            
            logger.info("Browser started successfully")
            return True
        
        except Exception as e:
            logger.error(f"Error starting browser: {e}")
            return False
    
    async def stop(self) -> bool:
        """
        Stop the browser.
        
        Returns:
            bool: True if successful, False otherwise.
        """
        try:
            if self.browser:
                await self.browser.close()
            
            if self.playwright:
                await self.playwright.stop()
            
            self.browser = None
            self.page = None
            self.context = None
            self.playwright = None
            
            logger.info("Browser stopped successfully")
            return True
        
        except Exception as e:
            logger.error(f"Error stopping browser: {e}")
            return False
    
    async def navigate(self, url: str) -> bool:
        """
        Navigate to a URL.
        
        Args:
            url (str): URL to navigate to.
            
        Returns:
            bool: True if successful, False otherwise.
        """
        try:
            if not self.page:
                logger.error("Browser not started")
                return False
            
            await self.page.goto(url)
            logger.info(f"Navigated to {url}")
            return True
        
        except Exception as e:
            logger.error(f"Error navigating to {url}: {e}")
            return False
    
    async def get_page_content(self) -> str:
        """
        Get the content of the current page.
        
        Returns:
            str: Page content.
        """
        try:
            if not self.page:
                logger.error("Browser not started")
                return ""
            
            content = await self.page.content()
            return content
        
        except Exception as e:
            logger.error(f"Error getting page content: {e}")
            return ""
    
    async def get_page_text(self) -> str:
        """
        Get the text content of the current page.
        
        Returns:
            str: Page text content.
        """
        try:
            if not self.page:
                logger.error("Browser not started")
                return ""
            
            text = await self.page.evaluate("() => document.body.innerText")
            return text
        
        except Exception as e:
            logger.error(f"Error getting page text: {e}")
            return ""
    
    async def screenshot(self, path: str) -> bool:
        """
        Take a screenshot of the current page.
        
        Args:
            path (str): Path to save the screenshot.
            
        Returns:
            bool: True if successful, False otherwise.
        """
        try:
            if not self.page:
                logger.error("Browser not started")
                return False
            
            await self.page.screenshot(path=path)
            logger.info(f"Screenshot saved to {path}")
            return True
        
        except Exception as e:
            logger.error(f"Error taking screenshot: {e}")
            return False
    
    async def click(self, selector: str) -> bool:
        """
        Click an element on the page.
        
        Args:
            selector (str): CSS selector of the element.
            
        Returns:
            bool: True if successful, False otherwise.
        """
        try:
            if not self.page:
                logger.error("Browser not started")
                return False
            
            await self.page.click(selector)
            logger.info(f"Clicked element with selector: {selector}")
            return True
        
        except Exception as e:
            logger.error(f"Error clicking element with selector {selector}: {e}")
            return False
    
    async def type(self, selector: str, text: str) -> bool:
        """
        Type text into an input element.
        
        Args:
            selector (str): CSS selector of the input element.
            text (str): Text to type.
            
        Returns:
            bool: True if successful, False otherwise.
        """
        try:
            if not self.page:
                logger.error("Browser not started")
                return False
            
            await self.page.fill(selector, text)
            logger.info(f"Typed text into element with selector: {selector}")
            return True
        
        except Exception as e:
            logger.error(f"Error typing text into element with selector {selector}: {e}")
            return False
    
    async def wait_for_selector(self, selector: str, timeout: Optional[int] = None) -> bool:
        """
        Wait for an element to appear on the page.
        
        Args:
            selector (str): CSS selector of the element.
            timeout (Optional[int], optional): Timeout in seconds. Defaults to None.
            
        Returns:
            bool: True if the element appeared, False otherwise.
        """
        try:
            if not self.page:
                logger.error("Browser not started")
                return False
            
            if timeout is None:
                timeout = self.timeout
            
            await self.page.wait_for_selector(selector, timeout=timeout * 1000)
            logger.info(f"Element with selector {selector} appeared")
            return True
        
        except Exception as e:
            logger.error(f"Error waiting for element with selector {selector}: {e}")
            return False
    
    async def wait_for_navigation(self, timeout: Optional[int] = None) -> bool:
        """
        Wait for navigation to complete.
        
        Args:
            timeout (Optional[int], optional): Timeout in seconds. Defaults to None.
            
        Returns:
            bool: True if navigation completed, False otherwise.
        """
        try:
            if not self.page:
                logger.error("Browser not started")
                return False
            
            if timeout is None:
                timeout = self.timeout
            
            await self.page.wait_for_load_state("networkidle", timeout=timeout * 1000)
            logger.info("Navigation completed")
            return True
        
        except Exception as e:
            logger.error(f"Error waiting for navigation: {e}")
            return False
    
    async def get_element_text(self, selector: str) -> str:
        """
        Get the text content of an element.
        
        Args:
            selector (str): CSS selector of the element.
            
        Returns:
            str: Text content of the element.
        """
        try:
            if not self.page:
                logger.error("Browser not started")
                return ""
            
            element = await self.page.query_selector(selector)
            
            if element:
                text = await element.inner_text()
                return text
            else:
                logger.warning(f"Element with selector {selector} not found")
                return ""
        
        except Exception as e:
            logger.error(f"Error getting text of element with selector {selector}: {e}")
            return ""
    
    async def get_element_attribute(self, selector: str, attribute: str) -> str:
        """
        Get an attribute of an element.
        
        Args:
            selector (str): CSS selector of the element.
            attribute (str): Attribute name.
            
        Returns:
            str: Attribute value.
        """
        try:
            if not self.page:
                logger.error("Browser not started")
                return ""
            
            element = await self.page.query_selector(selector)
            
            if element:
                value = await element.get_attribute(attribute)
                return value if value is not None else ""
            else:
                logger.warning(f"Element with selector {selector} not found")
                return ""
        
        except Exception as e:
            logger.error(f"Error getting attribute {attribute} of element with selector {selector}: {e}")
            return ""
    
    async def get_elements(self, selector: str) -> List[ElementHandle]:
        """
        Get all elements matching a selector.
        
        Args:
            selector (str): CSS selector.
            
        Returns:
            List[ElementHandle]: List of elements.
        """
        try:
            if not self.page:
                logger.error("Browser not started")
                return []
            
            elements = await self.page.query_selector_all(selector)
            return elements
        
        except Exception as e:
            logger.error(f"Error getting elements with selector {selector}: {e}")
            return []
    
    async def scroll(self, x: int = 0, y: int = 0) -> bool:
        """
        Scroll the page.
        
        Args:
            x (int, optional): Horizontal scroll amount. Defaults to 0.
            y (int, optional): Vertical scroll amount. Defaults to 0.
            
        Returns:
            bool: True if successful, False otherwise.
        """
        try:
            if not self.page:
                logger.error("Browser not started")
                return False
            
            await self.page.evaluate(f"window.scrollBy({x}, {y})")
            logger.info(f"Scrolled by ({x}, {y})")
            return True
        
        except Exception as e:
            logger.error(f"Error scrolling: {e}")
            return False
    
    async def scroll_to_bottom(self) -> bool:
        """
        Scroll to the bottom of the page.
        
        Returns:
            bool: True if successful, False otherwise.
        """
        try:
            if not self.page:
                logger.error("Browser not started")
                return False
            
            await self.page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            logger.info("Scrolled to bottom")
            return True
        
        except Exception as e:
            logger.error(f"Error scrolling to bottom: {e}")
            return False
    
    async def scroll_to_element(self, selector: str) -> bool:
        """
        Scroll to an element.
        
        Args:
            selector (str): CSS selector of the element.
            
        Returns:
            bool: True if successful, False otherwise.
        """
        try:
            if not self.page:
                logger.error("Browser not started")
                return False
            
            element = await self.page.query_selector(selector)
            
            if element:
                await element.scroll_into_view_if_needed()
                logger.info(f"Scrolled to element with selector: {selector}")
                return True
            else:
                logger.warning(f"Element with selector {selector} not found")
                return False
        
        except Exception as e:
            logger.error(f"Error scrolling to element with selector {selector}: {e}")
            return False
    
    async def execute_javascript(self, script: str) -> Any:
        """
        Execute JavaScript on the page.
        
        Args:
            script (str): JavaScript code to execute.
            
        Returns:
            Any: Result of the script execution.
        """
        try:
            if not self.page:
                logger.error("Browser not started")
                return None
            
            result = await self.page.evaluate(script)
            return result
        
        except Exception as e:
            logger.error(f"Error executing JavaScript: {e}")
            return None
    
    async def get_cookies(self) -> List[Dict[str, Any]]:
        """
        Get all cookies.
        
        Returns:
            List[Dict[str, Any]]: List of cookies.
        """
        try:
            if not self.context:
                logger.error("Browser not started")
                return []
            
            cookies = await self.context.cookies()
            return cookies
        
        except Exception as e:
            logger.error(f"Error getting cookies: {e}")
            return []
    
    async def set_cookies(self, cookies: List[Dict[str, Any]]) -> bool:
        """
        Set cookies.
        
        Args:
            cookies (List[Dict[str, Any]]): List of cookies.
            
        Returns:
            bool: True if successful, False otherwise.
        """
        try:
            if not self.context:
                logger.error("Browser not started")
                return False
            
            await self.context.add_cookies(cookies)
            logger.info("Cookies set successfully")
            return True
        
        except Exception as e:
            logger.error(f"Error setting cookies: {e}")
            return False
    
    async def clear_cookies(self) -> bool:
        """
        Clear all cookies.
        
        Returns:
            bool: True if successful, False otherwise.
        """
        try:
            if not self.context:
                logger.error("Browser not started")
                return False
            
            await self.context.clear_cookies()
            logger.info("Cookies cleared successfully")
            return True
        
        except Exception as e:
            logger.error(f"Error clearing cookies: {e}")
            return False
    
    async def new_page(self) -> Optional[Page]:
        """
        Open a new page.
        
        Returns:
            Optional[Page]: New page or None if failed.
        """
        try:
            if not self.context:
                logger.error("Browser not started")
                return None
            
            page = await self.context.new_page()
            logger.info("New page opened")
            return page
        
        except Exception as e:
            logger.error(f"Error opening new page: {e}")
            return None
    
    async def close_page(self, page: Optional[Page] = None) -> bool:
        """
        Close a page.
        
        Args:
            page (Optional[Page], optional): Page to close. Defaults to None (current page).
            
        Returns:
            bool: True if successful, False otherwise.
        """
        try:
            if page is None:
                if not self.page:
                    logger.error("Browser not started")
                    return False
                
                page = self.page
            
            await page.close()
            logger.info("Page closed")
            return True
        
        except Exception as e:
            logger.error(f"Error closing page: {e}")
            return False
    
    async def get_page_url(self) -> str:
        """
        Get the URL of the current page.
        
        Returns:
            str: Page URL.
        """
        try:
            if not self.page:
                logger.error("Browser not started")
                return ""
            
            return self.page.url
        
        except Exception as e:
            logger.error(f"Error getting page URL: {e}")
            return ""
    
    async def get_page_title(self) -> str:
        """
        Get the title of the current page.
        
        Returns:
            str: Page title.
        """
        try:
            if not self.page:
                logger.error("Browser not started")
                return ""
            
            return await self.page.title()
        
        except Exception as e:
            logger.error(f"Error getting page title: {e}")
            return ""
    
    async def press_key(self, key: str) -> bool:
        """
        Press a key.
        
        Args:
            key (str): Key to press (e.g., "Enter", "ArrowDown").
            
        Returns:
            bool: True if successful, False otherwise.
        """
        try:
            if not self.page:
                logger.error("Browser not started")
                return False
            
            await self.page.keyboard.press(key)
            logger.info(f"Pressed key: {key}")
            return True
        
        except Exception as e:
            logger.error(f"Error pressing key {key}: {e}")
            return False
    
    async def wait_for_download(self, timeout: Optional[int] = None) -> Optional[str]:
        """
        Wait for a download to complete.
        
        Args:
            timeout (Optional[int], optional): Timeout in seconds. Defaults to None.
            
        Returns:
            Optional[str]: Path to the downloaded file or None if failed.
        """
        try:
            if not self.page:
                logger.error("Browser not started")
                return None
            
            if timeout is None:
                timeout = self.timeout
            
            with self.page.expect_download(timeout=timeout * 1000) as download_info:
                # Trigger the download (e.g., by clicking a button)
                # This should be done by the caller before calling this method
                pass
            
            download = download_info.value
            path = await download.path()
            
            logger.info(f"Download completed: {path}")
            return str(path)
        
        except Exception as e:
            logger.error(f"Error waiting for download: {e}")
            return None
    
    async def wait_for_file_chooser(self, timeout: Optional[int] = None) -> bool:
        """
        Wait for a file chooser dialog and handle it.
        
        Args:
            timeout (Optional[int], optional): Timeout in seconds. Defaults to None.
            
        Returns:
            bool: True if successful, False otherwise.
        """
        try:
            if not self.page:
                logger.error("Browser not started")
                return False
            
            if timeout is None:
                timeout = self.timeout
            
            with self.page.expect_file_chooser(timeout=timeout * 1000) as file_chooser_info:
                # Trigger the file chooser (e.g., by clicking a button)
                # This should be done by the caller before calling this method
                pass
            
            file_chooser = file_chooser_info.value
            
            # Set the files to upload (should be provided by the caller)
            # await file_chooser.set_files(files)
            
            logger.info("File chooser handled")
            return True
        
        except Exception as e:
            logger.error(f"Error handling file chooser: {e}")
            return False
    
    async def upload_file(self, selector: str, file_path: str) -> bool:
        """
        Upload a file.
        
        Args:
            selector (str): CSS selector of the file input element.
            file_path (str): Path to the file to upload.
            
        Returns:
            bool: True if successful, False otherwise.
        """
        try:
            if not self.page:
                logger.error("Browser not started")
                return False
            
            await self.page.set_input_files(selector, file_path)
            logger.info(f"File uploaded: {file_path}")
            return True
        
        except Exception as e:
            logger.error(f"Error uploading file {file_path}: {e}")
            return False
    
    async def get_page_html(self) -> str:
        """
        Get the HTML content of the current page.
        
        Returns:
            str: HTML content.
        """
        try:
            if not self.page:
                logger.error("Browser not started")
                return ""
            
            html = await self.page.content()
            return html
        
        except Exception as e:
            logger.error(f"Error getting page HTML: {e}")
            return ""
    
    async def get_element_html(self, selector: str) -> str:
        """
        Get the HTML content of an element.
        
        Args:
            selector (str): CSS selector of the element.
            
        Returns:
            str: HTML content of the element.
        """
        try:
            if not self.page:
                logger.error("Browser not started")
                return ""
            
            element = await self.page.query_selector(selector)
            
            if element:
                html = await self.page.evaluate("(element) => element.outerHTML", element)
                return html
            else:
                logger.warning(f"Element with selector {selector} not found")
                return ""
        
        except Exception as e:
            logger.error(f"Error getting HTML of element with selector {selector}: {e}")
            return ""
    
    async def wait_for_function(self, function: str, timeout: Optional[int] = None) -> bool:
        """
        Wait for a JavaScript function to return a truthy value.
        
        Args:
            function (str): JavaScript function to evaluate.
            timeout (Optional[int], optional): Timeout in seconds. Defaults to None.
            
        Returns:
            bool: True if the function returned a truthy value, False otherwise.
        """
        try:
            if not self.page:
                logger.error("Browser not started")
                return False
            
            if timeout is None:
                timeout = self.timeout
            
            await self.page.wait_for_function(function, timeout=timeout * 1000)
            logger.info("Function returned truthy value")
            return True
        
        except Exception as e:
            logger.error(f"Error waiting for function: {e}")
            return False
    
    async def wait_for_timeout(self, timeout: int) -> None:
        """
        Wait for a specified amount of time.
        
        Args:
            timeout (int): Timeout in milliseconds.
        """
        try:
            if not self.page:
                logger.error("Browser not started")
                return
            
            await self.page.wait_for_timeout(timeout)
        
        except Exception as e:
            logger.error(f"Error waiting for timeout: {e}")