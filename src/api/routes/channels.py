"""
Flask API Routes for Channel Management
Handles all channel-related API endpoints
"""
from flask import Blueprint, request, jsonify
from typing import Dict, Any, List
import logging

from ...bot.client import create_bot
from ...config.config import config
from ...utils.permission_bits import get_permissions_from_bits, validate_permission_combination

# Create blueprint for channel routes
channels_bp = Blueprint('channels', __name__)

# Initialize bot instance
bot = None
if config.discord_token:
    bot = create_bot(config.discord_token)

logger = logging.getLogger(__name__)


@channels_bp.route('/api/channels/<int:guild_id>', methods=['GET'])
def get_guild_channels(guild_id: int):
    """
    Get all channels in a guild with their permissions
    """
    global bot
    if not bot or not bot.is_ready():
        return jsonify({"error": "Bot is not ready"}), 500
    
    try:
        channels_data = bot.loop.run_until_complete(
            bot.get_guild_channels_with_permissions(guild_id)
        )
        return jsonify(channels_data)
    except Exception as e:
        logger.error(f"Error getting guild channels: {e}")
        return jsonify({"error": "Failed to get guild channels"}), 500


@channels_bp.route('/api/channel/<int:channel_id>/permissions', methods=['GET'])
def get_channel_permissions(channel_id: int):
    """
    Get permissions for a specific channel
    """
    global bot
    if not bot or not bot.is_ready():
        return jsonify({"error": "Bot is not ready"}), 500
    
    try:
        # Find the channel in the bot's cache
        channel = bot.get_channel(channel_id)
        if not channel:
            return jsonify({"error": "Channel not found"}), 404
        
        permissions = bot.loop.run_until_complete(
            bot.get_channel_permissions(channel)
        )
        return jsonify({"permissions": permissions})
    except Exception as e:
        logger.error(f"Error getting channel permissions: {e}")
        return jsonify({"error": "Failed to get channel permissions"}), 500


@channels_bp.route('/api/channel/<int:channel_id>/permissions', methods=['POST'])
def update_channel_permissions(channel_id: int):
    """
    Update permissions for a specific channel
    Expected JSON format:
    {
        "target_type": "role" or "member",
        "target_id": id of role or member,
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
        
        target_type = data.get("target_type")
        target_id = data.get("target_id")
        permissions = data.get("permissions", {})
        
        if not target_type or not target_id or not permissions:
            return jsonify({"error": "Missing required fields"}), 400
        
        # Find the channel in the bot's cache
        channel = bot.get_channel(channel_id)
        if not channel:
            return jsonify({"error": "Channel not found"}), 404
        
        # Find the target (role or member)
        guild = channel.guild
        if target_type == "role":
            target = guild.get_role(target_id)
            if not target:
                return jsonify({"error": "Role not found"}), 404
        elif target_type == "member":
            target = guild.get_member(target_id)
            if not target:
                return jsonify({"error": "Member not found"}), 404
        else:
            return jsonify({"error": "Invalid target type"}), 400
        
        # Validate permission combinations
        perm_names = [perm for perm, value in permissions.items() if value]
        warnings = validate_permission_combination(perm_names)
        if warnings:
            logger.warning(f"Permission warnings for channel {channel.name}: {warnings}")
        
        # Update the permissions
        success = bot.loop.run_until_complete(
            bot.update_channel_permissions(channel, target, permissions)
        )
        
        if success:
            return jsonify({"message": "Permissions updated successfully"})
        else:
            return jsonify({"error": "Failed to update permissions"}), 500
            
    except Exception as e:
        logger.error(f"Error updating channel permissions: {e}")
        return jsonify({"error": "Failed to update channel permissions"}), 500


@channels_bp.route('/api/channel/<int:channel_id>/permissions/reset', methods=['POST'])
def reset_channel_permissions(channel_id: int):
    """
    Reset permissions for a specific target on a channel
    Expected JSON format:
    {
        "target_type": "role" or "member",
        "target_id": id of role or member
    }
    """
    global bot
    if not bot or not bot.is_ready():
        return jsonify({"error": "Bot is not ready"}), 500
    
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        target_type = data.get("target_type")
        target_id = data.get("target_id")
        
        if not target_type or not target_id:
            return jsonify({"error": "Missing required fields"}), 400
        
        # Find the channel in the bot's cache
        channel = bot.get_channel(channel_id)
        if not channel:
            return jsonify({"error": "Channel not found"}), 404
        
        # Find the target (role or member)
        guild = channel.guild
        if target_type == "role":
            target = guild.get_role(target_id)
            if not target:
                return jsonify({"error": "Role not found"}), 404
        elif target_type == "member":
            target = guild.get_member(target_id)
            if not target:
                return jsonify({"error": "Member not found"}), 404
        else:
            return jsonify({"error": "Invalid target type"}), 400
        
        # Reset the permissions
        success = bot.loop.run_until_complete(
            bot.reset_channel_permissions(channel, target)
        )
        
        if success:
            return jsonify({"message": "Permissions reset successfully"})
        else:
            return jsonify({"error": "Failed to reset permissions"}), 500
            
    except Exception as e:
        logger.error(f"Error resetting channel permissions: {e}")
        return jsonify({"error": "Failed to reset channel permissions"}), 500


@channels_bp.route('/api/guild/<int:guild_id>/roles', methods=['GET'])
def get_guild_roles(guild_id: int):
    """
    Get all roles in a guild
    """
    global bot
    if not bot or not bot.is_ready():
        return jsonify({"error": "Bot is not ready"}), 500
    
    try:
        roles = bot.loop.run_until_complete(
            bot.get_guild_roles(guild_id)
        )
        return jsonify({"roles": roles})
    except Exception as e:
        logger.error(f"Error getting guild roles: {e}")
        return jsonify({"error": "Failed to get guild roles"}), 500


@channels_bp.route('/api/guild/<int:guild_id>/members', methods=['GET'])
def get_guild_members(guild_id: int):
    """
    Get all members in a guild
    """
    global bot
    if not bot or not bot.is_ready():
        return jsonify({"error": "Bot is not ready"}), 500
    
    try:
        members = bot.loop.run_until_complete(
            bot.get_guild_members(guild_id)
        )
        return jsonify({"members": members})
    except Exception as e:
        logger.error(f"Error getting guild members: {e}")
        return jsonify({"error": "Failed to get guild members"}), 500