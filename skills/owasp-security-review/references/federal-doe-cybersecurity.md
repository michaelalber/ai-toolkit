# DOE Cybersecurity Requirements

## Contents

- Applicable Directives
- DOE Order 205.1D Key Requirements
- DOE Site-Specific Requirements
- Security Assessment Requirements
- Development and Deployment Requirements
- Search Patterns for DOE Compliance
- Compliance Checklist
- References

Security requirements specific to Department of Energy environments and other DOE/NNSA facilities.

---

## Applicable Directives

| Directive | Title | Relevance |
|-----------|-------|-----------|
| DOE Order 205.1D | Department of Energy Cyber Security Program | Primary cybersecurity policy |
| DOE Order 206.1A | Department of Energy Privacy Program | PII handling |
| DOE Order 206.2 | Identity, Credential, and Access Management | ICAM requirements (confirm the current change number) |
| DOE Order 471.6 | Information Security | Classified information |
| DOE Order 471.7 | Controlled Unclassified Information | CUI (replaced OUO in 2022) |

Revisions as of 2026-12: confirm on the DOE Directives site before citing. <!-- VERIFY: whether DOE O 470.7 (2026-07-23) cancels 471.6/471.7 for some facilities -->

---

## DOE Order 205.1D Key Requirements

### System Categorization

DOE systems are categorized based on potential impact:

| Impact Level | Confidentiality | Integrity | Availability |
|--------------|-----------------|-----------|--------------|
| Low | Limited adverse effect | Limited adverse effect | Limited adverse effect |
| Moderate | Serious adverse effect | Serious adverse effect | Serious adverse effect |
| High | Severe/catastrophic effect | Severe/catastrophic effect | Severe/catastrophic effect |

**Most DOE/NNSA internal systems are Moderate or High impact.**

### Required Security Controls

DOE O 205.1D implements the NIST RMF (SP 800-37) and SP 800-53 controls. It does not set lockout counts,
idle timeouts or audit retention: those are organization-defined parameters in the site's SSP. Values marked
"site-defined" below are common examples, not DOE requirements; take the real value from the SSP.

#### Authentication Requirements

```csharp
// DOE O 205.1D: phishing-resistant MFA (PIV or equivalent at AAL3) for all network users and any cloud
// service; no SMS, voice, OTP or push. Once that MFA is mandatory, no special-character or rotation rules.
services.AddIdentity<ApplicationUser, IdentityRole>(options =>
{
    options.Password.RequiredLength = 15;  // NIST SP 800-63B-4: 15+ when the password is the only factor
    // No composition rules (800-63B-4); screen against a breached-password blocklist instead

    options.Lockout.MaxFailedAccessAttempts = 3;  // site-defined (AC-7); 800-63B-4 caps it at 100
    options.Lockout.DefaultLockoutTimeSpan = TimeSpan.FromMinutes(30);  // site-defined
});
```

#### Session Management

```csharp
// Idle timeout is site-defined (AC-11/AC-12). DOE O 205.1D: remote connections log off after 12 hours.
services.ConfigureApplicationCookie(options =>
{
    options.ExpireTimeSpan = TimeSpan.FromMinutes(15);  // site-defined example
    options.SlidingExpiration = true;

    // Concurrent session control
    options.Cookie.Name = ".DOE.Session";
    options.Cookie.HttpOnly = true;
    options.Cookie.SecurePolicy = CookieSecurePolicy.Always;
    options.Cookie.SameSite = SameSiteMode.Strict;
});
```

#### Audit Requirements

The site defines the auditable events (AU-2) in its SSP; this is a typical set:

```csharp
// Typical audit events for DOE systems
public interface IDoeAuditService
{
    // Authentication events
    void LogAuthentication(string userId, bool success, string method);
    void LogLogoff(string userId, string reason);

    // Authorization events
    void LogAuthorizationDecision(string userId, string resource, bool allowed);
    void LogPrivilegeEscalation(string userId, string newRole);

    // Data access events (required for CUI/UCNI)
    void LogDataAccess(string userId, string dataClassification, string action);
    void LogDataExport(string userId, string dataType, string destination);

    // Administrative events
    void LogConfigurationChange(string userId, string setting, string oldValue, string newValue);
    void LogUserAccountChange(string adminId, string targetUserId, string changeType);

    // Security events
    void LogSecurityIncident(string description, string severity);
    void LogMalwareDetection(string location, string signature);
}

// Audit record retention: organization-defined (NIST AU-11); DOE O 205.1D sets no period, so confirm with the site cyber office
```

---

## DOE Site-Specific Requirements

### Network Zones

DOE/NNSA sites typically operate multiple network security zones:

