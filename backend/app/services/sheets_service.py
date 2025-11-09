"""
Google Sheets Service

Handles all interactions with our tech stack database stored in Google Sheets.

Why Google Sheets?
- Easy to edit and visualize data
- No database setup needed
- Non-technical team members can update tools
- Free for small-scale usage

Later, we can swap this with Supabase by just changing this service!
"""

import os
from typing import List, Dict, Optional
import gspread
from oauth2client.service_account import ServiceAccountCredentials
from app.models.schemas import TechTool


class SheetsService:
    """
    Service for interacting with Google Sheets.

    This uses the Singleton pattern - only one instance exists.
    This prevents creating multiple connections to Google Sheets.
    """

    _instance = None
    _sheet = None

    def __new__(cls):
        """
        Singleton pattern: Returns same instance every time.

        Why? We don't want to authenticate with Google multiple times.
        """
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        """Initialize connection to Google Sheets if not already connected."""
        if self._sheet is None:
            self._connect()

    def _connect(self):
        """
        Authenticate and connect to Google Sheets.

        This uses OAuth2 credentials from a service account.

        Steps to get credentials:
        1. Go to Google Cloud Console
        2. Create a new project
        3. Enable Google Sheets API
        4. Create service account credentials
        5. Download JSON key file
        6. Share your Google Sheet with the service account email
        """
        try:
            # Define the scope for Google Sheets API
            scope = [
                'https://spreadsheets.google.com/feeds',
                'https://www.googleapis.com/auth/drive'
            ]

            # Path to credentials file (from .env)
            creds_file = os.getenv('GOOGLE_SHEETS_CREDENTIALS_FILE')

            if not creds_file:
                raise ValueError(
                    "GOOGLE_SHEETS_CREDENTIALS_FILE not set in environment variables"
                )

            # Authenticate using service account
            credentials = ServiceAccountCredentials.from_json_keyfile_name(
                creds_file,
                scope
            )

            # Create client and open the sheet
            client = gspread.authorize(credentials)
            sheet_id = os.getenv('TECH_STACK_SHEET_ID')

            if not sheet_id:
                raise ValueError(
                    "TECH_STACK_SHEET_ID not set in environment variables"
                )

            # Open the specific worksheet (first sheet by default)
            spreadsheet = client.open_by_key(sheet_id)
            self._sheet = spreadsheet.sheet1  # First worksheet

            print("✅ Successfully connected to Google Sheets")

        except Exception as e:
            print(f"❌ Error connecting to Google Sheets: {e}")
            raise

    def get_all_tools(self) -> List[TechTool]:
        """
        Retrieve all tools from the Google Sheet.

        Returns:
            List of TechTool objects

        The sheet should have these columns:
        name, category, pricing_free, pricing_starter, pricing_pro,
        use_cases, learning_curve, integration_capabilities, best_for
        """
        try:
            # Get all records as list of dictionaries
            # gspread automatically uses first row as headers
            records = self._sheet.get_all_records()

            # Convert dictionaries to TechTool objects
            tools = []
            for record in records:
                try:
                    tool = TechTool(
                        name=record.get('name', ''),
                        category=record.get('category', ''),
                        pricing_free=record.get('pricing_free', ''),
                        pricing_starter=record.get('pricing_starter', ''),
                        pricing_pro=record.get('pricing_pro', ''),
                        use_cases=record.get('use_cases', ''),
                        learning_curve=record.get('learning_curve', ''),
                        integration_capabilities=record.get('integration_capabilities', ''),
                        best_for=record.get('best_for', '')
                    )
                    tools.append(tool)
                except Exception as e:
                    print(f"⚠️  Skipping invalid row: {e}")
                    continue

            print(f"📊 Retrieved {len(tools)} tools from Google Sheets")
            return tools

        except Exception as e:
            print(f"❌ Error fetching tools from sheet: {e}")
            return []

    def get_tools_by_category(self, category: str) -> List[TechTool]:
        """
        Get tools filtered by category.

        Args:
            category: The category to filter by (e.g., "Vibe Coding AI")

        Returns:
            List of TechTool objects in that category
        """
        all_tools = self.get_all_tools()
        return [
            tool for tool in all_tools
            if tool.category.lower() == category.lower()
        ]

    def search_tools(self, keywords: List[str]) -> List[TechTool]:
        """
        Search for tools matching any of the keywords.

        Args:
            keywords: List of keywords to search for

        Returns:
            List of TechTool objects matching the keywords

        This searches across: name, category, use_cases, and best_for fields
        """
        all_tools = self.get_all_tools()
        matching_tools = []

        for tool in all_tools:
            # Combine searchable fields into one string
            searchable_text = " ".join([
                tool.name,
                tool.category,
                tool.use_cases,
                tool.best_for
            ]).lower()

            # Check if any keyword matches
            for keyword in keywords:
                if keyword.lower() in searchable_text:
                    matching_tools.append(tool)
                    break  # Don't add the same tool multiple times

        return matching_tools

    def add_tool(self, tool: TechTool) -> bool:
        """
        Add a new tool to the Google Sheet.

        Args:
            tool: TechTool object to add

        Returns:
            True if successful, False otherwise

        This is useful for future features where users can suggest tools!
        """
        try:
            row = [
                tool.name,
                tool.category,
                tool.pricing_free,
                tool.pricing_starter,
                tool.pricing_pro,
                tool.use_cases,
                tool.learning_curve,
                tool.integration_capabilities,
                tool.best_for
            ]

            self._sheet.append_row(row)
            print(f"✅ Added tool: {tool.name}")
            return True

        except Exception as e:
            print(f"❌ Error adding tool: {e}")
            return False

    def refresh_connection(self):
        """
        Refresh the Google Sheets connection.

        Useful if the connection times out (Google tokens expire after ~1 hour).
        """
        self._sheet = None
        self._connect()


# ============================================================================
# HELPER FUNCTION FOR EASY ACCESS
# ============================================================================

def get_sheets_service() -> SheetsService:
    """
    Get the singleton SheetsService instance.

    This is a convenient helper function used throughout the app.

    Usage:
        sheets = get_sheets_service()
        tools = sheets.get_all_tools()
    """
    return SheetsService()
