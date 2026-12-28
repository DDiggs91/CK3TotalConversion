FROM mcr.microsoft.com/devcontainers/python:3.13-bookworm

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        dnsutils \
        fd-find \
        file \
        htop \
        jq \
        less \
        ripgrep \
        rsync \
        shellcheck \
        tree \
        unzip \
        vim \
        zip \
    && rm -rf /var/lib/apt/lists/* \
    && ln -s /usr/bin/fdfind /usr/local/bin/fd

# Created up front so the named volumes mounted here are owned by vscode, not root.
RUN install -d -o vscode -g vscode /home/vscode/.claude /home/vscode/.config /home/vscode/.config/gh
