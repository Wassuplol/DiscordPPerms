/*
 * Discord Channel Permission Manager - Main JavaScript
 */

// Global state
let currentGuildId = null;
let allChannels = {};
let allRoles = [];
let allMembers = [];

// DOM Elements
const elements = {
    botStatus: document.getElementById('bot-status'),
    botStatusText: document.getElementById('bot-status-text'),
    discordToken: document.getElementById('discord-token'),
    saveTokenBtn: document.getElementById('save-token-btn'),
    configAlert: document.getElementById('config-alert'),
    serverSelectionCard: document.getElementById('server-selection-card'),
    guildSelect: document.getElementById('guild-select'),
    mainNav: document.getElementById('main-nav'),
    navTabs: document.querySelectorAll('.nav-tab'),
    tabContents: document.querySelectorAll('.tab-content'),
    channelTree: document.getElementById('channel-tree'),
    channelPermissionsView: document.getElementById('channel-permissions-view')
};

// Initialize the application
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
    setupEventListeners();
    checkBotStatus();
});

// Initialize the application
function initializeApp() {
    // Check if we have a saved token
    checkSavedToken();
}

// Set up event listeners
function setupEventListeners() {
    // Save token button
    elements.saveTokenBtn.addEventListener('click', saveDiscordToken);
    
    // Navigation tabs
    elements.navTabs.forEach(tab => {
        tab.addEventListener('click', () => switchTab(tab.dataset.tab));
    });
    
    // Guild selection
    elements.guildSelect.addEventListener('change', handleGuildSelection);
}

// Check if we have a saved token
function checkSavedToken() {
    // In a real app, we would check for a saved token in localStorage or via API
    // For now, we'll just check if there's a value in the input
    if (elements.discordToken.value) {
        updateBotStatus(true);
    }
}

// Save Discord token
async function saveDiscordToken() {
    const token = elements.discordToken.value.trim();
    
    if (!token) {
        showAlert('Please enter a Discord bot token', 'error');
        return;
    }
    
    try {
        showLoading(elements.saveTokenBtn, 'Saving...');
        
        const response = await fetch('/api/configure', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ token: token })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            showAlert('Token saved successfully! Bot is starting...', 'success');
            updateBotStatus(true);
            
            // Show server selection after a delay
            setTimeout(loadGuilds, 2000);
        } else {
            showAlert(data.error || 'Failed to save token', 'error');
        }
    } catch (error) {
        console.error('Error saving token:', error);
        showAlert('Network error. Please try again.', 'error');
    } finally {
        hideLoading(elements.saveTokenBtn, 'Save Token');
    }
}

// Load guilds for selection
async function loadGuilds() {
    try {
        const response = await fetch('/api/guilds');
        const data = await response.json();
        
        if (response.ok) {
            populateGuildSelect(data.guilds);
            elements.serverSelectionCard.classList.remove('hidden');
        } else {
            console.error('Failed to load guilds:', data.error);
        }
    } catch (error) {
        console.error('Error loading guilds:', error);
    }
}

// Populate guild selection dropdown
function populateGuildSelect(guilds) {
    elements.guildSelect.innerHTML = '<option value="">Select a server</option>';
    
    guilds.forEach(guild => {
        const option = document.createElement('option');
        option.value = guild.id;
        option.textContent = guild.name;
        elements.guildSelect.appendChild(option);
    });
}

// Handle guild selection
async function handleGuildSelection(event) {
    currentGuildId = parseInt(event.target.value);
    
    if (currentGuildId) {
        // Show main navigation
        elements.mainNav.classList.remove('hidden');
        
        // Load guild data
        await loadGuildData(currentGuildId);
        
        // Switch to dashboard tab by default
        switchTab('dashboard');
    } else {
        elements.mainNav.classList.add('hidden');
    }
}

