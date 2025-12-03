/*
 * Discord Permission Calculator
 * Handles real-time permission bit calculations and validation
 */

class PermissionCalculator {
    constructor() {
        this.permissionBits = {
            // General Permissions
            'CREATE_INSTANT_INVITE': 1 << 0,
            'KICK_MEMBERS': 1 << 1,
            'BAN_MEMBERS': 1 << 2,
            'ADMINISTRATOR': 1 << 3,
            'MANAGE_CHANNELS': 1 << 4,
            'MANAGE_GUILD': 1 << 5,
            'ADD_REACTIONS': 1 << 6,
            'VIEW_AUDIT_LOG': 1 << 7,
            'PRIORITY_SPEAKER': 1 << 8,
            'STREAM': 1 << 9,
            'VIEW_CHANNEL': 1 << 10,
            'SEND_MESSAGES': 1 << 11,
            'SEND_TTS_MESSAGES': 1 << 12,
            'MANAGE_MESSAGES': 1 << 13,
            'EMBED_LINKS': 1 << 14,
            'ATTACH_FILES': 1 << 15,
            'READ_MESSAGE_HISTORY': 1 << 16,
            'MENTION_EVERYONE': 1 << 17,
            'USE_EXTERNAL_EMOJIS': 1 << 18,
            'VIEW_GUILD_INSIGHTS': 1 << 19,
            'CONNECT': 1 << 20,
            'SPEAK': 1 << 21,
            'MUTE_MEMBERS': 1 << 22,
            'DEAFEN_MEMBERS': 1 << 23,
            'MOVE_MEMBERS': 1 << 24,
            'USE_VAD': 1 << 25,
            'CHANGE_NICKNAME': 1 << 26,
            'MANAGE_NICKNAMES': 1 << 27,
            'MANAGE_ROLES': 1 << 28,
            'MANAGE_WEBHOOKS': 1 << 29,
            'MANAGE_GUILD_EXPRESSIONS': 1 << 30,
            'USE_APPLICATION_COMMANDS': 1 << 31,
            'REQUEST_TO_SPEAK': 1 << 32,
            'MANAGE_EVENTS': 1 << 33,
            'MANAGE_THREADS': 1 << 34,
            'CREATE_PUBLIC_THREADS': 1 << 35,
            'CREATE_PRIVATE_THREADS': 1 << 36,
            'USE_EXTERNAL_STICKERS': 1 << 37,
            'SEND_MESSAGES_IN_THREADS': 1 << 38,
            'USE_EMBEDDED_ACTIVITIES': 1 << 39,
            'MODERATE_MEMBERS': 1 << 40,
            'VIEW_CREATOR_MONETIZATION_ANALYTICS': 1 << 41,
            'USE_SOUNDBOARD': 1 << 42,
            'CREATE_GUILD_EXPRESSIONS': 1 << 43,
            'CREATE_EVENTS': 1 << 44,
            'USE_EXTERNAL_SOUNDS': 1 << 45,
            'SEND_VOICE_MESSAGES': 1 << 46,
            'SEND_POLLS': 1 << 49,
            'USE_EXTERNAL_APPS': 1 << 50,
            
            // NEW PERMISSIONS ADDED RECENTLY
            'BYPASS_SLOWMODE': 1 << 220,  // NEW: Bypass Slowmode permission
            'PIN_MESSAGES': 1 << 15       // CORRECTED: Pin Messages (was incorrectly documented as "PING_MESSAGES")
        };
        
        this.permissionDependencies = {
            'SEND_MESSAGES': ['VIEW_CHANNEL'],
            'MANAGE_MESSAGES': ['VIEW_CHANNEL'],
            'CONNECT': ['VIEW_CHANNEL'],
            'SPEAK': ['CONNECT'],
            'STREAM': ['CONNECT'],
            'USE_VAD': ['CONNECT'],
            'PRIORITY_SPEAKER': ['CONNECT'],
            'MUTE_MEMBERS': ['CONNECT'],
            'DEAFEN_MEMBERS': ['CONNECT'],
            'MOVE_MEMBERS': ['CONNECT'],
            'USE_EMBEDDED_ACTIVITIES': ['CONNECT'],
            'USE_EXTERNAL_SOUNDS': ['CONNECT'],
            'SEND_VOICE_MESSAGES': ['CONNECT']
        };
    }
    
    /**
     * Calculate permission bits from an array of permission names
     * @param {string[]} permissions - Array of permission names
     * @returns {bigint} - Combined permission bits
     */
    calculatePermissionBits(permissions) {
        let bits = 0n; // Use BigInt for large permission values
        
        for (const perm of permissions) {
            if (this.permissionBits[perm] !== undefined) {
                // Convert to BigInt and combine
                bits |= BigInt(this.permissionBits[perm]);
            }
        }
        
        return bits;
    }
    
