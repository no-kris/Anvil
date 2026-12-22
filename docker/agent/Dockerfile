FROM python:3.12-slim

ARG NODE_MAJOR=22
# Supported values: antigravity (default), claude, codex, all, none
ARG AGENT_CLI=antigravity

RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates \
    curl \
    git \
    gnupg \
    ripgrep \
    && mkdir -p /etc/apt/keyrings \
    && curl -fsSL https://deb.nodesource.com/gpgkey/nodesource-repo.gpg.key \
       | gpg --dearmor -o /etc/apt/keyrings/nodesource.gpg \
    && echo "deb [signed-by=/etc/apt/keyrings/nodesource.gpg] https://deb.nodesource.com/node_${NODE_MAJOR}.x nodistro main" \
       > /etc/apt/sources.list.d/nodesource.list \
    && apt-get update && apt-get install -y --no-install-recommends nodejs \
    && rm -rf /var/lib/apt/lists/*

COPY --from=ghcr.io/astral-sh/uv:0.9 /uv /uvx /usr/local/bin/

RUN useradd --create-home --shell /bin/bash --uid 1000 agent \
    && mkdir -p /workspace /home/agent/.local/bin /home/agent/.npm-global \
       /home/agent/.gemini /home/agent/.claude /home/agent/.codex \
    && chown -R agent:agent /workspace /home/agent

USER agent
WORKDIR /workspace

ENV NPM_CONFIG_PREFIX=/home/agent/.npm-global
ENV PATH="/home/agent/.local/bin:/home/agent/.npm-global/bin:${PATH}"

# Install the selected agentic CLI as the non-root user.
RUN set -eux; \
    case "${AGENT_CLI}" in \
      antigravity) \
        curl -fsSL https://antigravity.google/cli/install.sh | bash \
        ;; \
      claude) \
        npm install -g @anthropic-ai/claude-code \
        ;; \
      codex) \
        npm install -g @openai/codex \
        ;; \
      all) \
        curl -fsSL https://antigravity.google/cli/install.sh | bash; \
        npm install -g @anthropic-ai/claude-code @openai/codex \
        ;; \
      none) \
        echo "Skipping pre-installed agent CLI (AGENT_CLI=none)" \
        ;; \
      *) \
        echo "Unsupported AGENT_CLI='${AGENT_CLI}'" >&2; exit 1 \
        ;; \
    esac

CMD ["bash"]