// Load guild data (channels, roles, members)
async function loadGuildData(guildId) {
    try {
        // Load all guild data in parallel
        const [channelsRes, rolesRes, membersRes] = await Promise.all([
            fetch(`/api/channels/${guildId}`),
            fetch(`/api/guild/${guildId}/roles`),
            fetch(`/api/guild/${guildId}/members`)
        ]);
        
        const channelsData = await channelsRes.json();
        const rolesData = await rolesRes.json();
        const membersData = await membersRes.json();
        
        if (channelsRes.ok && rolesRes.ok && membersRes.ok) {
            allChannels = channelsData;
            allRoles = rolesData.roles;
            allMembers = membersData.members;
            
            // Update dashboard stats
            updateDashboardStats();
            
            // Load channel tree
            renderChannelTree();
        } else {
            console.error('Failed to load guild data');
        }
    } catch (error) {
        console.error('Error loading guild data:', error);
    }
}

// Update dashboard statistics
function updateDashboardStats() {
    // Calculate stats
    const totalCategories = allChannels.categories ? allChannels.categories.length : 0;
    const totalTextChannels = allChannels.text_channels ? allChannels.text_channels.length : 0;
    const totalVoiceChannels = allChannels.voice_channels ? allChannels.voice_channels.length : 0;
    const totalStageChannels = allChannels.stage_channels ? allChannels.stage_channels.length : 0;
    const totalForumChannels = allChannels.forum_channels ? allChannels.forum_channels.length : 0;
    
    const totalChannels = totalCategories + totalTextChannels + totalVoiceChannels + totalStageChannels + totalForumChannels;
    
    // Update DOM elements
    document.getElementById('total-channels').textContent = totalChannels;
    document.getElementById('total-roles').textContent = allRoles.length;
    document.getElementById('total-members').textContent = allMembers.length;
    document.getElementById('total-categories').textContent = totalCategories;
}

// Render channel tree
function renderChannelTree() {
    if (!allChannels) {
        elements.channelTree.innerHTML = '<div class="text-center text-muted py-5">No channels available</div>';
        return;
    }
    
    let html = '';
    
    // Render categories first
    if (allChannels.categories && allChannels.categories.length > 0) {
        allChannels.categories.forEach(category => {
            html += `
                <div class="category-item">
                    <div class="category-header" onclick="toggleCategory(${category.id})">
                        <i class="fas fa-folder me-2"></i>
                        <span>${category.name}</span>
                        <i class="fas fa-chevron-down ms-auto toggle-icon" data-id="${category.id}"></i>
                    </div>
                    <div class="category-content hidden" id="category-${category.id}-content">
            `;
            
            // Find channels that belong to this category
            const childChannels = [
                ...(allChannels.text_channels || []).filter(ch => ch.parent_id === category.id),
                ...(allChannels.voice_channels || []).filter(ch => ch.parent_id === category.id),
                ...(allChannels.stage_channels || []).filter(ch => ch.parent_id === category.id),
                ...(allChannels.forum_channels || []).filter(ch => ch.parent_id === category.id)
            ];
            
            childChannels.forEach(channel => {
                html += `
                    <div class="channel-item" onclick="selectChannel(${channel.id})">
                        <span>
                            <i class="fas fa-${getChannelIcon(channel.type)} me-1"></i>
                            ${channel.name}
                        </span>
                        <span class="badge bg-secondary">${Object.keys(channel.permissions || {}).length}</span>
                    </div>
                `;
            });
            
            html += '</div></div>';
        });
    }
    
    // Render channels that are not in categories
    const orphanChannels = [
        ...(allChannels.text_channels || []).filter(ch => !ch.parent_id),
        ...(allChannels.voice_channels || []).filter(ch => !ch.parent_id),
        ...(allChannels.stage_channels || []).filter(ch => !ch.parent_id),
        ...(allChannels.forum_channels || []).filter(ch => !ch.parent_id)
    ];
    
    if (orphanChannels.length > 0) {
        orphanChannels.forEach(channel => {
            html += `
                <div class="channel-item" onclick="selectChannel(${channel.id})">
                    <span>
                        <i class="fas fa-${getChannelIcon(channel.type)} me-1"></i>
                        ${channel.name}
                    </span>
                    <span class="badge bg-secondary">${Object.keys(channel.permissions || {}).length}</span>
                </div>
            `;
        });
    }
    
    elements.channelTree.innerHTML = html || '<div class="text-center text-muted py-5">No channels available</div>';
}

