"""
Flask API Routes for Category Management
Handles all category-related API endpoints
"""
from flask import Blueprint, request, jsonify
from typing import Dict, Any
import logging

from ...bot.client import create_bot
from ...config.config import config
from ...utils.permission_bits import validate_permission_combination

# Create blueprint for category routes
categories_bp = Blueprint('categories', __name__)

# Initialize bot instance
bot = None
if config.discord_token:
    bot = create_bot(config.discord_token)

logger = logging.getLogger(__name__)


@categories_bp.route('/api/category/<int:category_id>/apply-to-children', methods=['POST'])
def apply_category_permissions_to_children(category_id: int):
    """
    Apply category permissions to all child channels
    Expected JSON format:
    {
        "permissions": {
            "PERMISSION_NAME": true/false for each permission to set
        }
    }
    """
    global bot
    if not bot or not bot.is_ready():
        return jsonify({"error": "Bot is not ready"}), 500
    
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        permissions = data.get("permissions", {})
        
        if not permissions:
            return jsonify({"error": "No permissions provided"}), 400
        
        # Find the category in the bot's cache
        category = bot.get_channel(category_id)
        if not category:
            return jsonify({"error": "Category not found"}), 404
        
        if not hasattr(category, 'channels'):  # Make sure it's actually a category
            return jsonify({"error": "Channel is not a category"}), 400
        
        # Validate permission combinations
        perm_names = [perm for perm, value in permissions.items() if value]
        warnings = validate_permission_combination(perm_names)
        if warnings:
            logger.warning(f"Permission warnings for category {category.name}: {warnings}")
        
        # Apply permissions to all child channels
        updated_count = bot.loop.run_until_complete(
            bot.apply_category_permissions_to_children(category, permissions)
        )
        
        return jsonify({
            "message": f"Successfully updated permissions for {updated_count} child channels",
            "updated_count": updated_count
        })
        
    except Exception as e:
        logger.error(f"Error applying category permissions to children: {e}")
        return jsonify({"error": "Failed to apply category permissions to children"}), 500


@categories_bp.route('/api/category/<int:category_id>/children', methods=['GET'])
def get_category_children(category_id: int):
    """
    Get all child channels of a category
    """
    global bot
    if not bot or not bot.is_ready():
        return jsonify({"error": "Bot is not ready"}), 500
    
    try:
        # Find the category in the bot's cache
        category = bot.get_channel(category_id)
        if not category:
            return jsonify({"error": "Category not found"}), 404
        
        if not hasattr(category, 'channels'):  # Make sure it's actually a category
            return jsonify({"error": "Channel is not a category"}), 400
        
        children = []
        for channel in category.channels:
            children.append({
                "id": channel.id,
                "name": channel.name,
                "type": str(channel.type)
            })
        
        return jsonify({"children": children})
        
    except Exception as e:
        logger.error(f"Error getting category children: {e}")
        return jsonify({"error": "Failed to get category children"}), 500