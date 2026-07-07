"""Synthetic data generator for Enterprise Risk Intelligence Copilot.
Generates 9 realistic (but synthetic) risk/policy documents for testing the RAG pipeline.
"""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
POLICIES_DIR = DATA_DIR / "sample_policies"
REPORTS_DIR = DATA_DIR / "sample_risk_reports"
STRUCTURED_DIR = DATA_DIR / "sample_structured"

POLICIES = {
    "technology_risk_policy.md": """# Technology Risk Management Policy

## 1. Purpose and Scope
This policy establishes the framework for identifying, assessing, monitoring, and mitigating technology-related risks across the enterprise. It applies to all business units, subsidiaries, and third-party service providers that manage or interact with enterprise technology assets.

## 2. Risk Classification
Technology risks shall be classified into four severity levels:
- **Critical**: Risks that could result in severe operational disruption, regulatory penalties exceeding $10M, or significant reputational damage.
- **High**: Risks with potential operational impact lasting more than 24 hours, regulatory findings, or customer data exposure.
- **Medium**: Risks causing limited operational impact, resolvable within standard business processes.
- **Low**: Minor risks addressable through routine operational controls.

## 3. Risk Assessment Framework
All technology assets and processes must undergo risk assessment at least annually. Assessment criteria include:
- Inherent risk rating based on asset criticality, data sensitivity, and threat landscape
- Control effectiveness score (percentage of controls operating as designed)
- Residual risk rating after considering compensating controls
- Risk velocity — how quickly the risk could materialize

## 4. Third-Party Technology Risk
All third-party technology providers must undergo due diligence prior to onboarding, including:
- Security posture assessment (SOC 2, ISO 27001 certification verification)
- Data handling and residency compliance review
- Business continuity and disaster recovery capability evaluation
- Financial viability and service continuity assessment
- SLA review against enterprise requirements

Third-party risks must be re-assessed quarterly, with heightened scrutiny for vendors rated High or Critical. Any vendor SLA breach exceeding 30 days requires executive escalation and remediation plan within 15 business days.

## 5. Cloud Technology Controls
Cloud workloads must implement defense-in-depth controls including:
- Network segmentation with zero-trust architecture principles
- Encryption at rest (AES-256) and in transit (TLS 1.3)
- Identity and access management with MFA enforcement
- Continuous monitoring and threat detection
- Automated compliance validation against CIS benchmarks

## 6. Technology Obsolescence Management
Systems approaching end-of-life must be identified at least 12 months in advance. A migration or decommissioning plan must be documented and approved. No system shall operate beyond its vendor-supported lifecycle without a documented exception approved by the CTO and CISO.

## 7. Incident Response & Escalation
Technology-related incidents follow the enterprise Incident Management Policy. Additionally:
- P1 incidents (critical system outage, data breach) require notification to CISO within 30 minutes
- Root cause analysis must be completed within 5 business days
- Post-incident review findings must be tracked in the risk register

## 8. Policy Compliance
Non-compliance with this policy may result in disciplinary action up to and including termination. Exceptions require documented approval from the Chief Risk Officer and are valid for a maximum of 12 months.
""",
    "vendor_risk_policy.md": """# Vendor Risk Management Policy

## 1. Introduction
This policy governs the identification, assessment, and management of risks arising from third-party vendor relationships. All vendors with access to enterprise data, systems, or facilities are in scope.

## 2. Vendor Tiering
Vendors are tiered based on risk exposure:
- **Tier 1 (Critical)**: Vendors with access to sensitive data, critical systems, or those whose failure would cause significant business disruption. Quarterly assessments required.
- **Tier 2 (High)**: Vendors processing confidential data or supporting important business functions. Semi-annual assessments.
- **Tier 3 (Medium)**: Vendors with limited data access or supporting non-critical functions. Annual assessments.
- **Tier 4 (Low)**: Commodity vendors with no data access. Assessment at onboarding only.

## 3. SLA Management and Breach Protocol
Service Level Agreements must define:
- Availability targets (minimum 99.5% for Tier 1, 99.0% for Tier 2)
- Incident response time (Severity 1: 1 hour, Severity 2: 4 hours, Severity 3: 24 hours)
- Data recovery time objective (RTO) and recovery point objective (RPO)
- Penalty clauses for repeated SLA breaches

SLA breach escalation:
1. First breach: Vendor notification and remediation request (30 days)
2. Second breach in quarter: Formal performance review and remediation plan (15 days)
3. Third breach: Executive escalation, potential contract termination review

## 4. Vendor Risk Scoring
Vendor risk score = (Inherent Risk × Control Gap) / Control Effectiveness
Where:
- Inherent Risk (1-5): Based on data access level, system criticality, and interconnectedness
- Control Gap (1-3): Number of missing or ineffective controls
- Control Effectiveness (0.2-1.0): Percentage of controls operating within thresholds

## 5. Exit Strategy and Offboarding
Every Tier 1 and Tier 2 vendor must have a documented exit strategy including:
- Data retrieval and destruction procedures
- Transition timeline (maximum 90 days for Tier 1)
- Alternative vendor identification
- Regulatory notification requirements if applicable

## 6. Fourth-Party Risk
Vendors must disclose their own critical subcontractors (fourth parties). Fourth-party risk must be evaluated when the subcontractor processes enterprise data or supports a critical service. The enterprise reserves the right to audit fourth-party relationships.
""",
    "access_control_policy.md": """# Access Control Policy

## 1. Policy Statement
Access to enterprise information systems and data shall be granted based on the principle of least privilege and need-to-know. All access shall be reviewed, authorized, and audited.

## 2. User Access Lifecycle
### 2.1 Provisioning
Access requests must be approved by the resource owner and the requestor's manager. All approvals must be documented in the access management system. Privileged access (administrator, root, DBA) requires additional approval from Information Security.

### 2.2 Periodic Review
- Standard user access: Reviewed quarterly by department managers
- Privileged access: Reviewed monthly by Information Security
- Service accounts: Reviewed quarterly with attestation of continued need
- Emergency access (break-glass): Reviewed within 24 hours of use

### 2.3 Deprovisioning
Access must be revoked within 24 hours of:
- Employee termination (immediate for involuntary termination)
- Role change that no longer requires the access
- Contract end for temporary/contract workers

## 3. Access Control Models
- **Role-Based Access Control (RBAC)** for enterprise applications
- **Attribute-Based Access Control (ABAC)** for data warehouses and analytics platforms
- **Mandatory Access Control (MAC)** for systems handling classified or regulatory data

## 4. Authentication Standards
- Multi-factor authentication (MFA) required for all remote access and privileged accounts
- Password complexity: Minimum 14 characters, combination of character types
- Password rotation: 90 days for standard accounts, 60 days for privileged
- Service account passwords must be stored in an approved secrets vault

## 5. Segregation of Duties (SoD)
The following duties must be segregated:
- Requesting access vs. approving access
- Developing code vs. deploying to production
- Managing security controls vs. auditing security controls
- Initiating payments vs. approving payments

SoD conflicts must be identified during access request and periodic review processes. Identified conflicts require compensating controls or exception approval.

## 6. Audit and Monitoring
All access events (grant, modify, revoke, failed authentication) must be logged and retained for a minimum of 365 days. Anomalous access patterns (off-hours access, unusual data volume, privilege escalation attempts) must generate real-time alerts to the Security Operations Center.
""",
    "incident_management_policy.md": """# Incident Management Policy

## 1. Overview
This policy defines the framework for detecting, responding to, and recovering from information security incidents. Timely and effective incident response is critical to minimizing operational, financial, and reputational impact.

## 2. Incident Classification
| Severity | Description | Response SLA | Escalation |
|---|---|---|---|
| P1 - Critical | Active data breach, critical system outage affecting customers, ransomware deployment | 15 min acknowledge, 2 hr contain | CISO, CEO, Legal |
| P2 - High | Malware detected on critical systems, unauthorized access to sensitive data, DDoS attack | 30 min acknowledge, 4 hr contain | CISO, VP Engineering |
| P3 - Medium | Phishing campaign detected, policy violation, isolated malware | 2 hr acknowledge, 24 hr contain | Security Manager |
| P4 - Low | Security event requiring investigation, minor policy deviation | 24 hr acknowledge, 5 days resolve | Security Analyst |

## 3. Incident Response Lifecycle
### 3.1 Detection
Incidents may be detected through SIEM alerts, user reports, vendor notifications, threat intelligence feeds, or proactive threat hunting.

### 3.2 Triage & Analysis
The Security Operations Center (SOC) performs initial triage within the acknowledgment SLA. Analysis determines scope, impact, root cause, and appropriate containment strategy.

### 3.3 Containment
Short-term containment stops immediate damage. Long-term containment prepares the environment for eradication while preserving forensic evidence.

### 3.4 Eradication & Recovery
Root cause is eliminated. Systems are restored from known-good backups. Verification testing confirms remediation effectiveness.

### 3.5 Post-Incident Review
A post-incident review must be conducted within 10 business days for all P1 and P2 incidents. Findings, root cause, and preventive actions are documented and tracked to closure.

## 4. Communication Plan
- Internal notifications via established escalation paths
- Regulatory notification within mandated timeframes (GDPR: 72 hours)
- Customer notification if data breach confirmed, in coordination with Legal and Communications
- Board notification for P1 incidents within 48 hours

## 5. Disaster Recovery Integration
This policy integrates with the Business Continuity and Disaster Recovery Plan. Incident response teams coordinate with DR teams when incidents trigger failover or recovery procedures. The disaster recovery testing schedule (quarterly tabletop, annual full-scale) must include incident management scenarios.

## 6. Training and Awareness
All employees must complete annual incident reporting training. Incident response team members must complete specialized training quarterly and participate in at least two tabletop exercises per year.
""",
}

