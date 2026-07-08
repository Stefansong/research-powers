#!/bin/bash
# Research-Powers Installer
# Works on macOS and Linux

set -e

# ─── Colors ───
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
BOLD='\033[1m'
NC='\033[0m'

echo ""
echo -e "${BOLD}╔══════════════════════════════════════════════╗${NC}"
echo -e "${BOLD}║       Research-Powers v1.0.0 Installer       ║${NC}"
echo -e "${BOLD}║     全领域科研方法论框架                      ║${NC}"
echo -e "${BOLD}╚══════════════════════════════════════════════╝${NC}"
echo ""

# ─── Detect OS ───
OS="$(uname -s)"
case "$OS" in
    Darwin*) PLATFORM="macOS" ;;
    Linux*)  PLATFORM="Linux" ;;
    MINGW*|MSYS*|CYGWIN*) PLATFORM="Windows" ;;
    *) PLATFORM="Unknown" ;;
esac
echo -e "${CYAN}Platform: ${PLATFORM}${NC}"

# ─── Detect Claude Code ───
CLAUDE_DIR=""
if [ -d "$HOME/.claude" ]; then
    CLAUDE_DIR="$HOME/.claude"
    echo -e "${GREEN}✓ Found Claude Code config: $CLAUDE_DIR${NC}"
else
    echo -e "${YELLOW}⚠ Claude Code config not found at ~/.claude${NC}"
    echo -e "  If Claude Code is installed elsewhere, enter the path:"
    read -r -p "  Path (or press Enter to create ~/.claude): " CUSTOM_PATH
    if [ -n "$CUSTOM_PATH" ] && [ -d "$CUSTOM_PATH" ]; then
        CLAUDE_DIR="$CUSTOM_PATH"
    else
        CLAUDE_DIR="$HOME/.claude"
        mkdir -p "$CLAUDE_DIR"
        echo -e "${GREEN}✓ Created $CLAUDE_DIR${NC}"
    fi
fi

# ─── Get script directory (where Research-Powers was cloned) ───
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

# ─── Verify Research-Powers files exist ───
if [ ! -f "$SCRIPT_DIR/skills/using-research-powers/SKILL.md" ]; then
    echo -e "${RED}✗ Error: Cannot find Research-Powers skill files in $SCRIPT_DIR${NC}"
    echo "  Make sure you run this script from the research-powers directory."
    exit 1
fi

# ─── Choose install method ───
echo ""
echo -e "${BOLD}Installation method:${NC}"
echo "  1) Claude Code Plugin (recommended — auto-updates, hooks + MCP server work)"
echo "  2) Copy skills to ~/.claude/skills/ (manual, no hooks, no MCP server)"
echo "  3) Symlink (development — edit files in place)"
echo ""
read -r -p "Choose [1/2/3] (default: 1): " INSTALL_METHOD
INSTALL_METHOD=${INSTALL_METHOD:-1}

