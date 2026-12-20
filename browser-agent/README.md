# Sudipa Browser Agent

A Playwright + MCP browser service for a user-controlled browsing session.

## Tools
- \`open_url\`: open a URL on an explicitly allowed host.
- \`get_page_text\`: read visible page text.
- \`take_screenshot\`: capture the current page.
- \`click_element\`, \`enter_text\`, \`press_key\`, \`scroll_page\`: interact with the current page.
- \`close_browser\`: close Chromium while preserving the profile.

## Important limitations
- This code is committed to GitHub, but it is **not yet deployed or connected to this ChatGPT conversation**.
- To let ChatGPT call it, the MCP service must be deployed over HTTPS and added as a custom MCP connector in a ChatGPT environment that supports custom connectors.
- This first version launches headless Chromium. Facebook may require an interactive login, device confirmation, CAPTCHA, or other verification. Do not bypass those controls. This version does not include a remote desktop for interactive login.
- Never send passwords, one-time codes, cookies, or recovery codes in chat.
- Keep the browser profile private. Never commit it to Git.
- Use interaction tools only for actions the account owner explicitly requests. Do not automate spam, fake engagement, or policy evasion.

## Local setup
Requires Python 3.12+.

\`\`\`bash
cd browser-agent
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
playwright install chromium
export AGENT_API_TOKEN="$(python -c 'import secrets; print(secrets.token_urlsafe(32))')"
export ALLOWED_HOSTS="facebook.com,m.facebook.com,www.facebook.com"
export BROWSER_PROFILE_DIR="$PWD/browser-profile"
python server.py
\`\`\`

FastMCP serves the Streamable HTTP MCP endpoint (default port 8000). Keep it behind HTTPS and private access controls before exposing it publicly.

## Docker
Build with \`docker build -t sudipa-browser-agent .\`. Mount a private persistent volume at \`/data\` and set a strong \`AGENT_API_TOKEN\`. Do not expose an unauthenticated browser endpoint to the public internet.
