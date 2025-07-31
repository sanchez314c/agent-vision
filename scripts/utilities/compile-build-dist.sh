#!/bin/bash

# AgentVISION Python Application Compile-Build-Dist Script
# One-command solution for complete multi-platform build process

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
MAGENTA='\033[0;35m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# Configuration
APP_NAME="AgentVISION"
APP_VERSION="1.0.0"
# Main script location - use v00 which is working
MAIN_SCRIPT="src/agentvision_main.py"
ICON_PATH="assets/icon"  # Path to icon files (without extension)

# Get the script directory and project root
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_ROOT="$SCRIPT_DIR/../.."  # This script is in scripts/utilities/ directory
cd "$PROJECT_ROOT"

# Function to print colored output
print_status() {
    echo -e "${BLUE}[$(date +'%H:%M:%S')]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[$(date +'%H:%M:%S')] ✓${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[$(date +'%H:%M:%S')] ⚠${NC} $1"
}

print_error() {
    echo -e "${RED}[$(date +'%H:%M:%S')] ✗${NC} $1"
}

print_info() {
    echo -e "${CYAN}[$(date +'%H:%M:%S')] ℹ${NC} $1"
}

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Function to display help
show_help() {
    echo "AgentVISION Complete Build Script"
    echo ""
    echo "Usage: ./compile-build-dist.sh [options]"
    echo ""
    echo "Options:"
    echo "  --no-clean         Skip cleaning build artifacts"
    echo "  --platform PLAT    Build only for specific platform (macos-intel|macos-arm64|windows|linux|all)"
    echo "  --no-venv          Skip virtual environment creation"
    echo "  --debug            Build with debug mode enabled"
    echo "  --help             Display this help message"
    echo ""
    echo "Examples:"
    echo "  ./compile-build-dist.sh                           # Full build for all platforms"
    echo "  ./compile-build-dist.sh --platform macos-arm64    # Build only for macOS ARM64"
    echo "  ./compile-build-dist.sh --no-clean                # Build without cleaning first"
}

# Parse command line arguments
NO_CLEAN=false
NO_VENV=false
DEBUG_MODE=false
BUILD_PLATFORM="all"

while [[ $# -gt 0 ]]; do
    case $1 in
        --no-clean)
            NO_CLEAN=true
            shift
            ;;
        --no-venv)
            NO_VENV=true
            shift
            ;;
        --debug)
            DEBUG_MODE=true
            shift
            ;;
        --platform)
            BUILD_PLATFORM="$2"
            shift 2
            ;;
        --help)
            show_help
            exit 0
            ;;
        *)
            print_error "Unknown option: $1"
            show_help
            exit 1
            ;;
    esac
done

# Check for required tools
print_status "Checking requirements..."

if ! command_exists python3; then
    print_error "Python 3 is not installed. Please install Python 3.9 or higher."
    exit 1
fi

# Get Python version
PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
print_info "Python version: $PYTHON_VERSION"

# Check for pip
if ! command_exists pip3; then
    print_error "pip3 is not installed. Please install pip3."
    exit 1
fi

# Check for Poetry (optional but preferred)
if command_exists poetry; then
    print_info "Poetry detected - will use for dependency management"
    USE_POETRY=true
else
    print_info "Poetry not found - using pip instead"
    USE_POETRY=false
fi

print_success "Base requirements met"

# Step 1: Clean everything if not skipped
if [ "$NO_CLEAN" = false ]; then
    print_status "🧹 Purging all existing builds..."
    rm -rf dist/
    rm -rf build/
    rm -rf __pycache__/
    rm -rf *.spec
    find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
    print_success "All build artifacts purged"
fi

# Step 2: Setup virtual environment if not skipped
if [ "$NO_VENV" = false ]; then
    print_status "🐍 Setting up shared virtual environment..."
    
    # Use shared venv at project root
    VENV_PATH="$PROJECT_ROOT/venv"
    
    if [ ! -d "$VENV_PATH" ]; then
        python3 -m venv "$VENV_PATH"
        print_success "Shared virtual environment created at $VENV_PATH"
    else
        print_info "Shared virtual environment already exists at $VENV_PATH"
    fi
    
    # Activate virtual environment
    source "$VENV_PATH/bin/activate"
    print_success "Virtual environment activated"
else
    print_info "Skipping virtual environment setup"
fi

# Step 3: Install/update dependencies
print_status "📦 Installing/updating dependencies..."

# Upgrade pip first
pip3 install --upgrade pip -q

