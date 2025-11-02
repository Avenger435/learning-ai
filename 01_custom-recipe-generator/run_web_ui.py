#!/usr/bin/env python3
"""Example usage of the Custom Recipe Generator Gradio Web Interface."""

import os
import sys

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from app import main

if __name__ == "__main__":
    print("🍳 Starting Custom Recipe Generator Web Interface...")
    print("📱 Open your browser to http://localhost:7860")
    print("⚙️  Configure your AI provider in the .env file first")
    print("🔧 Supported providers: OpenAI, Azure OpenAI, LM Studio, GitHub Models")
    print()

    # Launch the Gradio interface
    main()