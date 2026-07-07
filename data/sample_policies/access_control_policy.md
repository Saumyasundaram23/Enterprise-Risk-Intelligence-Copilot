# Access Control Policy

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