# Install PyInstaller and other build tools
pip3 install --upgrade pyinstaller wheel setuptools

# Install project dependencies
if [ "$USE_POETRY" = true ] && [ -f "pyproject.toml" ]; then
    poetry install
    print_success "Dependencies installed with Poetry"
elif [ -f "requirements.txt" ]; then
    pip3 install -r requirements.txt
    if [ $? -ne 0 ]; then
        print_error "Failed to install project dependencies"
        exit 1
    fi
    print_success "Project dependencies installed"
else
    print_warning "No requirements.txt or pyproject.toml found"
fi

# Install audio requirements if available
if [ -f "requirements-audio.txt" ]; then
    print_status "Installing audio dependencies..."
    pip3 install -r requirements-audio.txt
fi

# Additional build tools for creating installers
if [ "$(uname)" = "Darwin" ]; then
    # macOS specific tools
    if ! command_exists create-dmg; then
        print_info "Installing create-dmg for macOS installer creation..."
        if command_exists brew; then
            brew install create-dmg 2>/dev/null || print_warning "create-dmg installation failed"
        else
            print_warning "Homebrew not found. DMG creation will be skipped."
        fi
    fi
elif [ "$(uname)" = "Linux" ]; then
    # Linux specific tools
    if ! command_exists appimagetool; then
        print_info "Note: appimagetool not found. AppImage creation will be skipped."
    fi
fi

print_success "All dependencies ready"

# Step 4: Create icon directory if needed
if [ ! -d "assets" ]; then
    mkdir -p assets
fi

# Step 5: Determine PyInstaller options
print_status "📝 Configuring PyInstaller..."

PYINSTALLER_OPTS="--name $APP_NAME"
PYINSTALLER_OPTS="$PYINSTALLER_OPTS --onefile"
PYINSTALLER_OPTS="$PYINSTALLER_OPTS --clean"

# Add paths for AgentVISION modules
PYINSTALLER_OPTS="$PYINSTALLER_OPTS --paths=."
PYINSTALLER_OPTS="$PYINSTALLER_OPTS --paths=src"
PYINSTALLER_OPTS="$PYINSTALLER_OPTS --paths=agentvision"

# Add hidden imports for AgentVISION
PYINSTALLER_OPTS="$PYINSTALLER_OPTS --hidden-import=anthropic"
PYINSTALLER_OPTS="$PYINSTALLER_OPTS --hidden-import=pyautogui"
PYINSTALLER_OPTS="$PYINSTALLER_OPTS --hidden-import=mss"
PYINSTALLER_OPTS="$PYINSTALLER_OPTS --hidden-import=whisper"
PYINSTALLER_OPTS="$PYINSTALLER_OPTS --hidden-import=torch"

if [ "$DEBUG_MODE" = false ]; then
    PYINSTALLER_OPTS="$PYINSTALLER_OPTS --windowed"
    PYINSTALLER_OPTS="$PYINSTALLER_OPTS --noconsole"
else
    PYINSTALLER_OPTS="$PYINSTALLER_OPTS --console"
    PYINSTALLER_OPTS="$PYINSTALLER_OPTS --debug all"
fi

# Add icon if it exists
if [ -f "${ICON_PATH}.icns" ] || [ -f "${ICON_PATH}.ico" ] || [ -f "${ICON_PATH}.png" ]; then
    if [ "$(uname)" = "Darwin" ] && [ -f "${ICON_PATH}.icns" ]; then
        PYINSTALLER_OPTS="$PYINSTALLER_OPTS --icon=${ICON_PATH}.icns"
    elif [ -f "${ICON_PATH}.ico" ]; then
        PYINSTALLER_OPTS="$PYINSTALLER_OPTS --icon=${ICON_PATH}.ico"
    elif [ -f "${ICON_PATH}.png" ]; then
        PYINSTALLER_OPTS="$PYINSTALLER_OPTS --icon=${ICON_PATH}.png"
    fi
fi

# Step 6: Build for specified platforms
print_status "🏗️  Building for platform(s): $BUILD_PLATFORM"

# Create dist directories
mkdir -p dist/installers

