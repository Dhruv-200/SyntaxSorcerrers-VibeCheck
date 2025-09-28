#!/usr/bin/env python3
"""
Setup script for Classroom Video Analytics System
"""

import subprocess
import sys
import os
import cv2

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 8):
        print("Error: Python 3.8 or higher is required")
        print(f"Current version: {sys.version}")
        return False
    print(f"✓ Python version: {sys.version.split()[0]}")
    return True

def install_requirements():
    """Install required packages"""
    print("Installing required packages...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✓ All packages installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"Error installing packages: {e}")
        return False

def verify_opencv():
    """Verify OpenCV installation"""
    try:
        import cv2
        print(f"✓ OpenCV version: {cv2.__version__}")
        
        # Test HOG descriptor
        hog = cv2.HOGDescriptor()
        hog.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())
        print("✓ HOG descriptor for people detection is working")
        return True
    except ImportError:
        print("Error: OpenCV not properly installed")
        return False
    except Exception as e:
        print(f"Error testing OpenCV: {e}")
        return False

def verify_other_packages():
    """Verify other required packages"""
    packages = ['numpy', 'matplotlib', 'pandas', 'flask', 'plotly']
    
    for package in packages:
        try:
            __import__(package)
            print(f"✓ {package} imported successfully")
        except ImportError:
            print(f"Error: {package} not properly installed")
            return False
    
    return True

def create_directories():
    """Create necessary directories"""
    directories = ['analysis_output', 'templates', 'static/css', 'static/js']
    
    for directory in directories:
        if not os.path.exists(directory):
            os.makedirs(directory)
            print(f"✓ Created directory: {directory}")
        else:
            print(f"✓ Directory exists: {directory}")

def test_video_analyzer():
    """Test if video analyzer can be imported"""
    try:
        from video_analyzer import VideoAnalyzer
        print("✓ Video analyzer module imported successfully")
        return True
    except ImportError as e:
        print(f"Error importing video analyzer: {e}")
        return False

def test_dashboard():
    """Test if dashboard can be imported"""
    try:
        from dashboard import DashboardData
        print("✓ Dashboard module imported successfully")
        return True
    except ImportError as e:
        print(f"Error importing dashboard: {e}")
        return False

def main():
    """Main setup function"""
    print("=" * 60)
    print("Classroom Video Analytics System - Setup")
    print("=" * 60)
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Install requirements
    if not install_requirements():
        sys.exit(1)
    
    # Verify OpenCV
    if not verify_opencv():
        print("\nTrying to fix OpenCV installation...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "uninstall", "opencv-python", "-y"])
            subprocess.check_call([sys.executable, "-m", "pip", "install", "opencv-python==4.8.1.78"])
            if not verify_opencv():
                sys.exit(1)
        except subprocess.CalledProcessError:
            print("Failed to fix OpenCV installation")
            sys.exit(1)
    
    # Verify other packages
    if not verify_other_packages():
        sys.exit(1)
    
    # Create directories
    create_directories()
    
    # Test modules
    if not test_video_analyzer():
        sys.exit(1)
    
    if not test_dashboard():
        sys.exit(1)
    
    print("\n" + "=" * 60)
    print("Setup completed successfully!")
    print("=" * 60)
    print("\nNext steps:")
    print("1. Place your video files in the 'Videos' directory")
    print("2. Run analysis: python video_analyzer.py --video_dir Videos")
    print("3. Start dashboard: python dashboard.py")
    print("4. Open browser: http://localhost:5000")
    print("\nFor detailed instructions, see README.md")

if __name__ == "__main__":
    main()
