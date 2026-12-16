# Security Policy

**[Report a vulnerability privately](#2-how-to-report)** in the affected repository. If its reporting option is unavailable, use the [private fallback form](https://github.com/baranakgull/.github/security/advisories/new).

This policy applies to every public repository owned by [@baranakgull](https://github.com/baranakgull), unless a repository ships its own `SECURITY.md`. In that case the repository's file takes precedence.

Most of my projects are AI-powered applications: voice assistants, RAG pipelines, LLM agents and automation tools. Besides classic web and infrastructure flaws, this policy covers the issues that are specific to those systems.

---

## 1. Supported versions

| Version | Supported |
| --- | --- |
| Default branch (`main` / `master`) | ✅ |
| Latest tagged release | ✅ |
| Older releases and tags | ❌ (please upgrade first and check whether the issue still reproduces) |
| Archived repositories | ❌ |
| Forks owned by other people | ❌ (report to the fork's owner) |

---

## 2. How to report

**Do not report vulnerabilities in public issues, discussions, pull requests, commit comments or social media.**

Report privately through GitHub's private vulnerability reporting:

1. Open the affected repository.
2. Go to the **Security** tab.
3. Click **Report a vulnerability** and fill in the advisory form.

GitHub restricts access to the reporter and people authorized to handle the advisory, including invited collaborators. Keep follow-up messages in the private advisory.

If the button is missing, use the [private reporting form for this account](https://github.com/baranakgull/.github/security/advisories/new). Name the affected public repository in the title. If you are unsure what you can share, ask for guidance in the private form first.

### Exposed credentials or personal data

Stop testing immediately. For an exposed credential, report the file path and commit or the location where you saw it. Do not try the credential or paste its value. If you control it, revoke it and replace it promptly.

Use synthetic examples. Remove tokens, cookies, identifying details and private content from screenshots, logs, prompts, recordings and attachments. If you suspect active exploitation or exposure of real data, flag it in the first line and report what you already observed. You can submit the report without a reproduction.

### What to include

The more of this you provide, the faster I can fix it:

- **Where:** repository, file or component, branch and commit hash or release version.
- **What:** vulnerability type, ideally with a CWE identifier (for example CWE-79 XSS, CWE-89 SQL injection, CWE-611 XXE, CWE-1427 prompt injection).
- **Evidence:** the smallest safe example from your own local copy, if available. Include the expected and observed behavior.
- **Environment:** OS, runtime version (Python, Node, .NET), container image, model and provider if relevant.
- **Impact:** what an attacker gains (code execution, data access, privilege escalation, cost abuse) and under which preconditions.
- **Severity estimate:** a CVSS v3.1 or v4.0 vector if you have one.
- **Fix idea:** optional, but welcome.
- **Credit:** tell me if you prefer to stay anonymous in the published advisory. GitHub may add a pending credit automatically.

Please send one report per issue. If several issues chain together, describe the chain in one report and link the parts.

---

## 3. What happens next

| Stage | Target time |
| --- | --- |
| Acknowledgement of your report | 3 business days |
| Triage: confirmed / not reproducible / out of scope, with severity | 7 business days |
| Status updates while the fix is in progress | at least every 14 days |
| Fix released — **Critical** | 7 days after triage |
| Fix released — **High** | 30 days after triage |
| Fix released — **Medium** | 60 days after triage |
| Fix released — **Low** | 90 days or next planned release |

These are targets for a project maintained by one person, not contractual guarantees. If a target will be missed, I will tell you why and give a new date.

### Severity

I use CVSS as a starting point and consider the affected data, permissions, deployment and evidence of active exploitation. These examples illustrate typical ratings. Actual severity depends on impact.

- **Critical:** unauthenticated remote code execution; leakage of secrets (API keys, tokens, credentials); full read or write access to user data.
- **High:** authentication or authorization bypass; injection (SQL, command, template); prompt injection that makes an agent run tools, exfiltrate data or act on behalf of the user; stored XSS.
- **Medium:** reflected XSS; CSRF on state-changing actions; SSRF with limited reach; sensitive data in logs; denial of service that a single request can trigger.
- **Low:** missing security headers; verbose error messages; issues that need unlikely preconditions.

### After the fix

1. A fix is merged to the default branch, and a release is tagged if the project uses releases.
2. A GitHub Security Advisory is published, with a CVE requested through GitHub when the issue warrants one.
3. You are credited in the advisory, unless you asked to stay anonymous.
4. For code changes, I add a regression test using synthetic data. For configuration changes, I verify the relevant setting and document the result.

---

## 4. Coordinated disclosure

- Please keep details private until the advisory is published, or until 90 days after your report, whichever comes first.
- If the issue is being actively exploited, I may publish sooner, and I will tell you before I do.
- If you need an earlier date (a conference talk, for example), tell me and we will agree on one.
- If I stop responding for 30 days despite reminders, you may disclose responsibly.

---

## 5. Scope

### In scope

**Application and web**
- Injection: SQL, NoSQL, OS command, template, LDAP.
- XSS, CSRF, open redirects, clickjacking on sensitive actions.
- Authentication, session and cookie flaws; broken access control and IDOR.
- SSRF, path traversal, unsafe file upload, XXE, insecure deserialization.
- API endpoints that expose protected operations or data through missing authorization or ineffective usage limits.
- Cross-tenant access through exports, caches, search results, background jobs or shared files.
- Access that persists after a role change or session revocation, and gaps in approval checks for sensitive actions.

**AI, LLM and RAG specific**
- **Direct and indirect prompt injection:** malicious text in a user message, a retrieved document, a web page, an email or a file that makes the model ignore its instructions, call tools, or leak data.
- **Tool and agent abuse:** an agent executing commands, writing files, sending messages or calling APIs beyond its intended permissions.
- **System prompt or secret disclosure:** the system prompt, hidden instructions or credentials leaking through model output.
- **RAG data leakage:** retrieval returning documents that the requesting user is not allowed to see; cross-tenant leakage in vector stores.
- **Data and memory poisoning:** inputs that persistently corrupt embeddings, memory stores, few-shot examples or fine-tuning data.
- **Unsafe output handling:** model output rendered as HTML, executed as code or used in queries without validation.
- **Cost and resource abuse:** inputs that force unbounded token use, recursion or model calls.
- **Voice and audio paths:** spoofed wake words, audio-borne injection, or unauthorized device control in voice assistants.
- **MCP and connected tools:** a tool acting outside the approved account, project or data scope, or performing a sensitive action without the required approval.

**Infrastructure and supply chain**
- Secrets committed to a repository or baked into a container image.
- Insecure defaults in `Dockerfile`, `docker-compose.yml`, CI workflows or deployment config.
- Vulnerable dependencies **when they are actually exploitable** in my code.
- GitHub Actions workflow flaws: script injection, overly broad `GITHUB_TOKEN` permissions, `pull_request_target` misuse.

**Privacy**
- Personal data processed or stored in ways that conflict with **KVKK** (Turkish Personal Data Protection Law) or **GDPR**: missing minimization, logging of personal data, retention without purpose.

### Out of scope

- Known vulnerabilities in third-party dependencies that are not reachable from my code (please report them upstream).
- Reports generated by automated scanners without a demonstrated, reproducible impact.
- Model "jailbreaks" that only produce offensive or off-topic text **without** a security impact such as data access, tool execution or bypassing an authorization check. Report harmful model behavior to the model provider instead.
- Hallucinations or factually wrong answers, unless they cause a security impact.
- Missing best practices with no exploitable consequence (for example a missing `X-Powered-By` removal).
- Social engineering, phishing or physical attacks against me or any user.
- Volumetric denial of service (flooding, load testing).
- Issues confined to isolated demo or test code, unless they expose real credentials, personal data or production resources.
- Issues that require an already compromised device, a malicious browser extension, or root access.
- Vulnerabilities in services I do not operate (GitHub, cloud providers, model APIs).

---

## 6. Testing rules (safe harbor)

I will not pursue or support legal action against anyone who acts in good faith and follows these rules:

- Test only against **your own local or self-hosted copy** of a project. Do not test against any deployment run by me or by other users without written permission.
- Do not access, modify, delete or keep data that is not yours. If you encounter personal data by accident, stop immediately and report the location without copying the data.
- Do not degrade service availability or run denial-of-service tests.
- Do not use social engineering, phishing or physical access.
- Do not run up costs on paid APIs (LLM, cloud) that belong to someone else.
- Give me reasonable time to fix the issue before disclosure, as described in §4.
- Comply with applicable law, including KVKK and GDPR.

If you are unsure whether something is allowed, ask in your report before testing further.

This safe harbor covers my own projects only. It cannot grant permission on behalf of third parties such as GitHub, cloud providers or model providers.

---

## 7. Security practices

The controls below guide maintenance. Their applicability depends on the repository and its deployment.

- **Secrets and dependencies.** Keep credentials out of source, logs and build artifacts. Use a credential store or protected environment, lock dependencies and review security updates.
- **CI and releases.** Limit workflow permissions, pin third-party actions to reviewed commits and check changes for exposed secrets and vulnerable code. Use GitHub security features where available.
- **Applications.** Require HTTPS for public traffic. Enforce authorization on the server for each protected operation and resource. Bound requests and isolate each customer's data.
- **AI and connected tools.** Treat retrieved documents, files, email and web pages as untrusted data. Validate model output and limit tools to the permissions needed for the approved task.
- **Containers.** Prefer minimal images, run as a non-root user and keep credentials out of image layers.

## 8. No bug bounty

I do not offer monetary rewards. I am grateful for every good-faith report, and I credit reporters publicly in the advisory unless they ask to stay anonymous.

---

*Last updated: 2026-12-15*
