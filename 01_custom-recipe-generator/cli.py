#!/usr/bin/env python3
"""Command-line interface for the Custom Recipe Generator."""

from recipe_generator import RecipeGenerator, RecipeRequest
import sys
import os
from typing import List, Optional
import argparse

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # dotenv not installed, continue without it

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))


# ASCII art for inappropriate content detection
INAPPROPRIATE_ASCII_ART = [
    """
    (╯°□°)╯︵ ┻━┻
    TABLE FLIP!
    """,
    """
    ¯\\_(ツ)_/¯
    Whatever that was...
    """,
    """
    (•_•)
    ( •_•)>⌐■-■
    (⌐■_■)
    Nope!
    """,
    """
    ಠ_ಠ
    Really?
    """,
    """
    (╯°□°）╯︵ ┻━┻
    FLIP ALL THE TABLES!
    """
]


def get_random_ascii_art() -> str:
    """Get a random ASCII art for inappropriate content."""
    import random
    return random.choice(INAPPROPRIATE_ASCII_ART)


def parse_ingredients(ingredients_str: str) -> List[str]:
    """Parse comma-separated ingredients string."""
    return [ing.strip() for ing in ingredients_str.split(',') if ing.strip()]


def main():
    """Main CLI function."""
    parser = argparse.ArgumentParser(
        description="Generate custom recipes using AI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python cli.py "chicken, rice, broccoli" --servings 4 --cuisine asian
  python cli.py "tofu, vegetables" --dietary "vegan,gluten-free" --quick
  python cli.py "pasta, tomatoes" --provider lmstudio --cuisine italian

AI Providers:
  auto: Auto-detect based on environment variables (default)
  openai: Use OpenAI API
  azure: Use Azure OpenAI
  lmstudio: Use local LM Studio server
        """
    )

    parser.add_argument(
        'ingredients',
        help='Comma-separated list of available ingredients'
    )

    parser.add_argument(
        '--servings', '-s',
        type=int,
        default=4,
        help='Number of servings (default: 4)'
    )

    parser.add_argument(
        '--difficulty', '-d',
        choices=['easy', 'medium', 'hard'],
        default='medium',
        help='Difficulty level (default: medium)'
    )

    parser.add_argument(
        '--cuisine', '-c',
        help='Cuisine type (e.g., italian, mexican, asian)'
    )

    parser.add_argument(
        '--dietary',
        help='Comma-separated dietary restrictions (e.g., vegetarian,vegan,gluten-free)'
    )

    parser.add_argument(
        '--quick',
        action='store_true',
        help='Generate a quick meal (30 minutes max)'
    )

    parser.add_argument(
        '--provider', '-p',
        choices=['openai', 'azure', 'lmstudio', 'auto'],
        default='auto',
        help='AI provider to use (default: auto-detect)'
    )

    parser.add_argument(
        '--max-time', '-t',
        type=int,
        help='Maximum cooking time in minutes'
    )

    args = parser.parse_args()

    # Parse ingredients
    ingredients = parse_ingredients(args.ingredients)
    if not ingredients:
        print("❌ Error: No valid ingredients provided")
        return 1

    # Parse dietary restrictions
    dietary_restrictions = None
    if args.dietary:
        dietary_restrictions = parse_ingredients(args.dietary)

    # Set max cooking time for quick meals
    max_cooking_time = args.max_time
    if args.quick and not max_cooking_time:
        max_cooking_time = 30

    # Create recipe request
    request = RecipeRequest(
        ingredients=ingredients,
        dietary_restrictions=dietary_restrictions,
        cuisine_type=args.cuisine,
        servings=args.servings,
        difficulty_level=args.difficulty,
        max_cooking_time=max_cooking_time
    )

    print("🍳 Custom Recipe Generator")
    print("=" * 40)
    print(f"Ingredients: {', '.join(ingredients)}")
    print(f"Servings: {args.servings}")
    print(f"Difficulty: {args.difficulty}")
    if args.cuisine:
        print(f"Cuisine: {args.cuisine}")
    if dietary_restrictions:
        print(f"Dietary: {', '.join(dietary_restrictions)}")
    if max_cooking_time:
        print(f"Max time: {max_cooking_time} minutes")
    print()

    # Try to create recipe generator with specified provider
    try:
        generator = RecipeGenerator(provider=args.provider)

        if generator.ai_client:
            print(f"🤖 Using AI provider: {args.provider}")
            result = generator.generate_recipe(request)

            if result.get("success"):
                recipe = result["recipe"]
                print("✅ Recipe Generated Successfully!")
                print(f"\n🍽️  {recipe['name']}")
                print(
                    f"⏰ Prep: {recipe['prep_time']}min | Cook: {recipe['cook_time']}min | Servings: {recipe['servings']}")
                print(
                    f"📊 Difficulty: {recipe['difficulty']} | Cuisine: {recipe['cuisine_type']}")

                print(f"\n🥕 Ingredients:")
                for ingredient in recipe['ingredients']:
                    qty = ingredient['quantity']
                    item = ingredient['item']
                    print(f"  • {qty} {item}")

                print(f"\n👨‍🍳 Instructions:")
                for i, instruction in enumerate(recipe['instructions'], 1):
                    print(f"  {i}. {instruction}")

                if recipe.get('nutritional_notes'):
                    print(f"\n💡 Notes: {recipe['nutritional_notes']}")
            else:
                error_msg = result.get('error', 'Unknown error')
                if "inappropriate content" in error_msg.lower():
                    print("\n🚫 Inappropriate Content Detected!")
                    print(get_random_ascii_art())
                    print(f"\n{error_msg}")
                    print("\n**Pro tip:** Let's keep things family-friendly! 🍳")
                else:
                    print("❌ Recipe generation failed:")
                    print(f"   {error_msg}")
        else:
            print("⚠️  Demo Mode: AI client not configured")
            print("To use this tool, set up your AI API keys in .env file")
            print(f"Requested provider: {args.provider}")

    except Exception as e:
        print(f"❌ Error: {e}")
        print("Make sure your environment is properly configured.")

    print()
    print("Configuration help:")
    print("- OpenAI: Set OPENAI_API_KEY in .env")
    print("- Azure: Set AZURE_OPENAI_API_KEY and AZURE_OPENAI_ENDPOINT in .env")
    print("- LM Studio: Set LM_STUDIO_BASE_URL in .env (run LM Studio locally)")
    print("- GitHub Models: Set GITHUB_TOKEN in .env")

    return 0


if __name__ == '__main__':
    sys.exit(main())
