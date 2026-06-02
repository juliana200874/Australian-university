#!/usr/bin/env bash
# =============================================================================
# run_all.sh  –  Fetch real data and regenerate all JSON files
#
# Usage:
#   bash scripts/run_all.sh            # run all steps
#   bash scripts/run_all.sh --skip-qilt   # skip the large QILT ZIP download
#
# Requirements:  Python 3.10+  and  pip packages listed in scripts/requirements.txt
# =============================================================================

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

# ── Colours ───────────────────────────────────────────────────────────────────
RED='\033[0;31m'; GREEN='\033[0;32m'; YELLOW='\033[1;33m'; BLUE='\033[0;34m'; NC='\033[0m'
info()    { echo -e "${BLUE}[INFO]${NC}  $*"; }
success() { echo -e "${GREEN}[OK]${NC}    $*"; }
warn()    { echo -e "${YELLOW}[WARN]${NC}  $*"; }
error()   { echo -e "${RED}[ERR]${NC}   $*"; exit 1; }

# ── Parse flags ───────────────────────────────────────────────────────────────
SKIP_QILT=false
for arg in "$@"; do
  case "$arg" in
    --skip-qilt) SKIP_QILT=true ;;
  esac
done

# ── Python executable ─────────────────────────────────────────────────────────
PYTHON=$(command -v python3 || command -v python || true)
[[ -z "$PYTHON" ]] && error "Python 3 not found. Install it and re-run."
PYTHON_VER=$("$PYTHON" -c "import sys; print(sys.version_info[:2])")
info "Using Python at $PYTHON ($PYTHON_VER)"

# ── Install dependencies ──────────────────────────────────────────────────────
info "Installing/checking Python dependencies …"
"$PYTHON" -m pip install -q -r "$SCRIPT_DIR/requirements.txt" \
  && success "Dependencies ready" \
  || warn "pip install had warnings – continuing anyway"

# ── Create cache dir ──────────────────────────────────────────────────────────
mkdir -p "$SCRIPT_DIR/cache"

# ── Step 1: QILT GOS data ─────────────────────────────────────────────────────
if [[ "$SKIP_QILT" == "true" ]]; then
  warn "Skipping QILT download (--skip-qilt flag set)"
  if [[ ! -f "$SCRIPT_DIR/cache/qilt_gos_data.json" ]]; then
    warn "No cached qilt_gos_data.json – national fallback data will be used in step 4"
    echo "{}" > "$SCRIPT_DIR/cache/qilt_gos_data.json"
  fi
else
  info "Step 1/3 – Downloading QILT Graduate Outcomes Survey data …"
  info "  Source: https://www.qilt.edu.au/surveys/graduate-outcomes-survey-(gos)"
  info "  This downloads up to 5 ZIP files (~10 MB each). Use --skip-qilt to skip."
  "$PYTHON" "$SCRIPT_DIR/01_fetch_qilt.py" && success "QILT data fetched"
fi

# ── Step 2: University rankings ───────────────────────────────────────────────
info "Step 2/3 – Fetching university rankings …"
info "  Sources: QS World University Rankings, Dept of Education enrolment data"
"$PYTHON" "$SCRIPT_DIR/02_fetch_rankings.py" && success "Rankings data fetched"

# ── Step 3: ATAR cutoffs ──────────────────────────────────────────────────────
info "Step 3/3 – Fetching ATAR/selection-rank cutoffs …"
info "  Sources: UAC, VTAC, QTAC, SATAC, TISC (state admissions centres)"
"$PYTHON" "$SCRIPT_DIR/03_fetch_atars.py" && success "ATAR data fetched"

# ── Step 4: Generate JSON ─────────────────────────────────────────────────────
info "Step 4/4 – Generating final JSON files …"
"$PYTHON" "$SCRIPT_DIR/04_generate_json.py" && success "JSON files generated"

# ── Summary ───────────────────────────────────────────────────────────────────
echo ""
echo -e "${GREEN}══════════════════════════════════════════════════════${NC}"
echo -e "${GREEN}  Data refresh complete!${NC}"
echo -e "${GREEN}══════════════════════════════════════════════════════${NC}"
echo ""
echo "  Updated files:"
for f in universities.json courses.json fields.json companies.json; do
  path="$PROJECT_DIR/src/data/$f"
  if [[ -f "$path" ]]; then
    size=$(wc -c < "$path")
    lines=$(wc -l < "$path")
    echo -e "    ${GREEN}✓${NC}  src/data/$f  (${lines} lines, ${size} bytes)"
  fi
done
echo ""
echo "  Cached source data:"
for f in qilt_gos_data.json rankings_data.json atar_data.json; do
  path="$SCRIPT_DIR/cache/$f"
  if [[ -f "$path" ]]; then
    size=$(wc -c < "$path")
    echo -e "    ${BLUE}→${NC}  scripts/cache/$f  (${size} bytes)"
  fi
done
echo ""
echo "  Run 'npm run dev' to preview the updated site."
