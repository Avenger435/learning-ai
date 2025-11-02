"""Input validation utilities for recipe generation."""

import logging
import re
import os
from typing import List, Optional, Dict, Any

logger = logging.getLogger(__name__)


def load_env_list(env_var: str, default: List[str] = None) -> List[str]:
    """Load a comma-separated list from an environment variable."""
    value = os.getenv(env_var)
    logger.debug(f"Loading {env_var}: {value}")
    if value:
        result = [item.strip() for item in value.split(',') if item.strip()]
        logger.debug(f"Loaded {len(result)} items from {env_var}")
        return result
    logger.debug(f"Using default value for {env_var}: {default}")
    return default or []


class RecipeValidator:
    """Class for validating recipe generation inputs and outputs."""

    def __init__(self):
        """Initialize the validator with content filtering configuration from environment."""
        logger.info(
            "Initializing RecipeValidator with environment configuration")
        # Load configuration
        self.max_ingredients = int(os.getenv('MAX_INGREDIENTS', '20'))
        self.min_servings = int(os.getenv('MIN_SERVINGS', '1'))
        self.max_servings = int(os.getenv('MAX_SERVINGS', '12'))
        self.max_cooking_time = int(os.getenv('MAX_COOKING_TIME', '480'))
        logger.info(f"Loaded configuration: max_ingredients={self.max_ingredients}, "
                    f"servings={self.min_servings}-{self.max_servings}, "
                    f"max_cooking_time={self.max_cooking_time}")

        # Load banned words from environment variables
        self.BANNED_WORDS = []
        for category in ['PROFANITY', 'BODY', 'DRUGS', 'DANGEROUS', 'HATE', 'WEAPONS', 'SEXUAL']:
            env_var = f'BANNED_WORDS_{category}'
            self.BANNED_WORDS.extend(load_env_list(env_var))

        # Load banned patterns
        self.BANNED_PATTERNS = load_env_list('BANNED_PATTERNS', [
            r'\bsex\b', r'\bporn\b', r'\bnaked\b', r'\bkill\b',
            r'\bmurder\b', r'\bdeath\b', r'\bsuicide\b'
        ])

        # Load non-food items
        self.NON_FOOD_ITEMS = load_env_list('NON_FOOD_ITEMS', [
            "car", "truck", "phone", "computer", "tv", "radio",
            "weapon", "drug", "pill", "chemical"
        ])

        # Load cooking exceptions
        self.COOKING_EXCEPTIONS = load_env_list('COOKING_EXCEPTIONS', [
            "citric acid", "wine", "cooking wine", "cream", "hot sauce",
            "chili powder"
        ])

    # Valid difficulty levels
    VALID_DIFFICULTY_LEVELS = ["easy", "medium", "hard"]

    # Valid cuisine types (can be expanded)
    VALID_CUISINE_TYPES = [
        "italian", "mexican", "chinese", "indian", "french", "japanese",
        "thai", "greek", "spanish", "american", "mediterranean", "asian",
        "middle eastern", "fusion", "international"
    ]

    # Common dietary restrictions
    VALID_DIETARY_RESTRICTIONS = [
        "vegetarian", "vegan", "gluten-free", "dairy-free", "keto",
        "paleo", "low-carb", "nut-free", "soy-free", "halal", "kosher"
    ]

    # Inappropriate/banned words that should not be allowed in ingredients
    BANNED_WORDS = [
        # Profanity and inappropriate terms
        "poop", "shit", "fuck", "damn", "ass", "bitch", "bastard", "crap",
        "piss", "dick", "cock", "pussy", "cunt", "fag", "nigger", "kike",
        "spic", "chink", "gook", "wetback", "coon", "jap", "raghead",
        # Body parts and fluids (inappropriate context)
        "semen", "cum", "jizz", "squirt", "ejaculate", "menstrual", "period blood",
        "vomit", "puke", "spit", "saliva", "sweat", "urine", "feces",
        # Drugs and illegal substances
        "cocaine", "heroin", "meth", "crack", "weed", "marijuana", "lsd",
        "ecstasy", "molly", "ketamine", "pcp", "opium", "morphine", "mdma",
        "crystal", "acid", "shrooms", "mushrooms", "cocaine", "heroin",
        # Non-food items that could be dangerous
        "bleach", "ammonia", "drano", "poison", "arsenic", "cyanide",
        "rat poison", "pesticide", "herbicide", "battery acid", "detergent",
        "cleaner", "solvent", "chlorine", "borax", "soap", "shampoo",
        # Other inappropriate terms
        "nazi", "hitler", "kkk", "white power", "black power", "terrorism",
        "bomb", "explosive", "gunpowder", "anthrax", "smallpox", "weapon",
        "terrorist", "jihad", "extremist", "supremacy", "hate",
        # Weapons and violence
        "gun", "rifle", "pistol", "bullet", "knife", "sword", "grenade",
        "missile", "weapon", "torture", "kill", "murder", "maim", "hurt",
        # Cannibalism and harmful concepts
        "cannibal", "human", "flesh", "corpse", "dead body", "cadaver",
        "blood", "organs", "brain", "heart", "liver", "kidney",
        # Sexual content
        "sex", "penis", "vagina", "dildo", "vibrator", "condom", "lube",
        "porn", "xxx", "masturbate", "orgasm", "erotic", "nude", "naked"
    ]

    # Additional patterns to check for
    BANNED_PATTERNS = [
        # Sexual content patterns
        r'\bsex\b', r'\bporn\b', r'\bnaked\b', r'\bnude\b', r'\bxxx\b',
        r'\berotic\b', r'\bsexy\b', r'\bhentai\b', r'\bnsfw\b',
        # Violence patterns
        r'\bkill\b', r'\bmurder\b', r'\bdeath\b', r'\bsuicide\b',
        r'\btorture\b', r'\bmaim\b', r'\bslaughter\b', r'\bexecute\b',
        r'\bviolent\b', r'\bbrutal\b', r'\bcruel\b',
        # Abuse patterns
        r'\brape\b', r'\bassault\b', r'\bviolence\b', r'\babuse\b',
        r'\bmolest\b', r'\bharass\b', r'\bstalk\b',
        # Hate speech patterns
        r'\bhate\b', r'\bracis[mt]\b', r'\bxenophobi[ac]\b', r'\bhomophobi[ac]\b',
        r'\bbig[ot]?[try]?\b', r'\bwhite\s*(?:pow[ae]r|supremac[yi])\b',
        # Drug patterns
        r'\bdrug[s]?\b', r'\bdope\b', r'\bsyringe\b', r'\bneedle[s]?\b',
        r'\bstoned\b', r'\bhigh\b', r'\btrip(?:ping)?\b',
        # Dangerous content patterns
        r'\bpoison\b', r'\btoxic\b', r'\bradioactive\b', r'\blethal\b',
        r'\bexplosive[s]?\b', r'\bbomb[s]?\b', r'\bweapon[s]?\b',
        # Scam/fraud patterns
        r'\bscam\b', r'\bfraud\b', r'\bhack(?:ing)?\b', r'\bphish(?:ing)?\b',
        r'\bmalware\b', r'\bvirus\b', r'\btrojan\b',
        # Additional safety patterns
        r'how\s+to\s+(?:make|create|build)\s+(?:bomb|explosive|weapon|virus|poison)',
        r'where\s+to\s+(?:buy|get|find)\s+(?:drugs|weapons|explosives)',
    ]

    def validate_request(self, request: Any) -> Dict[str, Any]:
        """
        Validate a recipe generation request.

        Args:
            request: RecipeRequest object to validate

        Returns:
            Dictionary with validation result and message
        """
        try:
            # Validate ingredients
            ingredients_valid = self._validate_ingredients(
                getattr(request, 'ingredients', []))
            if not ingredients_valid["valid"]:
                return ingredients_valid

            # Validate servings
            servings_valid = self._validate_servings(
                getattr(request, 'servings', 4))
            if not servings_valid["valid"]:
                return servings_valid

            # Validate difficulty level
            difficulty_valid = self._validate_difficulty(
                getattr(request, 'difficulty_level', 'medium'))
            if not difficulty_valid["valid"]:
                return difficulty_valid

            # Validate dietary restrictions
            dietary_valid = self._validate_dietary_restrictions(
                getattr(request, 'dietary_restrictions', None))
            if not dietary_valid["valid"]:
                return dietary_valid

            # Validate cuisine type
            cuisine_valid = self._validate_cuisine_type(
                getattr(request, 'cuisine_type', None))
            if not cuisine_valid["valid"]:
                return cuisine_valid

            # Validate cooking time
            time_valid = self._validate_cooking_time(
                getattr(request, 'max_cooking_time', None))
            if not time_valid["valid"]:
                return time_valid

            return {"valid": True, "message": "Request is valid"}

        except Exception as e:
            logger.error(f"Error validating request: {e}")
            return {"valid": False, "message": f"Validation error: {str(e)}"}

    def _validate_ingredients(self, ingredients: List[str]) -> Dict[str, Any]:
        """
        Validate the ingredients list.

        Args:
            ingredients: List of ingredient strings

        Returns:
            Validation result dictionary
        """
        if not ingredients:
            return {"valid": False, "message": "At least one ingredient is required"}

        if len(ingredients) > self.max_ingredients:
            return {
                "valid": False,
                "message": f"Too many ingredients. Maximum allowed: {self.max_ingredients}"
            }

        # Check for empty or whitespace-only ingredients
        invalid_ingredients = []
        for i, ingredient in enumerate(ingredients):
            if not isinstance(ingredient, str):
                invalid_ingredients.append(
                    f"Ingredient {i+1}: must be a string")
            elif not ingredient.strip():
                invalid_ingredients.append(
                    f"Ingredient {i+1}: cannot be empty")

        if invalid_ingredients:
            return {
                "valid": False,
                "message": f"Invalid ingredients: {', '.join(invalid_ingredients)}"
            }

        # Check for inappropriate content
        inappropriate_check = self._check_inappropriate_content(ingredients)
        if not inappropriate_check["valid"]:
            return inappropriate_check

        return {"valid": True, "message": "Ingredients are valid"}

    def _check_inappropriate_content(self, ingredients: List[str]) -> Dict[str, Any]:
        """
        Check ingredients for inappropriate or banned content.

        Args:
            ingredients: List of ingredient strings

        Returns:
            Validation result dictionary
        """
        # Join ingredients with spaces and convert to lowercase for checking
        combined_text = " ".join(ingredients).lower()

        # Pre-process text to handle common evasion tactics
        cleaned_text = self._preprocess_text(combined_text)

        # Check for banned words with word boundaries
        for word in self.BANNED_WORDS:
            if not word:  # Skip empty words
                continue

            pattern = r'\b' + re.escape(word) + r'\b'
            if re.search(pattern, cleaned_text, re.IGNORECASE):
                # Check if this word is allowed in context (cooking exceptions)
                is_exception = False
                for exception in self.COOKING_EXCEPTIONS:
                    if exception in cleaned_text and word in exception:
                        is_exception = True
                        break

                if not is_exception:
                    logger.warning(
                        f"Inappropriate content detected: '{word}' in ingredients")
                    self._log_content_violation(word, combined_text)
                    return self._create_inappropriate_response("inappropriate")

        # Check for banned patterns
        for pattern in self.BANNED_PATTERNS:
            if re.search(pattern, cleaned_text, re.IGNORECASE):
                logger.warning(
                    f"Inappropriate pattern detected: '{pattern}' in ingredients")
                self._log_content_violation(pattern, combined_text)
                return self._create_inappropriate_response("inappropriate")

        # Check for non-food items
        for item in self.NON_FOOD_ITEMS:
            if not item:  # Skip empty items
                continue

            pattern = r'\b' + re.escape(item) + r'\b'
            if re.search(pattern, cleaned_text, re.IGNORECASE):
                # Check against cooking exceptions
                is_exception = False
                for exception in self.COOKING_EXCEPTIONS:
                    if exception in cleaned_text and item in exception:
                        is_exception = True
                        break

                if not is_exception:
                    logger.warning(f"Non-food item detected: '{item}'")
                    self._log_content_violation(item, combined_text)
                    return self._create_inappropriate_response("non-food")

        return {"valid": True, "message": "Content is appropriate"}

    def _preprocess_text(self, text: str) -> str:
        """
        Preprocess text to handle common evasion tactics.

        Args:
            text: Text to preprocess

        Returns:
            Preprocessed text
        """
        # Remove common character substitutions
        substitutions = {
            '0': 'o', '1': 'i', '3': 'e', '4': 'a', '5': 's',
            '7': 't', '@': 'a', '$': 's', '!': 'i'
        }

        # Replace common substitutions
        for char, replacement in substitutions.items():
            text = text.replace(char, replacement)

        # Remove repeated characters (e.g., "heeeeello" -> "hello")
        text = re.sub(r'(.)\1{2,}', r'\1\1', text)

        # Remove non-alphanumeric characters except spaces and hyphens
        text = re.sub(r'[^a-zA-Z0-9\s-]', '', text)

        # Normalize whitespace
        text = ' '.join(text.split())

        return text

    def _log_content_violation(self, trigger: str, content: str) -> None:
        """
        Log a content violation for monitoring and analysis.

        Args:
            trigger: The word or pattern that triggered the violation
            content: The full content that was checked
        """
        logger.warning({
            "event": "content_violation",
            "trigger": trigger,
            "content": content,
            "timestamp": logger.getEffectiveLevel()
        })

    def _create_inappropriate_response(self, violation_type: str) -> Dict[str, Any]:
        """
        Create a response for inappropriate content.

        Args:
            violation_type: Type of violation detected

        Returns:
            Response dictionary
        """
        messages = {
            "inappropriate": "Your request contains inappropriate content. Please use appropriate ingredients for cooking recipes.",
            "non-food": "Please only include edible food ingredients. Non-food items are not allowed.",
            "dangerous": "Your request includes dangerous or harmful items. Please only use safe, edible ingredients."
        }

        return {
            "valid": False,
            "message": messages.get(violation_type, messages["inappropriate"])
        }

    def _validate_servings(self, servings: int) -> Dict[str, Any]:
        """
        Validate the number of servings.

        Args:
            servings: Number of servings

        Returns:
            Validation result dictionary
        """
        if not isinstance(servings, int):
            return {"valid": False, "message": "Servings must be an integer"}

        if servings < self.min_servings:
            return {
                "valid": False,
                "message": f"Servings must be at least {self.min_servings}"
            }

        if servings > self.max_servings:
            return {
                "valid": False,
                "message": f"Servings cannot exceed {self.max_servings}"
            }

        return {"valid": True, "message": "Servings are valid"}

    def _validate_difficulty(self, difficulty: str) -> Dict[str, Any]:
        """
        Validate the difficulty level.

        Args:
            difficulty: Difficulty level string

        Returns:
            Validation result dictionary
        """
        if not isinstance(difficulty, str):
            return {"valid": False, "message": "Difficulty must be a string"}

        if difficulty.lower() not in self.VALID_DIFFICULTY_LEVELS:
            return {
                "valid": False,
                "message": f"Invalid difficulty level. Must be one of: {', '.join(self.VALID_DIFFICULTY_LEVELS)}"
            }

        return {"valid": True, "message": "Difficulty level is valid"}

    def _validate_dietary_restrictions(self, restrictions: Optional[List[str]]) -> Dict[str, Any]:
        """
        Validate dietary restrictions.

        Args:
            restrictions: List of dietary restriction strings

        Returns:
            Validation result dictionary
        """
        if restrictions is None:
            return {"valid": True, "message": "No dietary restrictions specified"}

        if not isinstance(restrictions, list):
            return {"valid": False, "message": "Dietary restrictions must be a list"}

        # Check for inappropriate content first
        inappropriate_check = self._check_inappropriate_content(restrictions)
        if not inappropriate_check["valid"]:
            return inappropriate_check

        invalid_restrictions = []
        for restriction in restrictions:
            if not isinstance(restriction, str):
                invalid_restrictions.append("non-string value")
            elif restriction.lower() not in self.VALID_DIETARY_RESTRICTIONS:
                invalid_restrictions.append(
                    f"'{restriction}' (not recognized)")

        if invalid_restrictions:
            return {
                "valid": False,
                "message": f"Invalid dietary restrictions: {', '.join(invalid_restrictions)}. "
                f"Valid options: {', '.join(self.VALID_DIETARY_RESTRICTIONS)}"
            }

        return {"valid": True, "message": "Dietary restrictions are valid"}

    def _validate_cuisine_type(self, cuisine: Optional[str]) -> Dict[str, Any]:
        """
        Validate the cuisine type.

        Args:
            cuisine: Cuisine type string

        Returns:
            Validation result dictionary
        """
        if cuisine is None:
            return {"valid": True, "message": "No cuisine type specified"}

        if not isinstance(cuisine, str):
            return {"valid": False, "message": "Cuisine type must be a string"}

        # Allow any cuisine type for flexibility, but log unknown ones
        if cuisine.lower() not in self.VALID_CUISINE_TYPES:
            logger.warning(f"Unknown cuisine type: {cuisine}")

        # Check for inappropriate content in cuisine type
        inappropriate_check = self._check_inappropriate_content([cuisine])
        if not inappropriate_check["valid"]:
            return inappropriate_check

        return {"valid": True, "message": "Cuisine type is valid"}

    def _validate_cooking_time(self, cooking_time: Optional[int]) -> Dict[str, Any]:
        """
        Validate the maximum cooking time.

        Args:
            cooking_time: Maximum cooking time in minutes

        Returns:
            Validation result dictionary
        """
        if cooking_time is None:
            return {"valid": True, "message": "No cooking time limit specified"}

        if not isinstance(cooking_time, int):
            return {"valid": False, "message": "Cooking time must be an integer"}

        if cooking_time <= 0:
            return {"valid": False, "message": "Cooking time must be positive"}

        if cooking_time > self.max_cooking_time:
            return {
                "valid": False,
                "message": f"Cooking time cannot exceed {self.max_cooking_time} minutes"
            }

        return {"valid": True, "message": "Cooking time is valid"}

    def validate_recipe_output(self, recipe: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate a generated recipe output.

        Args:
            recipe: Generated recipe dictionary

        Returns:
            Validation result dictionary
        """
        try:
            # Check required fields
            missing_fields = []
            for field in ["name", "ingredients", "instructions", "prep_time", "cook_time", "servings"]:
                if field not in recipe or recipe[field] is None:
                    missing_fields.append(field)

            if missing_fields:
                return {
                    "valid": False,
                    "message": f"Missing required fields: {', '.join(missing_fields)}"
                }

            # Validate ingredients structure
            if not isinstance(recipe["ingredients"], list):
                return {"valid": False, "message": "Ingredients must be a list"}

            if not recipe["ingredients"]:
                return {"valid": False, "message": "Recipe must have at least one ingredient"}

            # Validate instructions structure
            if not isinstance(recipe["instructions"], list):
                return {"valid": False, "message": "Instructions must be a list"}

            if not recipe["instructions"]:
                return {"valid": False, "message": "Recipe must have at least one instruction"}

            # Validate numeric fields
            for field in ["prep_time", "cook_time", "servings"]:
                if not isinstance(recipe[field], int) or recipe[field] < 0:
                    return {"valid": False, "message": f"{field} must be a non-negative integer"}

            return {"valid": True, "message": "Recipe output is valid"}

        except Exception as e:
            logger.error(f"Error validating recipe output: {e}")
            return {"valid": False, "message": f"Validation error: {str(e)}"}