# Function to build for macOS
build_macos() {
    local arch=$1
    print_status "Building for macOS ($arch)..."
    
    local dist_dir="dist/macos-$arch"
    mkdir -p "$dist_dir"
    
    # Build with PyInstaller
    if [ "$arch" = "intel" ]; then
        pyinstaller $PYINSTALLER_OPTS --distpath "$dist_dir" "$MAIN_SCRIPT"
    else
        pyinstaller $PYINSTALLER_OPTS --distpath "$dist_dir" "$MAIN_SCRIPT"
    fi
    
    if [ $? -eq 0 ]; then
        print_success "macOS $arch build completed"
        
        # Create .app bundle
        if [ -f "$dist_dir/$APP_NAME" ]; then
            print_status "Creating macOS app bundle..."
            
            # Create app bundle structure
            APP_BUNDLE="$dist_dir/$APP_NAME.app"
            mkdir -p "$APP_BUNDLE/Contents/MacOS"
            mkdir -p "$APP_BUNDLE/Contents/Resources"
            
            # Move executable
            mv "$dist_dir/$APP_NAME" "$APP_BUNDLE/Contents/MacOS/$APP_NAME"
            
            # Create Info.plist
            cat > "$APP_BUNDLE/Contents/Info.plist" << EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleExecutable</key>
    <string>$APP_NAME</string>
    <key>CFBundleIdentifier</key>
    <string>com.agentvision.$APP_NAME</string>
    <key>CFBundleName</key>
    <string>$APP_NAME</string>
    <key>CFBundlePackageType</key>
    <string>APPL</string>
    <key>CFBundleShortVersionString</key>
    <string>$APP_VERSION</string>
    <key>LSMinimumSystemVersion</key>
    <string>10.13.0</string>
    <key>NSHighResolutionCapable</key>
    <true/>
    <key>NSAppleEventsUsageDescription</key>
    <string>AgentVISION needs to control your computer to perform automation tasks.</string>
    <key>NSAccessibilityUsageDescription</key>
    <string>AgentVISION needs accessibility access to control your screen.</string>
</dict>
</plist>
EOF
            
            # Copy icon if exists
            if [ -f "${ICON_PATH}.icns" ]; then
                cp "${ICON_PATH}.icns" "$APP_BUNDLE/Contents/Resources/icon.icns"
            fi
            
            print_success "App bundle created: $APP_BUNDLE"
            
            # Create DMG installer if create-dmg is available
            if command_exists create-dmg; then
                print_status "Creating DMG installer..."
                create-dmg \
                    --volname "$APP_NAME" \
                    --window-pos 200 120 \
                    --window-size 800 400 \
                    --icon-size 100 \
                    --app-drop-link 600 185 \
                    "dist/installers/${APP_NAME}-${APP_VERSION}-${arch}.dmg" \
                    "$APP_BUNDLE" 2>/dev/null
                    
                if [ $? -eq 0 ]; then
                    print_success "DMG created: dist/installers/${APP_NAME}-${APP_VERSION}-${arch}.dmg"
                else
                    print_warning "DMG creation failed"
                fi
            fi
        fi
    else
        print_error "macOS $arch build failed"
        return 1
    fi
}

# Function to build for Windows
build_windows() {
    print_status "Building for Windows..."
    
    local dist_dir="dist/windows"
    mkdir -p "$dist_dir"
    
    # Build with PyInstaller
    pyinstaller $PYINSTALLER_OPTS --distpath "$dist_dir" "$MAIN_SCRIPT"
    
    if [ $? -eq 0 ]; then
        print_success "Windows build completed"
    else
        print_error "Windows build failed"
        return 1
    fi
}

# Function to build for Linux
build_linux() {
    print_status "Building for Linux..."
    
    local dist_dir="dist/linux"
    mkdir -p "$dist_dir"
    
    # Build with PyInstaller
    pyinstaller $PYINSTALLER_OPTS --distpath "$dist_dir" "$MAIN_SCRIPT"
    
    if [ $? -eq 0 ]; then
        print_success "Linux build completed"
        
        # Create AppImage if appimagetool is available
        if command_exists appimagetool; then
            print_status "Creating AppImage..."
            
            # Create AppDir structure
            APPDIR="$dist_dir/$APP_NAME.AppDir"
            mkdir -p "$APPDIR/usr/bin"
            mkdir -p "$APPDIR/usr/share/applications"
            mkdir -p "$APPDIR/usr/share/icons/hicolor/256x256/apps"
            
            # Copy executable
            cp "$dist_dir/$APP_NAME" "$APPDIR/usr/bin/"
            
            # Create desktop file
            cat > "$APPDIR/usr/share/applications/$APP_NAME.desktop" << EOF
[Desktop Entry]
Name=$APP_NAME
Exec=$APP_NAME
Icon=$APP_NAME
Type=Application
Categories=Utility;Development;
Comment=AI-powered voice-controlled computer automation
EOF
            
            # Copy icon if exists
            if [ -f "${ICON_PATH}.png" ]; then
                cp "${ICON_PATH}.png" "$APPDIR/usr/share/icons/hicolor/256x256/apps/$APP_NAME.png"
            fi
            
            # Create AppRun script
            cat > "$APPDIR/AppRun" << 'EOF'
#!/bin/bash
HERE="$(dirname "$(readlink -f "${0}")")"
exec "$HERE/usr/bin/AgentVISION" "$@"
EOF
            chmod +x "$APPDIR/AppRun"
            
            # Build AppImage
            appimagetool "$APPDIR" "dist/installers/${APP_NAME}-${APP_VERSION}.AppImage" 2>/dev/null
            
            if [ $? -eq 0 ]; then
                print_success "AppImage created"
            else
                print_warning "AppImage creation failed"
            fi
            
            # Clean up AppDir
            rm -rf "$APPDIR"
        fi
    else
        print_error "Linux build failed"
        return 1
    fi
}

