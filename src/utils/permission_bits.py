"""
Modern Discord Permission Bits Calculator
Based on Discord API documentation as of December 2025
Reference: https://discord.com/developers/docs/topics/permissions
"""

from enum import IntFlag
from typing import Dict, List, Set


class Permission(IntFlag):
    """
    Modern Discord Permission Flags with correct bit values as of December 2025
    """
    # General Permissions
    CREATE_INSTANT_INVITE = 1 << 0
    KICK_MEMBERS = 1 << 1
    BAN_MEMBERS = 1 << 2
    ADMINISTRATOR = 1 << 3
    MANAGE_CHANNELS = 1 << 4
    MANAGE_GUILD = 1 << 5
    ADD_REACTIONS = 1 << 6
    VIEW_AUDIT_LOG = 1 << 7
    PRIORITY_SPEAKER = 1 << 8
    STREAM = 1 << 9
    VIEW_CHANNEL = 1 << 10
    SEND_MESSAGES = 1 << 11
    SEND_TTS_MESSAGES = 1 << 12
    MANAGE_MESSAGES = 1 << 13
    EMBED_LINKS = 1 << 14
    ATTACH_FILES = 1 << 15
    READ_MESSAGE_HISTORY = 1 << 16
    MENTION_EVERYONE = 1 << 17
    USE_EXTERNAL_EMOJIS = 1 << 18
    VIEW_GUILD_INSIGHTS = 1 << 19
    CONNECT = 1 << 20
    SPEAK = 1 << 21
    MUTE_MEMBERS = 1 << 22
    DEAFEN_MEMBERS = 1 << 23
    MOVE_MEMBERS = 1 << 24
    USE_VAD = 1 << 25
    CHANGE_NICKNAME = 1 << 26
    MANAGE_NICKNAMES = 1 << 27
    MANAGE_ROLES = 1 << 28
    MANAGE_WEBHOOKS = 1 << 29
    MANAGE_GUILD_EXPRESSIONS = 1 << 30  # New in 2023-2024
    USE_APPLICATION_COMMANDS = 1 << 31
    REQUEST_TO_SPEAK = 1 << 32
    MANAGE_EVENTS = 1 << 33
    MANAGE_THREADS = 1 << 34
    CREATE_PUBLIC_THREADS = 1 << 35
    CREATE_PRIVATE_THREADS = 1 << 36
    USE_EXTERNAL_STICKERS = 1 << 37
    SEND_MESSAGES_IN_THREADS = 1 << 38
    USE_EMBEDDED_ACTIVITIES = 1 << 39
    MODERATE_MEMBERS = 1 << 40
    VIEW_CREATOR_MONETIZATION_ANALYTICS = 1 << 41
    USE_SOUNDBOARD = 1 << 42
    CREATE_GUILD_EXPRESSIONS = 1 << 43
    CREATE_EVENTS = 1 << 44
    USE_EXTERNAL_SOUNDS = 1 << 45
    SEND_VOICE_MESSAGES = 1 << 46
    SEND_POLLS = 1 << 49
    USE_EXTERNAL_APPS = 1 << 50
    
    # NEW PERMISSIONS ADDED RECENTLY
    BYPASS_SLOWMODE = 1 << 220  # NEW: Bypass Slowmode permission
    PIN_MESSAGES = 1 << 15      # CORRECTED: Pin Messages (was incorrectly documented as "PING_MESSAGES" in some sources)


# Define permission categories for UI organization
PERMISSION_CATEGORIES = {
    "General": [
        "VIEW_CHANNEL",
        "MANAGE_CHANNELS",
        "MANAGE_GUILD",
        "CREATE_INSTANT_INVITE",
        "KICK_MEMBERS",
        "BAN_MEMBERS",
        "ADMINISTRATOR",
        "CHANGE_NICKNAME",
        "MANAGE_NICKNAMES",
        "MANAGE_ROLES",
        "MANAGE_WEBHOOKS",
        "MANAGE_GUILD_EXPRESSIONS",
        "CREATE_GUILD_EXPRESSIONS",
        "CREATE_EVENTS",
        "MANAGE_EVENTS"
    ],
    "Text": [
        "SEND_MESSAGES",
        "SEND_TTS_MESSAGES",
        "MANAGE_MESSAGES",
        "EMBED_LINKS",
        "ATTACH_FILES",
        "READ_MESSAGE_HISTORY",
        "MENTION_EVERYONE",
        "USE_EXTERNAL_EMOJIS",
        "USE_EXTERNAL_STICKERS",
        "USE_APPLICATION_COMMANDS",
        "MANAGE_THREADS",
        "CREATE_PUBLIC_THREADS",
        "CREATE_PRIVATE_THREADS",
        "USE_PUBLIC_THREADS",
        "USE_PRIVATE_THREADS",
        "SEND_MESSAGES_IN_THREADS",
        "BYPASS_SLOWMODE",
        "PIN_MESSAGES"
    ],
    "Voice": [
        "CONNECT",
        "SPEAK",
        "STREAM",
        "USE_VAD",
        "PRIORITY_SPEAKER",
        "MUTE_MEMBERS",
        "DEAFEN_MEMBERS",
        "MOVE_MEMBERS",
        "USE_EMBEDDED_ACTIVITIES",
        "USE_EXTERNAL_SOUNDS",
        "SEND_VOICE_MESSAGES"
    ],
    "Moderation": [
        "MODERATE_MEMBERS",
        "VIEW_AUDIT_LOG",
        "VIEW_CREATOR_MONETIZATION_ANALYTICS"
    ],
    "Other": [
        "ADD_REACTIONS",
        "REQUEST_TO_SPEAK",
        "USE_SOUNDBOARD",
        "SEND_POLLS",
        "USE_EXTERNAL_APPS"
    ]
}


