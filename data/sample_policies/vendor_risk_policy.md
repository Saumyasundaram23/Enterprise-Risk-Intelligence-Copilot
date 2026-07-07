# Vendor Risk Management Policy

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