// Toggle category visibility
function toggleCategory(categoryId) {
    const contentElement = document.getElementById(`category-${categoryId}-content`);
    const toggleIcon = document.querySelector(`.toggle-icon[data-id="${categoryId}"]`);
    
    if (contentElement.classList.contains('hidden')) {
        contentElement.classList.remove('hidden');
        toggleIcon.classList.remove('fa-chevron-down');
        toggleIcon.classList.add('fa-chevron-up');
    } else {
        contentElement.classList.add('hidden');
        toggleIcon.classList.remove('fa-chevron-up');
        toggleIcon.classList.add('fa-chevron-down');
    }
}

// Select a channel and show its permissions
async function selectChannel(channelId) {
    try {
        const response = await fetch(`/api/channel/${channelId}/permissions`);
        const data = await response.json();
        
        if (response.ok) {
            renderChannelPermissions(channelId, data.permissions);
        } else {
            console.error('Failed to load channel permissions:', data.error);
            elements.channelPermissionsView.innerHTML = `
                <div class="alert alert-error">
                    Failed to load channel permissions: ${data.error}
                </div>
            `;
        }
    } catch (error) {
        console.error('Error loading channel permissions:', error);
        elements.channelPermissionsView.innerHTML = `
            <div class="alert alert-error">
                Error loading channel permissions
            </div>
        `;
    }
}

// Render channel permissions view
function renderChannelPermissions(channelId, permissions) {
    // Get the channel info
    let channelInfo = null;
    
    // Search in all channel types
    for (const channelType of ['categories', 'text_channels', 'voice_channels', 'stage_channels', 'forum_channels']) {
        if (allChannels[channelType]) {
            channelInfo = allChannels[channelType].find(ch => ch.id === channelId);
            if (channelInfo) break;
        }
    }
    
    if (!channelInfo) {
        elements.channelPermissionsView.innerHTML = `
            <div class="alert alert-error">
                Channel not found
            </div>
        `;
        return;
    }
    
    // Create the permissions editor HTML
    let html = `
        <div class="d-flex justify-content-between align-items-center mb-3">
            <h5>
                <i class="fas fa-${getChannelIcon(channelInfo.type)} me-2"></i>
                ${channelInfo.name}
            </h5>
            <button class="btn btn-sm btn-outline-secondary">
                <i class="fas fa-sync-alt"></i> Refresh
            </button>
        </div>
        
        <div class="alert alert-info">
            <i class="fas fa-info-circle me-2"></i>
            Select a role or member to edit permissions
        </div>
        
        <div class="row mb-3">
            <div class="col-md-6">
                <label class="form-label">Select Target</label>
                <select class="form-select" id="target-select">
                    <option value="">Select a role or member</option>
    `;
    
    // Add roles to the select
    allRoles.forEach(role => {
        html += `<option value="role-${role.id}">${role.name}</option>`;
    });
    
    // Add members to the select
    allMembers.slice(0, 20).forEach(member => {  // Limit to first 20 members for performance
        html += `<option value="member-${member.id}">${member.display_name}</option>`;
    });
    
    html += `
                </select>
            </div>
            <div class="col-md-6">
                <label class="form-label">&nbsp;</label>
                <div>
                    <button class="btn btn-success" onclick="saveChannelPermissions(${channelId})">
                        <i class="fas fa-save me-1"></i>Save Permissions
                    </button>
                    <button class="btn btn-outline-secondary" onclick="resetChannelPermissions(${channelId})">
                        <i class="fas fa-undo me-1"></i>Reset
                    </button>
                </div>
            </div>
        </div>
        
        <div id="permissions-editor" class="hidden">
            <h6>Permissions</h6>
            <div class="table-responsive">
                <table class="table table-sm">
                    <thead>
                        <tr>
                            <th>Permission</th>
                            <th class="text-center">Allow</th>
                            <th class="text-center">Deny</th>
                            <th class="text-center">Inherit</th>
                        </tr>
                    </thead>
                    <tbody id="permissions-body">
                        <!-- Permissions will be populated here -->
                    </tbody>
                </table>
            </div>
        </div>
    `;
    
    elements.channelPermissionsView.innerHTML = html;
    
    // Add event listener for target selection
    document.getElementById('target-select').addEventListener('change', function() {
        const targetValue = this.value;
        if (targetValue) {
            const [type, id] = targetValue.split('-');
            showPermissionsEditor(channelId, type, parseInt(id));
        } else {
            document.getElementById('permissions-editor').classList.add('hidden');
        }
    });
}