    /**
     * Get permission names from permission bits
     * @param {bigint} permissionBits - Combined permission bits
     * @returns {string[]} - Array of permission names
     */
    getPermissionsFromBits(permissionBits) {
        const permissions = [];
        const bits = BigInt(permissionBits);
        
        for (const [name, value] of Object.entries(this.permissionBits)) {
            if ((bits & BigInt(value)) !== 0n) {
                permissions.push(name);
            }
        }
        
        return permissions;
    }
    
    /**
     * Validate permission combinations for dependencies
     * @param {string[]} permissions - Array of permission names to validate
     * @returns {string[]} - Array of validation warnings
     */
    validatePermissions(permissions) {
        const warnings = [];
        
        for (const perm of permissions) {
            const dependencies = this.permissionDependencies[perm];
            if (dependencies) {
                for (const dep of dependencies) {
                    if (!permissions.includes(dep)) {
                        warnings.push(`${perm} requires ${dep} to function properly`);
                    }
                }
            }
        }
        
        return warnings;
    }
    
    /**
     * Check if a specific permission is included in the bits
     * @param {bigint} permissionBits - Combined permission bits
     * @param {string} permissionName - Name of permission to check
     * @returns {boolean} - Whether the permission is included
     */
    hasPermission(permissionBits, permissionName) {
        if (!this.permissionBits[permissionName]) {
            return false;
        }
        
        const bits = BigInt(permissionBits);
        const permBit = BigInt(this.permissionBits[permissionName]);
        
        return (bits & permBit) !== 0n;
    }
    
    /**
     * Add a permission to existing bits
     * @param {bigint} permissionBits - Current permission bits
     * @param {string} permissionName - Name of permission to add
     * @returns {bigint} - New permission bits with permission added
     */
    addPermission(permissionBits, permissionName) {
        if (!this.permissionBits[permissionName]) {
            return BigInt(permissionBits);
        }
        
        const bits = BigInt(permissionBits);
        const permBit = BigInt(this.permissionBits[permissionName]);
        
        return bits | permBit;
    }
    
    /**
     * Remove a permission from existing bits
     * @param {bigint} permissionBits - Current permission bits
     * @param {string} permissionName - Name of permission to remove
     * @returns {bigint} - New permission bits with permission removed
     */
    removePermission(permissionBits, permissionName) {
        if (!this.permissionBits[permissionName]) {
            return BigInt(permissionBits);
        }
        
        const bits = BigInt(permissionBits);
        const permBit = BigInt(this.permissionBits[permissionName]);
        
        return bits & ~permBit;
    }
    
    /**
     * Get all available permissions
     * @returns {string[]} - Array of all permission names
     */
    getAllPermissions() {
        return Object.keys(this.permissionBits);
    }
    
    /**
     * Get permissions by category
     * @returns {Object} - Permissions organized by category
     */
    getPermissionsByCategory() {
        return {
            "General": [
                "VIEW_CHANNEL", "MANAGE_CHANNELS", "MANAGE_GUILD", "CREATE_INSTANT_INVITE",
                "KICK_MEMBERS", "BAN_MEMBERS", "ADMINISTRATOR", "CHANGE_NICKNAME",
                "MANAGE_NICKNAMES", "MANAGE_ROLES", "MANAGE_WEBHOOKS", "MANAGE_GUILD_EXPRESSIONS"
            ],
            "Text": [
                "SEND_MESSAGES", "SEND_TTS_MESSAGES", "MANAGE_MESSAGES", "EMBED_LINKS",
                "ATTACH_FILES", "READ_MESSAGE_HISTORY", "MENTION_EVERYONE", "USE_EXTERNAL_EMOJIS",
                "USE_EXTERNAL_STICKERS", "USE_APPLICATION_COMMANDS", "MANAGE_THREADS",
                "CREATE_PUBLIC_THREADS", "CREATE_PRIVATE_THREADS", "USE_PUBLIC_THREADS",
                "USE_PRIVATE_THREADS", "SEND_MESSAGES_IN_THREADS", "BYPASS_SLOWMODE", "PIN_MESSAGES"
            ],
            "Voice": [
                "CONNECT", "SPEAK", "STREAM", "USE_VAD", "PRIORITY_SPEAKER",
                "MUTE_MEMBERS", "DEAFEN_MEMBERS", "MOVE_MEMBERS", "USE_EMBEDDED_ACTIVITIES",
                "USE_EXTERNAL_SOUNDS", "SEND_VOICE_MESSAGES"
            ],
            "Moderation": [
                "MODERATE_MEMBERS", "VIEW_AUDIT_LOG", "VIEW_CREATOR_MONETIZATION_ANALYTICS"
            ],
            "Other": [
                "ADD_REACTIONS", "REQUEST_TO_SPEAK", "USE_SOUNDBOARD", "CREATE_GUILD_EXPRESSIONS",
                "CREATE_EVENTS", "SEND_POLLS", "USE_EXTERNAL_APPS"
            ]
        };
    }
}

// Global instance
const permissionCalculator = new PermissionCalculator();

// Export for use in other modules (if using modules)
if (typeof module !== 'undefined' && module.exports) {
    module.exports = PermissionCalculator;
}