case "$INSTALL_METHOD" in
    1)
        echo ""
        echo -e "${CYAN}Installing as Claude Code plugin...${NC}"
        echo ""
        echo -e "Run the following command in Claude Code:"
        echo ""
        echo -e "  ${BOLD}/plugin install $SCRIPT_DIR${NC}"
        echo ""
        echo -e "Or if you've pushed to GitHub:"
        echo ""
        echo -e "  ${BOLD}/plugin install https://github.com/Stefansong/research-powers${NC}"
        echo ""
        echo -e "${GREEN}✓ Plugin files are ready. Run the command above in Claude Code.${NC}"
        echo -e "${YELLOW}  Note: only the plugin method registers the research-search MCP server${NC}"
        echo -e "${YELLOW}  (mcpServers block in .claude-plugin/plugin.json) and the session-start hook.${NC}"
        ;;
    2)
        SKILLS_DIR="$CLAUDE_DIR/skills"
        mkdir -p "$SKILLS_DIR"

        # Copy skills
        echo -e "${CYAN}Copying skills to $SKILLS_DIR ...${NC}"
        cp -r "$SCRIPT_DIR/skills/"* "$SKILLS_DIR/"
        echo -e "${GREEN}✓ Skills copied ($(ls -d "$SKILLS_DIR"/*/  | wc -l | tr -d ' ') skills)${NC}"

        # Copy commands if commands dir exists in claude
        COMMANDS_DIR="$CLAUDE_DIR/commands"
        if [ -d "$SCRIPT_DIR/commands" ]; then
            mkdir -p "$COMMANDS_DIR"
            cp "$SCRIPT_DIR/commands/"* "$COMMANDS_DIR/"
            echo -e "${GREEN}✓ Commands copied ($(ls "$COMMANDS_DIR"/*.md 2>/dev/null | wc -l | tr -d ' ') commands)${NC}"
        fi

        echo ""
        echo -e "${YELLOW}⚠ Note: Manual install does not enable the session-start hook or the${NC}"
        echo -e "${YELLOW}  research-search MCP server (bundled 4-source literature search).${NC}"
        echo -e "  Claude won't auto-discover Research-Powers skills or domain packs unless you tell it."
        echo -e "  Consider using Plugin install (method 1) for full functionality."
        ;;
    3)
        SKILLS_DIR="$CLAUDE_DIR/skills"
        mkdir -p "$SKILLS_DIR"

        echo -e "${CYAN}Creating symlinks...${NC}"
        for skill_dir in "$SCRIPT_DIR/skills"/*/; do
            skill_name=$(basename "$skill_dir")
            target="$SKILLS_DIR/$skill_name"
            if [ -L "$target" ]; then
                rm "$target"
            elif [ -d "$target" ]; then
                echo -e "${YELLOW}  ⚠ $skill_name already exists (not a symlink), skipping${NC}"
                continue
            fi
            ln -s "$skill_dir" "$target"
            echo -e "  ${GREEN}✓${NC} $skill_name → $skill_dir"
        done
        echo -e "${GREEN}✓ Symlinks created. Edits to source files take effect immediately.${NC}"
        ;;
    *)
        echo -e "${RED}Invalid choice. Exiting.${NC}"
        exit 1
        ;;
esac

# ─── Check Python dependencies ───
echo ""
echo -e "${BOLD}Checking optional dependencies...${NC}"

check_python_pkg() {
    python3 -c "import $1" 2>/dev/null && echo -e "  ${GREEN}✓${NC} $1" || echo -e "  ${YELLOW}○${NC} $1 (optional — install with: pip install $2)"
}

if command -v python3 &>/dev/null; then
    echo -e "${GREEN}✓ Python3 found: $(python3 --version 2>&1)${NC}"
    echo -e "  ${BOLD}manuscript-export:${NC}"
    check_python_pkg "docx" "python-docx"
    echo -e "  ${BOLD}statistical-analysis / figure-generation:${NC}"
    check_python_pkg "scipy" "scipy"
    check_python_pkg "statsmodels" "statsmodels"
    check_python_pkg "matplotlib" "matplotlib"
    check_python_pkg "pandas" "pandas"
    check_python_pkg "numpy" "numpy"
    echo -e "  ${BOLD}research-search MCP server${NC} (only needed if you run it manually outside the plugin's declarative registration):"
    check_python_pkg "mcp" "mcp"
    check_python_pkg "requests" "requests"
else
    echo -e "${YELLOW}○ Python3 not found. Scripts and the bundled MCP server won't run.${NC}"
    echo -e "  This is optional — Research-Powers skills work without them, just less efficiently,"
    echo -e "  and academic-search/literature-synthesis lose the bundled 4-source MCP search."
fi

# ─── Done ───
echo ""
echo -e "${BOLD}╔══════════════════════════════════════════════╗${NC}"
echo -e "${BOLD}║  ${GREEN}Installation complete!${NC}${BOLD}                       ║${NC}"
echo -e "${BOLD}╚══════════════════════════════════════════════╝${NC}"
echo ""
echo -e "  ${BOLD}Quick start:${NC}"
echo -e "  1. Start a new Claude Code session"
echo -e "  2. You should see the Research-Powers auto-discovery message"
echo -e "  3. Answer the 5 cold-start questions (research domain(s), role, venues,"
echo -e "     familiar methods, preferred analysis tool) — this drives which of the"
echo -e "     3 domain packs (medical / ai-cs / natural-science) get loaded"
echo -e "  4. Try: ${CYAN}/rp:using-rp${NC}"
echo -e "  5. Or just say: ${CYAN}\"帮我设计一个 AI 辅助诊断的研究\"${NC}"
echo ""
echo -e "  ${BOLD}21 skills, 21 slash commands — a few to start with:${NC}"
echo -e "  /rp:research-question-formulation  — 构建研究问题"
echo -e "  /rp:study-design                   — 研究设计（实验/观察/benchmark/仿真/定性/问卷）"
echo -e "  /rp:academic-search                 — 检索文献（PubMed/arXiv/CrossRef/Semantic Scholar）+ 验证引用"
echo -e "  /rp:data-analysis-planning          — 制定分析计划"
echo -e "  /rp:write-manuscript                — 撰写稿件"
echo -e "  /rp:reporting-standards             — 检查报告规范（投稿前必做）"
echo -e "  /rp:pre-submission-verification     — 6-Gate 投稿前验证（强制）"
echo -e "  /rp:peer-review-simulation          — 模拟同行评审"
echo ""
echo -e "  ${BOLD}Documentation:${NC} https://github.com/Stefansong/research-powers"
echo -e "  ${BOLD}User manual:${NC}   docs/USER-MANUAL.md"
echo -e "  ${BOLD}Architecture:${NC}  docs/architecture.md"
echo ""