REPORTS = {
    "etra_q1_2026.md": """# Enterprise Technology Risk Assessment (ETRA) — Q1 2026

## Executive Summary
The Q1 2026 ETRA identifies 5 Critical, 8 High, 12 Medium, and 4 Low technology risks across the enterprise. Overall risk posture is Stable compared to Q4 2025. Key areas of concern are cloud misconfiguration exposure and third-party vendor SLA compliance. Two previously Critical risks (Legacy VPN deprecation, Unpatched database cluster) have been resolved during the quarter.

## Technology Risk Summary (Q1 2026)

| Risk ID | Risk Description | Category | Inherent | Residual | Status | Business Unit |
|---|---|---|---|---|---|---|
| TR-001 | Cloud workload misconfiguration in AWS production | Cloud Security | Critical | High | Open | Technology |
| TR-002 | Third-party vendor SLA non-compliance (Acme Cloud) | Third Party | High | High | Open | Third-Party Tech |
| TR-003 | Excessive privileged access accounts not reviewed | Access Mgmt | High | Medium | Open | Technology |
| TR-004 | End-of-life database server (Oracle 12c) | Obsolescence | High | High | Open | Technology |
| TR-005 | Insufficient DR testing coverage for critical apps | BCP/DR | Medium | Medium | Open | Technology |
| TR-006 | Legacy VPN deprecation risk | Infrastructure | Critical | Low | Closed | Technology |
| TR-007 | Unpatched database cluster (PostgreSQL 14.x) | Vulnerability Mgmt | Critical | Low | Closed | Technology |
| TR-008 | Vendor risk assessment backlog (12 vendors overdue) | Third Party | High | High | Open | Third-Party Tech |

## Control Effectiveness Summary
- Overall control effectiveness: 78% (Target: 85%)
- Access management controls: 82% effective
- Change management controls: 75% effective (below target — remediation in progress)
- Incident response controls: 91% effective
- Vendor management controls: 68% effective (critical gap — see TR-008)

## Business Unit Breakdown
| Business Unit | Critical Risks | High Risks | Medium Risks | Risk Trend |
|---|---|---|---|---|
| Technology | 1 | 3 | 5 | Stable |
| Third-Party Technology | 0 | 2 | 2 | Worsening |
| Finance Technology | 0 | 1 | 1 | Improving |
| HR Technology | 0 | 0 | 1 | Stable |

## Key Recommendations
1. Accelerate cloud security posture management (CSPM) deployment to address TR-001
2. Initiate vendor audit program to clear the 12-vendor assessment backlog (TR-008)
3. Schedule Oracle 12c migration project with target completion Q3 2026 (TR-004)
4. Increase privileged access review frequency from quarterly to monthly (TR-003)
5. Expand DR testing to cover all Tier-1 applications by Q2 2026 (TR-005)
""",
    "etra_q2_2026.md": """# Enterprise Technology Risk Assessment (ETRA) — Q2 2026

## Executive Summary
The Q2 2026 ETRA identifies 4 Critical, 7 High, 14 Medium, and 3 Low technology risks. Overall risk posture has slightly Worsened compared to Q1 2026, driven primarily by a new cloud misconfiguration exposure and deteriorating vendor SLA compliance. One Critical risk from Q1 (Cloud misconfiguration TR-001) has been partially mitigated, but a new Critical risk emerged (API gateway vulnerability). Two Q1 risks were fully closed.

## Technology Risk Summary (Q2 2026)

| Risk ID | Risk Description | Category | Inherent | Residual | Status | Business Unit | Change from Q1 |
|---|---|---|---|---|---|---|---|
| TR-001 | Cloud workload misconfiguration in AWS production | Cloud Security | Critical | Medium | Mitigated | Technology | Improved |
| TR-002 | Third-party vendor SLA non-compliance (Acme Cloud) | Third Party | Critical | High | Open | Third-Party Tech | Worsened |
| TR-003 | Excessive privileged access accounts not reviewed | Access Mgmt | High | Medium | Open | Technology | Stable |
| TR-004 | End-of-life database server (Oracle 12c) | Obsolescence | High | High | Open | Technology | Stable |
| TR-005 | Insufficient DR testing coverage for critical apps | BCP/DR | Medium | Low | Mitigated | Technology | Improved |
| TR-009 | API gateway authentication bypass vulnerability | Application Security | Critical | High | Open | Technology | New |
| TR-010 | Delayed incident response for multiple P2 events | Incident Mgmt | High | Medium | Open | Technology | New |
| TR-011 | Vendor SLA breach — CloudStor (overdue 157 days) | Third Party | High | High | Open | Third-Party Tech | New |

## Control Effectiveness Summary
- Overall control effectiveness: 74% (Target: 85%, Down from 78% in Q1)
- Access management controls: 80% effective (down from 82%)
- Change management controls: 72% effective (down from 75%)
- Incident response controls: 88% effective (down from 91%)
- Vendor management controls: 62% effective (down from 68% — critical gap worsening)

## Business Unit Breakdown
| Business Unit | Critical Risks | High Risks | Medium Risks | Risk Trend |
|---|---|---|---|---|
| Technology | 2 | 3 | 6 | Worsening |
| Third-Party Technology | 1 | 2 | 3 | Worsening |
| Finance Technology | 0 | 1 | 1 | Stable |
| HR Technology | 0 | 0 | 1 | Stable |

## Comparison with Q1 2026
- TR-001: Reduced from Critical/High to Critical/Medium due to CSPM deployment
- TR-002: Escalated to Critical due to repeated SLA breaches (third breach in Q2)
- TR-005: Mitigated — DR testing expanded to 90% of Tier-1 apps
- TR-009 (New): Critical API gateway vulnerability discovered during penetration test
- TR-010 (New): Incident response degraded; average containment time increased 40%

## Key Recommendations
1. Immediately patch API gateway vulnerability (TR-009) — target: within 72 hours
2. Initiate vendor SLA enforcement for Acme Cloud and CloudStor (TR-002, TR-011)
3. Investigate root cause of incident response degradation (TR-010)
4. Continue Oracle 12c migration with Q3 target (TR-004)
5. Strengthen change management controls to reverse declining trend
""",
}