# Build based on platform selection
case $BUILD_PLATFORM in
    macos-intel)
        build_macos "intel"
        ;;
    macos-arm64)
        build_macos "arm64"
        ;;
    windows)
        build_windows
        ;;
    linux)
        build_linux
        ;;
    all)
        # Detect current platform and build accordingly
        if [ "$(uname)" = "Darwin" ]; then
            # On macOS, build for both architectures
            ARCH=$(uname -m)
            if [ "$ARCH" = "arm64" ]; then
                build_macos "arm64"
                print_info "Cross-compilation for Intel requires Rosetta"
            else
                build_macos "intel"
                print_info "Cross-compilation for ARM64 requires Apple Silicon"
            fi
        elif [ "$(uname)" = "Linux" ]; then
            build_linux
            print_info "Cross-compilation for macOS/Windows requires additional setup"
        else
            build_windows
            print_info "Cross-compilation for macOS/Linux requires additional setup"
        fi
        ;;
    *)
        print_error "Invalid platform: $BUILD_PLATFORM"
        exit 1
        ;;
esac

# Step 7: Create build info
print_status "📋 Creating build information..."

cat > dist/build-info.json << EOF
{
    "app_name": "$APP_NAME",
    "version": "$APP_VERSION",
    "build_date": "$(date -u +"%Y-%m-%dT%H:%M:%SZ")",
    "python_version": "$PYTHON_VERSION",
    "platform": "$BUILD_PLATFORM",
    "debug_mode": $DEBUG_MODE
}
EOF

# Step 8: Display build results
print_status "📊 Build Results:"
echo ""

if [ -d "dist" ]; then
    print_status "📁 Generated builds:"
    echo ""
    
    # Check macOS builds
    if [ -d "dist/macos-intel" ] || [ -d "dist/macos-arm64" ]; then
        print_success "macOS builds:"
        [ -d "dist/macos-intel" ] && echo "   ${GREEN}✓${NC} Intel: dist/macos-intel/"
        [ -d "dist/macos-arm64" ] && echo "   ${GREEN}✓${NC} ARM64: dist/macos-arm64/"
    fi
    
    # Check Windows build
    if [ -d "dist/windows" ]; then
        print_success "Windows build:"
        echo "   ${GREEN}✓${NC} dist/windows/${APP_NAME}.exe"
    fi
    
    # Check Linux build
    if [ -d "dist/linux" ]; then
        print_success "Linux build:"
        echo "   ${GREEN}✓${NC} dist/linux/${APP_NAME}"
    fi
    
    # Check installers
    if [ -d "dist/installers" ] && [ "$(ls -A dist/installers 2>/dev/null)" ]; then
        echo ""
        print_status "📦 Generated installers:"
        for installer in dist/installers/*; do
            if [ -f "$installer" ]; then
                size=$(du -h "$installer" | cut -f1)
                echo "   ${GREEN}✓${NC} $(basename "$installer") ($size)"
            fi
        done
    fi
else
    print_error "No dist directory found. Build may have failed."
fi

# Clean up spec files unless in debug mode
if [ "$DEBUG_MODE" = false ]; then
    rm -f *.spec
fi

echo ""
print_success "🎉 Build process completed!"
print_status "📁 All builds are in: ./dist/"
print_info "To run the app:"
print_info "  From source: ./run-python-source.sh"
print_info "  From binary: ./run-python.sh"