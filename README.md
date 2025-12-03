# Discord Channel Permission Manager

A comprehensive Discord bot for managing channel and category permissions exclusively through a localhost web interface. This tool provides advanced permission management capabilities with a user-friendly dashboard.

## Features

- **Channel & Category Permissions**: Manage permissions for text channels, voice channels, stage channels, forum channels, and categories
- **Modern Discord Permissions**: Supports all current Discord permissions as of December 2025 including `BYPASS_SLOWMODE` and `PIN_MESSAGES`
- **Advanced Name Matching**: Fuzzy matching, regex support, and wildcard patterns for finding channels/roles
- **Template System**: Save and apply permission configurations as reusable templates
- **Bulk Editor**: Apply permissions to multiple channels at once
- **Category Inheritance**: Manage permissions that cascade to child channels
- **Intuitive Dashboard**: Clean, modern interface with real-time updates
- **Localhost Only**: Runs entirely on your local machine for security

## Prerequisites

- Python 3.11 or higher
- A Discord bot token from the [Discord Developer Portal](https://discord.com/developers/applications)
- Proper permissions for your bot in your Discord server

## Installation

### 1. Clone the Repository

```bash
git clone <repository-url>
cd discord-permission-manager
```

### 2. Run the Setup Script

```bash
python setup.py
```

This will:
- Install all required dependencies
- Create configuration files
- Set up the templates directory

### 3. Configure Your Discord Bot

1. Go to the [Discord Developer Portal](https://discord.com/developers/applications)
2. Create a new application and add a bot
3. Copy your bot token (do not share this with anyone)
4. Add the bot to your server with these permissions:
   - View Channels
   - Manage Channels
   - Manage Roles
   - Read Message History
   - Connect (for voice channels)
   - Speak (for voice channels)

### 4. Add Your Token

You can add your token in one of these ways:

**Option 1: Edit config.json**
```json
{
  "discord_token": "your_token_here",
  "host": "127.0.0.1",
  "port": 5000,
  "debug": false,
  "log_level": "INFO"
}
```

**Option 2: Use the .env file**
```bash
DISCORD_TOKEN=your_token_here
```

**Option 3: Add via the web interface** (on first run)

## Usage

### Starting the Application

```bash
python -m src.app
```

The application will start and automatically open your browser to `http://localhost:5000`.

### Using the Dashboard

1. **Configuration**: Enter your Discord bot token in the configuration section
2. **Server Selection**: Choose the Discord server you want to manage
3. **Channel Permissions**: Select channels from the tree view to edit their permissions
4. **Bulk Editor**: Apply permissions to multiple channels at once
5. **Templates**: Save and reuse permission configurations

## Advanced Features

### Name Matching Patterns

The system supports several types of pattern matching:

- **Exact Match**: Case-insensitive exact name matching
- **Fuzzy Match**: Matches similar names using similarity algorithms
- **Regex Match**: Full regular expression support
- **Wildcard Match**: Support for `*` and `?` wildcards
- **Number-Aware Match**: Properly handles numbered channels (e.g., "Channel 2" vs "Channel 10")

### Permission Categories

Permissions are organized into categories for easier management:

- **General**: Basic channel access and management permissions
- **Text**: Permissions specific to text channels
- **Voice**: Permissions specific to voice channels
- **Moderation**: Advanced moderation permissions
- **Other**: Specialized permissions

### Template System

Create and manage permission templates:

1. Define permissions for common scenarios (e.g., "Read-Only", "Moderator", "VIP Access")
2. Save templates for reuse across different channels
3. Apply templates to multiple channels at once
4. Export/import templates as JSON files

## Security

- Runs exclusively on localhost (127.0.0.1)
- No external data storage or transmission
- Token stored locally only
- No user accounts or authentication required
- Designed for single-user local administration

## API Endpoints

The application provides a REST API for advanced usage:

- `GET /api/channels/<guild_id>` - Get all channels in a guild
- `GET /api/channel/<channel_id>/permissions` - Get permissions for a channel
- `POST /api/channel/<channel_id>/permissions` - Update channel permissions
- `POST /api/channel/<channel_id>/permissions/reset` - Reset channel permissions
- `GET /api/guilds` - Get all guilds the bot is in
- `GET /api/templates` - Get all permission templates
- `POST /api/template` - Create a new template

## Development

To run in development mode with auto-reload:

```bash
python -m src.app --debug
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

If you encounter any issues:

1. Check that your Discord bot has the required permissions
2. Verify your token is correct and properly formatted
3. Check the application logs for error messages
4. Ensure your Python version is 3.11 or higher
5. Open an issue in the repository with detailed error information