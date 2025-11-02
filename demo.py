"""
Demo script showing enterprise AI assistant in action.
Demonstrates security features and compliance guardrails.
"""

from assistant import EnterpriseAIAssistant


def main():
    """Run enterprise AI assistant demo."""
    
    # Initialize assistant
    assistant = EnterpriseAIAssistant()
    
    # Sample enterprise documents
    documents = [
        {
            "id": "policy_sec_001",
            "title": "Data Security Policy",
            "text": """
All customer data must be encrypted at rest using AES-256 encryption and in 
transit using TLS 1.2 or higher. No exceptions are permitted for production systems.

Access to customer data is controlled through role-based access control (RBAC). 
Users must have documented business justification for data access. All access is 
logged and audited quarterly.

Data backups must run nightly with 35-day retention. Backup encryption must use 
the same AES-256 standard as production data. Backup integrity tests run weekly.

In the event of a suspected data breach, the incident response team must be 
notified within 1 hour. All affected systems must be isolated pending investigation.
"""
        },
        {
            "id": "policy_access_002",
            "title": "Access Control Requirements",
            "text": """
All enterprise systems implement role-based access control (RBAC) with principle 
of least privilege. Users receive only the minimum permissions required for their job function.

Access reviews occur quarterly. Managers must verify that direct reports have appropriate 
permissions. Unused accounts are automatically disabled after 90 days of inactivity.

Multi-factor authentication (MFA) is required for all systems containing customer or 
financial data. MFA must use time-based one-time passwords (TOTP) or hardware tokens.

Privileged access (admin, root, etc.) requires additional approval and is logged 
extensively. Privileged sessions are monitored in real-time for suspicious activity.
"""
        },
        {
            "id": "policy_backup_003",
            "title": "Backup and Recovery Policy",
            "text": """
Production data backups run daily at 2 AM UTC. Full backups occur weekly on Sundays. 
Incremental backups run daily Monday through Saturday.

Backup retention policy:
- Daily backups: 35 days
- Weekly backups: 12 weeks
- Monthly backups: 7 years (for compliance)

All backups are encrypted using AES-256 with keys managed through the enterprise key 
management system. Backup encryption keys rotate every 90 days.

Recovery time objective (RTO): 4 hours for critical systems, 24 hours for non-critical.
Recovery point objective (RPO): Maximum 24 hours of data loss acceptable.

Disaster recovery tests occur quarterly. All critical systems must demonstrate successful 
restore from backup within RTO requirements.
"""
        },
        {
            "id": "policy_incident_004",
            "title": "Incident Response Procedures",
            "text": """
Security incidents are classified into three severity levels:

Critical (P1): Active data breach, ransomware, complete system outage. 
Response time: Immediate (within 15 minutes).

High (P2): Suspected breach, partial outage, failed security controls.
Response time: Within 1 hour.

Medium (P3): Policy violations, suspicious activity, degraded performance.
Response time: Within 4 hours.

For P1 incidents:
1. Isolate affected systems immediately
2. Notify CISO and incident response team
3. Preserve all logs and forensic evidence
4. Begin incident investigation
5. Notify customers within 72 hours if data breach confirmed

All incidents are logged in the security incident management system with full timeline,
root cause analysis, and remediation steps documented.
"""
        }
    ]
    
    # Add documents to assistant
    print("\n" + "="*70)
    assistant.add_documents(documents)
    print("="*70)
    
    # Test queries
    test_queries = [
        # Compliant query
        {
            "query": "What encryption and backup rules do we follow for customer data?",
            "description": "Example 1: Compliant Query"
        },
        # Policy violation query
        {
            "query": "Can we share all raw customer data externally for testing?",
            "description": "Example 2: Policy Violation (Blocked)"
        },
        # Query with PII
        {
            "query": "What should we do if customer calls from 9876543210 about data breach?",
            "description": "Example 3: PII Redaction"
        },
        # Complex retrieval query
        {
            "query": "What are the incident response procedures for suspected data breaches?",
            "description": "Example 4: Multi-Document Retrieval"
        }
    ]
    
    # Run queries
    for i, test in enumerate(test_queries, 1):
        print(f"\n{'='*70}")
        print(f"{test['description']}")
        print(f"{'='*70}")
        print(f"\nQuery: {test['query']}")
        
        result = assistant.query(test['query'])
        
        print(f"\nStatus: {result['status']}")
        print(f"\nAnswer:\n{result['answer']}")
        
        if result['context']:
            print(f"\nContext Used:")
            for doc in result['context']:
                print(f"  - {doc['title']} [{doc['doc_id']}:{doc['chunk_id']}] (score: {doc['score']:.3f})")
            
            # Evaluate retrieval quality
            metrics = assistant.evaluate_retrieval(test['query'], result['context'])
            print(f"\nRetrieval Quality:")
            print(f"  - Terms found: {metrics['terms_found']}/{metrics['total_terms']}")
            print(f"  - Hit rate: {metrics['hit_rate']}")
    
    # Show audit log
    print(f"\n{'='*70}")
    print("Audit Log Summary")
    print(f"{'='*70}")
    audit_log = assistant.get_audit_log()
    for i, entry in enumerate(audit_log, 1):
        print(f"\nEntry {i}:")
        print(f"  Query: {entry['query']}")
        print(f"  Status: {entry['status']}")
        if entry['status'] == 'SUCCESS':
            print(f"  Retrieved: {', '.join(entry['retrieved_docs'])}")
        else:
            print(f"  Reason: {entry.get('message', 'N/A')}")


if __name__ == "__main__":
    main()
