"""
Discord Bot Client for Channel Permission Management
Handles all Discord API interactions for channel and category permissions
"""
import discord
from discord.ext import commands
import asyncio
from typing import Dict, List, Optional, Tuple
from ..utils.permission_bits import Permission, calculate_permission_bits, get_permissions_from_bits, validate_permission_combination
import logging

# Set up logging
logger = logging.getLogger(__name__)


class PermissionManagerClient(commands.Bot):
    def __init__(self, intents: discord.Intents):
        super().__init__(command_prefix="!", intents=intents)
        self.synced = False

    async def on_ready(self):
        """Called when the bot is ready and connected to Discord"""
        logger.info(f"{self.user} has connected to Discord!")
        logger.info(f"Bot is in {len(self.guilds)} guild(s)")
        
        if not self.synced:
            await self.tree.sync()
            self.synced = True
            logger.info("Slash commands synced!")

    async def update_channel_permissions(
        self, 
        channel: discord.TextChannel | discord.VoiceChannel | discord.CategoryChannel | discord.StageChannel | discord.ForumChannel, 
        target: discord.Role | discord.Member, 
        permissions: Dict[str, bool]
    ) -> bool:
        """
        Update permissions for a target (role/user) on a specific channel or category
        
        Args:
            channel: The channel or category to update permissions for
            target: The role or member to update permissions for
            permissions: Dictionary of permission name to allow/deny (True/False)
        
        Returns:
            True if successful, False otherwise
        """
        try:
            # Create a Permissions object with the specified permissions
            perms_to_set = discord.Permissions.none()
            
            # Calculate allow and deny permissions separately
            allow_perms = 0
            deny_perms = 0
            
            for perm_name, allow in permissions.items():
                try:
                    perm_value = Permission[perm_name].value
                    if allow:
                        allow_perms |= perm_value
                    else:
                        deny_perms |= perm_value
                except KeyError:
                    logger.warning(f"Unknown permission: {perm_name}")
                    continue
            
            # Create the overwrite with calculated permissions
            overwrite = discord.PermissionOverwrite.from_pair(
                allow=discord.Permissions(allow_perms),
                deny=discord.Permissions(deny_perms)
            )
            
            # Apply the overwrite to the channel
            await channel.set_permissions(target, overwrite=overwrite)
            
            logger.info(f"Updated permissions for {target.name} on channel {channel.name}")
            return True
            
        except discord.Forbidden:
            logger.error(f"Missing permissions to update channel permissions: {channel.name}")
            return False
        except discord.HTTPException as e:
            logger.error(f"HTTP error updating channel permissions: {e}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error updating channel permissions: {e}")
            return False

    async def get_channel_permissions(
        self, 
        channel: discord.TextChannel | discord.VoiceChannel | discord.CategoryChannel | discord.StageChannel | discord.ForumChannel
    ) -> Dict:
        """
        Get all permission overwrites for a channel
        
        Args:
            channel: The channel to get permissions for
            
        Returns:
            Dictionary with role/user info and their permission overwrites
        """
        try:
            overwrites = {}
            
            for target, overwrite in channel.overwrites.items():
                # Get the allow and deny permissions as lists
                allow_perms = get_permissions_from_bits(overwrite.pair()[0].value)
                deny_perms = get_permissions_from_bits(overwrite.pair()[1].value)
                
                overwrites[str(target.id)] = {
                    "type": "role" if isinstance(target, discord.Role) else "member",
                    "name": target.name,
                    "allow": allow_perms,
                    "deny": deny_perms
                }
            
            return overwrites
            
        except Exception as e:
            logger.error(f"Error getting channel permissions: {e}")
            return {}

    async def get_guild_channels_with_permissions(self, guild_id: int) -> Dict:
        """
        Get all channels in a guild with their permission overwrites
        
        Args:
            guild_id: The ID of the guild to get channels for
            
        Returns:
            Dictionary of channel information with permissions
        """
        try:
            guild = self.get_guild(guild_id)
            if not guild:
                logger.error(f"Guild {guild_id} not found")
                return {}
            
            channels_data = {
                "categories": [],
                "text_channels": [],
                "voice_channels": [],
                "stage_channels": [],
                "forum_channels": []
            }
            
            for channel in guild.channels:
                channel_info = {
                    "id": channel.id,
                    "name": channel.name,
                    "type": str(channel.type),
                    "parent_id": channel.category_id,
                    "permissions": await self.get_channel_permissions(channel)
                }
                
                if isinstance(channel, discord.CategoryChannel):
                    channels_data["categories"].append(channel_info)
                elif isinstance(channel, discord.TextChannel):
                    channels_data["text_channels"].append(channel_info)
                elif isinstance(channel, discord.VoiceChannel):
                    channels_data["voice_channels"].append(channel_info)
                elif isinstance(channel, discord.StageChannel):
                    channels_data["stage_channels"].append(channel_info)
                elif isinstance(channel, discord.ForumChannel):
                    channels_data["forum_channels"].append(channel_info)
            
            return channels_data
            
        except Exception as e:
            logger.error(f"Error getting guild channels: {e}")
            return {}

    async def apply_category_permissions_to_children(self, category: discord.CategoryChannel, permissions: Dict[str, bool]) -> int:
        """
        Apply category permissions to all child channels
        
        Args:
            category: The category to apply permissions from
            permissions: Permissions to apply to child channels
            
        Returns:
            Number of channels updated
        """
        updated_count = 0
        
        for channel in category.channels:
            success = await self.update_channel_permissions(channel, category.guild.default_role, permissions)
            if success:
                updated_count += 1
        
        return updated_count

    async def reset_channel_permissions(self, channel: discord.TextChannel | discord.VoiceChannel | discord.CategoryChannel | discord.StageChannel | discord.ForumChannel, target: discord.Role | discord.Member) -> bool:
        """
        Reset permissions for a target on a channel (remove the overwrite)
        
        Args:
            channel: The channel to reset permissions for
            target: The role or member to reset permissions for
            
        Returns:
            True if successful, False otherwise
        """
        try:
            await channel.set_permissions(target, overwrite=None)
            logger.info(f"Reset permissions for {target.name} on channel {channel.name}")
            return True
        except Exception as e:
            logger.error(f"Error resetting channel permissions: {e}")
            return False

    async def get_guild_roles(self, guild_id: int) -> List[Dict]:
        """
        Get all roles in a guild
        
        Args:
            guild_id: The ID of the guild to get roles for
            
        Returns:
            List of role information
        """
        try:
            guild = self.get_guild(guild_id)
            if not guild:
                return []
            
            roles = []
            for role in guild.roles:
                roles.append({
                    "id": role.id,
                    "name": role.name,
                    "color": role.color.value,
                    "position": role.position,
                    "permissions": get_permissions_from_bits(role.permissions.value)
                })
            
            return roles
        except Exception as e:
            logger.error(f"Error getting guild roles: {e}")
            return []

    async def get_guild_members(self, guild_id: int) -> List[Dict]:
        """
        Get all members in a guild
        
        Args:
            guild_id: The ID of the guild to get members for
            
        Returns:
            List of member information
        """
        try:
            guild = self.get_guild(guild_id)
            if not guild:
                return []
            
            members = []
            for member in guild.members:
                members.append({
                    "id": member.id,
                    "name": member.name,
                    "display_name": member.display_name,
                    "roles": [role.id for role in member.roles]
                })
            
            return members
        except Exception as e:
            logger.error(f"Error getting guild members: {e}")
            return []


# Function to create the bot client with required intents
def create_bot(token: str):
    """
    Create and return a bot instance with necessary intents
    """
    intents = discord.Intents.default()
    intents.message_content = True  # Required for reading message content if needed
    intents.guilds = True  # Required for accessing guild information
    intents.guild_messages = True  # Required for accessing messages in guilds
    intents.voice_states = True  # Required for voice channel operations
    intents.members = True  # Required for accessing member information
    
    bot = PermissionManagerClient(intents=intents)
    
    @bot.tree.command(name="ping", description="Check if the bot is responding")
    async def ping(interaction: discord.Interaction):
        await interaction.response.send_message("Pong! Bot is working.")
    
    return bot