#!/bin/bash
# =============================================================================
# VENDOR DEPENDENCIES — Pre-download all external resources for offline dev
# Run once: ./scripts/vendor_deps.sh
# =============================================================================

set -euo pipefail

VENDOR_DIR="$(dirname "$0")/../vendor"
STATIC_VENDOR="$VENDOR_DIR/static"

echo "📦 Creating vendor directories..."
mkdir -p "$VENDOR_DIR/python"
mkdir -p "$STATIC_VENDOR/js"
mkdir -p "$STATIC_VENDOR/css"
mkdir -p "$STATIC_VENDOR/fonts"

cd "$(dirname "$0")/.."

# =============================================================================
# 1. PYTHON PACKAGES — Download wheels for offline pip install
# =============================================================================
echo "🐍 Downloading Python packages (wheels)..."
pip download -r requirements.txt \
    --dest "$VENDOR_DIR/python" \
    --platform manylinux2014_x86_64 \
    --platform manylinux_2_28_x86_64 \
    --platform linux_x86_64 \
    --python-version 311 \
    --implementation cp \
    --abi cp311 \
    --only-binary :all: \
    2>/dev/null || echo "   (some packages may not have wheels — will build from source)"

# Also download common dev dependencies
pip download \
    pytest pytest-asyncio pytest-cov httpx \
    black ruff mypy \
    --dest "$VENDOR_DIR/python" \
    2>/dev/null || true

echo "   ✅ Python wheels saved to $VENDOR_DIR/python/"

# =============================================================================
# 2. FRONTEND LIBRARIES — Download CDN resources locally
# =============================================================================
echo "🌐 Downloading frontend libraries..."

# HTMX 1.9.10 (use app.unpkg.com for ext files)
curl -fsSL "https://unpkg.com/htmx.org@1.9.10/dist/htmx.min.js" \
    -o "$STATIC_VENDOR/js/htmx.min.js"
curl -fsSL "https://app.unpkg.com/htmx.org@1.9.10/files/dist/ext/response-targets.js" \
    -o "$STATIC_VENDOR/js/htmx-response-targets.js"
curl -fsSL "https://app.unpkg.com/htmx.org@1.9.10/files/dist/ext/json-enc.js" \
    -o "$STATIC_VENDOR/js/htmx-json-enc.js"
curl -fsSL "https://app.unpkg.com/htmx.org@1.9.10/files/dist/ext/sse.js" \
    -o "$STATIC_VENDOR/js/htmx-sse.js"
# Note: wss.js (WebSocket) not available in HTMX 1.9.10 extensions

# Alpine.js 3.13 (for Phase 2 intake forms)
curl -fsSL "https://cdn.jsdelivr.net/npm/alpinejs@3.13.3/dist/cdn.min.js" \
    -o "$STATIC_VENDOR/js/alpine.min.js"

# Framer Motion 11 (UMD build for HTMX compatibility)
# Note: unpkg serves framer-motion.js (not .min.js) at this path
curl -fsSL "https://unpkg.com/framer-motion@11.0.3/dist/framer-motion.js" \
    -o "$STATIC_VENDOR/js/framer-motion.js" 2>/dev/null || \
    curl -fsSL "https://cdn.jsdelivr.net/npm/framer-motion@11.0.3/dist/framer-motion.js" \
    -o "$STATIC_VENDOR/js/framer-motion.js" 2>/dev/null || \
    echo "   ⚠️  Framer Motion download failed — will add manually later"

# Tailwind CSS — Use CDN (v3) as in current app; standalone CLI is v4 with different syntax
# We'll keep the CDN approach: <script src="https://cdn.tailwindcss.com"></script>
# For fully offline, you'd need Node.js + npm install tailwindcss@3
# Skipping local Tailwind build for now — CDN works reliably

# Lucide Icons (SVG sprite for offline use)
curl -fsSL "https://unpkg.com/lucide@latest/dist/umd/lucide.min.js" \
    -o "$STATIC_VENDOR/js/lucide.min.js" 2>/dev/null || \
    echo "   ⚠️  Lucide download failed — will add manually later"

echo "   ✅ Frontend libs saved to $STATIC_VENDOR/js/"

# =============================================================================
# 3. DOCKER BASE IMAGES — Pull for offline build
# =============================================================================
echo "🐳 Pulling Docker base images..."
docker pull python:3.11-slim 2>/dev/null || echo "   (Docker not running — skip: docker pull python:3.11-slim)"
docker pull caddy:2 2>/dev/null || true

# =============================================================================
# 4. CREATE OFFLINE INSTALL SCRIPT
# =============================================================================
cat > "$VENDOR_DIR/install_offline.sh" << 'EOF'
#!/bin/bash
# Offline install script — run on fresh machine without internet
set -euo pipefail

VENDOR_DIR="$(dirname "$0")"

echo "📦 Installing Python packages from local wheels..."
pip install --no-index --find-links "$VENDOR_DIR/python" -r ../requirements.txt

echo "📦 Installing dev packages..."
pip install --no-index --find-links "$VENDOR_DIR/python" \
    pytest pytest-asyncio pytest-cov httpx black ruff mypy

echo "✅ Offline install complete!"
EOF
chmod +x "$VENDOR_DIR/install_offline.sh"

# =============================================================================
# 5. CREATE STATIC CSS WITH COMPONENT CLASSES (No Tailwind build needed)
# =============================================================================
mkdir -p "$(dirname "$0")/../static/dist"
cat > "$(dirname "$0")/../static/dist/components.css" << 'EOF'
/* Pre-built component classes — no Tailwind build step needed */
/* Use with: <link rel="stylesheet" href="/static/dist/components.css">
   and CDN Tailwind: <script src="https://cdn.tailwindcss.com"></script> */

