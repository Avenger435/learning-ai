#!/usr/bin/env python3
"""Gradio web interface for the Custom Recipe Generator."""

from recipe_generator import RecipeGenerator, RecipeRequest
import sys
import os
from typing import List, Optional, Dict, Any
import gradio as gr

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    loaded = load_dotenv()
    if not loaded:
        print("Warning: Failed to load .env file")
    else:
        print("Successfully loaded .env file")
except ImportError:
    print("Warning: python-dotenv not installed. Environment variables may not be loaded correctly.")
    print("Install with: pip install python-dotenv")

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))


# Meme GIF URLs for inappropriate content detection
MEME_GIFS = [
    "https://media.giphy.com/media/3o7TKz9bX9v9Kz9kqM/giphy.gif",  # This is fine dog
    "https://media.giphy.com/media/l0MYt5jPR6QX5pnqM/giphy.gif",  # Confused math lady
    "https://media.giphy.com/media/3o7TKz9bX9v9Kz9kqM/giphy.gif",  # Nope cat
    "https://media.giphy.com/media/3o7TKz9bX9v9Kz9kqM/giphy.gif",  # Shocked pikachu
    "https://media.giphy.com/media/3o7TKz9bX9v9Kz9kqM/giphy.gif",  # Distracted boyfriend
]


def get_random_meme_gif() -> str:
    """Get a random meme GIF URL."""
    import random
    return random.choice(MEME_GIFS)


def parse_ingredients(ingredients_str: str) -> List[str]:
    """Parse comma-separated ingredients string."""
    return [ing.strip() for ing in ingredients_str.split(',') if ing.strip()]


def parse_dietary_restrictions(dietary_str: str) -> Optional[List[str]]:
    """Parse dietary restrictions string."""
    if not dietary_str or dietary_str.strip() == "":
        return None
    return [restriction.strip() for restriction in dietary_str.split(',') if restriction.strip()]


def generate_recipe_gradio(
    ingredients: str,
    servings: int,
    difficulty: str,
    cuisine: str,
    dietary_restrictions: str,
    max_time: Optional[int],
    provider: str
) -> str:
    """
    Generate a recipe using the RecipeGenerator and format for Gradio display.

    Args:
        ingredients: Comma-separated ingredients
        servings: Number of servings
        difficulty: Difficulty level
        cuisine: Cuisine type
        dietary_restrictions: Comma-separated dietary restrictions
        max_time: Maximum cooking time in minutes
        provider: AI provider to use

    Returns:
        Formatted recipe string for display
    """
    try:
        # Parse inputs
        ingredients_list = parse_ingredients(ingredients)
        if not ingredients_list:
            return "❌ Error: Please provide at least one ingredient."

        dietary_list = parse_dietary_restrictions(dietary_restrictions)

        # Create recipe request
        request = RecipeRequest(
            ingredients=ingredients_list,
            dietary_restrictions=dietary_list,
            cuisine_type=cuisine if cuisine and cuisine != "Any" else None,
            servings=servings,
            difficulty_level=difficulty,
            max_cooking_time=max_time if max_time and max_time > 0 else None
        )

        # Create recipe generator
        generator = RecipeGenerator(provider=provider)

        if not generator.ai_client:
            return f"""⚠️ AI client not configured for provider: {provider}

Please check your environment configuration:

**Configuration Help:**
- **OpenAI**: Set `OPENAI_API_KEY` in .env
- **Azure**: Set `AZURE_OPENAI_API_KEY` and `AZURE_OPENAI_ENDPOINT` in .env
- **LM Studio**: Set `LM_STUDIO_BASE_URL` in .env (run LM Studio locally)
- **GitHub Models**: Set `GITHUB_TOKEN` in .env

**Current Provider:** {provider}
"""

        # Generate recipe
        result = generator.generate_recipe(request)

        if not result.get("success"):
            error_msg = result.get('error', 'Unknown error')
            # Check if this is an inappropriate content error
            if "inappropriate content" in error_msg.lower():
                meme_gif = get_random_meme_gif()
                return f"""# 🚫 Inappropriate Content Detected!

{error_msg}

![Meme Alert]({meme_gif})

**Pro tip:** Let's keep things family-friendly! Try using actual cooking ingredients instead. 🍳
"""
            else:
                return f"❌ Recipe generation failed: {error_msg}"

        recipe = result["recipe"]

        # Format recipe for display
        output = f"""# 🍽️ {recipe['name']}

**⏰ Prep:** {recipe['prep_time']}min | **Cook:** {recipe['cook_time']}min | **Servings:** {recipe['servings']}  
**📊 Difficulty:** {recipe['difficulty']} | **Cuisine:** {recipe['cuisine_type']}

## 🥕 Ingredients:
"""
        for ingredient in recipe['ingredients']:
            qty = ingredient['quantity']
            item = ingredient['item']
            output += f"- {qty} {item}\n"

        output += f"\n## 👨‍🍳 Instructions:\n"
        for i, instruction in enumerate(recipe['instructions'], 1):
            output += f"{i}. {instruction}\n"

        if recipe.get('nutritional_notes'):
            output += f"\n## 💡 Notes:\n{recipe['nutritional_notes']}\n"

        return output

    except Exception as e:
        return f"❌ Error generating recipe: {str(e)}\n\nPlease check your configuration and try again."