STRUCTURED_DATA = {
    "risk_register.csv": """risk_id,risk_description,risk_category,risk_rating,business_unit,status,identified_date,mitigation_due_date,residual_risk
TR-001,Cloud workload misconfiguration in AWS production,Cloud Security,Medium,Technology,Mitigated,2026-01-15,2026-06-30,Low
TR-002,Third-party vendor SLA non-compliance (Acme Cloud),Third Party,High,Third-Party Tech,Open,2026-01-20,2026-08-15,High
TR-003,Excessive privileged access accounts not reviewed,Access Management,Medium,Technology,Open,2026-02-01,2026-07-31,Low
TR-004,End-of-life database server (Oracle 12c),Obsolescence,High,Technology,Open,2026-02-10,2026-09-30,High
TR-005,Insufficient DR testing coverage for critical apps,BCP/DR,Low,Technology,Mitigated,2026-02-15,2026-05-30,Low
TR-006,Legacy VPN deprecation risk,Infrastructure,Low,Technology,Closed,2025-11-01,2026-03-15,Low
TR-007,Unpatched database cluster (PostgreSQL 14.x),Vulnerability Mgmt,Low,Technology,Closed,2025-12-01,2026-02-28,Low
TR-008,Vendor risk assessment backlog (12 vendors overdue),Third Party,High,Third-Party Tech,Open,2026-01-05,2026-06-15,High
TR-009,API gateway authentication bypass vulnerability,Application Security,High,Technology,Open,2026-04-10,2026-07-10,High
TR-010,Delayed incident response for multiple P2 events,Incident Management,Medium,Technology,Open,2026-04-15,2026-07-15,Medium
TR-011,Vendor SLA breach — CloudStor (overdue 157 days),Third Party,High,Third-Party Tech,Open,2026-03-01,2026-07-01,High
TR-012,Incomplete SoD controls in financial systems,Segregation of Duties,Medium,Finance Tech,Open,2026-05-01,2026-08-01,Medium
TR-013,Cloud data residency compliance gap (EU region),Compliance,Medium,Technology,Open,2026-05-15,2026-08-15,Medium
""",
    "control_testing_results.csv": """control_id,control_name,business_unit,test_date,result,finding,severity,remediation_status
CTL-001,Quarterly Access Review,Technology,2026-03-15,Pass,All accounts reviewed within SLA,None,Complete
CTL-002,Quarterly Access Review,Finance Tech,2026-03-20,Fail,8 privileged accounts not reviewed,High,In Progress
CTL-003,Change Management Approval,Technology,2026-04-01,Fail,15% of changes lacked CAB approval,Medium,Open
CTL-004,Vendor Risk Assessment,Third-Party Tech,2026-04-05,Fail,12 vendors past due assessment date,High,Open
CTL-005,DR Test Execution,Technology,2026-04-10,Pass,Quarterly tabletop completed successfully,None,Complete
CTL-006,Patch Management Compliance,Technology,2026-04-12,Pass,98% of systems within patch SLA,None,Complete
CTL-007,Incident Response Drill,Technology,2026-04-20,Fail,Containment SLA missed for simulated P2,Medium,Open
CTL-008,Encryption at Rest Verification,Technology,2026-04-25,Pass,All production data stores encrypted,None,Complete
CTL-009,Firewall Rule Review,Technology,2026-05-01,Pass,All rules reviewed and justified,None,Complete
CTL-010,SoD Conflict Analysis,Finance Tech,2026-05-05,Fail,3 unresolved SoD conflicts,High,Open
CTL-011,Secrets Rotation Audit,Technology,2026-05-10,Pass,Service account secrets rotated on schedule,None,Complete
CTL-012,MFA Compliance Check,Technology,2026-05-15,Pass,99.2% of accounts MFA-enabled,None,Complete
""",
    "vendor_sla_exceptions.csv": """vendor_name,sla_metric,threshold,actual,overdue_days,risk_rating,business_unit,remediation_status
Acme Cloud,Availability,99.50%,98.90%,45,High,Third-Party Tech,In Progress
CloudStor Inc,Data Recovery RTO,4 hours,8 hours,157,High,Third-Party Tech,Not Started
DataStream Corp,Incident Response P1,1 hour,2.5 hours,30,Medium,Third-Party Tech,In Progress
SecureNet Ltd,Availability,99.00%,98.50%,22,Medium,Technology,In Progress
InfoVault,Security Patch SLA,30 days,60 days,15,Low,Technology,In Progress
NetGuard,Incident Notification,4 hours,6 hours,12,Low,Finance Tech,Resolved
Acme Cloud,Incident Response P2,4 hours,24 hours,90,High,Third-Party Tech,In Progress
CloudStor Inc,Availability,99.50%,97.20%,200,High,Third-Party Tech,Not Started
DataStream Corp,Data Recovery RPO,1 hour,4 hours,60,Medium,Third-Party Tech,In Progress
GlobalHost,Security Audit Compliance,Quarterly,6 months overdue,180,High,Technology,Not Started
""",
}


