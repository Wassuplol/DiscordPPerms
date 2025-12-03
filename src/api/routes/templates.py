"""
Flask API Routes for Template Management
Handles saving and loading permission templates
"""
from flask import Blueprint, request, jsonify
from typing import Dict, Any, List
import json
import os
import logging
from datetime import datetime

from ...utils.permission_bits import validate_permission_combination

# Create blueprint for template routes
templates_bp = Blueprint('templates', __name__)

logger = logging.getLogger(__name__)
TEMPLATES_DIR = 'templates_storage'

# Create templates directory if it doesn't exist
os.makedirs(TEMPLATES_DIR, exist_ok=True)


@templates_bp.route('/api/templates', methods=['GET'])
def get_all_templates():
    """
    Get all saved permission templates
    """
    try:
        templates = []
        for filename in os.listdir(TEMPLATES_DIR):
            if filename.endswith('.json'):
                filepath = os.path.join(TEMPLATES_DIR, filename)
                with open(filepath, 'r') as f:
                    template_data = json.load(f)
                    template_data['id'] = filename.replace('.json', '')
                    templates.append(template_data)
        
        return jsonify({"templates": templates})
    except Exception as e:
        logger.error(f"Error getting templates: {e}")
        return jsonify({"error": "Failed to get templates"}), 500


@templates_bp.route('/api/template/<template_id>', methods=['GET'])
def get_template(template_id: str):
    """
    Get a specific permission template
    """
    try:
        filepath = os.path.join(TEMPLATES_DIR, f"{template_id}.json")
        if not os.path.exists(filepath):
            return jsonify({"error": "Template not found"}), 404
        
        with open(filepath, 'r') as f:
            template_data = json.load(f)
            template_data['id'] = template_id
        
        return jsonify(template_data)
    except Exception as e:
        logger.error(f"Error getting template {template_id}: {e}")
        return jsonify({"error": "Failed to get template"}), 500


@templates_bp.route('/api/template', methods=['POST'])
def save_template():
    """
    Save a new permission template
    Expected JSON format:
    {
        "name": "Template Name",
        "description": "Template Description",
        "permissions": {
            "PERMISSION_NAME": true/false for each permission
        }
    }
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        name = data.get("name")
        description = data.get("description", "")
        permissions = data.get("permissions", {})
        
        if not name or not permissions:
            return jsonify({"error": "Missing required fields"}), 400
        
        # Validate permission combinations
        perm_names = [perm for perm, value in permissions.items() if value]
        warnings = validate_permission_combination(perm_names)
        if warnings:
            logger.warning(f"Permission warnings for template {name}: {warnings}")
        
        # Create template ID from name (replace spaces and special chars)
        template_id = name.lower().replace(" ", "_").replace("-", "_")
        
        # Add metadata
        template_data = {
            "name": name,
            "description": description,
            "permissions": permissions,
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat()
        }
        
        # Save to file
        filepath = os.path.join(TEMPLATES_DIR, f"{template_id}.json")
        with open(filepath, 'w') as f:
            json.dump(template_data, f, indent=2)
        
        template_data['id'] = template_id
        return jsonify(template_data)
    except Exception as e:
        logger.error(f"Error saving template: {e}")
        return jsonify({"error": "Failed to save template"}), 500


@templates_bp.route('/api/template/<template_id>', methods=['PUT'])
def update_template(template_id: str):
    """
    Update an existing permission template
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        name = data.get("name")
        description = data.get("description", "")
        permissions = data.get("permissions", {})
        
        if not name or not permissions:
            return jsonify({"error": "Missing required fields"}), 400
        
        # Validate permission combinations
        perm_names = [perm for perm, value in permissions.items() if value]
        warnings = validate_permission_combination(perm_names)
        if warnings:
            logger.warning(f"Permission warnings for template {name}: {warnings}")
        
        # Check if template exists
        filepath = os.path.join(TEMPLATES_DIR, f"{template_id}.json")
        if not os.path.exists(filepath):
            return jsonify({"error": "Template not found"}), 404
        
        # Update template
        template_data = {
            "name": name,
            "description": description,
            "permissions": permissions,
            "created_at": datetime.now().isoformat(),  # This will be overwritten with original time in file
            "updated_at": datetime.now().isoformat()
        }
        
        # Read existing template to preserve creation date
        with open(filepath, 'r') as f:
            existing_template = json.load(f)
        
        template_data['created_at'] = existing_template.get('created_at', template_data['created_at'])
        
        # Save updated template
        with open(filepath, 'w') as f:
            json.dump(template_data, f, indent=2)
        
        template_data['id'] = template_id
        return jsonify(template_data)
    except Exception as e:
        logger.error(f"Error updating template {template_id}: {e}")
        return jsonify({"error": "Failed to update template"}), 500


@templates_bp.route('/api/template/<template_id>', methods=['DELETE'])
def delete_template(template_id: str):
    """
    Delete a permission template
    """
    try:
        filepath = os.path.join(TEMPLATES_DIR, f"{template_id}.json")
        if not os.path.exists(filepath):
            return jsonify({"error": "Template not found"}), 404
        
        os.remove(filepath)
        return jsonify({"message": "Template deleted successfully"})
    except Exception as e:
        logger.error(f"Error deleting template {template_id}: {e}")
        return jsonify({"error": "Failed to delete template"}), 500


@templates_bp.route('/api/template/<template_id>/apply', methods=['POST'])
def apply_template_to_channels(template_id: str):
    """
    Apply a template to one or more channels
    Expected JSON format:
    {
        "channel_ids": [list of channel IDs to apply to],
        "target_type": "role" or "member",
        "target_id": ID of role or member
    }
    """
    try:
        # This would need to integrate with the channels API to actually apply permissions
        # For now, we'll return a message indicating this endpoint would apply the template
        data = request.get_json()
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        channel_ids = data.get("channel_ids", [])
        target_type = data.get("target_type")
        target_id = data.get("target_id")
        
        if not channel_ids or not target_type or not target_id:
            return jsonify({"error": "Missing required fields"}), 400
        
        # Get the template
        template_data = get_template(template_id)
        if "error" in template_data.get_json():
            return template_data
        
        # In a real implementation, this would call the channels API to update permissions
        # For now, we'll just return a success message
        return jsonify({
            "message": f"Template {template_id} would be applied to {len(channel_ids)} channels",
            "applied_to": channel_ids
        })
    except Exception as e:
        logger.error(f"Error applying template {template_id}: {e}")
        return jsonify({"error": "Failed to apply template"}), 500