// Show permissions editor for a specific target
function showPermissionsEditor(channelId, targetType, targetId) {
    // Get the target info
    let targetInfo = null;
    if (targetType === 'role') {
        targetInfo = allRoles.find(r => r.id === targetId);
    } else if (targetType === 'member') {
        targetInfo = allMembers.find(m => m.id === targetId);
    }
    
    if (!targetInfo) return;
    
    // Get current permissions for this target on this channel
    const channelInfo = getAllChannelInfo(channelId);
    const currentPerms = (channelInfo && channelInfo.permissions) ? channelInfo.permissions[targetId] : null;
    
    // Get all available permissions
    const allPerms = [
        'VIEW_CHANNEL', 'SEND_MESSAGES', 'SEND_TTS_MESSAGES', 'MANAGE_MESSAGES',
        'EMBED_LINKS', 'ATTACH_FILES', 'READ_MESSAGE_HISTORY', 'MENTION_EVERYONE',
        'USE_EXTERNAL_EMOJIS', 'ADD_REACTIONS', 'USE_EXTERNAL_STICKERS', 'USE_APPLICATION_COMMANDS',
        'MANAGE_THREADS', 'CREATE_PUBLIC_THREADS', 'CREATE_PRIVATE_THREADS', 'USE_PUBLIC_THREADS',
        'USE_PRIVATE_THREADS', 'USE_EXTERNAL_SOUNDS', 'SEND_VOICE_MESSAGES', 'CONNECT',
        'SPEAK', 'STREAM', 'USE_VAD', 'PRIORITY_SPEAKER', 'MUTE_MEMBERS',
        'DEAFEN_MEMBERS', 'MOVE_MEMBERS', 'USE_EMBEDDED_ACTIVITIES', 'MODERATE_MEMBERS',
        'VIEW_CREATOR_MONETIZATION_ANALYTICS', 'USE_SOUNDBOARD', 'BYPASS_SLOWMODE', 'PIN_MESSAGES'
    ];
    
    let permsHtml = '';
    
    allPerms.forEach(perm => {
        const allow = currentPerms && currentPerms.allow && currentPerms.allow.includes(perm);
        const deny = currentPerms && currentPerms.deny && currentPerms.deny.includes(perm);
        const inherit = !allow && !deny;
        
        permsHtml += `
            <tr>
                <td>${perm}</td>
                <td class="text-center">
                    <div class="form-check permission-toggle">
                        <input class="form-check-input" type="radio" name="perm-${perm}" value="allow" ${allow ? 'checked' : ''}>
                    </div>
                </td>
                <td class="text-center">
                    <div class="form-check permission-toggle">
                        <input class="form-check-input" type="radio" name="perm-${perm}" value="deny" ${deny ? 'checked' : ''}>
                    </div>
                </td>
                <td class="text-center">
                    <div class="form-check permission-toggle">
                        <input class="form-check-input" type="radio" name="perm-${perm}" value="inherit" ${inherit ? 'checked' : ''}>
                    </div>
                </td>
            </tr>
        `;
    });
    
    document.getElementById('permissions-body').innerHTML = permsHtml;
    document.getElementById('permissions-editor').classList.remove('hidden');
    
    // Store current state for saving
    window.currentChannelId = channelId;
    window.currentTargetType = targetType;
    window.currentTargetId = targetId;
}

// Get channel info by ID from all channel types
function getAllChannelInfo(channelId) {
    for (const channelType of ['categories', 'text_channels', 'voice_channels', 'stage_channels', 'forum_channels']) {
        if (allChannels[channelType]) {
            const channel = allChannels[channelType].find(ch => ch.id === channelId);
            if (channel) return channel;
        }
    }
    return null;
}

