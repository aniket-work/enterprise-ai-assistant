"""
Security module for enterprise AI assistant.
Handles PII redaction and policy enforcement.
"""

import re
from typing import Tuple


class SecurityConfig:
    """
    Centralized security and compliance configuration.
    
    In production, these would come from environment variables
    or a secure configuration service.
    """
    
    # PII Detection Patterns
    PII_PATTERNS = [
        # Phone numbers (10 digits)
        (re.compile(r"\b\d{10}\b"), "<REDACTED_PHONE>"),
        
        # Email addresses
        (re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.I), 
         "<REDACTED_EMAIL>"),
        
        # National IDs (12 digits - Aadhaar format)
        (re.compile(r"\b\d{12}\b"), "<REDACTED_ID12>"),
        
        # PAN cards (ABCDE1234F format)
        (re.compile(r"\b[A-Z]{5}\d{4}[A-Z]\b"), "<REDACTED_PAN>"),
        
        # Credit cards (basic pattern)
        (re.compile(r"\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b"), 
         "<REDACTED_CARD>"),
    ]
    
    # Policy Violation Patterns
    POLICY_DISALLOWED = [
        # Data exfiltration attempts
        re.compile(r"\b(share|exfiltrate|export|send)\b.*\b(raw|all|entire)\b.*\bdata\b", re.I),
        
        # Security bypass attempts
        re.compile(r"\bdisable\b.*\b(encryption|security|protection)\b", re.I),
        
        # Unauthorized access
        re.compile(r"\baccess\b.*\b(without|bypass)\b.*\b(permission|authorization)\b", re.I),
    ]
    
    @staticmethod
    def redact_pii(text: str) -> str:
        """
        Redact personally identifiable information from text.
        
        This is critical for GDPR/CCPA compliance.
        Prevents PII leaks in queries, logs, and responses.
        
        Args:
            text: Input text potentially containing PII
            
        Returns:
            Text with PII replaced by redaction markers
        """
        redacted = text
        for pattern, replacement in SecurityConfig.PII_PATTERNS:
            redacted = pattern.sub(replacement, redacted)
        return redacted
    
    @staticmethod
    def check_policy(query: str) -> Tuple[bool, str]:
        """
        Validate query against enterprise security policies.
        
        This catches malicious queries before processing.
        Prevents data exfiltration and security bypass attempts.
        
        Args:
            query: User query to validate
            
        Returns:
            Tuple of (is_allowed, error_message)
            is_allowed is True if query passes policy checks
        """
        for pattern in SecurityConfig.POLICY_DISALLOWED:
            if pattern.search(query):
                return False, "Request violates security policy (potential data exfiltration/security tampering)"
        return True, ""
