"""
Advanced Name Matching Algorithms for Discord Channel Permission Manager
Provides fuzzy matching, regex support, and pattern-based channel matching
"""
import re
from difflib import SequenceMatcher
from typing import List, Dict, Callable, Any
import fnmatch


class NameMatcher:
    """
    Advanced name matching utility for finding channels/roles that match patterns
    """
    
    def __init__(self):
        pass
    
    def exact_match(self, target_name: str, pattern: str) -> bool:
        """
        Check for exact name match (case-insensitive)
        """
        return target_name.lower() == pattern.lower()
    
    def fuzzy_match(self, target_name: str, pattern: str, threshold: float = 0.7) -> bool:
        """
        Check for fuzzy match using sequence similarity
        
        Args:
            target_name: The name to match against
            pattern: The pattern to match
            threshold: Minimum similarity ratio (0.0 to 1.0)
        
        Returns:
            True if similarity is above threshold
        """
        similarity = SequenceMatcher(None, target_name.lower(), pattern.lower()).ratio()
        return similarity >= threshold
    
    def regex_match(self, target_name: str, pattern: str) -> bool:
        """
        Check for regex pattern match
        """
        try:
            return bool(re.search(pattern, target_name, re.IGNORECASE))
        except re.error:
            return False  # Invalid regex
    
    def wildcard_match(self, target_name: str, pattern: str) -> bool:
        """
        Check for wildcard pattern match (* and ?)
        """
        return fnmatch.fnmatch(target_name.lower(), pattern.lower())
    
    def number_aware_match(self, target_name: str, pattern: str) -> bool:
        """
        Match considering numbers in names (e.g., "Channel 2" comes before "Channel 10")
        """
        # Extract number parts from both strings
        target_nums = [int(s) for s in re.findall(r'\d+', target_name)]
        pattern_nums = [int(s) for s in re.findall(r'\d+', pattern)]
        
        # If pattern has numbers, check if target contains similar number patterns
        if pattern_nums:
            return any(num in target_nums for num in pattern_nums)
        else:
            # If no numbers in pattern, fall back to simple substring match
            return pattern.lower() in target_name.lower()
    
    def smart_match(self, target_name: str, pattern: str) -> Dict[str, Any]:
        """
        Perform multiple types of matching and return detailed results
        
        Returns:
            Dictionary with match type and confidence score
        """
        results = {
            'exact': self.exact_match(target_name, pattern),
            'fuzzy': self.fuzzy_match(target_name, pattern),
            'regex': self.regex_match(target_name, pattern),
            'wildcard': self.wildcard_match(target_name, pattern),
            'number_aware': self.number_aware_match(target_name, pattern)
        }
        
        # Calculate overall confidence based on match types
        confidence = 0
        match_type = "none"
        
        if results['exact']:
            confidence = 1.0
            match_type = "exact"
        elif results['fuzzy']:
            confidence = SequenceMatcher(None, target_name.lower(), pattern.lower()).ratio()
            match_type = "fuzzy"
        elif results['regex']:
            confidence = 0.9  # High confidence for regex match
            match_type = "regex"
        elif results['wildcard']:
            confidence = 0.8  # High confidence for wildcard match
            match_type = "wildcard"
        elif results['number_aware']:
            confidence = 0.7  # Medium-high confidence
            match_type = "number_aware"
        
        return {
            'matches': any(results.values()),
            'confidence': confidence,
            'match_type': match_type,
            'details': results
        }
    
    def find_matching_channels(self, channels: List[Dict], pattern: str, exclude_ids: List[int] = None) -> List[Dict]:
        """
        Find channels that match the given pattern
        
        Args:
            channels: List of channel dictionaries with 'id', 'name', 'type' keys
            pattern: Pattern to match against channel names
            exclude_ids: List of channel IDs to exclude from results
        
        Returns:
            List of matching channel dictionaries
        """
        if exclude_ids is None:
            exclude_ids = []
        
        matches = []
        
        for channel in channels:
            if channel['id'] in exclude_ids:
                continue
                
            match_result = self.smart_match(channel['name'], pattern)
            
            if match_result['matches']:
                channel_copy = channel.copy()
                channel_copy['match_confidence'] = match_result['confidence']
                channel_copy['match_type'] = match_result['match_type']
                matches.append(channel_copy)
        
        # Sort by confidence (descending) then by name
        matches.sort(key=lambda x: (-x['match_confidence'], x['name']))
        
        return matches
    
    def find_matching_roles(self, roles: List[Dict], pattern: str, exclude_ids: List[int] = None) -> List[Dict]:
        """
        Find roles that match the given pattern
        
        Args:
            roles: List of role dictionaries with 'id', 'name' keys
            pattern: Pattern to match against role names
            exclude_ids: List of role IDs to exclude from results
        
        Returns:
            List of matching role dictionaries
        """
        if exclude_ids is None:
            exclude_ids = []
        
        matches = []
        
        for role in roles:
            if role['id'] in exclude_ids:
                continue
                
            match_result = self.smart_match(role['name'], pattern)
            
            if match_result['matches']:
                role_copy = role.copy()
                role_copy['match_confidence'] = match_result['confidence']
                role_copy['match_type'] = match_result['match_type']
                matches.append(role_copy)
        
        # Sort by confidence (descending) then by name
        matches.sort(key=lambda x: (-x['match_confidence'], x['name']))
        
        return matches
    
    def batch_match(self, items: List[Dict], patterns: List[str], exclude_ids: List[int] = None) -> List[Dict]:
        """
        Match items against multiple patterns
        
        Args:
            items: List of items with 'id', 'name' keys
            patterns: List of patterns to match against
            exclude_ids: List of IDs to exclude from results
        
        Returns:
            List of matching items with all matching patterns
        """
        if exclude_ids is None:
            exclude_ids = []
        
        matches = []
        
        for item in items:
            if item['id'] in exclude_ids:
                continue
            
            matching_patterns = []
            
            for pattern in patterns:
                match_result = self.smart_match(item['name'], pattern)
                
                if match_result['matches']:
                    matching_patterns.append({
                        'pattern': pattern,
                        'confidence': match_result['confidence'],
                        'match_type': match_result['match_type']
                    })
            
            if matching_patterns:
                item_copy = item.copy()
                item_copy['matching_patterns'] = matching_patterns
                # Use the highest confidence among all matching patterns
                item_copy['match_confidence'] = max(p['confidence'] for p in matching_patterns)
                matches.append(item_copy)
        
        # Sort by highest confidence (descending) then by name
        matches.sort(key=lambda x: (-x['match_confidence'], x['name']))
        
        return matches


# Singleton instance for convenience
name_matcher = NameMatcher()


def get_matching_channels(channels: List[Dict], pattern: str, exclude_ids: List[int] = None) -> List[Dict]:
    """
    Convenience function to find matching channels
    """
    return name_matcher.find_matching_channels(channels, pattern, exclude_ids)


def get_matching_roles(roles: List[Dict], pattern: str, exclude_ids: List[int] = None) -> List[Dict]:
    """
    Convenience function to find matching roles
    """
    return name_matcher.find_matching_roles(roles, pattern, exclude_ids)


def batch_match_items(items: List[Dict], patterns: List[str], exclude_ids: List[int] = None) -> List[Dict]:
    """
    Convenience function to batch match items
    """
    return name_matcher.batch_match(items, patterns, exclude_ids)