def get_permission_value(permission_name: str) -> int:
    """
    Get the integer value for a permission by name
    """
    try:
        return getattr(Permission, permission_name)
    except AttributeError:
        raise ValueError(f"Unknown permission: {permission_name}")


def get_permission_name(permission_value: int) -> str:
    """
    Get the name for a permission by its value
    """
    for perm_name, perm_value in Permission.__members__.items():
        if perm_value == permission_value:
            return perm_name
    raise ValueError(f"No permission found for value: {permission_value}")


def calculate_permission_bits(permissions_list: List[str]) -> int:
    """
    Calculate the combined permission bits from a list of permission names
    """
    result = 0
    for perm_name in permissions_list:
        perm_value = get_permission_value(perm_name)
        result |= perm_value
    return result


def get_permissions_from_bits(permission_bits: int) -> List[str]:
    """
    Get a list of permission names from permission bits
    """
    permissions = []
    for perm_name, perm_value in Permission.__members__.items():
        if permission_bits & perm_value:
            permissions.append(perm_name)
    return permissions


def get_channel_permissions() -> List[str]:
    """
    Get a list of permissions that apply to channels (not guild-wide)
    """
    # Channel-specific permissions
    channel_perms = []
    for category_perms in PERMISSION_CATEGORIES.values():
        channel_perms.extend(category_perms)
    return channel_perms


def get_text_channel_permissions() -> List[str]:
    """
    Get permissions that specifically apply to text channels
    """
    text_perms = PERMISSION_CATEGORIES["Text"] + PERMISSION_CATEGORIES["General"][:2]  # Add VIEW_CHANNEL and MANAGE_CHANNELS
    return text_perms


def get_voice_channel_permissions() -> List[str]:
    """
    Get permissions that specifically apply to voice channels
    """
    voice_perms = PERMISSION_CATEGORIES["Voice"] + PERMISSION_CATEGORIES["General"][:2]  # Add VIEW_CHANNEL and MANAGE_CHANNELS
    return voice_perms


def get_category_permissions() -> List[str]:
    """
    Get permissions that apply to categories (parent containers)
    """
    # Categories inherit most channel permissions
    category_perms = get_channel_permissions()
    return category_perms


def validate_permission_combination(permissions: List[str]) -> List[str]:
    """
    Validate permission combinations and return warnings for potential conflicts
    """
    warnings = []
    
    # Check for required dependencies
    if "SEND_MESSAGES" in permissions and "VIEW_CHANNEL" not in permissions:
        warnings.append("SEND_MESSAGES requires VIEW_CHANNEL to function")
    
    if "MANAGE_MESSAGES" in permissions and "VIEW_CHANNEL" not in permissions:
        warnings.append("MANAGE_MESSAGES requires VIEW_CHANNEL to function")
    
    if "CONNECT" in permissions and "VIEW_CHANNEL" not in permissions:
        warnings.append("CONNECT requires VIEW_CHANNEL to function")
    
    if "SPEAK" in permissions and "CONNECT" not in permissions:
        warnings.append("SPEAK requires CONNECT to function")
    
    return warnings


def get_permission_description(permission_name: str) -> str:
    """
    Get human-readable descriptions for permissions
    """
    descriptions = {
        "VIEW_CHANNEL": "Allows viewing the channel",
        "SEND_MESSAGES": "Allows sending messages in the channel",
        "SEND_TTS_MESSAGES": "Allows sending text-to-speech messages",
        "MANAGE_MESSAGES": "Allows managing messages from other users",
        "EMBED_LINKS": "Allows embedding content in messages",
        "ATTACH_FILES": "Allows attaching files to messages",
        "READ_MESSAGE_HISTORY": "Allows reading message history",
        "MENTION_EVERYONE": "Allows mentioning @everyone and @here",
        "USE_EXTERNAL_EMOJIS": "Allows using external emojis",
        "ADD_REACTIONS": "Allows adding reactions to messages",
        "USE_EXTERNAL_STICKERS": "Allows using external stickers",
        "USE_APPLICATION_COMMANDS": "Allows using application commands",
        "MANAGE_THREADS": "Allows managing threads",
        "CREATE_PUBLIC_THREADS": "Allows creating public threads",
        "CREATE_PRIVATE_THREADS": "Allows creating private threads",
        "USE_PUBLIC_THREADS": "Allows using public threads",
        "USE_PRIVATE_THREADS": "Allows using private threads",
        "USE_EXTERNAL_SOUNDS": "Allows using external sounds",
        "SEND_VOICE_MESSAGES": "Allows sending voice messages",
        "CONNECT": "Allows connecting to voice channels",
        "SPEAK": "Allows speaking in voice channels",
        "STREAM": "Allows video streaming",
        "USE_VAD": "Allows using voice activity detection",
        "PRIORITY_SPEAKER": "Allows priority speaker functionality",
        "MUTE_MEMBERS": "Allows muting members in voice channels",
        "DEAFEN_MEMBERS": "Allows deafening members in voice channels",
        "MOVE_MEMBERS": "Allows moving members between voice channels",
        "USE_EMBEDDED_ACTIVITIES": "Allows using embedded activities",
        "MODERATE_MEMBERS": "Allows moderating members (timeout)",
        "VIEW_CREATOR_MONETIZATION_ANALYTICS": "Allows viewing creator monetization analytics",
        "USE_SOUNDBOARD": "Allows using soundboard",
        "BYPASS_SLOWMODE": "Allows bypassing channel slowmode",
        "PIN_MESSAGES": "Allows pinning messages",
        "MANAGE_CHANNEL": "Allows managing the channel",
        "MANAGE_PERMISSIONS": "Allows managing permissions for the channel"
    }
    
    return descriptions.get(permission_name, f"Permission: {permission_name}")