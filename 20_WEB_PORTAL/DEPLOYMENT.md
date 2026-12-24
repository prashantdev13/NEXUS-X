# NEXUS X - Deployment Guide

## Local launch

From the project root:

    py -3.12 20_WEB_PORTAL/server.py

Open:

    http://127.0.0.1:8765

Stop with CTRL+C.

## Current architecture

- Frontend: HTML, CSS and JavaScript
- Backend: Python standard-library HTTP server
- Runtime: NEXUS Runtime V7
- Memory: Intelligent Memory V1
- API: read-only GET endpoints
- Execution: disabled
- Local binding: 127.0.0.1

## Public deployment status

This build is NOT publicly deployed.

The local server deliberately binds to 127.0.0.1.
Do not change this to 0.0.0.0 or expose this development
server directly to the internet.

Before public launch, the following work is required:

1. Select a hosting provider.
2. Register or configure a domain.
3. Configure HTTPS/TLS.
4. Add authentication and authorization.
5. Add rate limiting and request-size limits.
6. Configure production secrets outside source control.
7. Review privacy, logging and data retention.
8. Add production-grade server and process management.
9. Run security and deployment tests.
10. Obtain explicit approval before publishing.

## Feature limitations

The current dashboard is a monitoring interface.
It does not yet provide a working AI chat, autonomous coding,
persistent memory, or public user accounts.

These capabilities require separate implementation and testing.

## Safety

No files outside the NEXUS project are modified by this build.
No package installation, Git commit, GitHub push or public
deployment is performed.