| Zone | Access | Systems | Additional Controls |
|------|--------|---------|---------------------|
| Yellow (Open) | Internet accessible | Public web apps | WAF, DDoS protection |
| Green (Internal) | Site network only | Business systems | Internal firewall |
| Turquoise (Restricted) | Need-to-know | CUI systems | Enhanced monitoring |
| Red (Classified) | Cleared personnel | Classified systems | Air-gapped, TEMPEST |

**Application considerations:**

```csharp
// Network zone-aware authorization
public class NetworkZoneRequirement : IAuthorizationRequirement
{
    public string RequiredZone { get; set; }
}

public class NetworkZoneHandler : AuthorizationHandler<NetworkZoneRequirement>
{
    protected override Task HandleRequirementAsync(
        AuthorizationHandlerContext context,
        NetworkZoneRequirement requirement)
    {
        var clientNetwork = GetClientNetworkZone();

        if (IsZoneAuthorized(clientNetwork, requirement.RequiredZone))
        {
            context.Succeed(requirement);
        }
        else
        {
            _logger.LogWarning(
                "ZONE_VIOLATION User={User} RequiredZone={Required} ActualZone={Actual}",
                context.User.Identity.Name, requirement.RequiredZone, clientNetwork);
        }

        return Task.CompletedTask;
    }
}
```

### CUI/UCNI Handling

DOE sites handle Controlled Unclassified Information (CUI) and Unclassified Controlled Nuclear Information (UCNI):

```csharp
// Data classification markers
public enum DataClassification
{
    Public,
    Internal,              // Official Use Only (OUO)
    CUI,                   // Controlled Unclassified Information
    UCNI,                  // Unclassified Controlled Nuclear Information
    // Classified (CNSI, RD, FRD) should NOT be in unclassified systems
}

// Enforce classification-based access
[Authorize(Policy = "CUI_Access")]
public async Task<IActionResult> GetCuiDocument(int id)
{
    // Log CUI access (required)
    _auditService.LogDataAccess(
        _currentUser.Id,
        "CUI",
        $"READ Document/{id}");

    return View(document);
}

// CUI access policy
services.AddAuthorization(options =>
{
    options.AddPolicy("CUI_Access", policy =>
        policy.RequireClaim("CUI_Authorized", "true")
              .RequireClaim("Training_CUI_Current", "true"));
});
```

### Privileged Access Management

DOE/NNSA requires strict privileged access controls:

```csharp
// Privileged operations require additional authentication
[Authorize(Policy = "PrivilegedAccess")]
public class AdminController : Controller
{
    // Re-authentication for sensitive operations
    [RequireReauthentication]
    public async Task<IActionResult> ModifySecuritySettings() { }
}

// Privileged access policy
services.AddAuthorization(options =>
{
    options.AddPolicy("PrivilegedAccess", policy =>
    {
        policy.RequireRole("Administrator", "SecurityAdmin");
        policy.RequireClaim("amr", "mfa");  // MFA required
        policy.RequireClaim("Training_Privileged_Current", "true");
        policy.AddRequirements(new NetworkZoneRequirement { RequiredZone = "Green" });
    });
});
```

### Separation of Duties

```csharp
// DOE requires separation of duties for critical functions
public class SeparationOfDutiesService
{
    public async Task<bool> CanApprove(string userId, string requestType, string requesterId)
    {
        // Users cannot approve their own requests
        if (userId == requesterId)
        {
            _logger.LogWarning("SOD_VIOLATION User {User} attempted self-approval", userId);
            return false;
        }

        // Check for conflicting roles
        var userRoles = await _userManager.GetRolesAsync(user);
        if (HasConflictingRoles(userRoles, requestType))
        {
            _logger.LogWarning("SOD_VIOLATION User {User} has conflicting roles for {RequestType}",
                userId, requestType);
            return false;
        }

        return true;
    }
}
```

---

## Security Assessment Requirements

### Continuous Monitoring

DOE requires continuous monitoring per NIST SP 800-137:

```csharp
// Security metrics collection
public class SecurityMetricsService
{
    public async Task CollectDailyMetrics()
    {
        var metrics = new SecurityMetrics
        {
            Date = DateTime.UtcNow.Date,
            FailedLoginAttempts = await CountFailedLogins(24),
            LockedAccounts = await CountLockedAccounts(),
            PrivilegedAccessEvents = await CountPrivilegedAccess(24),
            CuiAccessEvents = await CountCuiAccess(24),
            ConfigurationChanges = await CountConfigChanges(24),
            VulnerabilitiesOpen = await CountOpenVulnerabilities(),
            PatchCompliancePercent = await CalculatePatchCompliance()
        };

        await _repository.SaveMetricsAsync(metrics);

        // Alert on anomalies
        if (metrics.FailedLoginAttempts > Threshold)
        {
            await _alertService.SendSecurityAlert("High failed login attempts");
        }
    }
}
```

### Incident Response