def generate_all():
    for dir_path in [POLICIES_DIR, REPORTS_DIR, STRUCTURED_DIR]:
        dir_path.mkdir(parents=True, exist_ok=True)

    for filename, content in POLICIES.items():
        path = POLICIES_DIR / filename
        path.write_text(content, encoding="utf-8")
        print(f"  + {path.relative_to(ROOT)}")

    for filename, content in REPORTS.items():
        path = REPORTS_DIR / filename
        path.write_text(content, encoding="utf-8")
        print(f"  + {path.relative_to(ROOT)}")

    for filename, content in STRUCTURED_DATA.items():
        path = STRUCTURED_DIR / filename
        path.write_text(content.strip(), encoding="utf-8")
        print(f"  + {path.relative_to(ROOT)}")

    manifest = {
        "generated_at": "2026-07-07T00:00:00Z",
        "documents": [
            {"file": str(POLICIES_DIR / f), "type": "policy"} for f in POLICIES
        ] + [
            {"file": str(REPORTS_DIR / f), "type": "risk_report"} for f in REPORTS
        ] + [
            {"file": str(STRUCTURED_DIR / f), "type": "structured_data"} for f in STRUCTURED_DATA
        ],
    }
    manifest_path = DATA_DIR / "synthetic_data_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2))
    print(f"  + {manifest_path.relative_to(ROOT)}")

    return {
        "policies": len(POLICIES),
        "reports": len(REPORTS),
        "structured": len(STRUCTURED_DATA),
    }


if __name__ == "__main__":
    print("Generating synthetic data documents...")
    result = generate_all()
    print(f"\nDone: {result['policies']} policies, {result['reports']} reports, {result['structured']} structured data files.")