def create_gradio_interface():
    """Create and configure the Gradio interface."""

    # Define common cuisine types
    cuisine_options = [
        "Any", "Italian", "Mexican", "Asian", "Indian", "Mediterranean",
        "American", "French", "Chinese", "Japanese", "Thai", "Greek",
        "Spanish", "Middle Eastern", "Korean", "Vietnamese"
    ]

    # Define dietary restriction options
    dietary_options = [
        "Vegetarian", "Vegan", "Gluten-Free", "Dairy-Free", "Keto",
        "Paleo", "Low-Carb", "Nut-Free", "Soy-Free", "Halal", "Kosher"
    ]

    with gr.Blocks(
        title="🍳 Custom Recipe Generator",
        theme=gr.themes.Soft(),
        css="""
        .gradio-container {
            max-width: 800px;
            margin: auto;
        }
        .title {
            text-align: center;
            color: #2E8B57;
            font-size: 2.5em;
            margin-bottom: 1em;
        }
        .subtitle {
            text-align: center;
            color: #666;
            margin-bottom: 2em;
        }
        """
    ) as interface:

        gr.HTML("""
        <div class="title">🍳 Custom Recipe Generator</div>
        <div class="subtitle">Generate personalized recipes using AI based on your available ingredients</div>
        """)

        with gr.Row():
            with gr.Column(scale=2):
                ingredients_input = gr.Textbox(
                    label="🍎 Available Ingredients",
                    placeholder="Enter ingredients separated by commas (e.g., chicken, rice, broccoli, garlic)",
                    lines=3,
                    info="List the ingredients you have available"
                )

                with gr.Row():
                    servings_slider = gr.Slider(
                        minimum=1,
                        maximum=12,
                        value=4,
                        step=1,
                        label="👥 Number of Servings"
                    )

                    difficulty_dropdown = gr.Dropdown(
                        choices=["easy", "medium", "hard"],
                        value="medium",
                        label="📊 Difficulty Level"
                    )

                cuisine_dropdown = gr.Dropdown(
                    choices=cuisine_options,
                    value="Any",
                    label="🌍 Cuisine Type",
                    info="Select a cuisine type or leave as 'Any'"
                )

                dietary_input = gr.Textbox(
                    label="🥗 Dietary Restrictions",
                    placeholder="e.g., vegetarian, gluten-free, vegan (optional)",
                    info="Enter dietary restrictions separated by commas"
                )

                max_time_input = gr.Number(
                    label="⏱️ Maximum Cooking Time (minutes)",
                    minimum=0,
                    value=None,
                    info="Leave empty for no time limit"
                )

                provider_dropdown = gr.Dropdown(
                    choices=["auto", "openai", "azure", "lmstudio"],
                    value="auto",
                    label="🤖 AI Provider",
                    info="Select AI provider (auto-detects based on your .env configuration)"
                )

                generate_btn = gr.Button(
                    "🍳 Generate Recipe",
                    variant="primary",
                    size="lg"
                )

            with gr.Column(scale=3):
                output_markdown = gr.Markdown(
                    label="📋 Generated Recipe",
                    value="Enter your ingredients and click 'Generate Recipe' to get started!",
                    height=600
                )

        # Event handling
        generate_btn.click(
            fn=generate_recipe_gradio,
            inputs=[
                ingredients_input,
                servings_slider,
                difficulty_dropdown,
                cuisine_dropdown,
                dietary_input,
                max_time_input,
                provider_dropdown
            ],
            outputs=output_markdown
        )

        # Footer
        gr.HTML("""
        <div style="text-align: center; margin-top: 2em; color: #666; font-size: 0.9em;">
            <p>Powered by AI • Configure your API keys in the .env file</p>
            <p>Supports OpenAI, Azure OpenAI, LM Studio, and GitHub Models</p>
        </div>
        """)

    return interface


def main():
    """Launch the Gradio web interface."""
    interface = create_gradio_interface()
    interface.launch(
        server_name="0.0.0.0",
        server_port=7860,
        show_api=False,
        share=False  # Set to True if you want a public link
    )


if __name__ == "__main__":
    main()