```csharp
// DOE incident reporting requirements
public class IncidentService
{
    public async Task ReportIncident(SecurityIncident incident)
    {
        // DOE O 205.1D: report to iJC3 per iJC3 procedures and OMB/CISA federal reporting requirements.
        // Take categories and deadlines from current iJC3 guidance; do not hard-code the old CAT 1-4 table.
        incident.Category = CategorizeIncident(incident);
        var reportingDeadline = GetReportingDeadline(incident.Category);

        _logger.LogCritical(
            "SECURITY_INCIDENT Category={Category} Deadline={Deadline} Description={Desc}",
            incident.Category, reportingDeadline, incident.Description);

        // Notify SOC
        await _socNotification.NotifyAsync(incident);
    }
}
```

---

## Development and Deployment Requirements

### Secure Development

DOE requires secure SDLC practices:

| Phase | Requirement | .NET Implementation |
|-------|------------|---------------------|
| Design | Threat modeling | STRIDE analysis |
| Development | Secure coding | OWASP guidelines |
| Testing | Security testing | SAST/DAST scans |
| Deployment | Hardened configs | CIS benchmarks |
| Operations | Vulnerability management | KEV catalog deadlines (BOD 22-01, named in DOE O 205.1D); others per site policy |

### Configuration Management

```csharp
// Approved configurations only (no developer overrides in production)
public class Startup
{
    public void ConfigureServices(IServiceCollection services)
    {
        // Load from approved configuration sources only
        if (_env.IsProduction())
        {
            // No appsettings.Development.json
            // No environment variable overrides for security settings
            // Configuration from approved CM database or vault
        }
    }
}

// Security settings must be in approved configuration management
public class SecuritySettings
{
    public int SessionTimeoutMinutes { get; init; } = 15;  // site-defined; immutable in production
    public int MaxLoginAttempts { get; init; } = 3;        // site-defined
    public bool RequireMfa { get; init; } = true;
}
```

### Change Management

All changes to DOE systems require:
1. Change request documentation
2. Security impact assessment
3. Approval workflow
4. Implementation verification
5. Rollback plan

---

## Search Patterns for DOE Compliance

```bash
# Authentication strength
grep -rn "RequiredLength\|MaxFailedAccessAttempts" --include="*.cs"

# Session management
grep -rn "ExpireTimeSpan\|SessionTimeout" --include="*.cs"

# MFA requirements
grep -rn "TwoFactor\|MFA\|amr" --include="*.cs"

# CUI/UCNI handling
grep -rn "CUI\|UCNI\|OUO\|Classification" --include="*.cs"

# Audit logging
grep -rn "LogInformation\|LogWarning\|LogError\|AuditLog" --include="*.cs"

# Network zone awareness
grep -rn "NetworkZone\|RemoteIpAddress\|ClientIp" --include="*.cs"

# Privileged access
grep -rn "Admin\|Privileged\|Elevated" --include="*.cs"

# Separation of duties
grep -rn "SelfApproval\|SeparationOfDuties\|Approve.*Own" --include="*.cs"
```

---

## Compliance Checklist

### Authentication (IA)
- [ ] Phishing-resistant MFA (PIV/AAL3) for network users and cloud access; no SMS/OTP/push
- [ ] Passwords 15+ characters where a password is the only factor; no composition rules
- [ ] Lockout threshold and idle timeout match the SSP's values
- [ ] Remote connections logged off after 12 hours

### Access Control (AC)
- [ ] Role-based access control implemented
- [ ] Least privilege enforced
- [ ] Separation of duties for critical functions
- [ ] Network zone restrictions enforced

### Audit (AU)
- [ ] All authentication events logged
- [ ] All authorization decisions logged
- [ ] CUI/UCNI access logged
- [ ] Privileged operations logged
- [ ] Audit records retained for the SSP's AU-11 period

### Data Protection (SC)
- [ ] TLS 1.2+ for all transmission
- [ ] FIPS-validated cryptography
- [ ] CUI encrypted at rest
- [ ] PII encrypted at rest

### Incident Response (IR)
- [ ] Incident detection capability
- [ ] Incident categorization process
- [ ] SOC notification integration
- [ ] Incident logging

---

## References

- DOE Order 205.1D (approved 2024-04-30; cancels 205.1C Chg 1, which replaced 205.1B): https://www.energy.gov/sites/default/files/2024-05/205.1D.pdf
- DOE Order 206.1A (approved 2024-01-19): https://www.directives.doe.gov/news/new-doe-o-206.1a
- DOE Order 471.7 (CUI, 2022): https://www.directives.doe.gov/news/new-doe-o-471-7-controlled-unclassified-information
- NIST SP 800-53 Rev 5: https://csrc.nist.gov/publications/detail/sp/800-53/rev-5/final
- NIST SP 800-137: https://csrc.nist.gov/publications/detail/sp/800-137/final
- CUI Registry: https://www.archives.gov/cui