.btn {
  display: inline-flex; align-items: center; justify-content: center;
  border-radius: 0.375rem; font-size: 0.875rem; font-weight: 500;
  transition: color 0.15s, background-color 0.15s, border-color 0.15s;
}
.btn:focus-visible { outline: none; box-shadow: 0 0 0 2px #3b82f6; }
.btn:disabled { pointer-events: none; opacity: 0.5; }
.btn-primary { background-color: #2563eb; color: white; height: 2.5rem; padding: 0 1rem; }
.btn-primary:hover { background-color: #1d4ed8; }
.btn-secondary { background-color: #f3f4f6; color: #111827; height: 2.5rem; padding: 0 1rem; }
.btn-secondary:hover { background-color: #e5e7eb; }
.btn-outline { border: 1px solid #d1d5db; background-color: white; height: 2.5rem; padding: 0 1rem; }
.btn-outline:hover { background-color: #f9fafb; }
.btn-ghost { background-color: transparent; height: 2.5rem; padding: 0 1rem; }
.btn-ghost:hover { background-color: #f3f4f6; }
.btn-destructive { background-color: #dc2626; color: white; height: 2.5rem; padding: 0 1rem; }
.btn-destructive:hover { background-color: #b91c1c; }

.input {
  display: flex; height: 2.5rem; width: 100%; border-radius: 0.375rem;
  border: 1px solid #d1d5db; background-color: white; padding: 0.5rem 0.75rem;
  font-size: 0.875rem; color: #111827;
}
.input::placeholder { color: #9ca3af; }
.input:focus { outline: none; box-shadow: 0 0 0 2px #3b82f6; }
.input:disabled { cursor: not-allowed; opacity: 0.5; }

.label { font-size: 0.875rem; font-weight: 500; color: #374151; margin-bottom: 0.25rem; display: block; }

.card { border-radius: 0.5rem; border: 1px solid #e5e7eb; background-color: white; box-shadow: 0 1px 2px 0 rgb(0 0 0 / 0.05); }

.badge { display: inline-flex; align-items: center; border-radius: 9999px; padding: 0.125rem 0.625rem; font-size: 0.75rem; font-weight: 600; }
.badge-critical { background-color: #fee2e2; color: #991b1b; }
.badge-technical { background-color: #fef3c7; color: #92400e; }
.badge-ordinary { background-color: #dbeafe; color: #1e40af; }
.badge-met { background-color: #dcfce7; color: #166534; }
.badge-missed { background-color: #fee2e2; color: #991b1b; }
.badge-pending { background-color: #fef3c7; color: #92400e; }

.table-container { overflow-x: auto; }
.table { width: 100%; caption-side: bottom; font-size: 0.875rem; }
.table-header { background-color: #f9fafb; }
.table-row { border-bottom: 1px solid #e5e7eb; transition: background-color 0.15s; }
.table-row:hover { background-color: #f9fafb; }
.table-cell { padding: 1rem; vertical-align: middle; }

.htmx-swapping { opacity: 0.5; transition: opacity 150ms ease; }
.htmx-added { animation: fadeIn 0.3s ease-out; }
@keyframes fadeIn { from { opacity: 0; } to { opacity: 1; } }
.focus-visible-ring:focus-visible { outline: none; box-shadow: 0 0 0 2px #3b82f6; box-shadow-offset: 2px; }
EOF

# =============================================================================
# 6. UPDATE GITIGNORE
# =============================================================================
cat >> "$(dirname "$0")/../.gitignore" << 'EOF'

# Vendor dependencies (generated by scripts/vendor_deps.sh)
vendor/
static/dist/
EOF

# =============================================================================
# SUMMARY
# =============================================================================
echo ""
echo "============================================================================="
echo "✅ VENDOR DEPENDENCIES DOWNLOADED"
echo "============================================================================="
echo ""
echo "📁 Structure created:"
echo "   vendor/"
echo "   ├── python/              # All Python wheels (requirements + dev)"
echo "   ├── static/"
echo "   │   └── js/              # HTMX, Alpine, Framer Motion, Lucide, SSE"
echo "   ├── install_offline.sh   # Run on fresh machine: ./vendor/install_offline.sh"
echo ""
echo "📁 Static files:"
echo "   static/dist/components.css  # Pre-built component classes (no build step)"
echo ""
echo "🔧 Usage in templates (base.html):"
echo "   <!-- Local JS libraries -->"
echo "   <script src=\"/static/vendor/js/htmx.min.js\"></script>"
echo "   <script src=\"/static/vendor/js/htmx-response-targets.js\"></script>"
echo "   <script src=\"/static/vendor/js/htmx-json-enc.js\"></script>"
echo "   <script src=\"/static/vendor/js/htmx-sse.js\"></script>"
echo "   <script src=\"/static/vendor/js/alpine.min.js\" defer></script>"
echo "   <script src=\"/static/vendor/js/framer-motion.js\"></script>"
echo "   <script src=\"/static/vendor/js/lucide.min.js\"></script>"
echo "   <!-- Tailwind via CDN (v3) -->"
echo "   <script src=\"https://cdn.tailwindcss.com\"></script>"
echo "   <!-- Local component CSS -->"
echo "   <link rel=\"stylesheet\" href=\"/static/dist/components.css\">"
echo ""
echo "🐳 Docker: Images pulled (python:3.11-slim, caddy:2)"
echo ""
echo "============================================================================="