// Save channel permissions
async function saveChannelPermissions(channelId) {
    if (!window.currentChannelId || !window.currentTargetType || !window.currentTargetId) {
        showAlert('Please select a target first', 'error');
        return;
    }
    
    // Get all permission states
    const permissions = {};
    const permInputs = document.querySelectorAll('[name^="perm-"]');
    
    permInputs.forEach(input => {
        if (input.checked) {
            const permName = input.name.replace('perm-', '');
            if (input.value === 'allow') {
                permissions[permName] = true;
            } else if (input.value === 'deny') {
                permissions[permName] = false;
            }
        }
    });
    
    try {
        showLoading(document.querySelector('.btn-success'), 'Saving...');
        
        const response = await fetch(`/api/channel/${channelId}/permissions`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                target_type: window.currentTargetType,
                target_id: window.currentTargetId,
                permissions: permissions
            })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            showAlert('Permissions saved successfully!', 'success');
            
            // Refresh the channel permissions view
            setTimeout(() => selectChannel(channelId), 1000);
        } else {
            showAlert(data.error || 'Failed to save permissions', 'error');
        }
    } catch (error) {
        console.error('Error saving permissions:', error);
        showAlert('Network error. Please try again.', 'error');
    } finally {
        hideLoading(document.querySelector('.btn-success'), '<i class="fas fa-save me-1"></i>Save Permissions');
    }
}

// Reset channel permissions
async function resetChannelPermissions(channelId) {
    if (!window.currentChannelId || !window.currentTargetType || !window.currentTargetId) {
        showAlert('Please select a target first', 'error');
        return;
    }
    
    if (!confirm('Are you sure you want to reset permissions for this target? This cannot be undone.')) {
        return;
    }
    
    try {
        const response = await fetch(`/api/channel/${channelId}/permissions/reset`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                target_type: window.currentTargetType,
                target_id: window.currentTargetId
            })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            showAlert('Permissions reset successfully!', 'success');
            
            // Refresh the channel permissions view
            setTimeout(() => selectChannel(channelId), 1000);
        } else {
            showAlert(data.error || 'Failed to reset permissions', 'error');
        }
    } catch (error) {
        console.error('Error resetting permissions:', error);
        showAlert('Network error. Please try again.', 'error');
    }
}

// Switch between tabs
function switchTab(tabName) {
    // Update active tab
    elements.navTabs.forEach(tab => {
        if (tab.dataset.tab === tabName) {
            tab.classList.add('active');
        } else {
            tab.classList.remove('active');
        }
    });
    
    // Show active content
    elements.tabContents.forEach(content => {
        if (content.id === `${tabName}-tab`) {
            content.classList.remove('hidden');
        } else {
            content.classList.add('hidden');
        }
    });
}

// Check bot status
async function checkBotStatus() {
    try {
        const response = await fetch('/api/health');
        const data = await response.json();
        
        updateBotStatus(data.bot_ready);
    } catch (error) {
        console.error('Error checking bot status:', error);
        updateBotStatus(false);
    }
}

// Update bot status indicator
function updateBotStatus(isReady) {
    if (isReady) {
        elements.botStatus.className = 'status-indicator status-online me-2';
        elements.botStatusText.textContent = 'Online';
        elements.botStatusText.className = 'text-success';
    } else {
        elements.botStatus.className = 'status-indicator status-offline me-2';
        elements.botStatusText.textContent = 'Offline';
        elements.botStatusText.className = 'text-danger';
    }
}

// Show alert message
function showAlert(message, type) {
    elements.configAlert.textContent = message;
    elements.configAlert.className = `alert alert-${type === 'error' ? 'danger' : type} mt-3`;
    elements.configAlert.classList.remove('hidden');
    
    // Auto-hide after 5 seconds
    setTimeout(() => {
        elements.configAlert.classList.add('hidden');
    }, 5000);
}

// Show loading state on button
function showLoading(button, loadingText) {
    button.disabled = true;
    button.innerHTML = `<span class="loading me-2"></span>${loadingText}`;
}

// Hide loading state on button
function hideLoading(button, originalHTML) {
    button.disabled = false;
    button.innerHTML = originalHTML;
}

// Get appropriate icon for channel type
function getChannelIcon(channelType) {
    switch (channelType) {
        case 'text':
            return 'hashtag';
        case 'voice':
            return 'volume-up';
        case 'stage_voice':
            return 'podcast';
        case 'forum':
            return 'comments';
        case 'category':
            return 'folder';
        default:
            return 'hashtag';
    }
}

// Periodically check bot status
setInterval(checkBotStatus, 10000);